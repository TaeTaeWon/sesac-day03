#!/usr/bin/env python3
"""Incrementally collect the HOLLYS store list into a resumable CSV.

Uses only the Python standard library. Existing rows are loaded first and
identified by normalized store name + address, so reruns skip saved stores.
Each page that adds stores is committed with an atomic file replacement.
"""

from __future__ import annotations

import argparse
import csv
import os
import random
import sys
import time
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


BASE_URL = "https://www.hollys.co.kr/store/korea/korStore2.do"
FIELDS = ["지역", "매장명", "현황", "주소", "매장 서비스", "전화번호"]
EXPECTED_HEADERS = ["지역", "매장명", "현황", "주소", "매장 서비스", "전화번호"]
USER_AGENT = "Mozilla/5.0 (compatible; StoreListCollector/1.0)"
REQUEST_TIMEOUT_SECONDS = 25
MAX_RETRIES = 4
MAX_PAGES = 2000


class StoreTableParser(HTMLParser):
    """Read HTML tables while preserving service icon alt labels."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[list[dict[str, Any]]] = []
        self.table_stack: list[list[dict[str, Any]]] = []
        self.row: dict[str, Any] | None = None
        self.cell_parts: list[str] | None = None
        self.cell_services: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "table":
            self.table_stack.append([])
        elif tag == "tr" and self.table_stack:
            self.row = {"cells": [], "services": []}
        elif tag in ("td", "th") and self.row is not None:
            self.cell_parts = []
            self.cell_services = []
        elif tag == "br" and self.cell_parts is not None:
            self.cell_parts.append(" ")
        elif tag == "img" and self.cell_parts is not None:
            # The fourth (zero-based) data cell contains the store service icons.
            if self.row is not None and len(self.row["cells"]) == 4:
                label = (attributes.get("alt") or attributes.get("title") or "").strip()
                if label and label not in self.cell_services:
                    self.cell_services.append(label)

    def handle_data(self, data: str) -> None:
        if self.cell_parts is not None:
            self.cell_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self.row is not None and self.cell_parts is not None:
            value = " ".join("".join(self.cell_parts).split())
            self.row["cells"].append(value)
            if len(self.row["cells"]) == 5:
                self.row["services"] = self.cell_services[:]
            self.cell_parts = None
            self.cell_services = []
        elif tag == "tr" and self.row is not None:
            if self.table_stack:
                self.table_stack[-1].append(self.row)
            self.row = None
            self.cell_parts = None
        elif tag == "table" and self.table_stack:
            table = self.table_stack.pop()
            # Nested tables are not expected in the store list. Keep the outer
            # table as the useful one if a nested table was encountered.
            if self.table_stack:
                self.table_stack[-1].extend(table)
            else:
                self.tables.append(table)


def normalize(value: str) -> str:
    """Normalize spacing and Unicode for stable duplicate detection."""
    return " ".join(unicodedata.normalize("NFKC", value).split()).casefold()


def store_key(row: dict[str, str]) -> tuple[str, str]:
    return normalize(row.get("매장명", "")), normalize(row.get("주소", ""))


def load_saved_rows(csv_path: Path) -> tuple[list[dict[str, str]], set[tuple[str, str]]]:
    if not csv_path.exists():
        return [], set()

    rows: list[dict[str, str]] = []
    keys: set[tuple[str, str]] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(
                f"기존 CSV에 필요한 열이 없습니다: {', '.join(missing)}. "
                "기존 파일은 변경하지 않았습니다."
            )
        for source_row in reader:
            row = {field: (source_row.get(field) or "").strip() for field in FIELDS}
            rows.append(row)
            keys.add(store_key(row))
    return rows, keys


def parse_store_page(html: str, page_number: int) -> list[dict[str, str]]:
    parser = StoreTableParser()
    parser.feed(html)
    header = [normalize(value) for value in EXPECTED_HEADERS]

    for table in parser.tables:
        header_index = next(
            (
                index
                for index, row in enumerate(table)
                if [normalize(value) for value in row["cells"][: len(header)]] == header
            ),
            None,
        )
        if header_index is None:
            continue

        results: list[dict[str, str]] = []
        for parsed_row in table[header_index + 1 :]:
            cells = parsed_row["cells"]
            if len(cells) < 6:
                continue
            row = {
                "지역": cells[0],
                "매장명": cells[1],
                "현황": cells[2],
                "주소": cells[3],
                "매장 서비스": ", ".join(parsed_row["services"]),
                "전화번호": cells[5],
            }
            if row["매장명"] and row["주소"]:
                results.append(row)
        return results

    raise ValueError(
        f"{page_number}페이지 응답에서 매장 표의 열 제목을 찾지 못했습니다. "
        "일시적인 오류 페이지일 수 있어 수집을 중단합니다."
    )


def fetch_page(page_number: int) -> list[dict[str, str]]:
    query = urlencode({"pageNo": page_number, "sido": "", "gugun": "", "store": ""})
    request = Request(
        f"{BASE_URL}?{query}",
        headers={"User-Agent": USER_AGENT, "Accept": "text/html"},
    )
    last_error: Exception | None = None

    for attempt in range(MAX_RETRIES):
        try:
            with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                status = getattr(response, "status", 200)
                if status != 200:
                    raise RuntimeError(f"HTTP {status}")
                body = response.read()
                charset = response.headers.get_content_charset() or "utf-8"
            html = body.decode(charset, errors="replace")
            return parse_store_page(html, page_number)
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, RuntimeError) as error:
            last_error = error
            if attempt + 1 < MAX_RETRIES:
                delay = min(2**attempt, 8) + random.uniform(0, 0.5)
                print(
                    f"  {page_number}페이지 요청 실패 ({attempt + 1}/{MAX_RETRIES}): "
                    f"{error}; {delay:.1f}초 후 재시도",
                    file=sys.stderr,
                )
                time.sleep(delay)

    raise RuntimeError(
        f"{page_number}페이지를 {MAX_RETRIES}회 요청했지만 가져오지 못했습니다: {last_error}"
    )


def save_atomically(csv_path: Path, rows: list[dict[str, str]]) -> None:
    temporary_path = csv_path.with_name(csv_path.name + ".tmp")
    try:
        with temporary_path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary_path, csv_path)
    finally:
        # If the process is interrupted before replacement, the original CSV
        # remains intact. A leftover temporary file is safely overwritten next run.
        if temporary_path.exists():
            try:
                temporary_path.unlink()
            except OSError:
                pass


def collect(csv_path: Path) -> int:
    rows, known_keys = load_saved_rows(csv_path)
    original_count = len(rows)
    print(f"저장된 매장 {original_count}개를 확인했습니다: {csv_path}")

    scanned_pages = 0
    added_count = 0
    try:
        for page_number in range(1, MAX_PAGES + 1):
            page_rows = fetch_page(page_number)
            scanned_pages += 1
            if not page_rows:
                print(f"{page_number}페이지가 비어 있어 수집을 마칩니다.")
                break

            new_rows = []
            for row in page_rows:
                key = store_key(row)
                if key in known_keys:
                    continue
                known_keys.add(key)
                new_rows.append(row)

            if new_rows:
                rows.extend(new_rows)
                # Commit after every page with new data. A later failure or
                # interruption cannot discard previously committed pages.
                save_atomically(csv_path, rows)
                added_count += len(new_rows)

            print(
                f"페이지 {page_number}: {len(page_rows)}개 확인, "
                f"신규 {len(new_rows)}개, 누적 {len(rows)}개"
            )
            time.sleep(0.25)
        else:
            raise RuntimeError(f"{MAX_PAGES}페이지까지 확인했지만 목록의 끝을 찾지 못했습니다.")
    except KeyboardInterrupt:
        print("중단 요청을 받았습니다. 이미 저장한 자료는 CSV에 남아 있습니다.", file=sys.stderr)
        return 130
    except Exception as error:
        print(
            f"수집 중단 (페이지 {scanned_pages + 1} 부근): {error}\n"
            f"지금까지 저장된 자료는 보존했습니다. 다시 실행하면 기존 매장은 건너뜁니다.",
            file=sys.stderr,
        )
        return 1

    # If no new rows were found and the CSV did not exist, still create the
    # header-only output for a consistent result.
    if not csv_path.exists():
        save_atomically(csv_path, rows)

    print(
        f"완료: {scanned_pages}페이지 확인, 신규 {added_count}개 저장, "
        f"총 {len(rows)}개 매장 ({csv_path})"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="할리스 매장 목록을 기존 CSV에 중복 없이 이어 수집합니다."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().with_name("hollys-stores.csv"),
        help="저장할 CSV 경로 (기본값: 스크립트와 같은 폴더의 hollys-stores.csv)",
    )
    args = parser.parse_args()
    output_path = args.output.expanduser().resolve()
    if not output_path.parent.is_dir():
        print(f"저장 폴더가 없습니다: {output_path.parent}", file=sys.stderr)
        return 2
    return collect(output_path)


if __name__ == "__main__":
    raise SystemExit(main())
