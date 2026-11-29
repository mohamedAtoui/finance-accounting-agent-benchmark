"""Multi-month campaigns: oracle holds, a flawed agent compounds and cannot recover."""

from __future__ import annotations

from finbalance.agents import BaselineAgent, OracleAgent
from finbalance.campaign import run_campaign


def test_oracle_holds_across_months():
    for seed in range(10):
        results = run_campaign(OracleAgent, seed, months=4, k=5)
        assert all(r.scorecard.final_score == 1.0 for r in results)
        assert all(r.drift_accounts == 0 for r in results)


def test_flawed_agent_drifts_and_does_not_recover():
    # With k=5 every month seeds an accrual, which the baseline never books, so it
    # must fail from month 1 and the drift must never return to zero.
    results = run_campaign(BaselineAgent, seed=1, months=4, k=5)
    assert results[0].scorecard.bs_recon is False
    drifts = [r.drift_accounts for r in results]
    assert drifts[0] > 0
    assert all(d > 0 for d in drifts)            # never recovers
    assert drifts == sorted(drifts)              # drift is non-decreasing (compounding)


def test_campaign_ground_truth_chain_is_consistent():
    # Every month's generation self-checks (replay(opening, gold) == gold_final)
    # still hold when built on a carried opening — run_campaign would raise otherwise.
    run_campaign(OracleAgent, seed=3, months=5, k=4)


def test_ordinary_campaign_agent_never_receives_answer_key():
    class ToolOnlyAgent:
        # A one-argument implementation must work; a hidden second argument fails.
        def run(self, session):
            return BaselineAgent().run(session)

    results = run_campaign(ToolOnlyAgent, seed=1, months=2, k=5)
    assert len(results) == 2
    assert all(not row.scorecard.bs_recon for row in results)


def test_saved_twelve_close_baseline_denominators_and_drift():
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    saved = json.loads((root / "samples/campaign-12-month-baseline.json").read_text())
    rows = saved["months"]
    assert saved["config"] == {
        "agent": "baseline", "seed": 1, "months": 12, "book_errors_per_month": 5,
    }
    assert len(rows) == saved["summary"]["evaluated_months"] == 12
    assert [row["month"] for row in rows] == list(range(1, 13))
    assert [row["generator_seed"] for row in rows] == list(range(1000, 1012))
    assert saved["summary"]["reconciled_months"] == sum(row["scorecard"]["bs_recon"] for row in rows) == 0
    assert saved["summary"]["failed_months"] == 12
    assert saved["summary"]["all_months_success"] is False
    assert all(row["tracked_accounts"] == 14 and row["drift_accounts"] == 2 for row in rows)
    # This baseline omits each new accrual; account errors strictly accumulate.
    errors = [row["max_account_drift_cents"] for row in rows]
    assert all(later > earlier for earlier, later in zip(errors, errors[1:]))
    assert errors[-1] == 1245834
    actual = run_campaign(BaselineAgent, seed=1, months=12, k=5)
    assert [row.scorecard.as_dict() for row in actual] == [row["scorecard"] for row in rows]
    assert [row.max_account_drift_cents for row in actual] == errors
