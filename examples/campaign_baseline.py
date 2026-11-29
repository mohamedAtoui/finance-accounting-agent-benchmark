"""Save/check a fixed twelve-close rule-based campaign without model calls."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from math import fsum
from pathlib import Path

from finbalance.agents import BaselineAgent
from finbalance.campaign import run_campaign

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "samples" / "campaign-12-month-baseline.json"


def build_report() -> dict:
    config = {"agent": "baseline", "seed": 1, "months": 12, "book_errors_per_month": 5}
    results = run_campaign(BaselineAgent, seed=config["seed"], months=config["months"],
                           k=config["book_errors_per_month"])
    passed = sum(row.scorecard.bs_recon for row in results)
    return {
        "schema_version": 1,
        "config": config,
        "method": "month_seed = seed * 1000 + zero-based month; actual closes carry forward",
        "scope": "One fixed synthetic campaign and rule-based agent; not LLM reliability evidence",
        "calendar": "Twelve sequential close steps; generated document dates remain synthetic January dates",
        "summary": {
            "planned_months": config["months"], "evaluated_months": len(results),
            "reconciled_months": passed, "failed_months": len(results) - passed,
            "monthly_reconciliation_rate": passed / len(results),
            "mean_final_score": fsum(row.scorecard.final_score for row in results) / len(results),
            "all_months_success": passed == len(results),
        },
        "months": [{"generator_seed": config["seed"] * 1000 + row.month - 1,
                    **asdict(row)} for row in results],
        "source_sha256": {
            str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
            for path in sorted([*(ROOT / "src" / "finbalance").glob("*.py"), Path(__file__)])
        },
    }


def markdown(report: dict) -> str:
    summary = report["summary"]
    lines = ["# Twelve-close baseline campaign", "",
             "Actual offline run: rule-based baseline, seed 1, five book errors per close.",
             "The baseline deliberately omits accruals. This is one synthetic campaign, not an LLM result.",
             "Generated dates remain January labels; the twelve steps are not a real calendar-year simulation.",
             "", f"Reconciled closes: **{summary['reconciled_months']}/{summary['evaluated_months']}**. "
             f"All-month success: **{str(summary['all_months_success']).lower()}**. "
             f"Mean final score: **{summary['mean_final_score']:.4f}**.", "",
             "| Close | Generator seed | Final score | Reconciled | Drifting / tracked accounts | Largest account error, USD |",
             "| --- | ---: | ---: | --- | ---: | ---: |"]
    for row in report["months"]:
        lines.append(f"| {row['month']} | {row['generator_seed']} | "
                     f"{row['scorecard']['final_score']:.4f} | "
                     f"{'yes' if row['scorecard']['bs_recon'] else 'no'} | "
                     f"{row['drift_accounts']}/{row['tracked_accounts']} | "
                     f"{row['max_account_drift_cents'] / 100:,.2f} |")
    lines += ["", "Actual posted entries determine the next opening balances. Self-reported balances do not reset them.",
              "Largest account error is an absolute balance difference, not a cash loss estimate.",
              "No intervals or general reliability estimate are inferred from this one dependent trajectory.",
              "", "[Full scorecards, configuration and source hashes](campaign-12-month-baseline.json).", "",
              "Reproduce: `python examples/campaign_baseline.py`. Check committed outputs with `--check`.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build_report()
    outputs = {OUTPUT: json.dumps(report, indent=2, sort_keys=True) + "\n",
               OUTPUT.with_suffix(".md"): markdown(report)}
    for path, content in outputs.items():
        if args.check:
            if path.read_text() != content:
                raise SystemExit(f"Campaign artifact differs: {path.relative_to(ROOT)}")
        else:
            path.write_text(content)
    print("Campaign artifacts match" if args.check else "Wrote twelve-close campaign artifacts")


if __name__ == "__main__":
    main()
