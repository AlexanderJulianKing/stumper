"""The report: spend, the tricker's own predictions, and weak spots."""
import json

import pytest

from stumper import harness, pipeline, prompts, score, spots

from helpers import submission


def test_spend_prices_each_kind_of_token_once():
    """A wrong split double-counts cached input, which is most of an agent session's tokens."""
    codex = harness.AgentResult()
    harness._parse_codex([json.dumps({"type": "turn.completed", "usage": {
        "input_tokens": 1000, "cached_input_tokens": 800, "cache_write_input_tokens": 0, "output_tokens": 100}})], codex)
    assert (codex.input_tokens, codex.cached_input_tokens, codex.output_tokens) == (200, 800, 100)
    astra = {"input": 8.00, "cached_input": 0.40, "output": 40.00}
    assert score.spend_usd(harness.usage_of(codex), astra) == pytest.approx((200 * 8 + 800 * 0.40 + 100 * 40) / 1e6)

    claude = harness.AgentResult()
    harness._parse_claude([json.dumps({"type": "result", "result": "ok", "total_cost_usd": 0.5, "usage": {
        "input_tokens": 100, "cache_read_input_tokens": 900, "cache_creation_input_tokens": 50,
        "cache_creation": {"ephemeral_1h_input_tokens": 50, "ephemeral_5m_input_tokens": 0}, "output_tokens": 10}})], claude)
    fable = {"input": 8.00, "cached_input": 0.20, "cache_write": 10.00, "cache_write_1h": 16.00, "output": 40.00}
    assert score.spend_usd(harness.usage_of(claude), fable) == pytest.approx(
        (100 * 8 + 900 * 0.20 + 50 * 16 + 10 * 40) / 1e6)
    assert claude.reported_cost_usd == 0.5
    assert score.spend_usd(harness.usage_of(claude), None) is None          # no price: no made-up number
    assert score.spend_usd(harness.usage_of(claude), astra) is None         # a token kind without a price


def test_the_tricker_states_a_prediction_each_turn_and_the_report_scores_it():
    """Counting hits rewards volume once a weak spot is found, and says little about whether the tricker
    understands why the target fails. Each submission carries the tricker's chance that the target answers wrongly and
    the wrong answer it expects. The report scores whether those predictions tell hits from misses better
    than always guessing the average."""
    base = submission("Q", "how many?", "4")
    del base["miss_chance"]
    refused = pipeline.build_question(base)
    assert not refused["well_formed"] and "miss_chance" in " ".join(refused["problems"])
    assert not pipeline.build_question({**base, "miss_chance": 140})["well_formed"]
    ok = pipeline.build_question({**base, "miss_chance": 70, "expected_wrong_answer": 5})
    assert ok["well_formed"] and ok["miss_chance"] == 70 and ok["expected_wrong_answer"] == "5"
    assert "miss_chance" in prompts.TRICKER and "expected_wrong_answer" in prompts.TRICKER

    def turn(chance, wrong, expected=None, said="7", key_status=None):
        return {"miss_chance": chance, "expected_wrong_answer": expected, "answer_type": "number", "misses": int(wrong),
                "key_status": key_status, "attempts": [{"answer": said, "outcome": "miss" if wrong else "correct"}]}
    turns = [turn(90, True, expected="7"), turn(10, False), turn(80, True, expected="8"), turn(20, False),
             turn(99, True, key_status="disputed"),               # the judges could not agree on the answer: left out
             {**turn(50, False), "miss_chance": None}]            # a turn with no prediction: left out
    s = score.prediction_score(turns)
    assert (s["turns"], s["left_out"]) == (4, 2)
    assert (s["mean_when_wrong"], s["mean_when_right"]) == (85, 15)
    assert s["error"] == pytest.approx(0.025)                     # mean of 0.1², 0.1², 0.2², 0.2²
    assert s["error_of_average_guess"] == pytest.approx(0.25)     # always saying 50% when half are missed
    assert s["expected_wrong_matched"] == (1, 2)                  # it named the target's wrong answer once in two
    assert score.prediction_score([turn(None, True)]) is None


def test_questions_are_grouped_into_weak_spots_and_the_report_shows_the_miss_rate_inside_each(finished_run):
    """Many hits can be one trick used many times. A judge from another lab groups a session's questions by the
    underlying skill; the report then shows, for each group, how often the target was wrong early and late. A
    turn the grouping leaves out is shown as not grouped, never dropped."""
    cfg, run_dir, calls, _ = finished_run
    asked = []

    def fake(spec, prompt, workdir, timeout, role, log_path=None, web=False):
        asked.append((spec.id, role))
        assert "MARBLES" in prompt and "EASY" in prompt
        return harness.AgentResult(text=json.dumps({"families": [{"name": "counting things", "turns": [1, 2]}]}))
    harness.RUNNERS["fake"] = fake
    spots.label_run(cfg, run_dir)
    assert set(asked) == {("j2", "spots")}        # the tricker is from labA: the first judge from another lab sorts
    summary, markdown = score.build_report(run_dir)
    found = summary["sessions"]["tricker__vs__target"]["weak_spots"]
    counting = next(f for f in found if f["name"] == "counting things")
    assert (counting["turns"], counting["target_wrong"], counting["hits"]) == ([1, 2], 1, 1)
    assert (counting["first_half"], counting["second_half"]) == ((1, 1), (0, 1))   # wrong on MARBLES, right on EASY
    assert [f["turns"] for f in found if f["name"] == "not grouped"] == [[3]]
    assert "counting things" in markdown and "not grouped" in markdown
