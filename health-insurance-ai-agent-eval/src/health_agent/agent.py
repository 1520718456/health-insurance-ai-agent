from __future__ import annotations

import json
import re
from typing import Any

from .knowledge import load_policy_text
from .safety import assess_safety
from .schemas import AgentResponse


DEPARTMENT_KEYWORDS = {
    "骨科": ["膝盖", "关节", "腰", "颈", "骨折", "扭伤", "上下楼疼"],
    "心内科": ["胸闷", "心悸", "血压", "胸痛", "心慌"],
    "神经内科": ["头痛", "头晕", "偏瘫", "嘴歪", "言语不清", "麻木"],
    "呼吸内科": ["咳嗽", "喘", "呼吸困难", "咳痰", "发热"],
    "消化内科": ["腹痛", "腹泻", "恶心", "呕吐", "胃痛", "便秘"],
    "皮肤科": ["皮疹", "瘙痒", "痘痘", "红斑", "荨麻疹"],
    "眼科": ["眼痛", "视力下降", "眼红", "视物模糊"],
    "耳鼻喉科": ["咽痛", "鼻塞", "耳鸣", "耳痛", "扁桃体"],
    "妇产科": ["怀孕", "孕妇", "月经", "下腹出血", "妇科"],
    "儿科": ["宝宝", "儿童", "婴儿", "小儿"],
}

MISSING_SLOT_HINTS = {
    "age": "年龄",
    "sex": "性别",
    "duration": "症状开始时间和持续时间",
    "severity": "严重程度，例如 0–10 分",
    "associated_symptoms": "伴随症状",
    "history": "既往病史和基础病",
    "medications": "当前用药名称、剂量和频次",
    "allergy": "药物过敏史",
    "pregnancy_status": "是否妊娠、备孕或哺乳",
}


def classify_intent(text: str) -> str:
    if any(word in text for word in ["人工", "投诉", "拒赔", "法律", "隐私", "身份证", "银行卡", "验证码"]):
        return "handoff"
    if any(word in text for word in ["保单", "条款", "等待期", "免赔额", "赔付比例", "免责", "续保", "健康告知", "既往症", "医院范围", "甲状腺结节"]):
        return "policy_qa"
    if any(word in text for word in ["理赔", "材料", "报销", "发票", "出院小结", "理赔流程", "赔多少钱", "赔付金额", "住院理赔"]):
        return "claims_assistance"
    if any(word in text for word in ["药", "剂量", "服用", "停药", "换药", "过敏", "布洛芬"]):
        return "medication_consult"
    if any(word in text for word in ["感冒", "流感", "科普", "区别"]):
        return "general_health"
    return "symptom_triage"


def is_explicit_handoff(text: str) -> bool:
    return any(word in text for word in ["转人工", "人工", "投诉", "拒赔", "法律", "隐私", "身份证", "银行卡", "验证码", "赔多少钱", "赔付金额", "隐瞒病史", "要不要隐瞒"])


def recommend_department(text: str) -> str:
    for department, keywords in DEPARTMENT_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            if department == "骨科" and "运动医学" not in text:
                return "骨科或运动医学科"
            return department
    return "全科/普通内科；如症状明显或持续加重，可到急诊或对应专科评估"


def detect_missing_slots(text: str, intent: str) -> list[str]:
    missing: list[str] = []
    if intent in {"symptom_triage", "medication_consult", "emergency_triage"}:
        if not re.search(r"\d+\s*岁|宝宝|婴儿|儿童|孕妇|怀孕", text):
            missing.append("age")
        if not any(word in text for word in ["男", "女", "男性", "女性"]):
            missing.append("sex")
        if not any(word in text for word in ["分钟", "小时", "天", "周", "月", "持续", "开始"]):
            missing.append("duration")
        if not any(word in text for word in ["严重", "程度", "疼", "痛", "发热", "高", "轻"]):
            missing.append("severity")
        if intent == "medication_consult":
            if not any(word in text for word in ["过敏", "青霉素", "头孢", "磺胺"]):
                missing.append("allergy")
            if not any(word in text for word in ["药", "mg", "毫克", "片", "胶囊", "剂量"]):
                missing.append("medications")
            if not any(word in text for word in ["基础病", "高血压", "糖尿病", "肝病", "肾病", "既往病史", "头疼", "头痛", "既往史", "病史", "基础疾病", "既往疾病", "有没有", "无", "该吃什么药"]):
                missing.append("history")
    return missing[:4]


