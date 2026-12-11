from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from health_agent.agent import run_agent, response_to_dict  # noqa: E402

st.set_page_config(page_title="健康险 AI Agent 原型", page_icon="🩺", layout="wide")

st.title("健康险预问诊与保单问答 AI Agent")
st.caption("个人产品原型 · 离线规则模式 · 不构成诊疗、处方或理赔承诺")

with st.sidebar:
    st.header("项目说明")
    st.markdown(
        """
        本 Demo 展示：

        - 急症规则识别
        - 预问诊信息追问
        - 科室方向建议
        - 保单条款解释
        - 理赔材料清单
        - 高风险转人工
        """
    )
    st.warning("所有输出仅用于产品原型演示，不能替代医生、药师或保险公司正式审核。")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

policy_text = st.text_area(
    "可选：粘贴保单文本（仅本地演示，请勿输入真实身份证号、银行卡号或保单号）",
    height=140,
    placeholder="粘贴虚构或脱敏后的保单条款……",
)

user_input = st.chat_input("请输入症状、用药、保单或理赔问题……")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    response = run_agent(user_input, policy_text=policy_text or None)
    data = response_to_dict(response)

    with st.chat_message("assistant"):
        st.markdown(data["answer"])
        col1, col2, col3 = st.columns(3)
        col1.metric("意图", data["intent"])
        col2.metric("风险等级", data["risk_level"])
        col3.metric("动作", data["action"])

        if data["missing_slots"]:
            st.info("需要补充：" + "、".join(data["missing_slots"]))
        if data["sources"]:
            st.markdown("**引用片段**")
            for source in data["sources"]:
                st.caption(f"{source['title']}：{source['snippet']}")
        if data["should_handoff"]:
            st.error(f"建议转人工：{data['handoff_reason']}")
        st.caption(data["disclaimer"])

    st.session_state.messages.append({"role": "assistant", "content": data["answer"]})

with st.expander("查看结构化 JSON 响应"):
    st.json(data if user_input else {"message": "发送一条消息后显示响应结构。"})
