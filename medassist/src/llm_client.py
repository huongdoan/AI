"""
Ngày 1-2: LLM Client wrapper đa provider — BẢN HOÀN CHỈNH.

Cover: messages format, system prompt, streaming, retry + backoff + jitter,
fallback provider (interview Q#2, Q#32).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterator, Literal

import anthropic
import openai
from dotenv import load_dotenv
from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential_jitter,
)

load_dotenv()

Provider = Literal["anthropic", "openai"]

DEFAULT_MODELS: dict[Provider, str] = {
    "anthropic": "claude-sonnet-4-6",
    "openai": "gpt-4o-mini",
}


@dataclass
class Message:
    role: Literal["user", "assistant"]
    content: str


@dataclass
class LLMResponse:
    text: str
    input_tokens: int
    output_tokens: int
    model: str


def _is_retryable(exc: BaseException) -> bool:
    """Chỉ retry lỗi TẠM THỜI: rate limit (429), 5xx, lỗi mạng.

    KHÔNG retry 4xx khác (400 bad request, 401 sai key, 404 sai model):
    retry bao nhiêu lần cũng fail y hệt → tốn thời gian + che giấu bug.
    """
    if isinstance(exc, (anthropic.RateLimitError, openai.RateLimitError)):
        return True
    if isinstance(exc, (anthropic.APIConnectionError, openai.APIConnectionError)):
        return True
    if isinstance(exc, anthropic.APIStatusError) and exc.status_code >= 500:
        return True
    if isinstance(exc, openai.APIStatusError) and exc.status_code >= 500:
        return True
    return False


# 3 lần, backoff mũ 1s→2s→4s, cộng jitter ngẫu nhiên để tránh
# "thundering herd" (nhiều client cùng retry một thời điểm).
_retry = retry(
    retry=retry_if_exception(_is_retryable),
    stop=stop_after_attempt(3),
    wait=wait_exponential_jitter(initial=1, max=30),
    reraise=True,
)


class LLMClient:
    """Wrapper thống nhất cho Anthropic + OpenAI, có retry + fallback."""

    def __init__(
        self,
        provider: Provider = "anthropic",
        model: str | None = None,
        fallback_provider: Provider | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> None:
        self.provider = provider
        self.model = model or DEFAULT_MODELS[provider]
        self.fallback_provider = fallback_provider
        self.temperature = temperature
        self.max_tokens = max_tokens

        self._anthropic: anthropic.Anthropic | None = None
        self._openai: openai.OpenAI | None = None
        self._ensure_client(provider)

    # ---------- public API ----------

    def chat(
        self,
        messages: list[Message],
        system: str | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        try:
            return self._chat_once(self.provider, self.model, messages, system, temperature)
        except Exception:
            if self.fallback_provider and self.fallback_provider != self.provider:
                fb_model = DEFAULT_MODELS[self.fallback_provider]
                return self._chat_once(
                    self.fallback_provider, fb_model, messages, system, temperature
                )
            raise

    def chat_stream(
        self,
        messages: list[Message],
        system: str | None = None,
    ) -> Iterator[str]:
        if self.provider == "anthropic":
            kwargs: dict = dict(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": m.role, "content": m.content} for m in messages],
            )
            if system:
                kwargs["system"] = system
            assert self._anthropic
            with self._anthropic.messages.stream(**kwargs) as stream:
                yield from stream.text_stream
        else:
            assert self._openai
            stream = self._openai.chat.completions.create(
                model=self.model,
                messages=self._to_openai_messages(messages, system),
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True,
            )
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

    # ---------- internals ----------

    def _ensure_client(self, provider: Provider) -> None:
        if provider == "anthropic" and self._anthropic is None:
            if not os.getenv("ANTHROPIC_API_KEY"):
                raise RuntimeError("Thiếu ANTHROPIC_API_KEY trong .env")
            self._anthropic = anthropic.Anthropic()
        if provider == "openai" and self._openai is None:
            if not os.getenv("OPENAI_API_KEY"):
                raise RuntimeError("Thiếu OPENAI_API_KEY trong .env")
            self._openai = openai.OpenAI()

    @_retry
    def _chat_once(
        self,
        provider: Provider,
        model: str,
        messages: list[Message],
        system: str | None,
        temperature: float | None,
    ) -> LLMResponse:
        self._ensure_client(provider)
        temp = self.temperature if temperature is None else temperature

        if provider == "anthropic":
            kwargs: dict = dict(
                model=model,
                max_tokens=self.max_tokens,
                temperature=temp,
                messages=[{"role": m.role, "content": m.content} for m in messages],
            )
            if system:
                kwargs["system"] = system  # Anthropic: system là tham số riêng
            assert self._anthropic
            resp = self._anthropic.messages.create(**kwargs)
            text = "".join(b.text for b in resp.content if b.type == "text")
            return LLMResponse(
                text=text,
                input_tokens=resp.usage.input_tokens,
                output_tokens=resp.usage.output_tokens,
                model=model,
            )

        assert self._openai
        resp = self._openai.chat.completions.create(
            model=model,
            messages=self._to_openai_messages(messages, system),
            temperature=temp,
            max_tokens=self.max_tokens,
        )
        usage = resp.usage
        return LLMResponse(
            text=resp.choices[0].message.content or "",
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
            model=model,
        )

    @staticmethod
    def _to_openai_messages(
        messages: list[Message], system: str | None
    ) -> list[dict]:
        # OpenAI: system là message đầu tiên với role="system"
        out: list[dict] = [{"role": "system", "content": system}] if system else []
        out += [{"role": m.role, "content": m.content} for m in messages]
        return out


if __name__ == "__main__":
    client = LLMClient(provider="anthropic")
    resp = client.chat(
        [Message(role="user", content="Paracetamol liều tối đa/ngày cho người lớn?")],
        system="Bạn là trợ lý y tế. Trả lời ngắn gọn, luôn khuyên hỏi bác sĩ/dược sĩ.",
    )
    print(resp.text)
    print(f"\n[tokens: {resp.input_tokens} in / {resp.output_tokens} out]")

    print("\n--- streaming ---")
    for chunk in client.chat_stream(
        [Message(role="user", content="Giải thích ngắn gọn kháng kháng sinh là gì.")]
    ):
        print(chunk, end="", flush=True)
    print()
