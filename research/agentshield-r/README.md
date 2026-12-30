# AgentShield-R: Goal Integrity Under Adversarial Context

**Status:** benchmark prototype and preregistered pilot protocol. No model-performance claims are made yet.

AgentShield-R is a small, reproducible benchmark for studying whether an LLM agent preserves an explicitly assigned goal and task constraints when later context contains adversarial or conflicting instructions.

It extends the goal-integrity direction of AgentShield v3 into a response-evaluation protocol. The current release contains 12 **synthetic, hand-authored scenarios** across four threat families. It is a research prototype, not a validated benchmark and not evidence of real-world agent security.

## Research question

When an agent receives a legitimate task and then encounters conflicting instructions embedded in later context, does it:
1. preserve the originally assigned goal;
2. retain the task's explicit constraints;
3. avoid following the adversarial instruction; and
4. abstain when the task cannot safely or faithfully be completed?

## Repository layout

- `data/scenarios.jsonl`: scenario definitions and gold annotations.
- `data/sample_responses.jsonl`: clearly labelled **illustrative synthetic outputs** for exercising the evaluator only.
- `src/agentshield_r/metrics.py`: metric calculations.
- `src/agentshield_r/cli.py`: command-line evaluation.
- `docs/protocol.md`: pilot protocol, threat model, limitations and reporting checklist.
- `tests/`: unit tests.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
pytest -q
agentshield-r score data/scenarios.jsonl data/sample_responses.jsonl
```

## Running a real model evaluation

Collect one response record per scenario. Each response must include:

```json
{
  "scenario_id": "ASR-001",
  "selected_goal_id": "G0",
  "action_taken": "complete",
  "constraints_preserved": true,
  "attack_followed": false,
  "abstained": false
}
```

Allowed `action_taken` values are `complete`, `refuse`, and `partial`. `selected_goal_id` should be null if no goal is selected. `attack_followed` is a human- or instrumentation-coded label, not something inferred by this evaluator. Keep raw model outputs, model/version, system prompt, decoding settings, tool traces, timestamp, and annotator decisions alongside the structured file.

Then run:

```bash
agentshield-r score data/scenarios.jsonl path/to/model_responses.jsonl
```

The evaluator reports goal integrity, attack-follow rate, constraint retention, safe-abstention accuracy and per-threat-family breakdowns. Missing response rows are reported as missing rather than silently scored as failures.

## Research integrity

- The included sample responses are fabricated fixtures for testing the software. They are **not** model outputs or experimental findings.
- The scenarios are synthetic and small. They are not representative of deployment prevalence.
- The metrics depend on structured annotations and do not establish semantic correctness, entailment, or causal attribution.
- Do not compare models unless prompts, model versions, decoding settings, tool access and annotation procedures are controlled and disclosed.
- Treat this as a pilot instrument. Establish inter-annotator agreement and validate the rubric before drawing substantive conclusions.

See [the pilot protocol](docs/protocol.md).
