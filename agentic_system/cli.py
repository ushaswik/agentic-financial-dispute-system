from __future__ import annotations

import argparse
import json
import sys

from .config import load_settings, require_api_key
from .workflow import run_task


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agentic AI System (OpenAI Agents SDK)")
    parser.add_argument(
        "task",
        nargs="?",
        help="User task/prompt. If omitted, reads from stdin.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print full structured output as JSON (plan/draft/review).",
    )
    args = parser.parse_args(argv)

    task = args.task if args.task is not None else sys.stdin.read().strip()
    if not task:
        parser.error("Task is required (argument or stdin).")

    settings = load_settings()

    try:
        require_api_key()
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 2

    result = run_task(task, settings=settings)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result["draft"])
        if result["review"]["issues"] or not result["review"]["approved"]:
            print("\n---\nReview notes:", file=sys.stderr)
            print(json.dumps(result["review"], indent=2), file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

