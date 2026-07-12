from chatbot_graph import ChatBotGraph


class FakeQAService:
    def ask(self, question):
        assert question == "糖尿病有哪些症状？"
        return {"answer": "糖尿病的症状包括：多饮"}


def test_chatbot_returns_answer_text_from_qa_service():
    chatbot = ChatBotGraph(qa_service=FakeQAService())

    assert chatbot.chat_main("糖尿病有哪些症状？") == "糖尿病的症状包括：多饮"