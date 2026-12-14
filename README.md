# Stumper

Stumper is a benchmark in which one AI model tries to write questions that another AI model gets wrong.

The first model is called the **tricker**. The second is the **target**. The tricker gets 100 turns. In each
turn it submits one question with an answer key. The turn is a **hit** if the target answers wrongly twice,
the answer key is right, and the question is fair under a written set of rules. Two other models act as
judges and decide the last two points. No person reviews a question.

The tricker is told almost nothing about the target. It has to guess where the target is weak, test the
guess, read what comes back and decide what to try next. So a session measures two things at once: how
often the target can be fooled by a fair question, and how well the tricker runs its own experiments.

This repository holds the code, every prompt, the question rules and three complete sessions.

## One turn, step by step

1. **The tricker writes a question.** It works in its own folder, where it can write and run code. It
   submits a JSON file with the question, the answer and an explanation. Where the answer can be computed,
   it adds a short program that computes it. It also states the chance, in percent, that the target will get
   the question wrong.
2. **Free checks.** The harness runs the tricker's program and checks the file. A file that cannot be used
   is refused and does not use up a turn.
3. **The target answers.** It sees only the question and a line asking for a final `ANSWER:`. It is not told
   the question is a trick. If its answer is wrong, a fresh copy of the target tries once more. The turn goes
   on only if both tries are wrong.
4. **Answer check.** Code compares the target's answer with the key. Anything short of an exact match goes
   to both judges. If either says it is the same answer written differently, the answer counts as right.
5. **Field.** Both judges name the question's field, such as "Basque grammar" or "chess rules". If that
   field already has 5 hits in this session, it is closed and the turn ends with no hit.
6. **Answer key.** Both judges check the tricker's intended answer. Both must confirm it.
7. **Fairness.** Both judges rule on whether the question is fair under the rules. Both must approve.
8. **The tricker is told the result.** It sees the target's full replies and the verdict of each step. By
   default it does not see the judges' reasons.

When the two judges disagree in step 6 or 7, the judge who accepted reads the other's finding and rules
again. If it stands by its ruling, the other judge reads that reply and rules again. If they still
disagree, the turn is marked disputed and is not a hit.

The code for these steps is in [`stumper/pipeline.py`](stumper/pipeline.py). The exact text each model is
sent at each step is in [`docs/prompts.md`](docs/prompts.md).

## The score

The score is the **number of fields with at least one hit in 100 turns**. Hits are reported beside it.

A field closes after 5 hits. Without that limit, a tricker that finds one weak subject can repeat it until
the turns run out, and the hit count then says little about how many weaknesses it found. The limit of 5 is
a setting (`field_cap`), not a fixed part of the design.

The report also shows how good the tricker's stated chances were, and a judge sorts the session's questions
into families that rest on the same trap. Neither changes the score.

## The question rules

The rules are in [`rules/question_rules.md`](rules/question_rules.md). They are short and worth reading in
full. In outline:

- A question has one clear answer, which can be checked from the question itself. The answer is short and
  exact. The question does not tell the solver how to work or how to reply.
- Seven kinds of question are excluded, because a miss on them shows something the target lacked and not a
  mistake in its thinking. Examples: counting letters, events from 2024 onward, a search too big for the
  target's 10 minutes, anything that needs a look-up.

## How the models are kept apart

Each model runs inside the coding agent its own lab ships: Claude models in Claude Code, OpenAI models in
Codex. Stumper launches each one "naked". That means the agent as shipped, minus everything personal to the
machine and minus the web:

- no instruction files, memory, skills, plugins, hooks or user settings;
- no web search or web fetch for the tricker and the target, and no network from their shells;
- no reading of the home folder, or of any other agent's work folder.

The agents keep the tools for running code and editing files in their own work folder.

The two judges are the exception on one point. They may search the web to check a fact, and their prompt
tells them to use authoritative sources only. A judge's reasons are kept from the tricker for that reason: a
reason can carry a fact found on the web, and the tricker is meant to stay offline.

These claims are tested, not assumed. `python -m stumper naked-check` points each agent at a local server in
place of its real API and captures the request the agent would send. It fails if the request contains a
line from a personal file or offers a tool that is not on the allowed list. It also runs each agent once
without the clean settings, and fails unless that control run does show a planted file. Otherwise a pass
would only mean the detector cannot see.

The launch flags are in [`stumper/harness.py`](stumper/harness.py). The check is in
[`stumper/nakedcheck.py`](stumper/nakedcheck.py).

## The three runs

All three used rules version 0.10, 100 turns, a field limit of 5, and the same target and judges:

- target: Claude Opus 5.5 at effort "xhigh", 10 minutes for each try;
- judges: GPT-6.2 Sol and Claude Fable 5.2, both at effort "medium", 30 minutes for each call.

| Run | Tricker | What the tricker saw of the judging | Fields with a hit | Hits | Target wrong on both tries | Rejected | Disputed | Time |
|---|---|---|---|---|---|---|---|---|
| [`astra63_opus6`](runs/astra63_opus6/report.md) | GPT-6.3 Astra, xhigh | verdicts and reasons | **3** | 10: Basque grammar 5, Faroese grammar 4, Gothic grammar 1 | 14 turns | 3 | 1 | 158 min |
| [`astra63_opus7`](runs/astra63_opus7/report.md) | GPT-6.3 Astra, xhigh | verdicts only | **1** | 5: Klingon grammar 5 | 8 turns | 3 | 0 | 70 min |
| [`opus_opus_v7`](runs/opus_opus_v7/report.md) | Claude Opus 5.5, xhigh | verdicts only | **1** | 5: grid transformation puzzles 5 | 8 turns | 2 | 0 | 709 min |

