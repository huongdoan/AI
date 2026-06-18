"""
CLI chatbot — output cuối Tuần 1: gộp client + tools + system prompt.

Chạy: uv run python -m src.chat
"""

from __future__ import annotations

import anthropic
from dotenv import load_dotenv

from src.prompts import MEDICAL_SYSTEM_PROMPT
from src.tools import run_tool_loop

load_dotenv()


def main() -> None:
    client = anthropic.Anthropic()
    messages: list[dict] = []  # lịch sử hội thoại (multi-turn)

    print("MedAssist — trợ lý thông tin y tế (gõ 'quit' để thoát)")
    print("Lưu ý: chỉ là thông tin tham khảo, không thay thế bác sĩ.\n")

    while True:
        try:
            user_input = input("Bạn: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if not user_input or user_input.lower() in {"quit", "exit", "q"}:
            break

        messages.append({"role": "user", "content": user_input})
        answer = run_tool_loop(client, messages, system=MEDICAL_SYSTEM_PROMPT)
        print(f"\nMedAssist: {answer}\n")


if __name__ == "__main__":
    main()
