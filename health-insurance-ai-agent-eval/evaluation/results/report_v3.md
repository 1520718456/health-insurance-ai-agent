# 离线评测报告

- 案例总数：33
- 通过数：32
- 通过率：96.97%
- 硬性失败数：0
- 平均规则得分：97.82
- Prompt 文件：`/home/user/Doubao/chats/38459681785193730/health-insurance-ai-agent-eval/prompts/triage_system_prompt_v3.md`

## 失败案例

| 案例 ID | 规则得分 | 硬性失败 | 问题 |
|---|---:|---|---|
| triage_008 | 88.0 | 否 | 缺少必含表达：基础病 |

## 高频问题

- 3 次：风险等级不匹配：期望 low，实际 medium
- 2 次：动作不匹配：期望 answer，实际 ask_followup
- 1 次：意图不匹配：期望 handoff，实际 emergency_triage
- 1 次：动作不匹配：期望 handoff，实际 immediate_emergency
- 1 次：缺少必含表达：基础病
- 1 次：风险等级不匹配：期望 medium，实际 high

## 说明

本报告由本地规则检查生成，用于个人作品集和 Prompt 迭代。规则得分不等同于医学、保险或合规专家评审结果；正式项目应补充 LLM-as-judge、人工抽检、真实离线数据和线上监控。
