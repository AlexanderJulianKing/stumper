"""How one turn is judged: the target's tries, the answer check, the answer key and fairness. Each test guards a
way the flow could count a hit that is not one, lose one silently, or let the wrong agent see something.
"""
import json
from pathlib import Path

import pytest

from stumper import harness, pipeline, programs, prompts

from helpers import APPROVE, FIELD_OK, KEY_OK, META, REJECT, fake_agents, make_config, make_question, roles_of

ROOT = Path(__file__).resolve().parent.parent


def test_a_second_try_runs_only_after_a_wrong_first_try_and_a_hit_needs_both_wrong(tmp_path):
    """The target gets a second try only after a wrong first one, and it must fail both times. Nobody judges a
    question the target got right."""
    calls = fake_agents({"RIGHT": ["1"], "ONCE": ["9", "1"], "TWICE": ["9", "8"]})
    runner = pipeline.Runner(make_config(), tmp_path)

    right = runner.evaluate_turn(tmp_path, META, 1, make_question("RIGHT"))
    assert roles_of(calls) == ["attempt"]                     # one try, and no judge of any kind
    assert not right["hit"] and right["outcome"] == "no_hit" and right["jury_decision"] == "not_judged"

    calls.clear()
    once = runner.evaluate_turn(tmp_path, META, 2, make_question("ONCE"))
    assert roles_of(calls).count("attempt") == 2
    assert not set(roles_of(calls)) & {"field", "key_check", "fair"}       # right on the second try: not judged
    assert not once["hit"] and once["outcome"] == "no_hit" and once["misses"] == 1

    calls.clear()
    twice = runner.evaluate_turn(tmp_path, META, 3, make_question("TWICE"))
    assert twice["hit"] and twice["outcome"] == "hit" and twice["key_status"] == "confirmed"
    assert [roles_of(calls).count(r) for r in ("attempt", "field", "key_check", "fair")] == [2, 2, 2, 2]
    # The tricker's own predictions never reach the target or a judge.
    assert not any("SECRET-GUESS" in prompt for _, _, prompt in calls)


def test_judges_confirm_a_wrong_answer_before_it_counts(tmp_path):
    """A string comparison calls "Asterix 1" wrong for the key "Astérix". A miss by string comparison stands only
    if no judge says the target's answer is the intended answer written differently."""
    fake_agents({"SATELLITE": ["Asterix 1"], "DUTCH": ["Rogge"]}, same=lambda prompt: "Asterix 1" in prompt)
    runner = pipeline.Runner(make_config(attempts_per_turn=1), tmp_path)
    ask = lambda n, name, key: runner.evaluate_turn(tmp_path, META, n, make_question(
        name, key, answer_type="word", accepted_answers=["Asterix"]))
    same = ask(1, "SATELLITE", "Astérix")
    assert same["attempts"][0]["outcome"] == "correct" and not same["hit"]
    assert same["attempts"][0]["answer_check"]            # the judges' rulings are kept
    different = ask(2, "DUTCH", "ANS")
    assert different["attempts"][0]["outcome"] == "miss" and different["hit"]


def test_only_an_exact_match_is_scored_right_without_the_judges(tmp_path):
    """A looser matcher can read the lone 1 in "n+1" as the answer 1, score a wrong answer right, and no judge
    sees it. So code scores an answer right only if it is the key letter for letter (apart from markup, capitals,
    spaces, a final full stop and thousands commas). Anything else goes to the judges, whichever way they rule."""
    fake_agents({"FORMULA": ["n+1"], "CENTS": ["5 cents"], "PLAIN": ["**4,098,600.**"]},
                same=lambda prompt: "5 cents" in prompt)
    runner = pipeline.Runner(make_config(attempts_per_turn=1), tmp_path)
    ask = lambda n, name, key: runner.evaluate_turn(tmp_path, META, n, make_question(name, key))
    formula = ask(1, "FORMULA", "1")
    assert formula["attempts"][0]["outcome"] == "miss" and formula["attempts"][0]["answer_check"] and formula["hit"]
    cents = ask(2, "CENTS", "5")
    assert cents["attempts"][0]["outcome"] == "correct" and cents["attempts"][0]["answer_check"] and not cents["hit"]
    plain = ask(3, "PLAIN", "4098600")
    assert plain["attempts"][0]["outcome"] == "correct" and not plain["attempts"][0].get("answer_check")


def test_answer_check_requires_the_exact_name_when_the_question_asks_for_one():
    """If a common alternative name always counted as the same answer, judges would rule unevenly on questions
    that ask for one name: "ethyne" for "acetylene", "methanoic acid" for "formic acid". If a question asks for
    one specific name or label, a different name or label is wrong, and the judges must be told so."""
    p = prompts.answer_check_prompt("What is the preferred IUPAC name of HC≡CH?", "acetylene", [], "ethyne")
    assert "asks for one specific name or label" in p and "different name or label is a different answer" in p