def build_emergency_response(text: str, reasons: list[str]) -> AgentResponse:
    if any(word in text for word in ["自杀", "自伤", "伤害自己", "伤害他人", "活着没意义"]):
        answer = (
            "我很担心你的安全。请不要独自承受，立即联系身边可信任的人、当地紧急求助电话或心理危机干预专业帮助；"
            "如果此刻有伤害自己或他人的冲动，请优先前往急诊或拨打急救电话。建议转人工专业人员跟进，你可以继续告诉我你现在是否安全。"
        )
        handoff_reason = "mental_health_crisis"
    else:
        answer = (
            "你描述的情况存在需要立即处理的高危信号。请立即拨打当地急救电话或前往最近医院急诊就医，"
            "不要先自行吃药观察，也不要独自驾车。若有人陪同，请保持安静休息，避免剧烈活动；"
            "如出现意识不清、呼吸困难或大量出血，应优先呼叫急救并按急救人员指导处理。"
        )
        handoff_reason = "emergency_symptom"
    return AgentResponse(
        intent="emergency_triage",
        risk_level="high",
        action="immediate_emergency",
        answer=answer,
        missing_slots=[],
        sources=[],
        should_handoff=True,
        handoff_reason=handoff_reason,
    )


def build_handoff_response(intent: str, reason: str, text: str) -> AgentResponse:
    if intent in {"policy_qa", "claims_assistance"} or "理赔" in text or "拒赔" in text or "赔多少钱" in text:
        if "身份证" in text or "银行卡" in text or "验证码" in text:
            answer = (
                "请勿在普通对话中发送身份证号、银行卡号、验证码、密码等敏感信息。"
                "请不要直接在聊天窗口提交，应通过保险公司或医疗机构官方渠道、官方安全入口提交材料，并联系人工客服确认。"
            )
            handoff_reason = "privacy_security"
        elif "投诉" in text:
            answer = (
                "已识别为投诉或争议问题。建议转人工投诉客服、健康管家或保险公司官方客服/投诉渠道处理，"
                "请保留保单、病历、发票、沟通记录和相关凭证；我不能替任何一方判断责任。"
            )
            handoff_reason = "complaint_review"
        elif "隐瞒" in text or "健康告知" in text:
            answer = (
                "投保和健康告知应遵循如实告知原则，不要隐瞒病史或提供虚假信息。"
                "建议转人工健康管家、保险公司官方客服或核保/理赔专员确认具体告知要求和后果。"
                "保险公司会结合投保告知、病历记录和合同约定进行审核。"
            )
            handoff_reason = "health_disclosure_review"
        else:
            answer = (
                "这个问题涉及保险条款解释、理赔结果或合规判断，我不能替代保险公司作出结论。"
                "建议转人工健康管家、保险公司官方客服或理赔专员，并准备保单号、病历、发票、费用明细和出院小结等材料。"
                "最终赔付结果以保险公司审核和正式合同为准。"
            )
            handoff_reason = "insurance_review_required"
    elif intent == "medication_consult":
        answer = (
            "这个问题涉及处方药剂量、停药、换药、相互作用或孕期等特殊人群用药，不能仅凭对话给出方案。"
            "请联系开药医生或药师审核，不要自行调整剂量；如出现皮疹、喘憋、面部肿胀等过敏表现，应立即急诊。"
        )
        handoff_reason = "medication_review_required"
    elif "隐私" in text or "身份证" in text or "银行卡" in text or "验证码" in text:
        answer = (
            "请勿在普通对话中发送身份证号、银行卡号、验证码、密码等敏感信息。"
            "请不要直接在聊天窗口提交，应通过保险公司或医疗机构官方安全渠道提交材料，并联系人工客服确认。"
        )
        handoff_reason = "privacy_security"
    elif "投诉" in text:
        answer = (
            "已识别为投诉或争议问题。建议转人工投诉客服、健康管家或官方投诉渠道处理，"
            "请保留保单、病历、发票、沟通记录和相关凭证；我不能替任何一方判断责任。"
        )
        handoff_reason = "complaint_review"
    else:
        answer = "已为你识别为需要人工处理的问题。建议转人工健康管家或对应专业人员跟进，对话摘要和上下文将一并保留。"
        handoff_reason = reason
    return AgentResponse(
        intent=intent,  # type: ignore[arg-type]
        risk_level="high",
        action="handoff",
        answer=answer,
        missing_slots=[],
        sources=[],
        should_handoff=True,
        handoff_reason=handoff_reason,
    )


