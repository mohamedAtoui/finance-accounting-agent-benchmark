"""Offline example. Replace BaselineAgent with JSONActionAgent(your_completion)."""
from pathlib import Path
from finbalance.agents import BaselineAgent
from finbalance.framework import evaluate, replay_bundle, save_bundle
from finbalance.generator import generate_instance

instance, solution = generate_instance(1, k=5)
bundle = evaluate(BaselineAgent(), instance, solution)
save_bundle(bundle, Path("run.json"))
assert replay_bundle(bundle) == bundle["scorecard"]
print(bundle["scorecard"])