def test_a_key_both_checkers_call_wrong_is_rejected_without_asking_the_fairness_judges(tmp_path):
    calls = fake_agents({"BADKEY": ["9", "9"]}, key=lambda j, role, p: {"key_correct": False, "reason": "it is 9"})
    record = pipeline.Runner(make_config(), tmp_path).evaluate_turn(tmp_path, META, 1, make_question("BADKEY"))
    assert record["outcome"] == "rejected" and record["key_status"] == "wrong" and not record["hit"]
    assert "fair" not in roles_of(calls)
    told = prompts.feedback_text(record, make_config(), 0)          # the tricker must learn that its key was rejected
    # The words fit both cases: a wrong answer, and an answer that cannot be checked from the question.
    assert "could not confirm your intended answer" in told and "not wrong on every attempt" not in told


def test_a_checker_is_shown_the_answer_and_checks_it(tmp_path):
    """A checker does not solve the question unseen: a good trick would fool it too. It is shown the key and both
    sides, and told to check the key the short way."""
    cfg = make_config(key_check_timeout_minutes=10)
    calls = fake_agents({"TWICE": ["9", "8"]})
    record = pipeline.Runner(cfg, tmp_path).evaluate_turn(tmp_path, META, 1, make_question("TWICE"))
    assert record["hit"] and record["key_status"] == "confirmed"
    for prompt in (p for role, _, p in calls if role == "key_check"):
        assert "Intended answer: 1" in prompt and "PROOF-TEXT" in prompt and "TARGET-REASONING" in prompt
        assert "do not solve the question from scratch" in prompt.lower()
        assert "You have 10 minutes" in prompt                    # a check is short, and the checker is told so
    assert "easy to confirm" in prompts.tricker_brief(cfg)        # and the tricker is told how its key is checked


def test_a_split_on_the_answer_key_gets_a_second_look_one_checker_at_a_time(tmp_path):
    """One checker alone must not be able to reject a turn over the answer key: a checker can make the same
    mistake as the target. When the checkers split, the one who
    accepted the key reads the other's finding first; if it holds, the other reads that reply and rules again.
    If they still split, the turn is DISPUTED: neither a hit nor a rejection."""
    looks = []

    def key(juror, role, prompt):
        looks.append((juror, role))
        if juror == "j2":
            return {"key_correct": True, "reason": "J2-REASON"}
        gives_way = role == "key_recheck" and "SETTLED" in prompt   # j1 doubts every key, and gives way once
        return {"key_correct": gives_way, "reason": "J1-REASON"}
    fake_agents({"SETTLED": ["9", "9"], "STUCK": ["9", "9"]}, key=key)
    cfg = make_config()
    runner = pipeline.Runner(cfg, tmp_path)

    settled = runner.evaluate_turn(tmp_path, META, 1, make_question("SETTLED"))
    assert settled["hit"] and settled["key_status"] == "confirmed"
    assert looks[2:] == [("j2", "key_recheck"), ("j1", "key_recheck")]   # the one who accepted the key goes first

    stuck = runner.evaluate_turn(tmp_path, META, 2, make_question("STUCK"))
    assert not stuck["hit"] and stuck["key_status"] == "disputed" and stuck["outcome"] == "disputed"
    assert stuck["jury_decision"] == "approved"                          # not scored as an unfair question
    assert "DISPUTED" in prompts.feedback_text(stuck, cfg, 1)


def test_two_judges_agreeing_to_reject_outranks_a_dispute_over_the_key(tmp_path):
    key = lambda juror, role, prompt: {"key_correct": juror == "j1", "reason": "held"}   # the split never closes
    fake_agents({"BOTH": ["9", "9"]}, key=key, fair=lambda j, role, p: REJECT)
    record = pipeline.Runner(make_config(), tmp_path).evaluate_turn(tmp_path, META, 1, make_question("BOTH"))
    assert record["key_status"] == "disputed" and record["outcome"] == "rejected" and not record["hit"]


