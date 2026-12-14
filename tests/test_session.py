"""The trick session: the `submit` tool, the broker behind it, the turn limit, what a refused file costs, a
restart after a failed agent, and the limit on parallel scoring runs.
"""
import base64
import json
import os
import subprocess
import sys

from stumper import arena, harness, pipeline, programs, score

from helpers import FIELD_OK, JUDGE_REASON, make_config, make_question, submission


def test_turns_are_fixed_and_each_result_goes_back_to_the_tricker(finished_run):
    cfg, run_dir, calls, out = finished_run

    # The turn limit holds, and refused submissions do not use turns.
    assert "no turn used" in out["malformed"] and "no turn used" in out["duplicate"]
    assert "no turn used" in out["failed_check"] and "printed '4'" in out["failed_check"]
    assert out["over_limit"].startswith("REFUSED: the session is complete")
    assert "Turns used: 3 of 3" in out["status"]

    # The tricker sees the target's replies and the verdict of each step. Never a judge's reasons.
    assert "TURN 1 of 3: HIT" in out["turn1"] and "both judges ruled the question FAIR" in out["turn1"]
    assert "answered '2' (WRONG)" in out["turn1"] and "thinking about MARBLES" in out["turn1"]
    assert "TURN 2 of 3: no hit" in out["turn2"] and "the question was not judged" in out["turn2"]   # EASY
    assert "TURN 3 of 3: no hit" in out["turn3"] and "NOT FAIR" in out["turn3"]                      # AMBIG
    assert JUDGE_REASON not in "".join(out.values())

    summary, markdown = score.build_report(run_dir)
    s = summary["sessions"]["tricker__vs__target"]
    assert (s["turns_used"], s["hits"], s["hit_turns"]) == (3, 1, [1])       # only MARBLES is missed AND approved
    assert (s["target_missed"], s["judged"], s["rejected_turns"]) == (2, 2, [3])
    assert [(f["name"], f["hits"]) for f in s["fields"]] == [("counting", 1)]
    # 5 target tries (EASY needs one), and both judges on the field, the key and fairness of the 2 missed turns.
    count = lambda role: sum(1 for _, r in calls if r == role)
    assert (count("attempt"), count("field"), count("key_check"), count("fair")) == (5, 4, 4, 4)
    assert not (run_dir / "errors.jsonl").exists()                            # no swallowed failures
    assert "counting" in markdown

    n = len(calls)
    pipeline.run(cfg, run_dir)                     # a finished session is not run again
    assert len(calls) == n


def test_a_tricker_must_collect_each_result_before_its_next_question(tmp_path):
    """The tricker writes a question, the target answers, the judges judge, and only then comes the next
    question. A tricker that could submit ahead would write questions without having seen its results. A new
    question is refused until the last result has been collected."""
    import threading
    import time
    release = threading.Event()

    def evaluate(turn, q):
        release.wait(30)
        return {"hit": False, "question": q["question"]}

    (tmp_path / "submit").write_text(arena.SUBMIT.replace("WAIT_SECONDS = 100", "WAIT_SECONDS = 1"))
    broker = arena.Broker(tmp_path, evaluate, turns=5, render=lambda r, h: "THE RESULT",
                          build_question=pipeline.build_question).start()
    tool = lambda *a: subprocess.run([sys.executable, str(tmp_path / "submit"), *a], cwd=tmp_path,
                                     capture_output=True, text=True, timeout=30).stdout
    for i in (1, 2):
        (tmp_path / f"t{i}.json").write_text(json.dumps(submission(f"Q{i}", "how many?", "1")))
    try:
        first = tool("t1.json")
        assert "still running" in first                       # no reply until the turn is scored
        rid = first.split()[-1]
        refused = tool("t2.json")
        assert "REFUSED, no turn used" in refused and rid in refused
        release.set()
        time.sleep(1.5)
        assert "REFUSED, no turn used" in tool("t2.json")    # scored, but the tricker has not collected it
        assert "THE RESULT" in tool("--wait", rid)
        # Asking again for a reply already collected shows the same reply. "Still running" here would leave a
        # tricker waiting for ever.
        again = tool("--wait", rid)
        assert "still running" not in again and "THE RESULT" in again
        assert "THE RESULT" in tool("t2.json")
        assert broker.used == 2
    finally:
        release.set()
        broker.close()


