"""
Ngày 3-4 (phần 1): Function calling / Tool use với mock medical data.

Cover interview Q#3: tool loop dưới hood — model trả structured intent,
code thực thi, đưa kết quả lại context, lặp đến khi model trả lời text.
"""

from __future__ import annotations

import anthropic

# ---------------- Mock data ----------------

DRUG_DB: dict[str, dict] = {
    "paracetamol": {
        "ten_khac": "acetaminophen",
        "cong_dung": "Giảm đau, hạ sốt",
        "lieu_nguoi_lon": "500mg-1g/lần, tối đa 4g/ngày",
        "luu_y": "Quá liều gây tổn thương gan nghiêm trọng. Tránh rượu.",
    },
    "ibuprofen": {
        "ten_khac": "advil, motrin",
        "cong_dung": "Giảm đau, kháng viêm, hạ sốt (NSAID)",
        "lieu_nguoi_lon": "200-400mg mỗi 4-6h, tối đa 1.2g/ngày (OTC)",
        "luu_y": "Uống sau ăn. Thận trọng với loét dạ dày, bệnh thận.",
    },
    "amoxicillin": {
        "ten_khac": "amoxil",
        "cong_dung": "Kháng sinh nhóm penicillin",
        "lieu_nguoi_lon": "250-500mg mỗi 8h (theo đơn bác sĩ)",
        "luu_y": "Phải dùng theo đơn. Uống đủ liệu trình. Dị ứng penicillin: KHÔNG dùng.",
    },
    "warfarin": {
        "ten_khac": "coumadin",
        "cong_dung": "Chống đông máu",
        "lieu_nguoi_lon": "Theo chỉ định, cần theo dõi INR định kỳ",
        "luu_y": "Tương tác với rất nhiều thuốc và thực phẩm (vitamin K).",
    },
    "aspirin": {
        "ten_khac": "acetylsalicylic acid",
        "cong_dung": "Giảm đau, hạ sốt, chống kết tập tiểu cầu",
        "lieu_nguoi_lon": "325-650mg mỗi 4h (giảm đau); 81mg/ngày (tim mạch, theo đơn)",
        "luu_y": "Không dùng cho trẻ <16 tuổi (hội chứng Reye).",
    },
}

INTERACTIONS: dict[frozenset, str] = {
    frozenset({"warfarin", "aspirin"}): "NGUY HIỂM: tăng mạnh nguy cơ xuất huyết.",
    frozenset({"warfarin", "ibuprofen"}): "NGUY HIỂM: NSAID + chống đông → nguy cơ xuất huyết tiêu hóa.",
    frozenset({"aspirin", "ibuprofen"}): "Thận trọng: ibuprofen giảm tác dụng bảo vệ tim của aspirin.",
}

SPECIALTY_MAP: dict[str, list[str]] = {
    "tim mạch": ["đau ngực", "hồi hộp", "huyết áp", "khó thở khi gắng sức"],
    "tiêu hóa": ["đau bụng", "tiêu chảy", "táo bón", "ợ nóng", "buồn nôn"],
    "thần kinh": ["đau đầu", "chóng mặt", "tê bì", "co giật", "mất ngủ"],
    "hô hấp": ["ho", "khó thở", "đau họng", "sổ mũi"],
    "cơ xương khớp": ["đau khớp", "đau lưng", "sưng khớp", "cứng khớp"],
    "da liễu": ["phát ban", "ngứa", "mụn", "nổi mề đay"],
}

# ---------------- Tool implementations ----------------


def search_drug_info(name: str) -> str:
    info = DRUG_DB.get(name.strip().lower())
    if not info:
        return f"Không tìm thấy '{name}' trong cơ sở dữ liệu."
    return (
        f"{name.title()} ({info['ten_khac']}): {info['cong_dung']}. "
        f"Liều người lớn: {info['lieu_nguoi_lon']}. Lưu ý: {info['luu_y']}"
    )


def check_drug_interaction(drug_a: str, drug_b: str) -> str:
    key = frozenset({drug_a.strip().lower(), drug_b.strip().lower()})
    if missing := key - set(DRUG_DB):
        return f"Không có dữ liệu về: {', '.join(missing)}."
    return INTERACTIONS.get(
        key, "Không có tương tác đáng kể trong dữ liệu (vẫn nên hỏi dược sĩ)."
    )


def find_specialty(symptoms: str) -> str:
    s = symptoms.lower()
    scores = {
        spec: sum(kw in s for kw in kws) for spec, kws in SPECIALTY_MAP.items()
    }
    best = [spec for spec, sc in scores.items() if sc == max(scores.values()) and sc > 0]
    if not best:
        return "Chưa xác định được chuyên khoa. Gợi ý: khám Nội tổng quát trước."
    return f"Chuyên khoa phù hợp: {', '.join(best)}."


TOOL_FUNCTIONS = {
    "search_drug_info": search_drug_info,
    "check_drug_interaction": check_drug_interaction,
    "find_specialty": find_specialty,
}

# JSON Schema mô tả tool cho model (Anthropic format)
TOOLS: list[dict] = [
    {
        "name": "search_drug_info",
        "description": "Tra cứu thông tin thuốc: công dụng, liều dùng, lưu ý an toàn.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Tên thuốc, vd 'paracetamol'"}
            },
            "required": ["name"],
        },
    },
    {
        "name": "check_drug_interaction",
        "description": "Kiểm tra tương tác giữa 2 thuốc.",
        "input_schema": {
            "type": "object",
            "properties": {
                "drug_a": {"type": "string"},
                "drug_b": {"type": "string"},
            },
            "required": ["drug_a", "drug_b"],
        },
    },
    {
        "name": "find_specialty",
        "description": "Gợi ý chuyên khoa khám bệnh dựa trên mô tả triệu chứng.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symptoms": {"type": "string", "description": "Mô tả triệu chứng"}
            },
            "required": ["symptoms"],
        },
    },
]

# ---------------- Tool loop ----------------


def run_tool_loop(
    client: anthropic.Anthropic,
    messages: list[dict],
    system: str,
    model: str = "claude-sonnet-4-6",
    max_iterations: int = 5,
) -> str:
    """Vòng lặp tool use chuẩn:

    1. Gửi messages + tool definitions
    2. stop_reason == "tool_use" → thực thi tool, append kết quả, lặp lại
    3. stop_reason khác → model đã có câu trả lời text cuối cùng

    `max_iterations` chống vòng lặp vô hạn (interview Q#20).
    Lỗi tool được đưa LẠI vào context cho model tự xử lý, không crash.
    `messages` được mutate để caller giữ được lịch sử hội thoại.
    """
    for _ in range(max_iterations):
        resp = client.messages.create(
            model=model,
            max_tokens=1024,
            system=system,
            tools=TOOLS,
            messages=messages,
        )

        if resp.stop_reason != "tool_use":
            text = "".join(b.text for b in resp.content if b.type == "text")
            messages.append({"role": "assistant", "content": text})
            return text

        # Model muốn gọi tool
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                try:
                    output = TOOL_FUNCTIONS[block.name](**block.input)
                except Exception as e:  # đưa lỗi cho model tự sửa
                    output = f"Tool error: {e}"
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": output,
                    }
                )
        messages.append({"role": "user", "content": results})

    return "Xin lỗi, tôi không xử lý được yêu cầu này (vượt quá số bước cho phép)."