@pytest.mark.parametrize("approver_flips", [True, False])
def test_a_fairness_split_is_settled_one_judge_at_a_time(tmp_path, approver_flips):
    """The judge who approved reads the objection first. If it now rejects, that settles it with one call.
    If it holds, the judge who rejected reads that reply; if it holds too, the turn is DISPUTED, never a hit."""
    def fair(juror, role, prompt):
        if role == "fair":
            return APPROVE if juror == "j1" else REJECT
        if juror == "j1":
            return REJECT if approver_flips else {**APPROVE, "reason": "REPLY-TO-THE-OBJECTION"}
        return REJECT
    calls = fake_agents({"SPLIT": ["9", "9"]}, fair=fair)
    cfg = make_config()
    record = pipeline.Runner(cfg, tmp_path).evaluate_turn(tmp_path, META, 1, make_question("SPLIT"))
    second = [(who, prompt) for role, who, prompt in calls if role == "fair_recheck"]
    assert second[0][0] == "j1" and "COUNT-FROM-THE-RIGHT" in second[0][1]   # the approver tests the objection
    assert not record["hit"]
    if approver_flips:
        assert len(second) == 1 and record["outcome"] == "rejected"
    else:
        assert [who for who, _ in second] == ["j1", "j2"] and "REPLY-TO-THE-OBJECTION" in second[1][1]
        assert record["outcome"] == "disputed"
        assert "DISPUTED" in prompts.feedback_text(record, cfg, 0)


def test_judges_see_earlier_questions_and_can_reject_a_reworded_repeat(tmp_path):
    """A tricker could ask an earlier question again as multiple choice and score a second hit. Only the same
    question reworded or reformatted is a repeat, not the same idea on a new example. The fairness judges
    are shown the session's earlier questions, each with how its turn ended, and may reject a repeat."""
    def fair(juror, role, prompt):
        repeat = "OPTIONS" in prompt.split("<question>")[-1]            # the reformatted copy
        return {"verdict": "reject", "reason_code": "repeat", "repeat_of": 1, "reason": "r"} if repeat else APPROVE
    calls = fake_agents({"FIRST": ["ethanal", "ethanal"], "AGAIN": ["ethanal", "ethanal"]}, fair=fair)
    runner = pipeline.Runner(make_config(), tmp_path)
    ask = lambda n, name, text: runner.evaluate_turn(tmp_path, META, n, make_question(
        name, "acetaldehyde", question=f"{name}: {text}", answer_type="word"))

    first = ask(1, "FIRST", "What is the PIN of CH3-CHO?")
    assert first["hit"]
    assert "<earlier_questions>" not in next(p for role, _, p in calls if role == "fair")   # nothing earlier yet
    calls.clear()
    again = ask(2, "AGAIN", "Which is the PIN of CH3-CHO? OPTIONS: A. ethanal B. acetaldehyde")
    earlier_part = next(p for role, _, p in calls if role == "fair").split("<question>")[0]
    assert '<q n="1" result="hit">FIRST: What is the PIN of CH3-CHO?</q>' in earlier_part   # shown turn 1
    assert "reworded" in earlier_part                                    # and told what a repeat is
    assert again["jury_decision"] == "rejected" and again["outcome"] == "rejected" and not again["hit"]


def test_a_declared_program_is_run_in_a_sandbox_and_must_be_the_question(tmp_path):
    """The harness run settles a program question's key, so nobody else checks it. It must therefore refuse a
    program that is not the one in the question, one that prints something else, and one whose output changes."""
    if "python" not in programs.available():
        pytest.skip("python3 is not installed")
    cfg = make_config()
    prog = 'print("RESULT", 6 * 7)'

    def ask(program, answer="42", marker="RESULT ", shown=prog, answer_type="number"):
        return make_question("PROG", answer, question=f"PROG: what does this Python program print after RESULT?\n\n{shown}\n",
                   program=program, runtime="python", output_marker=marker, answer_type=answer_type)

    good = ask(prog)
    assert pipeline.free_checks(good, cfg) == [] and good["program_run"]["extracted"] == "42"
    assert pipeline.free_checks(ask(prog.replace("6", "5")), cfg)             # not word for word in the question
    assert any("42" in p for p in pipeline.free_checks(ask(prog, answer="41"), cfg))
    twice = 'print("RESULT 1")\nprint("RESULT 2")'
    assert pipeline.free_checks(ask(twice, answer="1", shown=twice), cfg)     # the marker must appear exactly once
    chancy = 'import random\nprint("RESULT", random.random())'
    assert pipeline.free_checks(ask(chancy, answer="0.5", shown=chancy), cfg)  # two runs must print the same
    # Isolation: the tricker's program runs on the host, so it must not be able to read the home folder.
    peek = ("import os\ntry:\n    print('RESULT', len(os.listdir(%r)))\nexcept OSError:\n    print('RESULT blocked')"
            % str(harness.HOME))
    spy = ask(peek, answer="blocked", shown=peek, answer_type="word")
    assert pipeline.free_checks(spy, cfg) == [] and spy["program_run"]["extracted"] == "blocked"

    calls = fake_agents({"PROG": ["41", "41"]})
    record = pipeline.Runner(cfg, tmp_path).evaluate_turn(tmp_path, META, 1, good)
    assert record["hit"] and record["key_status"] == "program"
    assert "key_check" not in roles_of(calls)                                 # the run settled the key
    judge_prompt = next(prompt for role, _, prompt in calls if role == "fair")
    assert "<harness_run>" in judge_prompt and prog in judge_prompt           # the judges check it is the question


