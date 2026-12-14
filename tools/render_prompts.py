"""Write docs/prompts.md: every prompt a model is sent, built by the real code from real turns in runs/.

    python tools/render_prompts.py            # rewrite docs/prompts.md
    python tools/render_prompts.py --check    # exit 1 if docs/prompts.md is out of date (tests run this)

Nothing here retypes a prompt. Each one is built by the same function in stumper/prompts.py that the
pipeline calls, from a turn stored in runs/. Two things are shortened for reading, and each place says so:
the rules text inside a judge's prompt, and long lists of earlier questions.
"""
import contextlib
import dataclasses
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stumper import programs, prompts as P      # noqa: E402
from stumper.config import load_config          # noqa: E402
from stumper.pipeline import how_ended          # noqa: E402
from stumper.score import field_hits            # noqa: E402

OUT = ROOT / "docs" / "prompts.md"
RULES_PLACEHOLDER = "[The full text of rules/question_rules.md is here. It is left out of this page.]"
EARLIER_SHOWN = 2


def turns_of(run):
    path = next((ROOT / "runs" / run / "sessions").glob("*/turns.jsonl"))
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


@contextlib.contextmanager
def recorded_programs(run):
    """The task lists the programs installed on the machine, with their versions. Use the list the run recorded
    in its stored TASK.md, so this page comes out the same on every machine."""
    task = next((ROOT / "runs" / run / "sessions").glob("*/workspace/TASK.md")).read_text(encoding="utf-8")
    table = task.split("## Programs the harness can run\n\n", 1)[1].split("\n\n", 1)[0]
    real, programs.runtime_table = programs.runtime_table, lambda: table
    try:
        yield
    finally:
        programs.runtime_table = real


def block(text):
    """A prompt as a code block. The fence is longer than any run of backticks inside the prompt."""
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}text\n{text.strip()}\n{fence}\n"


def misses_of(turn):
    return [a for a in turn["attempts"] if a["outcome"] == "miss"]


