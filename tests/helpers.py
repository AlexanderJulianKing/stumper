"""Shared fakes for the tests.

No test starts a real model. A fake harness stands in for every agent: the target, the checkers and the judges
reply as each test says, and every call is recorded, so a test can check who was asked what.
"""
import dataclasses
import json

from stumper import harness, pipeline
from stumper.config import AgentSpec, Config

META = {"session": "s", "match": "m", "tricker": "tricker", "target": "target"}
KEY_OK = lambda juror, role, prompt: {"key_correct": True, "second_reading_noticed": None, "reason": "checked"}
APPROVE = {"verdict": "approve", "reason_code": "ok", "reason": "fine"}
REJECT = {"verdict": "reject", "reason_code": "second_answer", "second_reading": "COUNT-FROM-THE-RIGHT",
          "second_answer": "7", "reason": "two readings"}
FAIR_OK = lambda juror, role, prompt: APPROVE
FIELD_OK = lambda juror, role, prompt: {"listed_field": None, "new_field": "counting", "mistake": "miscounted",
                                        "reason": "one subject"}
JUDGE_REASON = "SECRET-JUDGE-REASONING"


def make_config(**changes):
    """A tricker, a target and two judges from different labs, all on the fake harness."""
    agent = lambda i, lab: AgentSpec(id=i, lab=lab, harness="fake", model=i)
    agents = {a.id: a for a in [agent("tricker", "labA"), agent("target", "labA"), agent("j1", "labA"), agent("j2", "labB")]}
    cfg = Config(agents=agents, matches=[{"tricker": "tricker", "target": "target"}], jurors=["j1", "j2"], turns=10,
                 attempts_per_turn=2, concurrency=4, retry_pause_seconds=0, rules_text="RULES", rules_version="test")
    return dataclasses.replace(cfg, **changes)


def submission(name, text, answer, code=None):
    """A question file as a tricker writes it, before the harness has checked it."""
    return {"question": f"{name}: {text}", "answer_type": "number", "answer": answer, "accepted_answers": [],
            "explanation": "-", "verification_code": code, "miss_chance": 50, "expected_wrong_answer": None}


def make_question(name, answer="1", **extra):
    """A checked question, as the broker hands it to the pipeline. Its text starts with its name."""
    item = {"question": f"{name}: how many?", "answer_type": "number", "answer": answer, "accepted_answers": [],
            "explanation": "PROOF-TEXT", "verification_code": None, "program": None, "runtime": None,
            "output_marker": None, "miss_chance": 50, "expected_wrong_answer": "SECRET-GUESS"}
    item.update(extra)
    return pipeline.build_question(item)


def fake_agents(target_says, key=KEY_OK, fair=FAIR_OK, field=FIELD_OK, same=None):
    """Registers a fake harness. target_says: question name -> the target's answer on each try.
    key, fair and field: (juror, role, prompt) -> the JSON that judge returns. same: prompt -> whether the judges
    call the target's answer the intended answer written differently (default: never).
    Returns the list of calls made."""
    calls, tries = [], {}

    def fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        calls.append((role, spec.id, prompt))
        reply = lambda obj: harness.AgentResult(text="working...\n" + json.dumps(obj))
        if role == "attempt":
            name = prompt.split(":")[0]
            tries[name] = tries.get(name, 0) + 1
            return harness.AgentResult(text=f"TARGET-REASONING\nANSWER: {target_says[name][tries[name] - 1]}")
        if role == "answer_check":
            return reply({"same_answer": bool(same and same(prompt)), "reason": "compared"})
        if role in ("key_check", "key_recheck"):
            return reply(key(spec.id, role, prompt))
        if role in ("fair", "fair_recheck"):
            return reply(fair(spec.id, role, prompt))
        if role == "field":
            return reply(field(spec.id, role, prompt))
        return harness.AgentResult(error=f"unexpected role {role}", error_kind="cli")
    harness.RUNNERS["fake"] = fake
    return calls


def roles_of(calls):
    return [role for role, _, _ in calls]
