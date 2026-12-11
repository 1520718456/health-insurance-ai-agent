# Evaluation Results

该目录用于存放本地评测输出。

运行：

```bash
python evaluation/run_eval.py \
  --cases data/eval/eval_cases.jsonl \
  --prompt prompts/triage_system_prompt_v3.md \
  --output evaluation/results/results_v3.json

python evaluation/score_report.py \
  --input evaluation/results/results_v3.json \
  --output evaluation/results/report_v3.md
```

说明：

- `results_v3.json` 与 `report_v3.md` 已在 `.gitignore` 中忽略，避免把本地运行产物提交到 GitHub。
- 仓库首次运行后会自动生成结果文件。
- 若需要在 GitHub 展示评测结果，可将脱敏后的汇总报告复制到 `docs/` 或在 README 中补充截图。
