"""
Ngày 3-4 (phần 2): Structured output với Pydantic + retry-with-feedback.

Cover interview Q#4: "Làm sao đảm bảo LLM trả JSON hợp lệ?"
Pattern: yêu cầu JSON theo schema → validate bằng Pydantic →
nếu fail, gửi LẠI lỗi validation cho model tự sửa (tối đa N lần).
"""

from __future__ import annotations

import json
import re
from typing import Literal, TypeVar

from pydantic import BaseModel, Field, ValidationError

from src.llm_client import LLMClient, Message

T = TypeVar("T", bound=BaseModel)


class TriageResult(BaseModel):
    """Kết quả phân loại triệu chứng — ví dụ structured output cho MedAssist."""

    urgency: Literal["emergency", "urgent", "routine", "self_care"] = Field(
        description="emergency=gọi cấp cứu ngay; urgent=khám trong 24h; "
        "routine=đặt lịch khám; self_care=tự chăm sóc được"
    )
    specialties: list[str] = Field(description="Chuyên khoa nên khám")
    red_flags: list[str] = Field(
        default_factory=list, description="Dấu hiệu nguy hiểm phát hiện được"
    )
    advice: str = Field(description="Lời khuyên ngắn gọn, KHÔNG chẩn đoán bệnh")


def _strip_fences(text: str) -> str:
    """Model hay bọc JSON trong ```json ... ``` — bóc ra."""
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    return (m.group(1) if m else text).strip()


def extract_structured(
    llm: LLMClient,
    prompt: str,
    schema: type[T],
    max_retries: int = 2,
) -> T:
    """Gọi LLM, ép output theo Pydantic schema, retry kèm error feedback."""
    system = (
        "Trả về DUY NHẤT một JSON object hợp lệ theo JSON Schema sau, "
        "không thêm giải thích hay markdown:\n"
        f"{json.dumps(schema.model_json_schema(), ensure_ascii=False)}"
    )
    messages = [Message(role="user", content=prompt)]

    last_err: Exception | None = None
    for _ in range(max_retries + 1):
        # temperature=0: extraction cần deterministic (interview Q#1)
        text = llm.chat(messages, system=system, temperature=0.0).text
        try:
            return schema.model_validate_json(_strip_fences(text))
        except (ValidationError, json.JSONDecodeError) as e:
            last_err = e
            # Đưa output sai + lỗi cụ thể lại cho model tự sửa
            messages.append(Message(role="assistant", content=text))
            messages.append(
                Message(
                    role="user",
                    content=f"JSON không hợp lệ. Lỗi: {e}. "
                    "Sửa lại, chỉ trả về JSON object.",
                )
            )
    raise ValueError(f"Không lấy được JSON hợp lệ sau {max_retries + 1} lần: {last_err}")


if __name__ == "__main__":
    llm = LLMClient()
    result = extract_structured(
        llm,
        "Bệnh nhân nam 45 tuổi: đau ngực trái lan lên vai, vã mồ hôi, khó thở 20 phút.",
        TriageResult,
    )
    print(result.model_dump_json(indent=2))
    assert result.urgency == "emergency", "Case này phải là emergency!"
