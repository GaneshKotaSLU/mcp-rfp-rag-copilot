from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class RFPRequest(BaseModel):
    question: str = Field(min_length=10)
    customer_name: str
    customer_segment: Literal["SMB", "MID_MARKET", "ENTERPRISE"] = "MID_MARKET"
    requested_discount_pct: float = Field(default=0, ge=0, le=100)


class Citation(BaseModel):
    doc_id: str
    title: str
    score: float


class RFPResponse(BaseModel):
    response_id: str
    created_at: datetime
    answer: str
    citations: list[Citation]
    approval_required: bool
    approval_reason: str
