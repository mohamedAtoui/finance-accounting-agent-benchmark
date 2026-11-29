"""Bounded, provider-neutral JSON-action adapter. No credentials or SDK needed."""
from dataclasses import asdict
import json
from typing import Callable

from .harness import AgentSession
from .model import JournalEntry, JournalLine
from .verifier import Submission

INSTRUCTIONS = """Reconcile the month-end books using only these tools:
get_chart_of_accounts(), query_ledger(account=null), list_documents(),
read_document(doc_id), get_trial_balance(), post_journal_entry(entry),
submit_reconciliation(reported_balance_sheet).
Return one JSON object: {"tool": "tool_name", "arguments": {...}}.
Entry schema: {"entry_id": str, "date": "YYYY-MM-DD", "memo": str,
"lines": [{"account": str, "debit": integer_cents, "credit": integer_cents}]}.
All amounts are integer cents. Read the policy. Do not adjust timing differences.
A rejected entry changes no balances. Submit when finished.
"""


class JSONActionAgent:
    """Adapt any LLM JSON completion callback to the Agent protocol.

    The callback receives public messages only and returns an action dictionary.
    Timeout, cost, and provider token limits belong to the callback. A turn limit
    bounds tool calls; exceptions stop evaluation and are never scored as success.
    """
    def __init__(self, complete: Callable[[list[dict]], dict], max_turns: int = 64):
        if max_turns < 1:
            raise ValueError("max_turns must be positive")
        self.complete = complete
        self.max_turns = max_turns
        self.messages: list[dict] = []

    def run(self, session: AgentSession, gt=None) -> Submission:
        self.messages = [{"role": "system", "content": INSTRUCTIONS}]
        reads = {name: getattr(session, name) for name in
                 ("get_chart_of_accounts", "query_ledger", "list_documents",
                  "read_document", "get_trial_balance")}
        for _ in range(self.max_turns):
            action = self.complete(list(self.messages))
            self.messages.append({"role": "assistant", "content": json.dumps(action)})
            try:
                name, args = action["tool"], action["arguments"]
                if name == "submit_reconciliation":
                    balances = args["reported_balance_sheet"]
                    if not isinstance(balances, dict) or any(type(v) is not int for v in balances.values()):
                        raise ValueError("balances must be integer cents")
                    return session.submit_reconciliation(balances)
                if name in reads:
                    result = reads[name](**args)
                elif name == "post_journal_entry":
                    entry = args["entry"]
                    for line in entry["lines"]:
                        if any(type(line.get(k, 0)) is not int for k in ("debit", "credit")):
                            raise ValueError("journal amounts must be integer cents")
                    result = asdict(session.post_journal_entry(JournalEntry(
                        entry["entry_id"], entry["date"], entry["memo"],
                        tuple(JournalLine(**line) for line in entry["lines"]), "AGENT")))
                else:
                    raise ValueError("unsupported tool")
            except (KeyError, TypeError, ValueError) as exc:
                result = {"error": str(exc)}
            self.messages.append({"role": "user", "content": json.dumps(result)})
        raise RuntimeError("agent exhausted its tool-turn budget without submitting")