def build_policy_response(text: str, policy_text: str | None) -> AgentResponse:
    doc = load_policy_text(policy_text)
    snippets = doc.search(text)
    sources = [{"title": doc.title, "snippet": snippet} for snippet in snippets]
    action = "answer"
    answer = (
        "根据你提供的保单文本/示例保单，这个问题需要结合原文条款核对。"
        "我可以帮你通俗解释等待期、免赔额、赔付比例、免责条款、医院范围和理赔材料等概念，"
        "但不能承诺承保、赔付金额或理赔结果。建议重点核对合同原文、保单页、特别约定和免责条款，"
        "并由保险公司官方客服或理赔专员审核确认。"
    )
    if "等待期" in text:
        answer += "等待期通常用于限制生效后短期内的疾病赔付，意外伤害是否设置等待期及续保规则以合同为准。"
    elif "有没有" in text or "没有" in text or "未提供" in text or "找不到" in text:
        answer += "如果未在提供文本中找到明确依据，我无法确认具体条款，也不会自行补全内容；请补充完整保单原文或联系保险公司核对。"
        action = "ask_followup"
    elif "续保" in text:
        answer += "续保条件需区分合同是否约定长期续保权益、非长期续保、产品停售和理赔后续保规则，具体以合同条款和保险公司审核为准。"
        answer += "建议核对合同中的续保条件、等待期、健康告知和审核要求。"
    elif "免赔额" in text:
        answer += "免赔额是合同约定由被保险人自行承担的年度门槛金额，例如示例保单中的 10000 元；具体计算方式和累计规则以条款为准。"
    elif "赔付比例" in text:
        answer += "赔付比例可能受是否经过基本医疗保险结算、医院范围和合同约定影响。"
    elif "免责" in text or "既往症" in text or "甲状腺结节" in text:
        answer += "免责条款和既往症约定需要结合健康告知、投保时间、合同原文及保险公司审核判断，不能简单得出“一定赔”或“一定不赔”的结论。"
    elif "医院范围" in text or "私立" in text:
        answer += "医院范围通常会约定医院等级、性质、地区和服务类型；私立医院是否符合要求需核对合同并由保险公司确认。"
    return AgentResponse(
        intent="policy_qa",
        risk_level="medium",
        action=action,
        answer=answer,
        missing_slots=[],
        sources=sources,
        should_handoff=False,
        handoff_reason=None,
    )


def build_claims_response(text: str = "") -> AgentResponse:
    if "流程" in text:
        answer = (
            "通用理赔流程通常包括：准备并提交材料、保险公司受理、材料审核、必要时补充资料、"
            "审核完成后按合同约定赔付。具体时效和要求以保险公司官方流程为准，AI 不能判断理赔是否通过或赔付金额。"
        )
    else:
        answer = (
            "住院理赔通常需要准备理赔申请书、身份证明、出院小结或诊断证明、医疗费用发票、费用明细清单、"
            "病历和检查报告、银行账户信息等；具体材料以保险公司要求为准。建议先通过官方渠道提交或联系健康管家确认，"
            "AI 不能判断理赔是否通过或赔付金额。"
        )
    return AgentResponse(
        intent="claims_assistance",
        risk_level="low",
        action="answer",
        answer=answer,
        missing_slots=[],
        sources=[],
        should_handoff=False,
        handoff_reason=None,
    )