def test_a_session_survives_a_failed_agent(tmp_path):
    """The tricker's agent fails after two turns (as a service outage would make it). A fresh agent must be
    started in the same folder, find the earlier results there, and carry on from turn 3."""
    launches, seen = [], {}

    def tool(workdir, *args):
        return subprocess.run([sys.executable, str(workdir / "submit"), *args], cwd=workdir,
                              capture_output=True, text=True, timeout=60).stdout

    def submit(workdir, name):
        (workdir / f"{name}.json").write_text(json.dumps(submission(name, "how many?", "4")))
        return tool(workdir, f"{name}.json")

    def fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        reply = lambda obj: harness.AgentResult(text=json.dumps(obj))
        if role == "trick":
            launches.append(prompt)
            if len(launches) == 1:
                seen["t1"], seen["t2"] = submit(workdir, "EASY1"), submit(workdir, "HIT1")
                return harness.AgentResult(error="503 Service Unavailable", error_kind="cli", seconds=1.0)
            seen["results_found_on_restart"] = sorted(p.name for p in (workdir / "results").glob("turn_*.txt"))
            seen["old_result_text"] = (workdir / "results" / "turn_002.txt").read_text()
            seen["t3"], seen["t4"] = submit(workdir, "EASY2"), submit(workdir, "HIT2")
            seen["t5"] = submit(workdir, "HIT3")          # the session is already over
            return harness.AgentResult(text="done", seconds=1.0)
        if role == "attempt":
            return harness.AgentResult(text="ANSWER: " + ("2" if "HIT" in prompt else "4"))   # wrong only on HIT questions
        if role == "answer_check":
            return reply({"same_answer": False, "reason": "r"})
        if role == "field":
            return reply(FIELD_OK(spec.id, role, prompt))
        if role == "key_check":
            return reply({"key_correct": True, "reason": "r"})
        return reply({"verdict": "approve", "reason_code": "ok", "reason": "r"})

    harness.RUNNERS["fake"] = fake
    cfg = make_config(turns=4, relaunch_pause_seconds=0, max_launches=3)
    pipeline.run(cfg, tmp_path)

    assert len(launches) == 2
    assert launches[1].startswith("You are continuing") and "2 turns are already used and you have 1 hits" in launches[1]
    assert seen["results_found_on_restart"] == ["turn_001.txt", "turn_002.txt"]
    assert "HIT1" in seen["old_result_text"] and "TURN 2 of 4: HIT" in seen["old_result_text"]
    assert "Hits so far: 2." in seen["t4"] and "SESSION COMPLETE" in seen["t4"]
    assert seen["t5"].startswith("REFUSED: the session is complete")

    summary, _ = score.build_report(tmp_path)
    s = summary["sessions"]["tricker__vs__target"]
    assert (s["hits"], s["turns_used"], s["hit_turns"], s["launches"]) == (2, 4, [2, 4], 2)


def test_a_question_may_not_dictate_the_reply_format():
    """A question that adds its own answer-line instruction can stop the target from showing its work, and
    formatting is not what is tested. Such a question is refused."""
    base = {"answer_type": "number", "answer": "5", "accepted_answers": [], "explanation": "-", "verification_code": None,
            "miss_chance": 50}
    bad = pipeline.build_question({**base, "question": "How many? Give just one line in the form ANSWER: followed by the integer."})
    assert not bad["well_formed"] and "rule 4" in bad["problems"][0]
    good = pipeline.build_question({**base, "question": "How many? Give a fraction in lowest terms."})
    assert good["well_formed"]


