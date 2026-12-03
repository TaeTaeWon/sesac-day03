"""간단한 Solar Mini 4 멀티턴 면접 챗봇."""

import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_URL = "https://api.upstage.ai/v1/chat/completions"
MODEL = "solar-mini-4"
ENV_PATH = Path(__file__).resolve().parents[2] / "sesac-day02" / ".env"
SYSTEM_PROMPT = """너는 한국어로 진행하는 친절하고 현실적인 IT 직무 면접관이다.
지원자에게 한 번에 질문을 하나만 하고, 답변을 들은 뒤 답변에 근거한 짧은 평가와 꼬리 질문 하나를 한다.
면접이 처음이면 자기소개나 지원 직무를 묻는 질문으로 시작한다. 모르는 내용은 지어내지 않는다."""


def read_api_key(env_path=ENV_PATH):
    """환경 변수나 지정한 .env 파일에서 Upstage 키를 읽는다."""
    key = os.getenv("UPSTAGE_API_KEY")
    if key:
        return key

    try:
        lines = Path(env_path).read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        return None

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        if name.strip() == "UPSTAGE_API_KEY":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            return value or None
    return None


class InterviewChatbot:
    def __init__(self, api_key, opener=urlopen):
        self.api_key = api_key
        self.opener = opener
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def reply(self, text):
        """지원자 답변을 보내고 면접관의 다음 질문을 반환한다."""
        self.messages.append({"role": "user", "content": text})
        body = json.dumps({"model": MODEL, "messages": self.messages}).encode("utf-8")
        request = Request(
            API_URL,
            data=body,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with self.opener(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            self.messages.pop()
            if error.code == 401:
                raise RuntimeError("API 키가 유효하지 않습니다. UPSTAGE_API_KEY를 확인해 주세요.") from error
            if error.code == 429:
                raise RuntimeError("API 사용 한도에 도달했습니다. 잠시 후 다시 시도해 주세요.") from error
            raise RuntimeError(f"Upstage API 오류 (HTTP {error.code})") from error
        except URLError as error:
            self.messages.pop()
            raise RuntimeError(f"Upstage API에 연결할 수 없습니다: {error.reason}") from error
        except (TimeoutError, json.JSONDecodeError, KeyError, IndexError, TypeError) as error:
            self.messages.pop()
            raise RuntimeError("Upstage 응답을 읽지 못했습니다. 잠시 후 다시 시도해 주세요.") from error

        answer = result["choices"][0]["message"]["content"]
        self.messages.append({"role": "assistant", "content": answer})
        return answer


def main():
    api_key = read_api_key()
    if not api_key:
        print(f"API 키를 찾지 못했습니다. {ENV_PATH}에 UPSTAGE_API_KEY를 설정해 주세요.")
        return 1

    chatbot = InterviewChatbot(api_key)
    print("Solar Mini 4 면접 연습을 시작합니다. '종료'를 입력하면 마칩니다.\n")
    try:
        answer = chatbot.reply("면접을 시작해 주세요. 첫 질문을 해 주세요.")
        turn = 1
        print(f"면접관: {answer}\n")
        while True:
            text = input("나: ").strip()
            if text in {"종료", "그만", "quit", "exit"}:
                break
            if not text:
                continue
            answer = chatbot.reply(text)
            turn += 1
            print(f"면접관: {answer}\n[대화 {turn}턴]\n")
    except (KeyboardInterrupt, EOFError):
        print("\n면접을 마칩니다.")
    except RuntimeError as error:
        print(f"오류: {error}", file=sys.stderr)
        return 1

    print("면접 연습을 마쳤습니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
