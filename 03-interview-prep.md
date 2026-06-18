# Interview Prep — Câu hỏi theo 4 trụ cột

Cách dùng: cuối mỗi tuần, trả lời thành tiếng các câu của tuần đó. Câu nào ấp úng → quay lại code/đọc. Gợi ý trả lời chỉ là khung — câu trả lời tốt phải kèm ví dụ từ sản phẩm của bạn.

---

## 1. LLM API + Prompt Engineering (Tuần 1)

1. **Temperature/top_p ảnh hưởng gì? Khi nào set temperature=0?** → Deterministic cho extraction/classification; cao hơn cho creative.
2. **Xử lý rate limit và failure từ LLM API thế nào trong production?** → Retry + exponential backoff + jitter, fallback model, circuit breaker, queue.
3. **Function calling hoạt động thế nào dưới hood?** → Model trả structured intent, code của bạn thực thi, đưa result lại vào context, loop.
4. **Làm sao đảm bảo LLM trả về JSON hợp lệ 100%?** → Native structured outputs / JSON mode + Pydantic validation + retry với error message.
5. **Context window đầy thì làm gì?** → Summarize history, sliding window, RAG hóa lịch sử, prompt caching.
6. **Prompt injection là gì, phòng thế nào?** → Tách system/user, delimiters, output validation, least-privilege tools, không đưa secret vào prompt.
7. **Few-shot vs fine-tuning — khi nào dùng gì?** → Few-shot: nhanh, đổi được ngay. Fine-tune: style/format ổn định, khối lượng lớn, không phải để nhồi kiến thức.
8. **Đánh giá 2 prompt cái nào tốt hơn bằng cách nào?** → Golden dataset + LLM-as-judge / human eval, không vibe check.

## 2. RAG + Data (Tuần 2)

9. **Thiết kế RAG system cho [domain X]?** ← Câu mở màn phổ biến nhất. Khung: ingestion (chunk→embed→index) / retrieval (hybrid+rerank) / generation (grounded prompt+citation) / eval. Vẽ được diagram trong 2 phút.
10. **Chọn chunk size thế nào?** → Trade-off precision vs context; phụ thuộc document structure; đã test 256/512/1024 trên data thật, đo hit rate.
11. **Vector search miss kết quả hiển nhiên — debug thế nào?** → Kiểm tra chunking cắt mất context, embedding model phù hợp domain chưa, thêm BM25 hybrid, query rewriting.
12. **Hybrid search là gì, tại sao cần?** → Vector bắt semantic, BM25 bắt exact term (tên thuốc, mã ICD); RRF để merge.
13. **Reranking để làm gì khi đã có vector search?** → Bi-encoder nhanh nhưng thô; cross-encoder chính xác hơn trên top-k nhỏ. Two-stage: recall rồi precision.
14. **RAG vs fine-tuning để cập nhật kiến thức?** → RAG: cập nhật ngay, có citation, kiểm soát nguồn. Fine-tune brittle với facts.
15. **Đo chất lượng RAG bằng metrics gì?** → Retrieval: hit rate, MRR, context precision/recall. Generation: faithfulness, answer relevance. Tool: RAGAS.
16. **Chống hallucination trong RAG?** → Grounded prompt, citation bắt buộc, "I don't know" khi retrieval score thấp, output verification.
17. **pgvector vs Pinecone/Qdrant — chọn gì?** → Quy mô <10M vectors: pgvector đủ, ít infra. Scale lớn / filtering phức tạp: DB chuyên dụng.

## 3. Agent Workflows (Tuần 3)

18. **Workflow vs Agent — khác nhau gì, khi nào dùng gì?** → Workflow: path định trước, predictable. Agent: LLM tự quyết bước tiếp. Nguyên tắc Anthropic: dùng pattern đơn giản nhất đủ việc.
19. **Các agentic patterns cơ bản?** → Chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.
20. **Agent gọi tool bị lỗi thì xử lý sao?** → Đưa error vào context cho agent tự sửa, max retries, fallback, max iterations chống loop vô hạn.
21. **Quản lý memory cho agent hội thoại dài?** → Window + summarization, long-term store (vector), tách working/episodic memory.
22. **Khi nào cần multi-agent? Khi nào là over-engineering?** → Cần khi domain tách biệt rõ / context riêng. Đa số case: 1 agent + tools tốt là đủ. Nói được "không cần" là điểm cộng.
23. **Human-in-the-loop đặt ở đâu?** → Trước hành động irreversible / high-stakes (healthcare: mọi thứ liên quan điều trị). LangGraph interrupt.
24. **MCP là gì?** → Chuẩn mở kết nối LLM với tools/data, tách tool provider khỏi agent, tránh tích hợp N×M.
25. **Làm sao test agent?** → Unit test từng node/tool, eval end-to-end trên scenario set, trace để debug, eval tool-selection accuracy.

## 4. Production (Tuần 4)

26. **Đưa LLM feature ra production khác gì chạy demo?** → Evals, observability, cost control, latency, guardrails, fallback, versioning prompt như code.
27. **Giảm cost LLM thế nào?** → Model routing, prompt caching, giảm context thừa, batch, semantic cache, đo cost/request trước đã.
28. **Giảm latency?** → Streaming (cảm giác nhanh), model nhỏ hơn, parallel calls, caching, tránh chain quá dài.
29. **Monitor gì cho LLM app?** → Token/cost per request, latency P50/P95, error rate, eval scores theo thời gian, user feedback. Tool: Langfuse/LangSmith.
30. **Đổi prompt mà không làm hỏng behavior cũ?** → Prompt = code: version control, eval suite chạy CI, fail nếu metric tụt, canary rollout.
31. **Xử lý PII / dữ liệu nhạy cảm khi gọi LLM API?** → Masking trước khi gửi, zero-retention agreement, self-host nếu cần, không log raw, compliance (HIPAA-awareness).
32. **LLM provider sập thì sao?** → Multi-provider abstraction, fallback model, graceful degradation, queue + retry.
33. **Thiết kế hệ thống serve 10k user đồng thời với LLM?** → Async I/O (LLM call là I/O bound), connection pooling, queue cho heavy tasks, cache, rate limit per user, horizontal scale stateless API.

---

## Behavioral / Project pitch

- Chuẩn bị **5-minute pitch** về MedAssist: vấn đề → kiến trúc (vẽ) → 3 trade-offs → số liệu eval → điều sẽ làm khác đi.
- Câu "kể về một technical challenge": dùng chuyện thật từ project (vd: retrieval miss tên thuốc → hybrid search → hit rate tăng X%).
- Healthcare angle: chủ động nói về safety design — escalation, guardrails, không chẩn đoán. Đây là differentiator.

## Nguồn luyện thêm

- [50 AI Engineer Interview Questions 2026](https://letsdatascience.com/blog/50-llm-and-ai-engineer-interview-questions-for-2026)
- [DataCamp — 30 RAG Interview Questions](https://www.datacamp.com/blog/rag-interview-questions)
- [GitHub — AI Engineering Interview Questions](https://github.com/amitshekhariitbhu/ai-engineering-interview-questions)
