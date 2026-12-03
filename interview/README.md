# Solar Mini 4 면접 챗봇

## 환경 설정

PowerShell에서 `interview` 폴더로 이동한 뒤 실행합니다.

```powershell
uv sync
```

이 프로젝트는 Python 3.12와 표준 라이브러리만 사용합니다. API 키는 상위 `sesac-day02/.env`의 `UPSTAGE_API_KEY`를 읽습니다.

## 실행

저장소 루트에서:

```powershell
uv run --project interview python interview/chat.py
```

또는 `interview` 폴더에서:

```powershell
uv run python chat.py
```

`종료`를 입력하면 면접을 마칩니다. `uv sync`로 만든 가상환경을 명시해서 실행하려면 `uv run`이 `.venv`의 Python을 선택하므로 별도 활성화가 필요 없습니다.

## 테스트

`interview` 폴더에서:

```powershell
uv run python -m unittest -v test_chat
```
