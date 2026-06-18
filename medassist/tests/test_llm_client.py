"""Smoke test cho Ngày 1-2. Chạy: python -m tests.test_llm_client (từ thư mục medassist).

Pass hết = xong bài tập. Cần API key thật trong .env (tốn vài cent).
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.llm_client import LLMClient, Message


def test_basic_chat():
    client = LLMClient()
    resp = client.chat([Message(role="user", content="Say exactly: OK")])
    assert resp.text.strip(), "text rỗng"
    assert resp.input_tokens > 0 and resp.output_tokens > 0, "thiếu token usage"
    print(f"✓ basic chat ({resp.input_tokens} in / {resp.output_tokens} out)")


def test_system_prompt():
    client = LLMClient()
    resp = client.chat(
        [Message(role="user", content="What are you?")],
        system="You are a pirate. Always say 'Arrr' in every reply.",
    )
    assert "arr" in resp.text.lower(), f"system prompt không được áp dụng: {resp.text[:100]}"
    print("✓ system prompt")


def test_multi_turn():
    client = LLMClient()
    resp = client.chat([
        Message(role="user", content="My name is Huong. Remember it."),
        Message(role="assistant", content="Got it, your name is Huong."),
        Message(role="user", content="What is my name? Answer with just the name."),
    ])
    assert "huong" in resp.text.lower(), f"mất context multi-turn: {resp.text[:100]}"
    print("✓ multi-turn")


def test_temperature_zero_deterministic():
    client = LLMClient(temperature=0.0)
    prompt = [Message(role="user", content="Give one random English noun. Just the word.")]
    a = client.chat(prompt).text.strip().lower()
    b = client.chat(prompt).text.strip().lower()
    # temperature=0 thường (không tuyệt đối) deterministic
    print(f"{'✓' if a == b else '~'} temperature=0: '{a}' vs '{b}'"
          + ("" if a == b else " (khác nhau — đọc thêm về tại sao temp=0 vẫn không đảm bảo 100%)"))


def test_streaming():
    client = LLMClient()
    chunks = list(client.chat_stream([Message(role="user", content="Count from 1 to 5.")]))
    assert len(chunks) > 1, f"chỉ nhận {len(chunks)} chunk — chưa stream thật?"
    assert "".join(chunks).strip(), "stream rỗng"
    print(f"✓ streaming ({len(chunks)} chunks)")


def test_fallback_provider():
    """Optional — chỉ chạy nếu bạn có cả 2 API key."""
    if not (os.getenv("ANTHROPIC_API_KEY") and os.getenv("OPENAI_API_KEY")):
        print("- fallback: bỏ qua (cần cả 2 key)")
        return
    client = LLMClient(provider="anthropic", model="model-khong-ton-tai",
                       fallback_provider="openai")
    resp = client.chat([Message(role="user", content="Say OK")])
    assert resp.text.strip(), "fallback không hoạt động"
    print(f"✓ fallback sang provider khác (model dùng: {resp.model})")


if __name__ == "__main__":
    for fn in [test_basic_chat, test_system_prompt, test_multi_turn,
               test_temperature_zero_deterministic, test_streaming, test_fallback_provider]:
        try:
            fn()
        except NotImplementedError:
            print(f"✗ {fn.__name__}: chưa implement")
        except AssertionError as e:
            print(f"✗ {fn.__name__}: {e}")
    print("\nXong. Pass hết → sang Ngày 3-4 (tool calling).")