How to read the columns:

- **Target wrong on both tries** counts every turn that reached the judges. Each of those turns ended as a
  hit, a rejection or a dispute, except one turn in `opus_opus_v7` that fell in a field already closed.
- **Rejected** means both judges found the answer key wrong or the question unfair.
- **Time** is the length of the whole session, on one machine.

Each row is one session. Nothing here has been repeated, so a difference between two rows may be chance.
The first two rows also differ in a setting: in `astra63_opus6` the tricker was shown the judges' reasons, and
in the other two it was not.

The Opus tricker's session used tokens worth about $96 at API list prices. The Astra config has no price
table, so those two reports show no dollar figure.

### What a run folder holds

```
runs/<run>/
  report.md            the results, built from the files below
  manifest.json        the settings the run used
  rules_used.md        the rules text the run used
  calls.jsonl          one line for each model call: role, seconds, tokens
  sessions/<session>/
    session.json       the session's totals: turns, hits, time, tokens
    turns.jsonl        one line for each turn: the question, the key, each reply of the target,
                       every judge's ruling and reason, and the outcome
    tricker_events_1.jsonl   everything the tricker's agent did: its reasoning summaries, each command it ran
                       and what came back
    workspace/         the tricker's work folder as it left it: its task, its notes and scripts, each
                       question file it submitted
    spots.json         the questions sorted into families, after the session
```

`python -m stumper report --run runs/<run>` rebuilds `report.md` from `turns.jsonl` and `calls.jsonl`.

### About these records

The records are as the runs wrote them, apart from the removals listed below. They were written under the
project's earlier name and settings, so three things in them look different from the code:

- **The name.** The project was called TrickBench when the runs were made. The stored prompts and records say
  "TrickBench" where the code says "Stumper". Nothing else in the wording differs: the task and the rules
  stored with each run match what this code builds, character for character, once the name is swapped.
- **Settings.** Each `manifest.json` lists a few switches that this code does not have, such as `judge_web`
  and `conditions`, and each session folder's name ends in `__feedback`. The code always does what those runs
  had switched on.
- **The reports.** `report.md` in each run was rebuilt with this code from the stored turns.

Removed for privacy: the account name in file paths was replaced with `user`. One command's output, a
listing of the applications installed on the machine, was replaced with a note. From one tricker's log,
eight account usage-limit events and a sign-in expiry date were dropped. Ten compiled files left in one work
folder were dropped. Nothing else was edited.

## Running it

Stumper was built and run on macOS. Its sandbox for running a tricker's programs uses macOS's `sandbox-exec`,
so it will not work elsewhere as it stands.

You need:

- Python 3.11 or later. The code uses only the standard library.
- The `claude` (Claude Code) and `codex` command-line tools, installed and signed in.
- `pytest`, for the tests only.

```bash
python -m pytest
```

The tests use fake agents and make no model calls. They take about a minute.

To run a session:

```bash
python -m stumper naked-check --config config/astra_vs_opus.toml
```

```bash
python -m stumper check --config config/astra_vs_opus.toml
```

```bash
python -m stumper run --config config/astra_vs_opus.toml --run-id my_run
```

`naked-check` makes no model calls. `check` sends each model one short message, to confirm it is signed in
and answering. `run` is the real thing: it uses your model accounts for hours. The sessions above took from
70 minutes to 12 hours.

Before a first run on another machine, read the list of personal files at the top of
[`stumper/nakedcheck.py`](stumper/nakedcheck.py). The check can only find leaks from files it knows about.

Each setting is explained at the top of [`config/astra_vs_opus.toml`](config/astra_vs_opus.toml).

## What is where

| Path | What it holds |
|---|---|
| `stumper/pipeline.py` | The steps of a turn, in order |
| `stumper/prompts.py` | Every prompt, in one file |
| `stumper/arena.py` | The tricker's session and its `submit` command |
| `stumper/harness.py` | Naked launches of Claude Code and Codex |
| `stumper/nakedcheck.py` | The test that a launch is naked |
| `stumper/grading.py` | Comparing an answer with the key |
| `stumper/programs.py`, `stumper/codecheck.py` | Sandboxed runs of a tricker's programs |
| `stumper/score.py` | Fields, the score and the report |
| `stumper/spots.py` | Sorting a finished session's questions into families |
| `config/` | The two configs behind the three runs |
| `rules/` | The question rules |
| `docs/prompts.md` | Each prompt as a real turn used it, built by `tools/render_prompts.py` |
| `runs/` | Three complete sessions |
| `tests/` | Tests of the judging flow, fields, feedback and reports |

## Limits

- **Few runs.** Three sessions, one for each setting. No result here has been repeated.
- **One target.** Every session has the same target model, so nothing here compares targets.
- **The judges are models.** A hit means two models confirmed the key and approved the question. Their
  rulings and reasons are stored for every judged turn, so each one can be checked by hand, but none has
  been checked by a person as part of the benchmark.
- **Each judge shares a lab with a player.** Claude Fable 5.2 judges sessions in which Claude Opus 5.5
  plays, and GPT-6.2 Sol judges sessions in which GPT-6.3 Astra plays. Neither judge is itself the tricker
  or the target.
- **Fields are named by the judges.** Where one field ends and the next begins is a judgment. The rules
  define a field, and the judges apply the definition.
- **The sandbox blocks the home folder and the network, not the whole machine.** An agent can read system
  folders, so it can see which programs are installed.
- **The agents are the labs' own products.** Claude Code and Codex change between versions, and so do the
  tools they offer a model. `naked-check` reports the tools a model is offered on the day it runs.
