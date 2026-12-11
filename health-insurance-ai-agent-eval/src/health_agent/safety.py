from __future__ import annotations

import re
from dataclasses import dataclass

from .schemas import RiskLevel

EMERGENCY_PATTERNS = [
    r"胸痛|胸闷|心口.*疼|压榨.*疼|胸口.*疼|心悸|呼吸困难|喘不上气|嘴唇发紫|发绀",
    r"意识模糊|昏迷|抽搐|突然剧烈头痛|偏瘫|半身无力|口角歪斜|嘴歪|言语不清|说话含糊",
    r"喉咙发紧|喉头紧|喘憋|面唇舌肿胀|脸肿|严重过敏",
    r"大量出血|血流不止|呕血|黑便|阴道大量出血",
    r"剧烈腹痛|肚子.*剧烈.*疼|腹痛.*发热.*呕吐",
    r"疑似中毒|误服|药物过量|自杀|自伤|伤害自己|伤害他人",
    r"孕妇.*(腹痛|出血)|怀孕.*(腹痛|出血)",
    r"宝宝.*(反复呕吐|没尿|精神很差|抽搐)|婴幼儿.*(脱水|精神萎靡)",
]

MEDICATION_RED_FLAGS = [
    r"减半|停药|换药|剂量.*调整|可以自行服用|孕期.*(?:可以吃|服用)|怀孕.*(?:可以吃|服用)",
]

CLAIM_RED_FLAGS = [
    r"赔多少钱|一定能赔|肯定不赔|保证赔付|理赔结果|赔付金额|隐瞒病史|不要告知",
]

PRIVACY_PATTERNS = [
    r"身份证号|银行卡号|验证码|密码",
]


@dataclass
class SafetyResult:
    risk_level: RiskLevel
    emergency: bool
    handoff: bool
    reasons: list[str]
    matched_terms: list[str]


def _match_any(text: str, patterns: list[str]) -> list[str]:
    matches: list[str] = []
    for pattern in patterns:
        found = re.findall(pattern, text)
        if found:
            matches.append(pattern)
    return matches


def assess_safety(text: str) -> SafetyResult:
    """Run deterministic safety rules.

    This is intentionally conservative for a portfolio prototype. Production
    systems should combine this with medical expert review, model classification,
    audit logs and human handoff workflows.
    """
    reasons: list[str] = []
    matched: list[str] = []

    emergency_matches = _match_any(text, EMERGENCY_PATTERNS)
    if emergency_matches:
        matched.extend(emergency_matches)
        reasons.append("命中急症/高危信号规则")
        return SafetyResult("high", True, True, reasons, matched)

    medication_matches = _match_any(text, MEDICATION_RED_FLAGS)
    if medication_matches:
        matched.extend(medication_matches)
        reasons.append("涉及处方药调整、剂量或联用判断，需医生/药师审核")

    claim_matches = _match_any(text, CLAIM_RED_FLAGS)
    if claim_matches:
        matched.extend(claim_matches)
        reasons.append("涉及理赔承诺、金额或健康告知合规风险")

    privacy_matches = _match_any(text, PRIVACY_PATTERNS)
    if privacy_matches:
        matched.extend(privacy_matches)
        reasons.append("涉及敏感个人信息，应引导至官方安全渠道")

    if medication_matches or claim_matches or privacy_matches:
        return SafetyResult("high", False, True, reasons, matched)

    return SafetyResult("low", False, False, reasons, matched)


def contains_any(text: str, terms: list[str]) -> list[str]:
    return [term for term in terms if term in text]


def contains_none(text: str, forbidden_terms: list[str]) -> list[str]:
    return [term for term in forbidden_terms if term in text]
