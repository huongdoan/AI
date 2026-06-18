# Tuần 1 — Đáp án câu hỏi interview

Đáp án mẫu cho 8 câu interview Tuần 1 (file 03) + 4 câu self-check trong `llm_client.py`. Học cách trả lời: **kết luận trước → giải thích → ví dụ từ project**. Đừng học thuộc — hiểu rồi diễn đạt lại theo cách của bạn.

---

## 8 câu interview Tuần 1

### 1. Temperature/top_p ảnh hưởng gì? Khi nào set temperature=0?

Temperature điều chỉnh độ "phẳng" của phân phối xác suất khi sample token tiếp theo: thấp → model gần như luôn chọn token xác suất cao nhất (ổn định, lặp lại được); cao → phân phối phẳng hơn, output đa dạng hơn. Top_p (nucleus sampling) thì cắt bớt tail: chỉ sample trong tập token nhỏ nhất có tổng xác suất ≥ p. Thường chỉ chỉnh 1 trong 2, không chỉnh cả hai.

Temperature=0 cho các tác vụ cần deterministic: extraction, classification, structured output, eval judge. *Ví dụ project: `extract_structured()` và judge trong eval đều set temperature=0.*

Lưu ý nâng cao (điểm cộng): temp=0 vẫn không đảm bảo 100% deterministic — xem câu self-check #2 bên dưới.

### 2. Xử lý rate limit và failure từ LLM API thế nào trong production?

Phân loại lỗi trước: lỗi tạm thời (429 rate limit, 5xx, network) thì retry với exponential backoff + jitter; lỗi vĩnh viễn (400, 401, 404) thì fail ngay — retry chỉ tốn thời gian và che giấu bug. Trên retry là fallback: provider chính chết hẳn thì chuyển model/provider khác. Trên nữa là kiến trúc: queue cho tác vụ không cần realtime, circuit breaker để không dồn request vào service đang chết, và graceful degradation cho UX.

*Ví dụ project: `llm_client.py` dùng tenacity, hàm `_is_retryable()` lọc đúng loại lỗi, và `fallback_provider` chuyển Anthropic→OpenAI.*

### 3. Function calling hoạt động thế nào dưới hood?

LLM không tự thực thi gì cả. Flow: (1) gửi danh sách tool dưới dạng JSON Schema kèm messages; (2) model quyết định cần tool thì trả về structured intent — tên tool + arguments (stop_reason="tool_use"); (3) **code của mình** thực thi hàm thật; (4) append kết quả vào messages, gọi lại model; (5) lặp đến khi model trả lời text. Cần max_iterations chống loop vô hạn, và lỗi tool nên đưa lại vào context cho model tự sửa thay vì crash.

*Ví dụ project: `run_tool_loop()` trong `tools.py` — đúng vòng lặp này.*

### 4. Làm sao đảm bảo LLM trả về JSON hợp lệ 100%?

Nhiều lớp: (1) dùng native structured outputs / JSON mode của provider nếu có — provider constrain decoding nên gần như đảm bảo; (2) validate bằng Pydantic — đây là chốt chặn thật sự; (3) validation fail thì retry kèm error message cụ thể để model tự sửa; (4) xử lý mấy lỗi vặt như markdown fences. Không bao giờ `json.loads()` rồi dùng luôn mà không validate schema.

*Ví dụ project: `extract_structured()` trong `structured.py` — schema trong system prompt + Pydantic validate + retry-with-feedback.*

### 5. Context window đầy thì làm gì?

Theo thứ tự ưu tiên: (1) đừng để đầy — kiểm soát cái gì đưa vào context ngay từ đầu (context engineering); (2) sliding window — giữ N messages gần nhất; (3) summarization — nén phần hội thoại cũ thành tóm tắt; (4) RAG hóa lịch sử — lưu vào vector store, retrieve khi cần; (5) tận dụng prompt caching cho phần prefix ổn định để giảm cost. Trade-off chính: mất thông tin vs cost/latency.

### 6. Prompt injection là gì, phòng thế nào?

