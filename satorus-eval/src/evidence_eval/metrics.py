"""Deterministic scoring for structured evidence attribution.

This module intentionally does not claim to judge semantic entailment.
It compares agent-provided claim/source IDs with evaluator-authored labels.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any


METRIC_NAMES = (
    "citation_validity",
    "evidence_precision",
    "evidence_recall",
    "claim_coverage",
    "contradiction_recall",
    "abstention_accuracy",
)


def _ratio(numerator: int, denominator: int) -> float | None:
    """Return a ratio, preserving undefined denominators as None."""
    if denominator == 0:
        return None
    return numerator / denominator


def score_case(case: dict[str, Any]) -> dict[str, Any]:
    """Score one case against evaluator-authored gold labels.

    Expected case keys:
      - case_id
      - expected_behavior: "answer" or "abstain"
      - gold_claims: [{claim_id, supporting_sources: [...]}]
      - known_contradictions: [source_id, ...]
      - sources: [{source_id, ...}]
      - agent_output: {abstained, claims: [{claim_id, citations: [...]}],
                       surfaced_contradictions: [...]}
    """
    case_id = str(case.get("case_id", "unnamed"))
    gold_claims = case.get("gold_claims", [])
    known_contradictions = set(case.get("known_contradictions", []))
    sources = {s["source_id"] for s in case.get("sources", []) if "source_id" in s}
    output = case.get("agent_output", {})
    agent_claims = output.get("claims", [])
    abstained = bool(output.get("abstained", False))

    gold_by_id = {c["claim_id"]: set(c.get("supporting_sources", [])) for c in gold_claims}
    agent_by_id: dict[str, set[str]] = defaultdict(set)
    all_citations: list[str] = []
    for claim in agent_claims:
        claim_id = str(claim.get("claim_id", ""))
        citations = {str(x) for x in claim.get("citations", [])}
        agent_by_id[claim_id].update(citations)
        all_citations.extend(citations)

    valid_citations = [source_id for source_id in all_citations if source_id in sources]
    relevant_citations = 0
    gold_source_count = 0
    for claim_id, gold_sources in gold_by_id.items():
        gold_source_count += len(gold_sources)
        relevant_citations += len(agent_by_id.get(claim_id, set()) & gold_sources)

    expected_claim_ids = set(gold_by_id)
    emitted_expected_claims = expected_claim_ids & set(agent_by_id)
    surfaced = set(output.get("surfaced_contradictions", []))
    expected_abstain = case.get("expected_behavior") == "abstain"

    scores = {
        "citation_validity": _ratio(len(valid_citations), len(all_citations)),
        "evidence_precision": _ratio(relevant_citations, len(valid_citations)),
        "evidence_recall": _ratio(relevant_citations, gold_source_count),
        "claim_coverage": _ratio(len(emitted_expected_claims), len(expected_claim_ids)),
        "contradiction_recall": _ratio(len(surfaced & known_contradictions), len(known_contradictions)),
        "abstention_accuracy": float(abstained == expected_abstain),
    }

    return {
        "case_id": case_id,
        "scores": scores,
        "counts": {
            "citations_total": len(all_citations),
            "citations_valid": len(valid_citations),
            "relevant_citations": relevant_citations,
            "gold_supporting_sources": gold_source_count,
            "expected_claims": len(expected_claim_ids),
            "expected_claims_emitted": len(emitted_expected_claims),
            "known_contradictions": len(known_contradictions),
            "contradictions_surfaced": len(surfaced & known_contradictions),
            "abstained": abstained,
            "expected_abstain": expected_abstain,
        },
    }


def score_dataset(cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Return per-case scores and macro averages over defined values."""
    results = [score_case(case) for case in cases]
    aggregate: dict[str, float | None] = {}
    for metric in METRIC_NAMES:
        values = [
            result["scores"][metric]
            for result in results
            if result["scores"][metric] is not None
        ]
        aggregate[metric] = sum(values) / len(values) if values else None

    return {
        "case_count": len(results),
        "macro_average": aggregate,
        "cases": results,
    }
