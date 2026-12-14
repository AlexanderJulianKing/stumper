"""Fields: every hit belongs to a field, and a field closes once it has `field_cap` hits. Each test guards a way
a run could count a field it did not find, or lose a hit silently.
"""
import dataclasses
import re
from pathlib import Path

import pytest

from stumper import pipeline, prompts, score
from stumper.config import load_config

from helpers import META, fake_agents, make_config, make_question, roles_of

ROOT = Path(__file__).resolve().parent.parent


def cfg_fields(cap=2):
    return dataclasses.replace(make_config(), field_cap=cap, rules_text="RULES\n\n## Fields\nFIELD-RULE")


def subject_judge(juror, role, prompt):
    """A fake judge that puts a question named MAGIC3 in the field MAGIC: by number if the prompt lists it."""
    subject = re.search(r"<question>\s*([A-Z]+)\d", prompt).group(1)
    listed = {name: int(n) for n, name in re.findall(r"^(\d+)\. (\w+) \(", prompt, re.M)}
    return {"listed_field": listed.get(subject), "new_field": None if subject in listed else subject,
            "mistake": "MISTAKE-TEXT", "reason": "same specialist"}


def test_a_field_closes_at_its_cap_and_a_later_question_in_it_is_not_a_hit(tmp_path):
    cfg = cfg_fields(cap=2)
    wrong = ["9", "8"]
    calls = fake_agents({"MAGIC1": wrong, "MAGIC2": wrong, "MAGIC3": wrong, "CHESS1": wrong, "MAGIC4": ["1"],
                         "TAX1": wrong}, field=subject_judge)
    runner = pipeline.Runner(cfg, tmp_path)
    turn = lambda n, name: runner.evaluate_turn(tmp_path, META, n, make_question(name))

    first = turn(1, "MAGIC1")
    assert first["hit"] and first["field"] == "MAGIC" and first["field_new"]
    assert [roles_of(calls).count(r) for r in ("attempt", "field", "key_check", "fair")] == [2, 2, 2, 2]
    assert roles_of(calls).index("field") < roles_of(calls).index("key_check")     # the field is named first
    assert not any("SECRET-GUESS" in prompt for _, _, prompt in calls)             # predictions stay private
    assert "FIELD-RULE" in next(p for role, _, p in calls if role == "field")      # the judge is given the rule

    second = turn(2, "MAGIC2")
    assert second["hit"] and second["field"] == "MAGIC" and not second["field_new"]
    assert "MAGIC" in prompts.feedback_text(second, cfg, 2) and "CLOSED" in prompts.feedback_text(second, cfg, 2)

    calls.clear()
    third = turn(3, "MAGIC3")                                                      # the field is full
    assert not third["hit"] and third["outcome"] == "closed_field" and third["field"] == "MAGIC"
    assert roles_of(calls) == ["attempt", "answer_check", "answer_check"] * 2 + ["field", "field"]  # no key, no fairness
    assert "1. MAGIC (2 hits, closed)" in calls[-1][2]
    shown = prompts.feedback_text(third, cfg, 2)
    assert "TURN 3 of 10: no hit" in shown and "CLOSED" in shown and "checker failed" not in shown

    other = turn(4, "CHESS1")                                                      # a new field still counts
    assert other["hit"] and other["field"] == "CHESS" and other["field_new"]

    calls.clear()
    right = turn(5, "MAGIC4")                                                      # answered right: nobody names a field
    assert right["outcome"] == "no_hit" and "field" not in roles_of(calls)

    # A judge that names no field must not let the turn through as a hit in an unknown field.
    calls = fake_agents({"TAX1": wrong}, field=lambda j, role, p: {} if j == "j2" else subject_judge(j, role, p))
    lost = turn(6, "TAX1")
    assert not lost["hit"] and lost["outcome"] == "incomplete" and not set(roles_of(calls)) & {"key_check", "fair"}

    turns = [first, second, third, other, right, lost]
    assert score.field_hits(turns) == {"MAGIC": 2, "CHESS": 1}
    assert score.fields_summary(turns, 2) == [
        {"name": "MAGIC", "hits": 2, "hit_turns": [1, 2], "closed_at": 2, "turned_away": [3]},
        {"name": "CHESS", "hits": 1, "hit_turns": [4], "closed_at": None, "turned_away": []}]
    assert "MAGIC: 2 of 2 (CLOSED)" in prompts.feedback_text(other, cfg, 3)        # every result lists the fields
    brief = prompts.tricker_brief(cfg)
    assert "closes once it has 2 hits" in brief and "exactly 10 turns" in brief


def test_a_question_goes_to_a_listed_field_if_either_judge_puts_it_there():
    """Splitting one subject into two fields would count a field the tricker did not find, so a tie goes to the
    listed field, and between two listed fields to a closed one."""
    names, closed = ["Magic rules", "chess rules"], ["Magic rules"]
    pick = lambda obj: score.field_pick(obj, names)
    assert pick({"listed_field": 2, "new_field": None}) == "chess rules"
    assert pick({"listed_field": None, "new_field": " magic  RULES. "}) == "Magic rules"   # a listed name, written out
    assert pick({"listed_field": None, "new_field": "tax law"}) == "tax law"
    assert pick({"listed_field": 7, "new_field": None}) is None and pick({"listed_field": None, "new_field": " "}) is None
    place = lambda *picks: score.place_field(list(picks), names, closed)
    assert place("card game rules", "Magic rules") == "Magic rules"
    assert place("chess rules", "Magic rules") == "Magic rules"
    assert place("tax law", "UK tax law") == "tax law"                                     # both new: the first judge's name


def test_the_two_configs_differ_only_in_the_tricker(tmp_path):
    astra, opus = (load_config(ROOT / "config" / name) for name in ("astra_vs_opus.toml", "opus_vs_opus.toml"))
    for cfg in (astra, opus):
        assert cfg.field_cap == 5 and cfg.turns == 100 and cfg.jury_feedback == "verdict"
        assert cfg.rules_version.startswith("Stumper question rules (v0.10)") and "## Fields" in cfg.rules_text
    settings = lambda cfg: {k: v for k, v in cfg.public().items() if k not in ("agents", "matches", "prices")}
    assert settings(astra) == settings(opus)
    others = lambda cfg: {i: a for i, a in cfg.public()["agents"].items() if i != cfg.matches[0]["tricker"]}
    assert others(astra) == others(opus) and astra.matches[0]["target"] == opus.matches[0]["target"]
    # Rules that do not define a field: refuse to load, because the judges could not name one.
    rules = (ROOT / "rules" / "question_rules.md").read_text(encoding="utf-8")
    (tmp_path / "no_fields.md").write_text(rules.split("## Fields")[0], encoding="utf-8")
    config = (ROOT / "config" / "astra_vs_opus.toml").read_text().replace(
        "rules/question_rules.md", str(tmp_path / "no_fields.md"))
    (tmp_path / "no_fields.toml").write_text(config)
    with pytest.raises(ValueError, match="Fields"):
        load_config(tmp_path / "no_fields.toml")
