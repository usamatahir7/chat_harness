"""Print saved traces as readable conversations.

    python -m evals.show results/final/traces/harness/change_of_mind_1.jsonl
"""

import json
import sys

SKIP = {"run", "model_usage", "tool_result", "user_accepted", "probe"}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    for path in sys.argv[1:]:
        print(f"\n=== {path}")
        for line in open(path, encoding="utf-8"):
            e = json.loads(line)
            if e["kind"] in SKIP:
                continue
            who = f"job {e['job']}" if "job" in e else f"message {e['message']}" if e.get("message") else ""
            body = e.get("text") or e.get("question") or e.get("answer") or e.get("error") or e.get("tool") or ""
            when = e.get("t_start", e["t"])
            print(f"{when:7.2f}  {e['kind']:<13} {who:<10} {body}")


if __name__ == "__main__":
    main()
