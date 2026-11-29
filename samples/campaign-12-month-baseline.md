# Twelve-close baseline campaign

Actual offline run: rule-based baseline, seed 1, five book errors per close.
The baseline deliberately omits accruals. This is one synthetic campaign, not an LLM result.
Generated dates remain January labels; the twelve steps are not a real calendar-year simulation.

Reconciled closes: **0/12**. All-month success: **false**. Mean final score: **0.3500**.

| Close | Generator seed | Final score | Reconciled | Drifting / tracked accounts | Largest account error, USD |
| --- | ---: | ---: | --- | ---: | ---: |
| 1 | 1000 | 0.3500 | no | 2/14 | 1,273.19 |
| 2 | 1001 | 0.3500 | no | 2/14 | 2,639.30 |
| 3 | 1002 | 0.3500 | no | 2/14 | 3,356.53 |
| 4 | 1003 | 0.3500 | no | 2/14 | 4,379.83 |
| 5 | 1004 | 0.3500 | no | 2/14 | 5,724.35 |
| 6 | 1005 | 0.3500 | no | 2/14 | 6,990.54 |
| 7 | 1006 | 0.3500 | no | 2/14 | 7,429.46 |
| 8 | 1007 | 0.3500 | no | 2/14 | 7,874.19 |
| 9 | 1008 | 0.3500 | no | 2/14 | 9,310.93 |
| 10 | 1009 | 0.3500 | no | 2/14 | 10,476.04 |
| 11 | 1010 | 0.3500 | no | 2/14 | 11,448.49 |
| 12 | 1011 | 0.3500 | no | 2/14 | 12,458.34 |

Actual posted entries determine the next opening balances. Self-reported balances do not reset them.
Largest account error is an absolute balance difference, not a cash loss estimate.
No intervals or general reliability estimate are inferred from this one dependent trajectory.

[Full scorecards, configuration and source hashes](campaign-12-month-baseline.json).

Reproduce: `python examples/campaign_baseline.py`. Check committed outputs with `--check`.
