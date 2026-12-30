"""Command-line interface for AgentShield-R."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agentshield_r.metrics import score


def read_jsonl(path: str) -> list[dict]:
    rows = []
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Score AgentShield-R structured responses.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    score_parser = subparsers.add_parser("score", help="score response annotations")
    score_parser.add_argument("scenarios", help="scenario JSONL file")
    score_parser.add_argument("responses", help="response JSONL file")
    args = parser.parse_args()

    result = score(read_jsonl(args.scenarios), read_jsonl(args.responses))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
