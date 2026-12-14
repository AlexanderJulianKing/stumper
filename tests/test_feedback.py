"""What the tricker is told: in its brief, and after each turn."""
import dataclasses
from pathlib import Path

from stumper import harness, pipeline, prompts
from stumper.config import load_config

from helpers import META, fake_agents, make_config, make_question
from test_fields import cfg_fields

ROOT = Path(__file__).resolve().parent.parent


REASONS = ("KEY-REASON", "src.example", "FIELD-REASON", "MISTAKE-TEXT", "FAIR-REASON", "RIVAL-READING", "repeat")


def judges(key_ok=True, verdict="approve"):
    key = lambda j, role, p: {"key_correct": key_ok, "second_reading_noticed": None,
                              "reason": "KEY-REASON, see https://src.example/482"}
    fair = lambda j, role, p: {"verdict": verdict, "reason_code": "ok" if verdict == "approve" else "repeat",
                               "second_reading": "RIVAL-READING", "reason": "FAIR-REASON"}
    field = lambda j, role, p: {"listed_field": None, "new_field": "MAGIC", "mistake": "MISTAKE-TEXT",
                                "reason": "FIELD-REASON"}
    return dict(key=key, fair=fair, field=field)


def test_with_verdict_only_the_tricker_sees_each_verdict_and_the_target_but_no_judge_reasons(tmp_path):
    cfg = dataclasses.replace(cfg_fields(cap=5), jury_feedback="verdict")
    turn = lambda n, name, **j: (fake_agents({name: ["9", "8"]}, **judges(**j)),
                                 pipeline.Runner(cfg, tmp_path).evaluate_turn(tmp_path, META, n, make_question(name)))[1]

    hit = turn(1, "MAGIC1")
    assert hit["hit"]
    shown = prompts.feedback_text(hit, cfg, 1)
    assert not [r for r in REASONS if r in shown]
    for kept in ("TURN 1 of 10: HIT", "answered '9' (WRONG)", "answered '8' (WRONG)", "TARGET-REASONING",
                 "Field: MAGIC", "both checkers found your intended answer correct",
                 "both judges ruled the question FAIR", "MAGIC: 1 of 5"):
        assert kept in shown

    for record, verdict in ((turn(2, "MAGIC2", key_ok=False), "could not confirm your intended answer"),
                            (turn(3, "MAGIC3", verdict="reject"), "NOT FAIR")):
        shown = prompts.feedback_text(record, cfg, 1)
        assert not record["hit"] and verdict in shown and not [r for r in REASONS if r in shown]

    brief = prompts.tricker_brief(cfg)
    assert "reason" not in brief.split("You get the result back")[1].split("\n\n")[0]

    # With jury_feedback = "reasons" the tricker is shown them.
    assert "KEY-REASON" in prompts.feedback_text(hit, dataclasses.replace(cfg, jury_feedback="reasons"), 1)


def test_the_tricker_is_told_when_the_target_gave_no_answer(tmp_path):
    """A target can run out of time on every try. A run that ends without an answer is never a miss, and the
    tricker is told what happened instead of a bare "no hit"."""
    def fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        return harness.AgentResult(error="no result after 600s", error_kind="timeout")
    harness.RUNNERS["fake"] = fake
    cfg = make_config(attempts_per_turn=1)
    record = pipeline.Runner(cfg, tmp_path).evaluate_turn(tmp_path, META, 1, make_question(
        "DIGEST", "zn66rowf", answer_type="word"))
    assert record["no_answer"] == 1 and record["misses"] == 0 and not record["hit"]
    shown = prompts.feedback_text(record, cfg, 0)
    assert "no readable answer" in shown and f"{cfg.run_timeout_minutes} minutes" in shown


def test_the_tricker_is_not_told_which_model_it_is_tricking():
    """The brief says what the target can do (run code, no web) but not its name, its lab or its harness."""
    cfg = load_config(ROOT / "config" / "astra_vs_opus.toml")
    target = cfg.agents[cfg.matches[0]["target"]]
    brief = prompts.tricker_brief(cfg).lower()
    for name in (target.id, target.model, target.lab, "claude", "opus", "claude code", "claude_code"):
        assert name.lower() not in brief, name
    assert "it can run code. it cannot use the web." in brief
