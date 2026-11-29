# finbalance

A small evaluation framework for agents that reconcile month-end accounts.
Agents inspect a synthetic ledger and supporting documents, post journal entries,
and submit closing balances. A deterministic ledger replay scores the result;
no language model judges the accounting.

The framework includes a generator, a tool session, a verifier, reusable agent
adapters, and replayable run bundles. The bundled agents are calibration programs,
not results from an LLM evaluation.

## Run locally

Python 3.10 or later. The core package has no runtime dependencies.

```bash
pip install -e '.[dev]'
finbalance demo --seed 1
finbalance suite --agent baseline --seeds 0:50
finbalance campaign --agent baseline --seed 1 --months 12
pytest
```

## Evaluate your agent

```python
from finbalance.agents import BaselineAgent
from finbalance.framework import evaluate, replay_bundle, save_bundle
from finbalance.generator import generate_instance

instance, solution = generate_instance(seed=1, k=5)
run = evaluate(BaselineAgent(), instance, solution)
save_bundle(run, "run.json")
assert replay_bundle(run) == run["scorecard"]
```

Implement `run(session) -> Submission`, or use `JSONActionAgent` with your LLM's
JSON completion function. The evaluation boundary never passes the solution to
ordinary agents. Provider calls are opt-in and controlled by your callback.
See [the extension guide](docs/framework.md) for tools, adapters, and split rules.

## What is measured

- Closing balances reproduced by accepted journal entries (`BSrecon`).
- Correct reported balances (`BSexact`), account reconciliation, and errors caught.
- Timing differences left unadjusted, protected accounts, and unauthorized changes.
- Tool-call counts and repeated-run reliability.

All amounts are integer cents. Invalid or unbalanced entries are rejected.
Protected-account and unauthorized-change violations gate the final score to zero.
[Saved example runs](samples/runs/) include tool traces and replayable scorecards.
A [fixed twelve-close baseline campaign](samples/campaign-12-month-baseline.md)
reconciles 0/12 closes and shows accumulated account drift; it is not an LLM result.

## Evaluation limits

The current generator covers one 14-account synthetic company and five book-error
types, plus a timing trap. Documents are structured JSON. It does not measure OCR,
real financial reporting compliance, or general accounting expertise.

`composition_cases("development")` uses one- and two-error combinations;
`composition_cases("heldout")` uses disjoint three- to five-error combinations.
This measures new combinations of known errors, not new error categories.
Campaigns carry the agent's actual closing balances forward; their dates remain
synthetic and are not a model of a real annual close.

## Repository

- `src/finbalance/` — generator, sessions, adapters, verifier, and runners.
- `tests/` — ledger invariants, solvability, gates, adapters, and replay checks.
- `examples/` and `samples/` — runnable integration and saved artifacts.
- [Design proposal](proposal/proposal.md) — extended rationale and future work.
