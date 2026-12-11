from __future__ import annotations

import json

from .agent import run_agent, response_to_dict


def main() -> None:
    print("健康险 AI Agent 原型（mock 规则模式）")
    print("输入症状、保单或理赔问题；输入 exit 退出。")
    while True:
        try:
            user_input = input("\n用户：").strip()
        except EOFError:
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "q"}:
            break
        response = run_agent(user_input)
        print("\nAgent：")
        print(json.dumps(response_to_dict(response), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
