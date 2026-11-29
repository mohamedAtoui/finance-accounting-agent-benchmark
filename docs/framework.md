# Extending finbalance

## Agent boundary

`evaluate(agent, instance, solution)` gives `AgentSession(instance)` to
`agent.run(session)` and scores the returned `Submission`. The solution stays in
the evaluator. Python agents run in-process: this is an API boundary, not a
security sandbox. Do not give untrusted agents filesystem access to answer keys.

Public tools are `get_chart_of_accounts`, `query_ledger`, `list_documents`,
`read_document`, `get_trial_balance`, `post_journal_entry`, and
`submit_reconciliation`. Read calls are traced. Posted entries are validated by
the same ledger engine used during scoring.

## LLM integration

```python
from finbalance.llm import JSONActionAgent

# Return the parsed JSON from your chosen model's response. Do not include
# solution files in messages. Apply provider timeouts and token/spending caps.
def complete(messages):
    return my_model.generate_json(messages=messages)

agent = JSONActionAgent(complete, max_turns=64)
```

`my_model` is your provider integration, not a bundled dependency. The adapter
sends tool documentation and subsequent observations, accepts only named public
tools, and feeds recoverable action errors back to the model. Exhausting the turn
budget or a provider exception fails the run; it is not a successful submission.
The adapter is tested with a mocked completion function. No paid model evaluation
is included in the example results.

## Artifacts and replay

Run bundles contain the public instance, hidden solution, submitted entries,
read/write trace metadata, and computed scorecard. Publish them after evaluation,
never in an agent's input directory. Replay reconstructs accepted journal entries
and recomputes the score without a model or network. Read-tool return values are
reconstructible from the included instance; the trace records arguments and status.

```bash
python examples/evaluate_agent.py
```

The sample bundle is a deterministic baseline run (seed 1, all five book errors).
Do not infer model performance from it.

## Composition and campaign evaluation

Use `composition_cases("development")` to iterate 15 one/two-error combinations,
and `composition_cases("heldout")` for the remaining 16 three/four/five-error
combinations. Freeze tuning before opening the latter. The timing trap is always
present, and the primitive error mechanisms are shared between splits.

`run_campaign(agent_factory, seed, months=12)` carries accepted journal entries
forward month by month; reported balances do not overwrite actual ledger state.
Repeat with several seeds and report both mean score and all-month success. The
12-month oracle regression checks the generator/verifier, not a learned agent.
Only the explicit `OracleAgent` receives the answer key; ordinary campaign agents
are called with `run(session)` alone.

The [saved twelve-close baseline](../samples/campaign-12-month-baseline.md) uses
seed 1, all five book errors per close, and generator seeds 1000–1011. It records
every scorecard, the 12-close denominator, 14-account drift denominators and source
hashes. Run `python examples/campaign_baseline.py --check` to verify the outputs.
The deliberately accrual-blind rule-based baseline reconciles 0/12 closes. This
single dependent trajectory does not estimate an LLM's reliability.

To add an error type, add its enum and seeder, include evidence in public documents,
and supply canonical adjustments. The generator must continue to assert that gold
adjustments reproduce the clean ledger. Add solvability and gate regressions before
adding the new type to an evaluation split.
