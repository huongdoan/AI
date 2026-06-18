# MedAssist — Medical RAG Assistant

Capstone project cho lộ trình 4 tuần (xem `../01-lo-trinh-4-tuan.md`).

## Setup

```bash
cd medassist
uv sync                       # tạo .venv + cài dependencies từ pyproject.toml
copy .env.example .env        # rồi điền API key
```

Thêm package mới: `uv add <package>`. Chạy script: `uv run python -m tests.test_llm_client`.

Lấy API key: [console.anthropic.com](https://console.anthropic.com) và/hoặc [platform.openai.com](https://platform.openai.com). Chỉ cần 1 trong 2 để bắt đầu, nhưng nên có cả 2 để làm multi-provider.

## Tiến độ Tuần 1

- [ ] **Ngày 1–2:** `src/llm_client.py` — wrapper đa provider, retry, streaming → chạy `uv run python -m tests.test_llm_client`
- [ ] **Ngày 3–4:** `src/tools.py` — function calling + structured output
- [ ] **Ngày 5–6:** `src/prompts.py` — system prompt an toàn cho medical assistant
- [ ] **Ngày 7:** `evals/` — eval script đầu tiên

## Cấu trúc

```
medassist/
├── src/
│   ├── llm_client.py    # Ngày 1-2: wrapper đa provider, retry, streaming, fallback
│   ├── tools.py         # Ngày 3-4: function calling + mock medical tools
│   ├── structured.py    # Ngày 3-4: structured output (Pydantic + retry-feedback)
│   ├── prompts.py       # Ngày 5-6: system prompt an toàn + 10 edge cases
│   └── chat.py          # CLI chatbot (output cuối tuần 1): uv run python -m src.chat
├── evals/
│   ├── dataset.json     # Ngày 7: 15 test cases
│   └── run_eval.py      # LLM-as-judge: uv run python -m evals.run_eval
├── tests/
│   └── test_llm_client.py  # uv run python -m tests.test_llm_client
├── pyproject.toml
└── .env.example
```

Đáp án câu hỏi tuần 1: xem `../04-tuan1-dap-an.md`.
