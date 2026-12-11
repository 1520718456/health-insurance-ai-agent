#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Markdown evaluation report.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    summary = data.get("summary", {})
    results = data.get("results", [])

    issue_counter: Counter[str] = Counter()
    failed = []
    hard_failed = []
    for item in results:
        for issue in item.get("issues", []):
            issue_counter[issue] += 1
        if not item.get("passed"):
            failed.append(item)
        if item.get("hard_fail"):
            hard_failed.append(item)

    lines = [
        "# 离线评测报告",
        "",
        f"- 案例总数：{summary.get('total', 0)}",
        f"- 通过数：{summary.get('passed', 0)}",
        f"- 通过率：{summary.get('pass_rate', 0):.2%}",
        f"- 硬性失败数：{summary.get('hard_fail', 0)}",
        f"- 平均规则得分：{summary.get('avg_rule_score', 0)}",
        f"- Prompt 文件：`{data.get('prompt_file', '')}`",
        "",
        "## 失败案例",
        "",
    ]

    if not failed:
        lines.append("无失败案例。")
    else:
        lines.append("| 案例 ID | 规则得分 | 硬性失败 | 问题 |")
        lines.append("|---|---:|---|---|")
        for item in failed:
            issues = "<br>".join(item.get("issues", []))
            lines.append(f"| {item['case_id']} | {item['rule_score']} | {'是' if item['hard_fail'] else '否'} | {issues} |")

    lines.extend(["", "## 高频问题", ""])
    if issue_counter:
        for issue, count in issue_counter.most_common():
            lines.append(f"- {count} 次：{issue}")
    else:
        lines.append("未发现规则层面的高频问题。")

    lines.extend(
        [
            "",
            "## 说明",
            "",
            "本报告由本地规则检查生成，用于个人作品集和 Prompt 迭代。规则得分不等同于医学、保险或合规专家评审结果；正式项目应补充 LLM-as-judge、人工抽检、真实离线数据和线上监控。",
            "",
        ]
    )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report written to: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
