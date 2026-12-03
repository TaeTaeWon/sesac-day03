"""Collect up to ten pages of AI Times article-list metadata."""

from __future__ import annotations

import csv
from html import unescape
import json
import os
import re
import socket
import sys
import tempfile
import time
from datetime import date, datetime
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode, urljoin
from urllib.request import HTTPCookieProcessor, Request, build_opener
from urllib.error import HTTPError, URLError


BASE_URL = "https://www.aitimes.com"
LIST_URL = f"{BASE_URL}/news/articleList.html?view_type=sm"
PAGING_URL = f"{BASE_URL}/news/ajaxArticlePaging.php"

OUTPUT_PATH = Path(__file__).with_name("news_aitimes.csv")
STATE_PATH = Path(__file__).with_name(".aitimes-progress.json")

MAX_PAGES = 10
LIST_PER_PAGE = 20
PAGE_PER_PAGE = 10
TOTAL_ARTICLES = 38625
CSV_FIELDS = ("제목", "날짜", "기자", "링크")

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/158.0.0.0 Safari/537.36"
    ),
}
HTTP_OPENER = build_opener(HTTPCookieProcessor(CookieJar()))


def _request_bytes(url: str, *, referer: str | None = None, ajax: bool = False) -> bytes:
    headers = dict(REQUEST_HEADERS)
    if referer:
        headers["Referer"] = referer
    if ajax:
        headers["X-Requested-With"] = "XMLHttpRequest"
        headers["Accept"] = "application/json, text/javascript, */*; q=0.01"

    last_error: OSError | None = None
    for attempt in range(2):
        try:
            with HTTP_OPENER.open(Request(url, headers=headers), timeout=30) as response:
                return response.read()
        except (HTTPError, URLError, TimeoutError, socket.timeout, OSError) as error:
            last_error = error
            if attempt == 0:
                time.sleep(1)

    raise RuntimeError(f"요청이 2회 실패했습니다: {url}: {last_error}") from last_error


def _format_date(value: str, reference_date: date, published_date: str = "") -> str:
    """Combine the list's MM-DD HH:MM value with its known publication year."""
    time_match = re.search(r"(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{2})", value)
    if not time_match:
        raise ValueError(f"기사 날짜를 읽을 수 없습니다: {value!r}")

    month, day, hour, minute = map(int, time_match.groups())
    if published_date:
        try:
            year = date.fromisoformat(published_date).year
        except ValueError:
            year = reference_date.year
    else:
        year = reference_date.year
        # The newest-first list can cross a year boundary.
        if (month, day) > (reference_date.month, reference_date.day):
            year -= 1

    return datetime(year, month, day, hour, minute).strftime("%Y-%m-%d %H:%M")


def _article_row(
    title: str,
    display_date: str,
    reporter: str,
    link: str,
    reference_date: date,
    published_date: str = "",
) -> dict[str, str]:
    title = unescape(title).strip()
    display_date = unescape(display_date).strip()
    reporter = unescape(reporter).strip()
    link = unescape(link).strip()
    return {
        "제목": title,
        "날짜": _format_date(display_date, reference_date, published_date),
        "기자": reporter,
        "링크": urljoin(BASE_URL, link),
    }


def _load_csv() -> list[dict[str, str]]:
    if not OUTPUT_PATH.exists():
        return []

    with OUTPUT_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if tuple(reader.fieldnames or ()) != CSV_FIELDS:
            raise ValueError(
                f"CSV 헤더가 예상과 다릅니다. 필요한 헤더: {','.join(CSV_FIELDS)}"
            )
        rows = [
            {field: row.get(field, "") or "" for field in CSV_FIELDS}
            for row in reader
        ]
    decoded_rows = [
        {field: unescape(value).strip() for field, value in row.items()}
        for row in rows
    ]
    if decoded_rows != rows:
        _write_csv(decoded_rows)
    return decoded_rows


