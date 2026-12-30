"""Command-line interface for evidence-integrity evaluation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .metrics import score_dataset


def load_jsonl(path: Path) -> list[dict]:
    cases = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                cases.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{line_number}: invalid JSON: {exc}") from exc
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description="Score structured evidence attribution.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    score_parser = subparsers.add_parser("score", help="score a JSONL evaluation file")
    score_parser.add_argument("dataset", type=Path)
    score_parser.add_argument("--output", type=Path, help="optional JSON output path")
    args = parser.parse_args()

    report = score_dataset(load_jsonl(args.dataset))
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
