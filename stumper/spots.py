"""Weak spots: which of a session's questions test the same underlying skill.

Counting hits rewards volume: once a tricker finds a weak spot, more questions on it bring more hits.
A judge sorts a session's questions into families after the fact. The report then counts weak spots,
and shows how often the target was wrong inside each family early and late: a rising rate means the
tricker sharpened its idea of why the target fails. The sorting changes no turn's score.

  python -m stumper spots --config config/opus_vs_opus.toml --run runs/opus_opus_v7
"""
import json
from pathlib import Path

from . import prompts
from .util import extract_json_with, read_jsonl

UNGROUPED = "not grouped"


def sorter(cfg, tricker):
    """The first juror from a lab other than the tricker's, so a model does not sort its own lab's
    questions when another judge is there; otherwise the first juror."""
    other = [j for j in cfg.jurors if cfg.agents[j].lab != cfg.agents[tricker].lab]
    return (other or cfg.jurors)[0]


def clean(families, turn_numbers):
    """Each turn in exactly one family. A turn the judge named twice keeps its first family; a turn it
    left out, or a family it gave no usable name, goes to "not grouped" so that no turn is dropped."""
    seen, out = set(), []
    for f in families if isinstance(families, list) else []:
        if not isinstance(f, dict):
            continue
        turns = [t for t in f.get("turns") or [] if isinstance(t, int) and t in turn_numbers and t not in seen]
        name = str(f.get("name") or "").strip()
        if turns and name and name != UNGROUPED:
            seen.update(turns)
            out.append({"name": name, "turns": sorted(turns)})
    rest = sorted(set(turn_numbers) - seen)
    if rest:
        out.append({"name": UNGROUPED, "turns": rest})
    return sorted(out, key=lambda f: (f["name"] == UNGROUPED, f["turns"][0]))


def label_run(cfg, run_dir):
    """Sort every session's questions into families and store them as spots.json beside its turns."""
    from .pipeline import Runner
    run_dir = Path(run_dir)
    runner = Runner(cfg, run_dir)
    written = []
    for sdir in sorted((run_dir / "sessions").glob("*")):
        turns = sorted(read_jsonl(sdir / "turns.jsonl"), key=lambda t: t["turn"])
        if not turns:
            continue
        juror = sorter(cfg, turns[0]["tricker"])
        numbers, families = [t["turn"] for t in turns], []
        for _ in range(2):  # once more if the reply was unusable or left turns out
            result = runner.agent(cfg.agents[juror], prompts.spots_prompt(turns), "spots", sdir.name)
            reply = (extract_json_with(result.text, "families") or {}) if result else {}
            families = clean(reply.get("families"), numbers)
            if families and families[-1]["name"] != UNGROUPED:
                break
        path = sdir / "spots.json"
        path.write_text(json.dumps({"sorted_by": juror, "families": families}, indent=2, ensure_ascii=False),
                        encoding="utf-8")
        written.append(path)
    return written


def load(sdir):
    path = Path(sdir) / "spots.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
