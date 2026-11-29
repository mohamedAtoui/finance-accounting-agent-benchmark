"""Public evaluation boundary and portable, replayable run bundles."""
from dataclasses import asdict
from itertools import combinations
from pathlib import Path
import json

from .agents import Agent
from .generator import generate_instance
from .harness import AgentSession
from .model import DiscrepancyKind, GroundTruth, Instance
from .serialize import (_entry_to_dict, _entry_from_dict, instance_to_dict,
                        instance_from_dict, solution_to_dict, solution_from_dict)
from .verifier import Submission, score


def evaluate(agent: Agent, instance: Instance, solution: GroundTruth) -> dict:
    """Run an ordinary agent without exposing the hidden answer key."""
    session = AgentSession(instance)
    submission = agent.run(session)
    return {"schema_version": 1, "instance": instance_to_dict(instance),
            "solution": solution_to_dict(solution),
            "submission": {"entries": [_entry_to_dict(e) for e in submission.entries],
                           "reported_bs": submission.reported_bs,
                           "trace": [asdict(call) for call in session.trace]},
            "scorecard": score(instance, solution, submission).as_dict()}


def replay_bundle(bundle: dict) -> dict:
    """Recompute a scorecard from saved entries; never calls an agent or API."""
    if bundle.get("schema_version") != 1:
        raise ValueError("unsupported run bundle version")
    raw = bundle["submission"]
    sub = Submission(tuple(_entry_from_dict(e) for e in raw["entries"]),
                     dict(raw["reported_bs"]), tuple(raw["trace"]))
    return score(instance_from_dict(bundle["instance"]),
                 solution_from_dict(bundle["solution"]), sub).as_dict()


def save_bundle(bundle: dict, path: str | Path) -> None:
    """Bundles include the answer key. Release only after agent execution."""
    Path(path).write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n")


def composition_cases(split: str, seed: int = 100):
    """Disjoint combinations: development has 1–2 errors, held-out has 3–5.

    Primitive error types are shared. This measures composition transfer, not
    unseen error types. Do not tune on the held-out combinations.
    """
    if split not in {"development", "heldout"}:
        raise ValueError("split must be development or heldout")
    kinds = [k for k in DiscrepancyKind if k != DiscrepancyKind.TIMING_DIFFERENCE_NOADJUST]
    sizes = (1, 2) if split == "development" else (3, 4, 5)
    for size in sizes:
        for index, group in enumerate(combinations(kinds, size)):
            yield generate_instance(seed + index, kinds=group,
                                    instance_id=f"{split}-{size}-{index}")
