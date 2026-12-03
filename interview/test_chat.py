import json
import unittest

from chat import InterviewChatbot, MODEL


class FakeResponse:
    def __init__(self, answer):
        self.answer = answer

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps({"choices": [{"message": {"content": self.answer}}]}).encode()


class InterviewChatbotTests(unittest.TestCase):
    def test_keeps_context_across_turns(self):
        requests = []

        def fake_opener(request, timeout):
            requests.append(json.loads(request.data.decode()))
            return FakeResponse(f"질문 {len(requests)}")

        chatbot = InterviewChatbot("test-key", opener=fake_opener)
        self.assertEqual(chatbot.reply("시작"), "질문 1")
        self.assertEqual(chatbot.reply("첫 답변"), "질문 2")

        self.assertEqual(len(requests), 2)
        self.assertEqual(requests[0]["model"], MODEL)
        self.assertEqual(len(requests[0]["messages"]), 2)
        self.assertEqual(len(requests[1]["messages"]), 4)
        self.assertEqual(requests[1]["messages"][-2]["content"], "질문 1")
        self.assertEqual(requests[1]["messages"][-1]["content"], "첫 답변")
        self.assertEqual(len(chatbot.messages), 5)


if __name__ == "__main__":
    unittest.main()
