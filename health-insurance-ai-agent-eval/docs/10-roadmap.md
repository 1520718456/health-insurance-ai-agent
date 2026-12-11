# 10 项目路线图与 4 周执行计划

## 1. 版本路线图

| 版本 | 目标 | 核心交付物 | 验收标准 |
|---|---|---|---|
| v0.1 | 可演示原型 | README、PRD、规则引擎、Streamlit Demo、30 条案例 | 能运行，能识别急症和基本意图 |
| v0.2 | 评测与迭代 | Prompt v1–v3、评分 Rubric、评测报告、badcase 日志 | 可批量运行并输出维度得分 |
| v0.3 | RAG 与工具 | 保单知识库、检索、科室/材料/转人工工具 | 回答可引用来源，工具调用可追踪 |
| v0.4 | 健康管家工作台 | 对话摘要、风险标签、人工接管、质检表 | 能模拟管家审核和转人工流程 |
| v1.0 | 小范围灰度 | 权限、日志、隐私、监控、回滚、专家评审 | 合规与安全检查通过，可试点 |

## 2. 四周计划

### 第 1 周：定场景、写产品文档

- [ ] 确定主场景：预问诊分诊 + 保单条款解释。
- [ ] 完成 PRD、用户旅程、利益相关方分析。
- [ ] 完成 AI 能力边界、风险合规清单。
- [ ] 收集 20–30 条模拟/公开场景案例。
- [ ] 建立仓库目录和 README。

### 第 2 周：做最小可运行 Demo

- [ ] 实现配置、数据模型、安全规则和 mock Agent。
- [ ] 实现命令行入口和 Streamlit 页面。
- [ ] 支持急症识别、意图分类、信息追问、保单解释和转人工。
- [ ] 录制 60–90 秒演示视频或截图。
- [ ] 编写基础测试。

### 第 3 周：评测体系与 Prompt 迭代

- [ ] 扩充评测集至 50–100 条。
- [ ] 完成评分 Rubric 和 JSON Schema。
- [ ] 跑 Prompt v1/v2/v3 对比。
- [ ] 整理 18 条 badcase 和修复记录。
- [ ] 生成评测报告和图表。

### 第 4 周：打磨作品集与求职材料

- [ ] 完善 README、架构图和 Demo 截图。
- [ ] 写一页项目案例 PDF。
- [ ] 打磨简历项目描述。
- [ ] 准备 3 分钟项目讲述和面试问答。
- [ ] 检查仓库是否包含敏感信息、虚构数据声明和运行说明。

## 3. 每周交付物

### 第 1 周

- `docs/01-prd.md`
- `docs/02-user-journey.md`
- `docs/03-stakeholder-analysis.md`
- `docs/06-ai-boundary.md`
- `docs/07-risk-and-compliance.md`

### 第 2 周

- `src/health_agent/`
- `demo/streamlit_app.py`
- `tests/`
- `data/sample_policy/`
- 可运行 Demo 与演示素材

### 第 3 周

- `prompts/`
- `data/eval/eval_cases.jsonl`
- `data/eval/rubric.md`
- `evaluation/run_eval.py`
- `evaluation/score_report.py`
- `docs/08-badcase-log.md`

### 第 4 周

- `docs/04-architecture.md`
- `docs/05-competitive-analysis.md`
- `docs/09-model-capability-plan.md`
- `docs/10-roadmap.md`
- `docs/11-cross-team-delivery.md`
- `docs/12-interview-story.md`

## 4. 求职作品集质量检查

- [ ] README 能在 3 分钟内讲清项目问题、方案、证据和局限。
- [ ] 仓库有可运行代码，而不只是文档。
- [ ] 有评测集、评分标准和结果，而不只是 Demo 截图。
- [ ] 有 Prompt 版本对比和 badcase 迭代。
- [ ] 明确区分个人原型、离线模拟数据和真实线上成果。
- [ ] 医疗和保险边界清晰，没有夸大 AI 能力。
- [ ] 代码有注释、测试和依赖说明。
- [ ] 没有真实身份证、手机号、保单号、病历或 API Key。
- [ ] 简历描述与仓库内容一致，可被面试官追问。

## 5. 时间不足时的最小版本

如果只有 7–10 天，优先保留：

1. `README.md`
2. `docs/01-prd.md`
3. `docs/06-ai-boundary.md`
4. `prompts/triage_system_prompt_v3.md`
5. `data/eval/eval_cases.jsonl`
6. `src/health_agent/safety.py`
7. `src/health_agent/agent.py`
8. `demo/streamlit_app.py`
9. `docs/08-badcase-log.md`

可以暂时不做复杂 RAG、向量数据库和健康管家后台，但必须保留“需求边界 + 评测 + badcase + 安全兜底”。