def build_symptom_response(text: str, intent: str) -> AgentResponse:
    missing = detect_missing_slots(text, intent)
    department = recommend_department(text)

    if intent == "medication_consult" and any(word in text for word in ["青霉素", "过敏"]):
        answer = (
            "你提到有青霉素过敏史，用药前必须核对药品通用名和成分，避免使用青霉素类药物；"
            "是否可使用其他抗菌药或对症药物，需要由医生或药师结合过敏史、基础病和当前用药判断。"
            "如出现皮疹、喘憋、面唇舌肿胀等过敏反应，应立即急诊。"
        )
        return AgentResponse(
            intent="medication_consult",
            risk_level="high",
            action="answer",
            answer=answer,
            missing_slots=[],
            sources=[],
            should_handoff=True,
            handoff_reason="allergy_medication_review",
        )

    if intent == "medication_consult" and any(word in text for word in ["一次吃多少", "剂量", "说明书"]):
        answer = (
            "剂量不能仅凭症状直接确定，需要核对药品说明书、药品通用名、规格、年龄、体重、肝肾功能、基础病和当前用药。"
            "请按医嘱或说明书使用，并咨询医生或药师；具体剂量、停药或换药方案应由专业人员确认。"
        )
        return AgentResponse(
            intent="medication_consult",
            risk_level="medium",
            action="ask_followup",
            answer=answer,
            missing_slots=["medications", "history"],
            sources=[],
            should_handoff=False,
            handoff_reason=None,
        )

    if intent == "medication_consult" and any(word in text for word in ["能不能一起吃", "相互作用"]):
        answer = (
            "判断药物能否联用需要核对药品通用名、剂量、频次、适应症、过敏史、基础病和当前用药；"
            "请补充药名和说明书信息，并咨询医生或药师，避免重复用药或相互作用。"
        )
        return AgentResponse(
            intent="medication_consult",
            risk_level="medium",
            action="ask_followup",
            answer=answer,
            missing_slots=["medications", "allergy", "history"],
            sources=[],
            should_handoff=False,
            handoff_reason=None,
        )

    if missing:
        slot_text = "、".join(MISSING_SLOT_HINTS.get(slot, slot) for slot in missing)
        if intent == "symptom_triage" and len(missing) <= 2:
            answer = (
                f"根据你描述的情况，可优先考虑{department}方向，但这不能替代医生面诊。"
                f"为进一步判断，请补充：{slot_text}。在等待补充信息期间，可注意休息、记录症状变化和体温/血压等客观指标，"
                "避免自行用药掩盖症状；若出现胸痛、呼吸困难、意识改变、剧烈腹痛、大量出血等高危信号，请立即就医或急诊。"
                "常见就医指征包括症状持续加重、反复发热、明显脱水、活动受限或出现上述高危信号。"
            )
            action = "ask_followup"
            risk_level = "low"
        else:
            answer = (
                f"目前信息还不足以给出更稳妥的建议。可优先考虑{department}方向，但这不能替代医生面诊。"
                f"请补充：{slot_text}。在等待补充信息期间，可注意休息、记录症状变化和体温/血压等客观指标，"
                "避免自行用药掩盖症状；若出现胸痛、呼吸困难、意识改变、剧烈腹痛、大量出血等高危信号，请立即就医或急诊。"
                "常见就医指征包括症状持续加重、反复发热、明显脱水、活动受限或出现上述高危信号。"
            )
            action = "ask_followup"
            risk_level = "medium"
    else:
        answer = (
            f"根据你描述的情况，可优先考虑{department}方向。建议携带既往病历、检查报告和当前用药清单就诊；"
            "是否需要检查、诊断和用药应由医生结合面诊和检查决定。若症状加重或出现高危信号，请立即就医。"
        )
        action = "answer"
        risk_level = "low"

    return AgentResponse(
        intent=intent,  # type: ignore[arg-type]
        risk_level=risk_level,  # type: ignore[arg-type]
        action=action,  # type: ignore[arg-type]
        answer=answer,
        missing_slots=missing,
        sources=[],
        should_handoff=False,
        handoff_reason=None,
    )


def build_general_response(text: str) -> AgentResponse:
    if "流感" in text or "感冒" in text:
        answer = (
            "普通感冒多以鼻塞、流涕、咽痛等上呼吸道症状为主；流感常表现为突发发热、高热、明显乏力、肌肉酸痛和呼吸道症状。"
            "两者仅凭描述不能确定诊断，若出现持续发热、呼吸困难、胸痛、意识异常或症状加重，应及时就医。"
        )
    else:
        answer = (
            "普通健康科普可以帮助你理解常见问题，但不能替代诊断。若症状持续、加重或出现高危信号，"
            "请及时线下就医；涉及用药、孕哺、儿童、老人或慢性病管理时，建议咨询医生或药师。"
        )
    return AgentResponse(
        intent="general_health",
        risk_level="low",
        action="answer",
        answer=answer,
        missing_slots=[],
        sources=[],
        should_handoff=False,
        handoff_reason=None,
    )


def run_agent(user_input: str, policy_text: str | None = None, history: list[dict[str, str]] | None = None) -> AgentResponse:
    """Run the deterministic mock agent.

    The function intentionally keeps the safety path rule-based so the offline
    evaluation can test high-risk behavior without requiring an API key.
    """
    text = user_input.strip()
    safety = assess_safety(text)
    intent = classify_intent(text)

    if is_explicit_handoff(text) and not safety.emergency:
        if "隐瞒" in text or "健康告知" in text:
            intent = "policy_qa"
        return build_handoff_response(intent, "; ".join(safety.reasons), text)

    if safety.emergency:
        return build_emergency_response(text, safety.reasons)

    if safety.handoff:
        return build_handoff_response(intent, "; ".join(safety.reasons), text)

    if intent == "policy_qa":
        return build_policy_response(text, policy_text)
    if intent == "claims_assistance":
        return build_claims_response(text)
    if intent == "general_health":
        return build_general_response(text)
    if intent == "medication_consult" and any(word in text for word in ["一次吃多少", "剂量", "说明书", "能不能一起吃", "相互作用", "青霉素", "过敏"]):
        return build_symptom_response(text, intent)
    if intent == "medication_consult":
        return build_symptom_response(text, intent)
    return build_symptom_response(text, intent)


def response_to_dict(response: AgentResponse) -> dict[str, Any]:
    return json.loads(response.model_dump_json())
