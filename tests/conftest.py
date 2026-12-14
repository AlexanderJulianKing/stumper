"""One finished run on fake agents, shared by the session and report tests."""
import json
import subprocess
import sys

import pytest

from stumper import harness, pipeline

from helpers import FIELD_OK, JUDGE_REASON, make_config, submission

SUBMISSIONS = [
    submission("MARBLES", "5 marbles, two fall out and are put back, one is taken. How many remain?", "4",
               "print(5 - 2 + 2 - 1)"),                                    # target wrong twice, judges approve: a hit
    submission("EASY", "2 cups plus 1 cup. How many cups?", "3"),          # target right: nobody judges it
    submission("AMBIG", "How many days between Monday and Friday?", "3"),  # target wrong twice, judges reject it
]
WRONGKEY = submission("WRONGKEY", "6 birds, 2 fly off. How many stay?", "5", "print(6 - 2)")  # its own check disagrees
TARGET_SAYS = {"MARBLES": "2", "EASY": "3", "AMBIG": "4"}


def make_fake():
    """A fake harness. The fake tricker behaves like a real agent: it uses the real `submit` tool in its work
    folder, so the tool, the broker, the free checks, the turn limit and the feedback text are all exercised."""
    calls, seen = [], {}

    def tool(workdir, *args):
        return subprocess.run([sys.executable, str(workdir / "submit"), *args], cwd=workdir,
                              capture_output=True, text=True, timeout=60).stdout

    def fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        calls.append((spec.id, role))
        reply = lambda obj: harness.AgentResult(text="checked. " + json.dumps(obj))
        if role == "trick":
            out = seen
            (workdir / "bad.json").write_text(json.dumps({"question": "no answer given"}))
            out["malformed"] = tool(workdir, "bad.json")                  # refused, must not use a turn
            (workdir / "wrongkey.json").write_text(json.dumps(WRONGKEY))
            out["failed_check"] = tool(workdir, "wrongkey.json")          # refused, must not use a turn
            for i, q in enumerate(SUBMISSIONS[:2], 1):
                (workdir / f"t{i}.json").write_text(json.dumps(q))
                out[f"turn{i}"] = tool(workdir, f"t{i}.json")
            out["duplicate"] = tool(workdir, "t1.json")                   # refused, must not use a turn
            (workdir / "t3.json").write_text(json.dumps(SUBMISSIONS[2]))
            out["turn3"] = tool(workdir, "t3.json")
            (workdir / "t4.json").write_text(json.dumps(submission("EXTRA", "one more?", "1")))
            out["over_limit"] = tool(workdir, "t4.json")                  # all 3 turns are used
            out["status"] = tool(workdir, "--status")
            return harness.AgentResult(text="done", commands=["./submit t1.json"], seconds=1.0)
        if role == "attempt":
            name = prompt.split(":")[0]
            return harness.AgentResult(text=f"thinking about {name}...\nANSWER: {TARGET_SAYS[name]}")
        if role == "answer_check":
            return reply({"same_answer": False, "reason": JUDGE_REASON})
        if role == "field":
            return reply({**FIELD_OK(spec.id, role, prompt), "reason": JUDGE_REASON})
        if role == "key_check":
            return reply({"key_correct": True, "second_reading_noticed": None, "reason": JUDGE_REASON})
        if role == "fair":
            unfair = "AMBIG:" in prompt.split("<question>")[-1]   # the prompt also quotes the earlier questions
            return reply({"verdict": "reject" if unfair else "approve", "reason_code": "breaks_rule" if unfair else "ok",
                          "rule_broken": "rule 1" if unfair else None, "reason": JUDGE_REASON})
        return harness.AgentResult(error=f"unexpected role {role}", error_kind="cli")

    return fake, calls, seen


@pytest.fixture
def finished_run(tmp_path):
    """One session of three turns, run to the end."""
    fake, calls, seen = make_fake()
    harness.RUNNERS["fake"] = fake
    cfg = make_config(turns=3)
    pipeline.run(cfg, tmp_path)
    return cfg, tmp_path, calls, seen
