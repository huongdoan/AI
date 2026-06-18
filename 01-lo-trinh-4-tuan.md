# Lộ trình 4 tuần — AI Engineer Interview Prep

**Mục tiêu:** Pass interview AI Engineer với 4 trụ cột: LLM API, Agent Workflow, RAG/Data, Production.
**Giả định:** Đã rành lập trình + kiến trúc hệ thống. Stack: Python. Thời gian: 2–3h/ngày (~70h/tháng).
**Phương pháp:** Học qua xây sản phẩm thật — **Medical RAG Assistant** (xem `02-medical-rag-spec.md`). Mỗi tuần thêm 1 layer vào sản phẩm.

---

## Tuần 1 — LLM API + Prompt/Context Engineering

> Output cuối tuần: CLI chatbot y tế gọi LLM API, có tool calling, structured output, streaming.

### Ngày 1–2: LLM API cơ bản → nâng cao
- Gọi API OpenAI + Anthropic: messages format, system prompt, temperature/top_p, max_tokens
- **Streaming** (SSE), token counting, context window management
- Error handling: rate limits, retry với exponential backoff, timeout
- 📖 [Anthropic API docs](https://docs.claude.com), [OpenAI API reference](https://platform.openai.com/docs)
- 🛠️ Bài tập: viết wrapper class gọi được cả 2 provider, có retry + streaming

### Ngày 3–4: Tool Use / Function Calling + Structured Output
- Function calling: định nghĩa schema, parse tool_calls, multi-turn tool loop
- Structured output: JSON mode, Pydantic + `instructor` hoặc native structured outputs
- 📖 [OpenAI Cookbook](https://cookbook.openai.com), [Anthropic tool use docs](https://docs.claude.com/en/docs/build-with-claude/tool-use)
- 🛠️ Bài tập: chatbot trả lời triệu chứng, có tool `search_drug_info(name)` và `get_icd_code(diagnosis)` (mock data), output là Pydantic model

### Ngày 5–6: Prompt Engineering + Context Engineering
- Kỹ thuật: few-shot, chain-of-thought, XML tags, role prompting, prefill
- **Context engineering** (chủ đề hot 2026): quản lý cái gì đưa vào context, thứ tự, nén lịch sử hội thoại
- Prompt injection & cách phòng
- 📖 [Anthropic Prompt Engineering Guide](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview) — đọc hết, đây là tài liệu tốt nhất
- 🛠️ Bài tập: viết system prompt cho medical assistant — yêu cầu: từ chối chẩn đoán thay bác sĩ, luôn cite nguồn, escalate khi triệu chứng nguy hiểm. Test 10 edge cases.

### Ngày 7: Evals cơ bản (table stakes 2026)
- Tại sao "vibe check" không đủ; eval = unit test cho LLM
- LLM-as-judge, golden dataset, A/B prompts
- 🛠️ Bài tập: viết script eval 20 câu hỏi y tế, dùng Claude làm judge chấm điểm

---

## Tuần 2 — RAG + Kết nối dữ liệu

> Output cuối tuần: pipeline ingest tài liệu y khoa → vector DB → retrieval → grounded answer có citation.

### Ngày 8–9: Embeddings + Vector DB
- Embedding models (OpenAI text-embedding-3, Voyage), cosine similarity
- Vector DB: chọn 1 để làm chính — khuyến nghị **pgvector** (vì bạn rành hệ thống, Postgres quen thuộc) hoặc **Qdrant**; biết khái niệm Chroma/Pinecone để trả lời interview
- HNSW index, trade-off recall/latency
- 🛠️ Bài tập: ingest 50 trang tài liệu y khoa (WHO fact sheets, hướng dẫn Bộ Y tế) vào pgvector, query thử

### Ngày 10–11: Chunking + Retrieval nâng cao
- Chunking strategies: fixed-size, recursive, semantic, theo cấu trúc document — và tại sao chunking quyết định chất lượng RAG
- **Hybrid search** (BM25 + vector), metadata filtering
- **Reranking** (Cohere Rerank, cross-encoder)
- Query transformation: HyDE, multi-query, query rewriting
- 🛠️ Bài tập: so sánh 3 chiến lược chunking trên cùng bộ docs, đo retrieval hit rate

### Ngày 12–13: RAG pipeline hoàn chỉnh + citation
- Ghép: query → retrieve → rerank → prompt với context → answer + cite nguồn
- Chống hallucination: yêu cầu trả lời chỉ từ context, "I don't know" path
- 📖 [DataCamp RAG interview questions](https://www.datacamp.com/blog/rag-interview-questions) — đọc để biết người ta hỏi gì
- 🛠️ Bài tập: hoàn thiện RAG core của Medical Assistant, câu trả lời có [1][2] trỏ về đoạn gốc

### Ngày 14: RAG Evaluation
- Metrics: faithfulness, answer relevance, context precision/recall
- Tool: **RAGAS** hoặc tự viết LLM-as-judge
- 🛠️ Bài tập: build golden dataset 30 cặp Q&A, chạy RAGAS, ghi lại baseline số liệu (con số này sẽ dùng để kể chuyện trong interview)

---

## Tuần 3 — Agent Workflows

> Output cuối tuần: agent y tế multi-step — phân loại intent, quyết định dùng RAG hay tool, escalation logic.

### Ngày 15–16: Agent fundamentals + LangGraph
- Workflow vs Agent: khi nào dùng chain cố định, khi nào để LLM tự quyết (đọc [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) — bài này gần như chắc chắn được hỏi)
- Patterns: prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer
- **LangGraph**: state, nodes, edges, conditional routing
- 🛠️ Bài tập: chuyển chatbot thành LangGraph với router node: câu hỏi kiến thức → RAG, hỏi thuốc → tool, triệu chứng cấp cứu → escalate

### Ngày 17–18: Tool use trong agent + Memory
- ReAct loop, tool error handling, max iterations
- Memory: conversation history, summarization, long-term memory
- Human-in-the-loop: khi nào agent phải dừng chờ người duyệt (rất quan trọng với healthcare)
- 🛠️ Bài tập: thêm memory + human-approval node cho hành động nhạy cảm

### Ngày 19–20: MCP + Multi-agent
- **MCP (Model Context Protocol)**: chuẩn kết nối tool/data — chủ đề mới, được hỏi nhiều
- Multi-agent: khi nào cần, khi nào là over-engineering (biết nói "không cần multi-agent" cũng là điểm cộng)
- 🛠️ Bài tập: viết 1 MCP server đơn giản expose tool tra cứu thuốc

### Ngày 21: Guardrails + Safety
- Input/output validation, content filtering, PII detection
- Healthcare-specific: disclaimer, không chẩn đoán, escalation
- 🛠️ Bài tập: thêm guardrail layer (regex + LLM classifier) vào agent

---

## Tuần 4 — Production + Hoàn thiện sản phẩm + Interview prep

> Output cuối tuần: sản phẩm deploy được, có observability, và bạn pitch được nó trong 5 phút.

### Ngày 22–23: API service + Streaming
- FastAPI: endpoint chat với SSE streaming, async, background tasks cho ingestion
- Caching: prompt caching (Anthropic/OpenAI native), semantic caching
- 🛠️ Bài tập: wrap agent thành FastAPI service, stream từng token về client

### Ngày 24–25: Observability + Cost/Latency
- Tracing: **Langfuse** (open-source, tự host được) hoặc LangSmith
- Log mọi LLM call: tokens, latency, cost per request
- Tối ưu: model routing (câu dễ → model rẻ), prompt caching, batch
- 🛠️ Bài tập: tích hợp Langfuse, tạo dashboard cost/latency, thêm model router

### Ngày 26–27: Evals trong CI + Security
- Eval chạy tự động khi đổi prompt (regression test)
- Security: prompt injection defense, rate limiting, PII masking, data privacy (HIPAA-awareness — nói được khái niệm là đủ)
- 🛠️ Bài tập: GitHub Action chạy eval suite, fail nếu faithfulness < ngưỡng

### Ngày 28: Deploy + README
- Docker hóa, deploy (Railway/Fly.io/VPS), demo video ngắn
- README kể chuyện: vấn đề → kiến trúc → trade-offs → số liệu eval

### Ngày 29–30: Interview prep tổng lực
- Ôn `03-interview-prep.md`: mock answer thành tiếng cho từng câu
- Chuẩn bị 5-minute pitch về sản phẩm: kiến trúc diagram, 3 trade-off decisions, số liệu
- System design drill: "Design a RAG system for X" — luyện vẽ và nói 3 lần với 3 domain khác nhau

---

## Tài liệu cốt lõi (ưu tiên theo thứ tự)

1. **[Anthropic docs](https://docs.claude.com)** — prompt engineering, tool use, agents. Chất lượng cao nhất.
2. **[Building Effective Agents (Anthropic)](https://www.anthropic.com/research/building-effective-agents)** — bắt buộc đọc.
3. **Chip Huyen — "AI Engineering" (O'Reilly, 2025)** — sách nền tảng tốt nhất cho production AI. Đọc rải trong tháng.
4. **[OpenAI Cookbook](https://cookbook.openai.com)** — code mẫu thực dụng.
5. **[LangGraph docs + tutorials](https://langchain-ai.github.io/langgraph/)** — cho tuần 3.
6. **[DeepLearning.AI short courses](https://www.deeplearning.ai/short-courses/)** (miễn phí, 1-2h/course): "Building Agentic RAG", "LangGraph", "Evaluating AI Agents" — xem khi cần bổ trợ.
7. **[RAGAS docs](https://docs.ragas.io)**, **[Langfuse docs](https://langfuse.com/docs)** — cho eval + observability.

## Nguyên tắc

- **Code > đọc.** Tỷ lệ 70% làm / 30% đọc. Mỗi khái niệm phải có code chạy được.
- **Một sản phẩm xuyên suốt.** Đừng làm 5 demo nhỏ — interview muốn nghe 1 câu chuyện sâu với trade-offs thật.
- **Ghi lại số liệu.** "Tôi tăng faithfulness từ 0.72 lên 0.89 bằng reranking" ăn đứt "tôi biết RAG".
- **Cuối mỗi tuần:** tự trả lời 5 câu interview của tuần đó thành tiếng (xem file 03).
