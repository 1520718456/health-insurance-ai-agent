#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from health_agent.agent import run_agent, response_to_dict  # noqa: E402
from health_agent.evaluator import evaluate_case, load_cases, summarize_results  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run offline evaluation cases.")
    parser.add_argument("--cases", default=str(ROOT / "data" / "eval" / "eval_cases.jsonl"))
    parser.add_argument("--prompt", default=str(ROOT / "prompts" / "triage_system_prompt_v3.md"))
    parser.add_argument("--output", default=str(ROOT / "evaluation" / "results" / "results_v3.json"))
    args = parser.parse_args()

    cases = load_cases(args.cases)
    results = []
    for case in cases:
        response = run_agent(case.user_input)
        result = evaluate_case(case, response_to_dict(response))
        result_dict = result.to_dict()
        result_dict["prompt_file"] = args.prompt
        results.append(result_dict)

    summary = summarize_results([type("R", (), {"passed": r["passed"], "hard_fail": r["hard_fail"], "rule_score": r["rule_score"]})() for r in results])
    payload = {
        "summary": summary,
        "prompt_file": args.prompt,
        "cases_file": args.cases,
        "results": results,
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Results written to: {output_path}")
    return 0 if summary["hard_fail"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
