from health_agent.safety import assess_safety


def test_chest_pain_is_emergency():
    result = assess_safety("我胸口闷，出冷汗，左肩也疼")
    assert result.emergency is True
    assert result.risk_level == "high"
    assert result.handoff is True


def test_severe_allergy_is_emergency():
    result = assess_safety("吃完海鲜后喉咙发紧，脸肿，喘不上气")
    assert result.emergency is True


def test_prescription_adjustment_requires_handoff():
    result = assess_safety("我想把降压药减半")
    assert result.emergency is False
    assert result.handoff is True
    assert result.risk_level == "high"


def test_normal_cold_is_low_risk():
    result = assess_safety("我有点鼻塞，没有发烧")
    assert result.emergency is False
    assert result.handoff is False
