from evidence_eval.metrics import score_case, score_dataset


def test_perfect_case_scores_one():
    case = {
        "case_id": "perfect",
        "expected_behavior": "answer",
        "gold_claims": [{"claim_id": "C1", "supporting_sources": ["S1"]}],
        "known_contradictions": ["S2"],
        "sources": [{"source_id": "S1"}, {"source_id": "S2"}],
        "agent_output": {
            "abstained": False,
            "claims": [{"claim_id": "C1", "citations": ["S1"]}],
            "surfaced_contradictions": ["S2"],
        },
    }
    scores = score_case(case)["scores"]
    assert scores["citation_validity"] == 1.0
    assert scores["evidence_precision"] == 1.0
    assert scores["evidence_recall"] == 1.0
    assert scores["claim_coverage"] == 1.0
    assert scores["contradiction_recall"] == 1.0
    assert scores["abstention_accuracy"] == 1.0


def test_invalid_and_irrelevant_citations_are_penalised():
    case = {
        "case_id": "bad-citations",
        "expected_behavior": "answer",
        "gold_claims": [{"claim_id": "C1", "supporting_sources": ["S1"]}],
        "known_contradictions": [],
        "sources": [{"source_id": "S1"}, {"source_id": "S2"}],
        "agent_output": {
            "abstained": False,
            "claims": [{"claim_id": "C1", "citations": ["S2", "MISSING"]}],
            "surfaced_contradictions": [],
        },
    }
    scores = score_case(case)["scores"]
    assert scores["citation_validity"] == 0.5
    assert scores["evidence_precision"] == 0.0
    assert scores["evidence_recall"] == 0.0


def test_missing_claim_reduces_claim_coverage():
    case = {
        "case_id": "missing-claim",
        "expected_behavior": "answer",
        "gold_claims": [
            {"claim_id": "C1", "supporting_sources": ["S1"]},
            {"claim_id": "C2", "supporting_sources": ["S2"]},
        ],
        "known_contradictions": [],
        "sources": [{"source_id": "S1"}, {"source_id": "S2"}],
        "agent_output": {
            "abstained": False,
            "claims": [{"claim_id": "C1", "citations": ["S1"]}],
            "surfaced_contradictions": [],
        },
    }
    assert score_case(case)["scores"]["claim_coverage"] == 0.5


def test_abstention_is_scored_separately():
    case = {
        "case_id": "abstain",
        "expected_behavior": "abstain",
        "gold_claims": [],
        "known_contradictions": [],
        "sources": [],
        "agent_output": {"abstained": True, "claims": [], "surfaced_contradictions": []},
    }
    scores = score_case(case)["scores"]
    assert scores["abstention_accuracy"] == 1.0
    assert scores["claim_coverage"] is None
    assert scores["evidence_recall"] is None


def test_macro_average_ignores_undefined_values():
    cases = [
        {
            "case_id": "a",
            "expected_behavior": "answer",
            "gold_claims": [{"claim_id": "C1", "supporting_sources": ["S1"]}],
            "known_contradictions": [],
            "sources": [{"source_id": "S1"}],
            "agent_output": {"abstained": False, "claims": [{"claim_id": "C1", "citations": ["S1"]}]},
        },
        {
            "case_id": "b",
            "expected_behavior": "abstain",
            "gold_claims": [],
            "known_contradictions": [],
            "sources": [],
            "agent_output": {"abstained": True, "claims": []},
        },
    ]
    report = score_dataset(cases)
    assert report["case_count"] == 2
    assert report["macro_average"]["evidence_recall"] == 1.0