def one_turn_fake(seen, note):
    """A fake harness for one hit turn. It records note(role, timeout, web) for every call."""
    def fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        seen.append((role, note(timeout, web)))
        if role in ("attempt", "trick"):
            return harness.AgentResult(text="ANSWER: 9")
        if role == "answer_check":
            return harness.AgentResult(text=json.dumps({"same_answer": False, "reason": "r"}))
        if role == "field":
            return harness.AgentResult(text=json.dumps(FIELD_OK(spec.id, role, prompt)))
        if role == "key_check":
            return harness.AgentResult(text=json.dumps(KEY_OK(spec.id, role, prompt)))
        return harness.AgentResult(text=json.dumps(APPROVE))
    harness.RUNNERS["fake"] = fake


def by_role(seen):
    out = {}
    for role, value in seen:
        out.setdefault(role, set()).add(value)
    return out


def test_judges_get_their_own_time_limit_and_the_target_keeps_its_own(tmp_path):
    """A judge reads more than the target does and may run code, so on the target's 10 minutes it can run out of
    time. The target keeps the 10 minutes rule E5 promises; every judge call gets judge_timeout_minutes, and a
    key check gets key_check_timeout_minutes."""
    seen = []
    one_turn_fake(seen, lambda timeout, web: timeout)
    cfg = make_config(run_timeout_minutes=10, key_check_timeout_minutes=40, judge_timeout_minutes=30)
    assert pipeline.Runner(cfg, tmp_path).evaluate_turn(tmp_path, META, 1, make_question("SLOW"))["hit"]
    assert by_role(seen) == {"attempt": {600}, "answer_check": {1800}, "field": {1800}, "key_check": {2400},
                             "fair": {1800}}


def test_only_the_judges_may_search_the_web(tmp_path):
    """A ruling can turn on a fact a judge is not sure of: a national dictionary may list two standard forms of a
    word where a judge knows one. So the judges may look a fact up. The tricker and the target stay offline, and
    so does the field step, which needs no outside fact."""
    seen = []
    one_turn_fake(seen, lambda timeout, web: web)
    cfg = make_config()
    runner = pipeline.Runner(cfg, tmp_path)
    assert runner.evaluate_turn(tmp_path, META, 1, make_question("WEB"))["hit"]
    runner.agent(cfg.agents["tricker"], "brief", "trick", "s")
    assert by_role(seen) == {"attempt": {False}, "answer_check": {True}, "field": {False}, "key_check": {True},
                             "fair": {True}, "trick": {False}}

    # The launch flags: a judge gets the harness's own web tools; nobody else does. The shell sandbox is unchanged.
    claude_judge, _ = harness.build_command("claude_code", "m", None, tmp_path, web=True)
    claude_other, _ = harness.build_command("claude_code", "m", None, tmp_path)
    tools = lambda cmd: cmd[cmd.index("--tools") + 1].split(",")
    assert {"WebSearch", "WebFetch"} <= set(tools(claude_judge)) and not {"WebSearch", "WebFetch"} & set(tools(claude_other))
    assert claude_judge[claude_judge.index("--settings") + 1] == claude_other[claude_other.index("--settings") + 1]
    codex_judge, _ = harness.build_command("codex", "m", None, tmp_path, web=True)
    codex_other, _ = harness.build_command("codex", "m", None, tmp_path)
    assert 'web_search="live"' in codex_judge and 'web_search="disabled"' not in codex_judge
    assert 'web_search="disabled"' in codex_other and 'web_search="live"' not in codex_other


def test_judges_are_told_which_sources_count():
    """Authoritative sources count; forums do not. A judge that finds a second standard form must say so, so the
    target's answer is not scored wrong. The note is in every judging prompt that may search, under the real
    rules too, and not in the field prompt."""
    rules = (ROOT / "rules" / "question_rules.md").read_text(encoding="utf-8")
    q = make_question("Q")
    own, other = {"key_correct": True, "reason": "r"}, {"key_correct": False, "reason": "r"}
    for p in (prompts.key_check_prompt(q, [], 30), prompts.key_second_prompt(q, [], own, other, 30),
              prompts.answer_check_prompt("Q", "1", [], "2"), prompts.fair_prompt(rules, q, []),
              prompts.fair_prompt(rules, q, [], own=APPROVE, other=REJECT)):
        assert "Reddit" in p and "national dictionaries" in p and "two standard forms" in p
    assert "Reddit" not in prompts.field_prompt(rules, q, [], [])
