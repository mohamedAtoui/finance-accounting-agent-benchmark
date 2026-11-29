import json
import pytest
from finbalance.agents import BaselineAgent, OracleAgent
from finbalance.framework import composition_cases, evaluate, replay_bundle
from finbalance.generator import generate_instance
from finbalance.harness import AgentSession
from finbalance.llm import JSONActionAgent


def test_saved_submission_replays_without_agent():
    inst, gt = generate_instance(1)
    bundle = evaluate(BaselineAgent(), inst, gt)
    assert replay_bundle(json.loads(json.dumps(bundle))) == bundle["scorecard"]
    assert bundle["submission"]["trace"]


def test_compositions_are_disjoint_and_gold_replays():
    groups = []
    for split in ("development", "heldout"):
        seen = set()
        for inst, gt in composition_cases(split):
            seen.add(frozenset(d.kind for d in gt.discrepancies))
            from finbalance.verifier import score
            assert score(inst, gt, OracleAgent().run(AgentSession(inst), gt)).bs_recon
        groups.append(seen)
    assert len(groups[0]) == 15 and len(groups[1]) == 16
    assert groups[0].isdisjoint(groups[1])


def test_adapter_exposes_no_solution_and_rejects_unknown_tools():
    inst, gt = generate_instance(1)
    calls = iter([{"tool": "get_chart_of_accounts", "arguments": {}},
                  {"tool": "_instance", "arguments": {}},
                  {"tool": "submit_reconciliation", "arguments": {"reported_balance_sheet": {}}}])
    def complete(messages):
        assert "gold_adjustments" not in json.dumps(messages)
        return next(calls)
    agent = JSONActionAgent(complete)
    evaluate(agent, inst, gt)
    assert "unsupported tool" in json.dumps(agent.messages)


def test_adapter_turn_limit_is_failure():
    agent = JSONActionAgent(lambda _: {"tool": "list_documents", "arguments": {}}, max_turns=2)
    with pytest.raises(RuntimeError, match="budget"):
        evaluate(agent, *generate_instance(2))


def test_twelve_month_oracle_campaign():
    from finbalance.campaign import run_campaign
    assert all(m.scorecard.bs_recon for m in run_campaign(OracleAgent, 1, months=12))