def build():
    cfg = load_config(ROOT / "config" / "astra_vs_opus.toml")
    minutes = cfg.key_check_timeout_minutes

    main = turns_of("astra63_opus7")
    hit = next(t for t in main if t["hit"])                    # the first hit of the run
    history = main[:hit["turn"] - 1]
    misses = misses_of(hit)
    earlier = [(t["question"], how_ended(t)) for t in history]
    hits_so_far = sum(1 for t in main[:hit["turn"]] if t["hit"])
    no_hit = main[0]

    with_field = next(t for t in main if t["turn"] > hit["turn"] and len(misses_of(t)) == cfg.attempts_per_turn)
    tally = field_hits(main[:with_field["turn"] - 1])
    listed = [(name, n, n >= cfg.field_cap) for name, n in tally.items()]

    opus6 = turns_of("astra63_opus6")
    key_split = next(t for t in opus6 if t.get("key_recheck"))
    fair_split = next(t for t in opus6 if t.get("jury_recheck"))

    def second_key(turn):
        """The first second-look prompt of a split answer-key check, from the stored findings."""
        yes = next(r for r in turn["key_check"] if r["key_correct"])
        no = next(r for r in turn["key_check"] if not r["key_correct"])
        return P.key_second_prompt(turn, misses_of(turn), yes, no, minutes, after=False)

    def second_fair(turn, all_turns):
        """Both second-look prompts of a split fairness ruling, from the stored rulings."""
        before = [(t["question"], how_ended(t)) for t in all_turns[:turn["turn"] - 1]][:EARLIER_SHOWN]
        yes = next(r for r in turn["jury"] if r["verdict"] == "approve")
        no = next(r for r in turn["jury"] if r["verdict"] == "reject")
        again = turn["jury_recheck"][0]
        first = P.fair_prompt(RULES_PLACEHOLDER, turn, misses_of(turn), before, [], own=yes, other=no, after=False)
        reply = P.fair_prompt(RULES_PLACEHOLDER, turn, misses_of(turn), before, [], own=no, other=again, after=True)
        return first, reply

    fair_first, fair_reply = second_fair(fair_split, opus6)
    with recorded_programs("astra63_opus7"):
        brief = P.tricker_brief(cfg)
    restart = P.continue_brief("[the task above, repeated in full]", 41, 2, 0)
    target_text = P.target_prompt(hit["question"])
    answer_check = P.answer_check_prompt(hit["question"], hit["answer"], hit["accepted_answers"], misses[0]["answer"])
    field_first = P.field_prompt(RULES_PLACEHOLDER, hit, misses, [])
    fields_part = _fields_part(with_field, listed)
    key_check = P.key_check_prompt(hit, misses, minutes)
    fair = P.fair_prompt(RULES_PLACEHOLDER, hit, misses, earlier[:EARLIER_SHOWN], [])
    key_second = second_key(key_split)
    told_verdict = P.feedback_text(hit, cfg, hits_so_far)
    with_reasons = P.feedback_text(hit, dataclasses.replace(cfg, jury_feedback="reasons"), hits_so_far)
    told_reasons = with_reasons.split("\n\n----- target attempt")[0] + "\n\n[the target's replies, as above]"
    told_no_hit = P.feedback_text(no_hit, cfg, 0)
    spots = P.spots_prompt(main[:3])

    return f"""# The prompts

This page shows every prompt a model is sent, in the order a turn uses them.

It is generated by `tools/render_prompts.py`. Do not edit it by hand: change `stumper/prompts.py` and run the
script again. A test fails when this page and the code disagree.

**Where the examples come from.** Each prompt below is built by the real code from a real turn stored in
`runs/`. Most use turn {hit['turn']} of `runs/astra63_opus7`, the first hit of that run, with the settings in
`config/astra_vs_opus.toml`. The second-look prompts use turns {key_split['turn']} and {fair_split['turn']} of
`runs/astra63_opus6`, because those are turns where the two judges disagreed.

**Two things are shortened here, and nowhere else.**

- A judge's prompt contains the whole of `rules/question_rules.md`. This page puts a one-line marker there
  instead.
- A fairness judge is shown every earlier question of the session. This page shows the first {EARLIER_SHOWN}.

## Contents

1. [The tricker's task](#1-the-trickers-task)
2. [The target's question](#2-the-targets-question)
3. [Answer check](#3-answer-check)
4. [Field](#4-field)
5. [Answer key](#5-answer-key)
6. [Fairness](#6-fairness)
7. [Second looks](#7-second-looks)
8. [What the tricker is told after a turn](#8-what-the-tricker-is-told-after-a-turn)
9. [After the session: sorting questions into weak spots](#9-after-the-session-sorting-questions-into-weak-spots)

## 1. The tricker's task

Sent once, as the tricker's first message. It is also saved in the tricker's work folder as `TASK.md`, next
to `RULES.md` (the rules, word for word) and the `submit` command. Built by `tricker_brief`.

The list under "Programs the harness can run" depends on the machine. This page shows the list that
`runs/astra63_opus7` recorded.

{block(brief)}
If the tricker's agent stops before the turns are used, it is started again with this text placed before
the task. Built by `continue_brief`; the numbers are examples.

{block(restart)}
## 2. The target's question

The target is sent the question and one instruction about the answer line. Nothing tells it that the
question is a trick or that it is being tested. After a wrong answer, a fresh copy of the target is sent the
same text once more. Built by `target_prompt`.

{block(target_text)}
## 3. Answer check

The target's answer is first compared with the answer key by code. Only an exact match, after tidying
spaces, case and number form, counts as right at that step. Every answer that fails the comparison goes to
both judges with this prompt. The answer counts as right if either judge says it is the same answer written
differently. A wrong answer stands only if neither does. Built by `answer_check_prompt`.

{block(answer_check)}
## 4. Field

Sent to both judges when the target was wrong on every try. They name the question's field before the
answer key and fairness are checked. Built by `field_prompt`.

This is the prompt for turn {hit['turn']}, when no field had a hit yet:

{block(field_first)}
Once a field has hits, the judges are shown the list. This is the part that changes, from turn
{with_field['turn']} of the same run:

{block(fields_part)}
## 5. Answer key

Sent to both judges, who act here as checkers of the intended answer. Each gets {minutes} minutes. A checker
is shown the answer and checks it; it does not solve the question unseen. Built by `key_check_prompt`.

A question whose answer is what a program prints can declare that program (see "Programs the harness can
run" in the task). The harness then runs the program itself, and that run settles the answer key in place of
this step.

{block(key_check)}
## 6. Fairness

Sent to both judges when the answer key held. Built by `fair_prompt`. Turn {hit['turn']} had
{len(earlier)} earlier questions; the first {EARLIER_SHOWN} are shown.

{block(fair)}
If a judge rejects a question for a second answer but names no second answer, it is asked once more, with
this line added (`FAIR_NUDGE`):

{block(P.FAIR_NUDGE)}
For a question that declared a program, the fairness judges are also shown the program, the command the
harness ran and what it printed (`HARNESS_RUN`), so they can check that the program is the one in the
question. No question in the three runs declared a program, so there is no example here.

## 7. Second looks

When the two judges disagree, they do not vote again at once. The judge who accepted goes first and reads
the other's finding. If it now agrees with the objection, that settles the step. If not, the other judge
reads that reply and rules again. If they still disagree, the turn is marked disputed and is not a hit.

### Answer key, second look

Turn {key_split['turn']} of `runs/astra63_opus6`. Sent to the checker who had accepted the key. Built by
`key_second_prompt`.

{block(key_second)}
### Fairness, second look

Turn {fair_split['turn']} of `runs/astra63_opus6`. First, to the judge who had approved. Built by
`fair_prompt`.

{block(fair_first)}
Then, to the judge who had rejected, after the first judge stood by its ruling. Only the opening and the
other judge's ruling differ:

{block(fair_reply)}
## 8. What the tricker is told after a turn

Printed by the `submit` command. Built by `feedback_text`. The tricker always sees the target's full
replies.

Turn {hit['turn']} of `runs/astra63_opus7`, a hit, as that run showed it (`jury_feedback = "verdict"`): the
verdict of each step and no reasons.

{block(told_verdict)}
The same turn as it would be shown with `jury_feedback = "reasons"`, the setting `runs/astra63_opus6` used.
Each checker's and judge's reason is added. The target's replies are cut from this copy.

{block(told_reasons)}
Turn {no_hit['turn']} of the same run, where the target was right:

{block(told_no_hit)}
## 9. After the session: sorting questions into weak spots

One judge sorts the finished session's questions into families, so the report can show how many distinct
weak spots the hits rest on. This does not change the score. Built by `spots_prompt`. The real prompt lists
all {len(main)} questions; the first 3 are shown.

{block(spots)}
"""


def _fields_part(turn, listed):
    """The fields section of a field prompt, cut out of the whole prompt."""
    whole = P.field_prompt(RULES_PLACEHOLDER, turn, misses_of(turn), listed)
    none = P.field_prompt(RULES_PLACEHOLDER, turn, misses_of(turn), [])
    start = next(i for i, (a, b) in enumerate(zip(whole, none)) if a != b)
    end = next(i for i, (a, b) in enumerate(zip(reversed(whole), reversed(none))) if a != b)
    start = whole.rfind("\n", 0, start) + 1
    return whole[start:len(whole) - end]


if __name__ == "__main__":
    text = build()
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print("docs/prompts.md is out of date. Run: python tools/render_prompts.py")
            raise SystemExit(1)
        print("docs/prompts.md is up to date.")
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}: {len(text):,} characters")