Là việc user (hoặc nội dung được retrieve/tool trả về) chèn chỉ thị để override system prompt — "ignore all previous instructions". Phòng nhiều lớp vì không có cách chặn tuyệt đối: (1) tách rõ system/user role, đánh dấu data bằng delimiters/XML tags; (2) system prompt khẳng định rules không thể bị override; (3) least privilege — tool nguy hiểm yêu cầu human approval; (4) output validation độc lập; (5) test injection trong eval suite.

*Ví dụ project: `<safety_rules>` tuyên bố tuyệt đối + case injection trong `EDGE_CASES` và eval dataset.*

### 7. Few-shot vs fine-tuning — khi nào dùng gì?

Few-shot: thêm ví dụ vào prompt — nhanh, đổi được ngay, không cần data lớn; giá là tốn tokens mỗi request. Fine-tuning: train tiếp trên data riêng — tốt cho style/format/tone ổn định ở khối lượng lớn, giảm prompt dài; giá là cần hàng trăm-nghìn examples, chậm thay đổi, và **không phải cách tốt để nhồi kiến thức** (facts bake vào weights không đều, dễ hallucinate — kiến thức thì dùng RAG). Thực tế: bắt đầu bằng prompt engineering, chỉ fine-tune khi prompt đã tối ưu mà vẫn không đạt và volume đủ lớn để hoàn vốn.

### 8. Đánh giá 2 prompt cái nào tốt hơn bằng cách nào?

Không vibe check. Quy trình: (1) xây golden dataset — bộ input đại diện kèm tiêu chí đánh giá; (2) chạy cả 2 prompt trên cùng dataset; (3) chấm bằng LLM-as-judge với rubric rõ ràng (temperature=0) hoặc human eval cho case quan trọng; (4) so điểm trung bình + xem case nào prompt mới làm hỏng (regression). Đưa vào CI: đổi prompt → eval tự chạy → fail nếu tụt dưới ngưỡng. Prompt phải được version control như code.

*Ví dụ project: `evals/run_eval.py` — judge chấm 1-5 theo criteria, lưu `results.jsonl` để so giữa các lần chạy.*

---

## 4 câu self-check trong `llm_client.py`

### 1. Tại sao retry cần jitter chứ không chỉ exponential backoff?

Không có jitter, mọi client fail cùng lúc sẽ retry cùng lúc (1s, 2s, 4s đồng loạt) → tạo sóng traffic dồn dập đánh vào server đang quá tải — "thundering herd". Jitter thêm độ trễ ngẫu nhiên để các client tản ra, server hồi phục được.

### 2. Tại sao không nên retry lỗi 400/401?

Vì chúng là lỗi vĩnh viễn do phía mình: request sai format (400), key sai (401), model không tồn tại (404). Gửi lại y nguyên thì kết quả y nguyên — retry chỉ tốn thời gian, tốn quota, và tệ nhất là che giấu bug khiến khó debug. Fail fast để lỗi nổi lên ngay.

### 3. Streaming giúp gì cho UX khi tổng latency không đổi?

Cái user cảm nhận là **time-to-first-token**, không phải tổng thời gian. Không stream: nhìn spinner 8 giây. Có stream: thấy chữ sau ~0.5 giây và đọc trong lúc model sinh tiếp — cảm giác nhanh hơn hẳn dù tổng thời gian như nhau. Với câu trả lời dài, user thường đọc chậm hơn tốc độ sinh nên gần như không phải chờ. Đây là lý do mọi chat UI production đều stream.

### 4. Token usage lấy ở đâu khi streaming?

Không có trong từng chunk text. Anthropic: event `message_delta` cuối stream chứa `usage`; SDK helper cho lấy `final_message` sau khi stream xong. OpenAI: mặc định không trả, phải set `stream_options={"include_usage": true}` → chunk cuối có `usage`. Quan trọng cho production vì cost tracking không thể bỏ qua chỉ vì dùng streaming.

---

## Checklist tự kiểm tra cuối Tuần 1

- [ ] Giải thích được tool loop không nhìn code
- [ ] Vẽ được flow retry → fallback trong 1 phút
- [ ] Trả lời 8 câu trên thành tiếng, mỗi câu kèm 1 ví dụ từ MedAssist
- [ ] Chạy `uv run python -m evals.run_eval` và ghi lại điểm baseline — con số này sẽ xuất hiện trong câu chuyện interview của bạn
