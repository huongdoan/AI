# Spec: MedAssist — Medical RAG Assistant (Capstone)

**One-liner:** Trợ lý y tế trả lời câu hỏi sức khỏe dựa trên tài liệu y khoa chính thống, có trích dẫn nguồn, agent routing, và escalation khi phát hiện triệu chứng nguy hiểm.

**Mục đích thật:** Vehicle để học + demo trong interview. Mỗi thành phần map trực tiếp vào 1 chủ đề interview.

---

## Kiến trúc

```
                          ┌─────────────────────────────┐
User ──► FastAPI (SSE) ──►│  Guardrail (input check)    │
                          └──────────┬──────────────────┘
                                     ▼
                          ┌─────────────────────────────┐
                          │  Router Node (LangGraph)    │
                          │  phân loại intent           │
                          └──┬───────┬───────┬──────────┘
                             ▼       ▼       ▼
                      ┌────────┐ ┌───────┐ ┌────────────┐
                      │  RAG   │ │ Tools │ │ Escalation │
                      │ node   │ │ node  │ │ node       │
                      └───┬────┘ └───┬───┘ └────┬───────┘
                          ▼          ▼          ▼
                          ┌─────────────────────────────┐
                          │  Answer + Citations         │
                          │  Guardrail (output check)   │
                          └─────────────────────────────┘

Ingestion (offline): PDF/HTML ──► chunk ──► embed ──► pgvector
Observability: mọi node log vào Langfuse (tokens, latency, cost)
```

## Tech stack

| Layer | Lựa chọn | Lý do nói trong interview |
|---|---|---|
| LLM | Claude / GPT qua API, có model router | Câu dễ → model rẻ, giảm ~60% cost |
| Orchestration | LangGraph | State machine rõ ràng, dễ test từng node, human-in-the-loop |
| Vector DB | pgvector | Tận dụng Postgres ops sẵn có, không thêm infra mới; biết trade-off vs Qdrant/Pinecone |
| Retrieval | Hybrid (BM25 + vector) + rerank | Thuật ngữ y khoa cần exact match, vector miss tên thuốc |
| Structured output | Pydantic + instructor | Type-safe, validate được |
| API | FastAPI + SSE | Async, streaming UX |
| Eval | RAGAS + LLM-as-judge, chạy trong CI | Regression test khi đổi prompt |
| Observability | Langfuse (self-host) | Trace từng request, cost tracking |

## Dữ liệu

- WHO fact sheets, CDC pages, hướng dẫn chẩn đoán Bộ Y tế (public PDF)
- ~100–200 trang là đủ — chất lượng chunking quan trọng hơn số lượng
- Mock DB thuốc (tên, liều, tương tác) cho tool calling

## Tools (function calling)

- `search_drug_info(name)` — tra cứu thuốc từ mock DB
- `check_drug_interaction(drug_a, drug_b)`
- `find_specialty(symptoms)` — gợi ý chuyên khoa

## Safety design (điểm ăn tiền trong interview healthcare)

- System prompt: không chẩn đoán, không kê đơn, luôn khuyên gặp bác sĩ
- Escalation node: phát hiện red-flag symptoms (đau ngực, khó thở, ý định tự hại) → trả lời khẩn cấp ngay, bỏ qua RAG
- Output guardrail: kiểm tra câu trả lời có citation, không bịa thuốc/liều
- "I don't know" path: retrieval score thấp → từ chối trả lời thay vì bịa
- PII: không log nội dung nhạy cảm raw; nói được khái niệm HIPAA/data privacy

## Milestones (khớp lộ trình)

- **Tuần 1:** CLI chat + tools + structured output + system prompt an toàn
- **Tuần 2:** RAG pipeline + citations + RAGAS baseline
- **Tuần 3:** LangGraph router + memory + escalation + guardrails
- **Tuần 4:** FastAPI + streaming + Langfuse + eval CI + Docker + deploy

## Số liệu cần ghi lại (để kể trong interview)

- Retrieval hit rate trước/sau hybrid search + reranking
- Faithfulness score trước/sau khi siết prompt
- Cost per request trước/sau model routing + caching
- P95 latency, và bạn đã giảm nó thế nào

## Trade-offs phải nói được

1. pgvector vs vector DB chuyên dụng (đơn giản hóa infra vs scale)
2. Chunk size nhỏ (precision) vs lớn (context) — bạn đã test và chọn gì, tại sao
3. Workflow cố định vs agent tự quyết — tại sao router cố định đáng tin hơn cho healthcare
4. RAG vs fine-tuning — tại sao RAG đúng cho knowledge cập nhật được