def _write_csv(rows: list[dict[str, str]]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp_name = ""
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8-sig",
            newline="",
            dir=OUTPUT_PATH.parent,
            delete=False,
        ) as csv_file:
            temp_name = csv_file.name
            writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
            csv_file.flush()
            os.fsync(csv_file.fileno())
        os.replace(temp_name, OUTPUT_PATH)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def _load_progress() -> tuple[int, bool, date]:
    if not OUTPUT_PATH.exists() or not STATE_PATH.exists():
        return 0, False, date.today()
    try:
        with STATE_PATH.open("r", encoding="utf-8") as state_file:
            state = json.load(state_file)
        if state.get("version") != 2:
            return 0, False, date.today()
        completed_page = int(state.get("completed_page", 0))
        finished = bool(state.get("finished", False))
        reference_date = date.fromisoformat(state.get("reference_date", ""))
        if completed_page:
            return max(0, min(completed_page, MAX_PAGES)), finished, reference_date
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        pass
    return 0, False, date.today()


def _save_progress(
    completed_page: int,
    finished: bool,
    reference_date: date,
) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp_name = ""
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=STATE_PATH.parent,
            delete=False,
        ) as state_file:
            temp_name = state_file.name
            json.dump(
                {
                    "version": 2,
                    "completed_page": completed_page,
                    "finished": finished,
                    "reference_date": reference_date.isoformat(),
                },
                state_file,
            )
            state_file.flush()
            os.fsync(state_file.fileno())
        os.replace(temp_name, STATE_PATH)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def _prime_session() -> None:
    """Initialize cookies/session state from the verified article-list page."""
    _request_bytes(LIST_URL)


def _fetch_page(page_number: int, reference_date: date) -> list[dict[str, str]]:
    query = urlencode(
        {
            "total": TOTAL_ARTICLES,
            "list_per_page": LIST_PER_PAGE,
            "page_per_page": PAGE_PER_PAGE,
            "page": page_number,
            "view_type": "sm",
            "box_idxno": 0,
        }
    )
    request_url = f"{PAGING_URL}?{query}"
    payload = json.loads(
        _request_bytes(request_url, referer=LIST_URL, ajax=True).decode("utf-8")
    )

    if payload.get("result") != "success":
        raise RuntimeError(f"{page_number}쪽 요청이 성공하지 않았습니다.")
    articles = payload.get("data")
    if not isinstance(articles, list):
        raise ValueError("응답의 data 필드가 기사 목록 배열이 아닙니다.")

    rows = []
    for article in articles:
        rows.append(
            _article_row(
                str(article.get("title") or ""),
                str(article.get("viewDateTime") or ""),
                str(article.get("user_name") or ""),
                str(article.get("link_url") or ""),
                reference_date,
                str(article.get("pub_date") or ""),
            )
        )
    return rows


def _append_unique(
    existing_rows: list[dict[str, str]],
    new_rows: list[dict[str, str]],
    seen_links: set[str],
) -> list[dict[str, str]]:
    merged = list(existing_rows)
    for row in new_rows:
        if row["제목"] and row["링크"] and row["링크"] not in seen_links:
            merged.append(row)
            seen_links.add(row["링크"])
    return merged


def main() -> None:
    existing_rows = _load_csv()
    seen_links = {row["링크"] for row in existing_rows if row["링크"]}
    completed_page, finished, reference_date = _load_progress()

    if finished or completed_page >= MAX_PAGES:
        print(f"수집이 이미 완료되었습니다: {OUTPUT_PATH}")
        return

    if completed_page:
        print(f"완료된 {completed_page}쪽은 건너뜁니다.")
    _prime_session()

    for page_number in range(completed_page + 1, MAX_PAGES + 1):
        time.sleep(1)
        rows = _fetch_page(page_number, reference_date)
        existing_rows = _append_unique(existing_rows, rows, seen_links)
        _write_csv(existing_rows)

        # The site's pagination code treats an empty data array as the end.
        is_last_page = not rows
        completed_page = page_number
        finished = is_last_page or page_number == MAX_PAGES
        _save_progress(completed_page, finished, reference_date)
        print(f"{page_number}쪽 저장: {len(rows)}건")
        if finished:
            break

    print(f"CSV 저장 완료: {OUTPUT_PATH}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"수집 중 오류가 발생했습니다: {error}", file=sys.stderr)
        raise SystemExit(1) from error
