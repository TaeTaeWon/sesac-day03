# AI타임스 기사 목록 수집 요구사항

## 목표
AI타임스 기사 목록을 1쪽부터 10쪽까지 수집한다. 한 쪽에 기사 20건이므로 모두 받으면 200건이다.

## 목록 요청
- 목록 페이지: https://www.aitimes.com/news/articleList.html?view_type=sm
- 더보기 요청: GET https://www.aitimes.com/news/ajaxArticlePaging.php
- 확인한 요청 값: total=38625, list_per_page=20, page_per_page=10, view_type=sm, box_idxno=0
- page 값은 1부터 10까지 사용한다. 브라우저에서 확인한 실제 값이 달라지면 그 값을 따른다.
- 응답 JSON의 data 배열에 기사 목록이 있으며, 기사 필드는 title, viewDateTime, user_name, link_url이다.
- link_url은 /news/articleView.html?idxno=... 같은 상대 경로일 수 있다.
- 응답에 body와 summary가 있어도 수집하지 않는다.

## 수집 및 저장
- 제목, 날짜, 기자, 링크만 collect/news_aitimes.csv에 저장한다.
- 날짜는 YYYY-MM-DD HH:MM 형식으로 저장한다.
- CSV 첫 줄은 제목,날짜,기자,링크이다.
- 엑셀에서 한글이 깨지지 않게 저장한다.
- 같은 링크를 두 번 저장하지 않는다.
- 요청 사이에 1초씩 쉰다.
- 중간에 멈췄다가 다시 실행하면 이미 완료한 쪽은 건너뛰고 이어서 수집한다.
- HTTP 오류나 시간 초과가 나면 한 번 다시 요청한다. 다시 실패하면 오류 내용을 출력하고 멈춘다.

## 제한사항
- Python 표준 라이브러리만 사용한다.
- pyproject.toml은 수정하지 않는다.
- 스크립트 실행은 내가 터미널에서 직접 한다.
- CSV는 업로드하거나 Git에 포함하지 않는다.

## 완료 확인
- 최대 10쪽, 총 200건을 수집한다.
- 첫 줄이 제목,날짜,기자,링크이다.
- 첫 기사의 제목, 기자, 날짜가 브라우저 목록 맨 위 기사와 같다.
- 링크 중복, 기사 본문, 요약이 없다.