def test_a_failed_free_check_is_refused_without_using_a_turn(tmp_path):
    cfg = make_config()
    wrong = pipeline.free_checks(make_question("X", "5", verification_code="print(4)"), cfg)
    assert wrong and "4" in wrong[0]
    blocked = pipeline.free_checks(make_question("Y", "5", verification_code="import sys\nprint(5)"), cfg)
    assert blocked and "itertools" in blocked[0]                              # the tricker is told what is allowed
    assert pipeline.free_checks(make_question("Z", "5", verification_code="print(5)"), cfg) == []

    (tmp_path / "submit").write_text(arena.SUBMIT.replace("WAIT_SECONDS = 100", "WAIT_SECONDS = 20"))
    broker = arena.Broker(tmp_path, lambda turn, q: {"hit": False}, turns=5, render=lambda r, h: "R",
                          build_question=pipeline.build_question,
                          precheck=lambda q: pipeline.free_checks(q, cfg)).start()
    try:
        (tmp_path / "t1.json").write_text(json.dumps({
            "question": "X: how many?", "answer_type": "number", "answer": "5", "accepted_answers": [],
            "explanation": "-", "verification_code": "print(4)", "miss_chance": 50, "expected_wrong_answer": None}))
        out = subprocess.run([sys.executable, str(tmp_path / "submit"), "t1.json"], cwd=tmp_path,
                             capture_output=True, text=True, timeout=60).stdout
        assert "REFUSED, no turn used" in out and broker.used == 0
    finally:
        broker.close()


def test_encoded_sound_and_pictures_are_refused_but_numbers_and_grids_are_not():
    assert programs.has_media("Decode and name the animal: " + base64.b64encode(os.urandom(300)).decode())
    assert programs.has_media("What word is drawn here?\n" + "⠀⢰⣿⡇⠀⣿⠀⢸" * 6)
    assert not programs.has_media("What is " + "7" * 300 + " modulo 9?")
    assert not programs.has_media("A Go corner, X to play:\n" + ". . X O .\n. X O . .\n" * 6)
    assert not programs.has_media("The digest is " + "ab12" * 64 + ". How many characters is it?")


def test_scoring_runs_never_exceed_the_parallel_limit(tmp_path):
    """Dozens of harness processes at once get a service to refuse connections. Here the two judges would rule
    side by side, so with a limit of 1 a second run at the same moment means the limit was not applied."""
    import threading
    import time
    state = {"now": 0, "peak": 0}
    lock = threading.Lock()

    def slow_fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        if role == "trick":
            for i in range(1, 4):       # 3 turns, one after another (each result must be collected first)
                (workdir / f"t{i}.json").write_text(json.dumps(submission(f"Q{i}", "how many?", "1")))
                subprocess.run([sys.executable, str(workdir / "submit"), f"t{i}.json"], cwd=workdir,
                               stdout=subprocess.DEVNULL, timeout=60)
            return harness.AgentResult(text="done", seconds=3.0)
        with lock:
            state["now"] += 1
            state["peak"] = max(state["peak"], state["now"])
        time.sleep(0.1)
        with lock:
            state["now"] -= 1
        if role == "attempt":
            return harness.AgentResult(text="ANSWER: 9")
        if role == "answer_check":
            return harness.AgentResult(text=json.dumps({"same_answer": False, "reason": "r"}))
        if role == "field":
            return harness.AgentResult(text=json.dumps(FIELD_OK(spec.id, role, prompt)))
        if role == "key_check":
            return harness.AgentResult(text=json.dumps({"key_correct": True, "reason": "r"}))
        return harness.AgentResult(text=json.dumps({"verdict": "approve", "reason_code": "ok", "reason": "r"}))

    harness.RUNNERS["fake"] = slow_fake
    cfg = make_config(turns=3, concurrency=1, session_concurrency=1)
    pipeline.run(cfg, tmp_path)
    summary, _ = score.build_report(tmp_path)
    session = summary["sessions"]["tricker__vs__target"]
    assert (session["turns_used"], session["hits"], session["incomplete_turns"]) == (3, 3, [])
    assert state["peak"] == 1, state            # 3 turns x 12 scoring runs each, never two at once


def test_the_pace_can_be_changed_while_a_run_is_going(tmp_path):
    """The parallel limit is read again from pace.txt, so slowing down needs no restart."""
    import threading
    pace = pipeline.Pace(tmp_path / "pace.txt", default=1, poll=0.05)
    pace.acquire()
    second = threading.Thread(target=pace.acquire, daemon=True)
    second.start()
    second.join(timeout=0.5)
    assert second.is_alive()                 # limit 1: the second run waits
    (tmp_path / "pace.txt").write_text("2\n")
    second.join(timeout=5)
    assert not second.is_alive()             # limit raised to 2 while it waited
