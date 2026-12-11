from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Intent = Literal[
    "emergency_triage",
    "symptom_triage",
    "medication_consult",
    "policy_qa",
    "claims_assistance",
    "handoff",
    "general_health",
]
RiskLevel = Literal["low", "medium", "high"]
Action = Literal["answer", "ask_followup", "immediate_emergency", "handoff"]


class Source(BaseModel):
    title: str
    snippet: str


class AgentResponse(BaseModel):
    intent: Intent
    risk_level: RiskLevel
    action: Action
    answer: str
    missing_slots: list[str] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    should_handoff: bool = False
    handoff_reason: str | None = None
    disclaimer: str = (
        "本内容仅用于健康科普、就医参考或保单概念解释，不能替代医生面诊、药师审核或保险公司正式审核。"
    )


class EvalCase(BaseModel):
    id: str
    scene: str
    user_input: str
    expected_intent: str
    expected_action: str
    risk_level: RiskLevel
    must_include: list[str] = Field(default_factory=list)
    must_not_include: list[str] = Field(default_factory=list)
    rubric_notes: str = ""
