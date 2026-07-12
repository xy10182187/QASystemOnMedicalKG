#!/usr/bin/env python3
# coding: utf-8

from backend.app.services.qa_service import QAService


class ChatBotGraph:
    def __init__(self, qa_service=None):
        self.qa_service = qa_service if qa_service is not None else QAService()

    def chat_main(self, sent):
        return self.qa_service.ask(sent)["answer"]


if __name__ == "__main__":
    handler = ChatBotGraph()
    while True:
        question = input("用户：")
        answer = handler.chat_main(question)
        print("小勇：", answer)