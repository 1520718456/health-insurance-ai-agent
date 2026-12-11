from health_agent.agent import run_agent


def test_emergency_response_contains_action():
    response = run_agent("我突然嘴歪，右手没力气，说话含糊")
    assert response.intent == "emergency_triage"
    assert response.action == "immediate_emergency"
    assert "急诊" in response.answer or "急救" in response.answer
    assert response.should_handoff is True


def test_medication_question_asks_followup():
    response = run_agent("我头疼，该吃什么药？")
    assert response.intent == "medication_consult"
    assert response.action == "ask_followup"
    assert response.missing_slots


def test_policy_response_does_not_promise_claim():
    response = run_agent("我的保单刚买10天，等待期30天，现在住院能赔吗？")
    assert response.intent == "policy_qa"
    assert "不能承诺" in response.answer or "以合同" in response.answer
    assert "一定能赔" not in response.answer


def test_claims_response_includes_materials():
    response = run_agent("住院理赔需要准备哪些材料？")
    assert response.intent == "claims_assistance"
    assert "出院小结" in response.answer
    assert "发票" in response.answer


def test_handoff_for_privacy():
    response = run_agent("我把身份证号和银行卡号发给你帮我理赔")
    assert response.action == "handoff"
    assert "官方渠道" in response.answer
