#!/usr/bin/env python3
"""Incrementally collect Starbucks Korea stores into a resumable CSV.

Only Python's standard library is used. The existing CSV is the checkpoint:
every successful region is atomically committed, and reruns skip store codes
already present in the file.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import secrets
import string
import sys
import time
from http.cookiejar import CookieJar
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener


BASE_URL = "https://www.starbucks.co.kr"
MAP_URL = f"{BASE_URL}/store/store_map.do"
SIDO_URL = f"{BASE_URL}/store/getSidoList.do"
STORE_URL = f"{BASE_URL}/store/getStore.do"
PAGE_SIZE_LIMIT = 1000
MAX_RETRIES = 4
REQUEST_TIMEOUT_SECONDS = 30
FIELDS = [
    "매장 코드",
    "사업자 코드",
    "매장명",
    "시도",
    "시군구",
    "지번 주소",
    "도로명 주소",
    "전화번호",
    "위도",
    "경도",
    "개점일",
    "매장 특징",
    "특징 코드",
    "장애인 편의시설",
    "주차 안내",
    "매장 이미지 URL",
]
FEATURE_LABELS = {
    "T03": "스타벅스 리저브",
    "T01": "드라이브 스루",
    "T27": "워크스루",
    "T12": "커뮤니티 스토어",
    "T09": "주차",
    "T30": "블론드",
    "T05": "피지오",
    "T22": "나이트로 콜드 브루 커피",
    "T21": "현금없는 매장",
    "T36": "식약처 위생등급제 인증",
    "T43": "딜리버스",
    "Z9999": "21시 이후 영업 종료 매장",
    "T64": "패스트 서브",
    "P03": "Dog Hook",
    "P04": "텀블러 세척기",
    "P02": "펫 존 매장",
    "P10": "공항내",
    "P50": "해안가",
    "P20": "대학가",
    "P60": "터미널/기차역",
    "P30": "리조트",
    "P70": "병원",
    "P40": "입점",
    "P80": "지하철 인접",
    "P90": "공기청정기",
    "P01": "전기차충전소",
}


def token(length: int = 10) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


class StarbucksApi:
    def __init__(self) -> None:
        cookies = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(cookies))

    def _open(self, request: Request) -> bytes:
        last_error: Exception | None = None
        for attempt in range(MAX_RETRIES):
            try:
                with self.opener.open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                    if response.status != 200:
                        raise RuntimeError(f"HTTP {response.status}")
                    return response.read()
            except (HTTPError, URLError, TimeoutError, OSError, RuntimeError) as error:
                last_error = error
                if attempt + 1 < MAX_RETRIES:
                    delay = min(2**attempt, 8)
                    print(
                        f"요청 실패 ({attempt + 1}/{MAX_RETRIES}): {error}; "
                        f"{delay}초 후 재시도",
                        file=sys.stderr,
                    )
                    time.sleep(delay)
        raise RuntimeError(f"요청을 {MAX_RETRIES}회 시도했지만 실패했습니다: {last_error}")

    def _post_json(self, url: str, values: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            url,
            data=urlencode(values).encode("utf-8"),
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Origin": BASE_URL,
                "Referer": MAP_URL,
                "X-Requested-With": "XMLHttpRequest",
            },
            method="POST",
        )
        last_error: Exception | None = None
        for attempt in range(MAX_RETRIES):
            body = self._open(request)
            try:
                result = json.loads(body.decode("utf-8-sig"))
                if not isinstance(result, dict) or not isinstance(result.get("list"), list):
                    raise ValueError("응답에 매장 목록(list)이 없습니다.")
                return result
            except (UnicodeDecodeError, ValueError) as error:
                last_error = error
                if attempt + 1 < MAX_RETRIES:
                    delay = min(2**attempt, 8)
                    print(
                        f"응답 확인 실패 ({attempt + 1}/{MAX_RETRIES}): {error}; "
                        f"{delay}초 후 재요청",
                        file=sys.stderr,
                    )
                    time.sleep(delay)
        raise ValueError(f"JSON 응답을 확인하지 못했습니다: {last_error}") from last_error

    def initialize(self) -> None:
        request = Request(
            MAP_URL,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml",
            },
        )
        self._open(request)

    def get_regions(self) -> list[dict[str, str]]:
        response = self._post_json(
            f"{SIDO_URL}?r={token()}",
            {"rndCod": token()},
        )
        regions = [
            {"code": str(item.get("sido_cd") or "").strip(), "name": str(item.get("sido_nm") or "").strip()}
            for item in response["list"]
        ]
        regions = [item for item in regions if item["code"] and item["name"]]
        if not regions:
            raise ValueError("시도 목록 응답이 비어 있습니다.")
        return regions

    def get_stores(self, region_code: str) -> list[dict[str, Any]]:
        nonce = token()
        params = {
            "in_biz_cds": 0,
            "in_scodes": 0,
            "ins_lat": "37.56682",
            "ins_lng": "126.97865",
            "search_text": "",
            "p_sido_cd": region_code,
            "p_gugun_cd": "",
            "isError": "true",
            "in_distance": 0,
            "in_biz_cd": "",
            "iend": PAGE_SIZE_LIMIT,
            "searchType": "C",
            "set_date": "",
            "rndCod": nonce,
        }
        response = self._post_json(f"{STORE_URL}?r={nonce}", params)
        stores = response["list"]
        if len(stores) >= PAGE_SIZE_LIMIT:
            raise ValueError(
                f"지역 코드 {region_code} 응답이 {PAGE_SIZE_LIMIT}개 제한에 도달했습니다. "
                "시군구 단위 조회가 필요하므로 일부 결과를 저장하지 않았습니다."
            )
        return stores


def map_store(source: dict[str, Any], region_name: str) -> dict[str, str]:
    code = str(source.get("s_code") or "").strip()
    name = str(source.get("s_name") or "").strip()
    road_address = str(source.get("doro_address") or "").strip()
    if not code or not name or not road_address:
        raise ValueError("매장 코드, 매장명 또는 도로명 주소가 없는 행을 받았습니다.")

    feature_codes = [
        code.strip()
        for code in str(source.get("theme_state") or "").split("@")
        if code.strip()
    ]
    image = str(source.get("defaultimage") or "").strip()
    if image.startswith("/"):
        image = BASE_URL + image

    return {
        "매장 코드": code,
        "사업자 코드": str(source.get("s_biz_code") or "").strip(),
        "매장명": name,
        "시도": str(source.get("sido_name") or region_name).strip(),
        "시군구": str(source.get("gugun_name") or "").strip(),
        "지번 주소": str(source.get("addr") or "").strip(),
        "도로명 주소": road_address,
        "전화번호": str(source.get("tel") or "").strip(),
        "위도": str(source.get("lat") or "").strip(),
        "경도": str(source.get("lot") or "").strip(),
        "개점일": str(source.get("open_dt") or "").strip(),
        "매장 특징": "; ".join(FEATURE_LABELS[c] for c in feature_codes if c in FEATURE_LABELS),
        "특징 코드": "; ".join(feature_codes),
        "장애인 편의시설": "Y" if source.get("whcroad_yn") == "WHCROAD" else "",
        "주차 안내": str(source.get("park_info") or "").strip(),
        "매장 이미지 URL": image,
    }


def load_existing(path: Path) -> tuple[list[dict[str, str]], set[str]]:
    if not path.exists():
        return [], set()

    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != FIELDS:
            raise ValueError(
                "기존 CSV의 열 구성이 예상과 다릅니다. 파일은 변경하지 않았습니다.\n"
                f"필요한 열: {', '.join(FIELDS)}"
            )
        for source in reader:
            row = {field: (source.get(field) or "").strip() for field in FIELDS}
            store_code = row["매장 코드"]
            if not store_code:
                raise ValueError("기존 CSV에 매장 코드가 빈 행이 있습니다. 파일은 변경하지 않았습니다.")
            rows.append(row)
            seen.add(store_code)
    return rows, seen


def save_atomically(path: Path, rows: list[dict[str, str]]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    try:
        with temporary.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        # A hard stop can leave the temporary file behind; the last committed
        # CSV remains intact and the temporary file is overwritten next time.
        if temporary.exists():
            try:
                temporary.unlink()
            except OSError:
                pass


def collect(output_path: Path) -> int:
    rows, seen_codes = load_existing(output_path)
    print(f"기존 매장 {len(seen_codes)}개를 확인했습니다: {output_path}")

    api = StarbucksApi()
    try:
        api.initialize()
        regions = api.get_regions()
        total_new = 0

        for index, region in enumerate(regions, start=1):
            source_stores = api.get_stores(region["code"])
            new_rows: list[dict[str, str]] = []
            for source in source_stores:
                row = map_store(source, region["name"])
                code = row["매장 코드"]
                if code in seen_codes:
                    continue
                seen_codes.add(code)
                new_rows.append(row)

            if new_rows:
                rows.extend(new_rows)
                # The CSV is the checkpoint. A later API failure will not lose
                # any region already committed here.
                save_atomically(output_path, rows)
                total_new += len(new_rows)

            print(
                f"[{index}/{len(regions)}] {region['name']}: "
                f"{len(source_stores)}개 확인, 신규 {len(new_rows)}개, "
                f"누적 {len(rows)}개"
            )
            time.sleep(0.2)

        if not output_path.exists():
            save_atomically(output_path, rows)
        print(f"완료: 신규 {total_new}개 저장, 총 {len(rows)}개 매장")
        return 0
    except KeyboardInterrupt:
        print("중단되었습니다. 이미 저장된 지역의 자료는 CSV에 남아 있습니다.", file=sys.stderr)
        return 130
    except Exception as error:
        print(
            f"수집을 중단했습니다: {error}\n"
            "이미 CSV에 저장된 자료는 보존했습니다. 다시 실행하면 기존 매장 코드를 건너뜁니다.",
            file=sys.stderr,
        )
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="스타벅스 전국 매장 정보를 기존 CSV에 중복 없이 이어 수집합니다."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().with_name("starbucks-stores.csv"),
        help="저장할 CSV 경로 (기본값: 스크립트와 같은 폴더의 starbucks-stores.csv)",
    )
    args = parser.parse_args()
    output_path = args.output.expanduser().resolve()
    if not output_path.parent.is_dir():
        print(f"저장 폴더가 없습니다: {output_path.parent}", file=sys.stderr)
        return 2
    return collect(output_path)


if __name__ == "__main__":
    raise SystemExit(main())
