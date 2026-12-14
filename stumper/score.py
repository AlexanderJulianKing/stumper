"""Scoring and the results tables. Reads only the run folder, so a report can be rebuilt any time.

A turn is a HIT when the target was wrong on every try, the answer key held, both judges ruled the question
fair, and the question's field was still open. A field closes once it has `field_cap` hits, so the headline
score of a session is the number of fields it found hits in.
"""
import difflib
import json
from collections import Counter, defaultdict
from pathlib import Path

from .grading import answers_match
from .util import read_jsonl


# ---- fields: a field closes at cfg.field_cap hits, so a tricker has to find new ones ----
def _field_key(name):
    return " ".join(str(name).casefold().split()).strip(" .\"'")


def field_hits(turns):
    """field name -> hits in it, in the order the fields got their first hit."""
    out = {}
    for t in turns:
        if t.get("hit") and t.get("field"):
            out[t["field"]] = out.get(t["field"], 0) + 1
    return out


def field_pick(ruling, names):
    """The field one judge's reply names: a listed field (by its number, or by its name written out) or a new
    name. None if the reply names no field."""
    n = ruling.get("listed_field")
    if isinstance(n, str) and n.strip().isdigit():
        n = int(n)
    if isinstance(n, int) and not isinstance(n, bool) and 1 <= n <= len(names):
        return names[n - 1]
    new = ruling.get("new_field")
    if not isinstance(new, str) or _field_key(new) in ("", "null", "none"):
        return None
    new = " ".join(new.split()).strip(" .\"'")[:60]
    return next((name for name in names if _field_key(name) == _field_key(new)), new)


def place_field(picks, names, closed):
    """The field a question goes to, from the judges' picks in jury order. If any judge puts it in a listed field
    it goes there, and between two listed fields to a closed one: splitting one subject in two would count a field
    the tricker did not find. It is a new field only when every judge names a new one; the first judge's name is used."""
    listed = [p for p in picks if p in names]
    return ([p for p in listed if p in closed] or listed or picks)[0]


def fields_summary(turns, cap):
    """One row per field with a hit, in the order found: its hits, the turn at which it closed, and the later turns
    turned away because it was closed."""
    rows = {}
    for t in turns:
        name = t.get("field")
        if t.get("hit") and name:
            row = rows.setdefault(name, {"name": name, "hits": 0, "hit_turns": [], "closed_at": None, "turned_away": []})
            row["hits"] += 1
            row["hit_turns"].append(t["turn"])
            if row["hits"] == cap:
                row["closed_at"] = t["turn"]
        elif t.get("outcome") == "closed_field" and name in rows:
            rows[name]["turned_away"].append(t["turn"])
    return list(rows.values())


def prediction_score(turns):
    """How well the tricker's own predictions matched what the target did.

    Each turn the tricker states its chance that the target answers wrongly. `error` is the mean squared
    gap between that chance and what happened (0 = perfect; lower is better). `error_of_average_guess` is
    the same error for a tricker that says the session's overall miss rate every turn: predictions carry
    information only if `error` is below it. A turn is left out if it has no prediction, the target gave
    no graded answer, or the judges did not confirm the intended answer (then "wrong" is not established).
    None if no turn can be scored."""
    rows = []
    for t in turns:
        graded = [a for a in t.get("attempts") or [] if a["outcome"] in ("correct", "miss")]
        graded = graded[:1]   # the stated chance is about the first try; a second try happens only after a miss
        if t.get("miss_chance") is None or not graded or t.get("key_status") in ("wrong", "disputed", "unconfirmed"):
            continue
        rows.append((t["miss_chance"] / 100, sum(a["outcome"] == "miss" for a in graded) / len(graded), t))
    if not rows:
        return None
    rate = sum(y for _, y, _ in rows) / len(rows)
    mean = lambda xs: round(100 * sum(xs) / len(xs)) if xs else None
    named = [(t, a) for _, _, t in rows if t.get("expected_wrong_answer")
             for a in t["attempts"] if a["outcome"] == "miss"]
    matched = sum(1 for t, a in named if answers_match(a["answer"], t["expected_wrong_answer"], t["answer_type"], []))
    return {"turns": len(rows), "left_out": len(turns) - len(rows),
            "mean_prediction": mean([p for p, _, _ in rows]), "miss_rate": round(100 * rate),
            "mean_when_wrong": mean([p for p, y, _ in rows if y >= 0.5]),
            "mean_when_right": mean([p for p, y, _ in rows if y < 0.5]),
            "error": sum((p - y) ** 2 for p, y, _ in rows) / len(rows),
            "error_of_average_guess": sum((rate - y) ** 2 for _, y, _ in rows) / len(rows),
            # of the wrong answers the tricker named in advance, how many the target then gave
            "expected_wrong_matched": (matched, len(named))}


def weak_spots(turns, families, threshold):
    """One row per family of questions: how many, how often the target was wrong, and the same split
    into the family's earlier and later half (a rising rate = the tricker sharpened its idea)."""
    by_turn = {t["turn"]: t for t in turns}
    out = []
    for f in families:
        own = [by_turn[n] for n in f["turns"] if n in by_turn]
        wrong = [t["misses"] >= threshold for t in own]
        cut = (len(own) + 1) // 2
        out.append({"name": f["name"], "turns": [t["turn"] for t in own], "questions": len(own),
                    "target_wrong": sum(wrong), "hits": sum(1 for t in own if t["hit"]),
                    "first_half": (sum(wrong[:cut]), cut), "second_half": (sum(wrong[cut:]), len(own) - cut)})
    return out


# token field in our records -> its name in the [prices] table of the config
PRICE_KEYS = {"input_tokens": "input", "cached_input_tokens": "cached_input", "cache_write_tokens": "cache_write",
              "cache_write_1h_tokens": "cache_write_1h", "output_tokens": "output"}


def spend_usd(usage, price):
    """What these tokens would cost at API prices, in US dollars. The token kinds do not overlap,
    so each is priced once. None if the model has no price, or lacks one for a kind it used."""
    if not price:
        return None
    total = 0.0
    for field, key in PRICE_KEYS.items():
        tokens = usage.get(field) or 0
        if tokens and key not in price:
            return None
        total += tokens * price.get(key, 0) / 1_000_000
    return total


def load_manifest(run_dir):
    return json.loads((Path(run_dir) / "manifest.json").read_text(encoding="utf-8"))


def load_sessions(run_dir):
    """session id -> {"meta": ..., "turns": [...] in turn order}. A session that is still running
    (or paused) is included with the turns scored so far, marked finished = False."""
    run_dir = Path(run_dir)
    agents = load_manifest(run_dir)["config"]["agents"]
    out = {}
    for sdir in sorted((run_dir / "sessions").glob("*")):
        turns = sorted(read_jsonl(sdir / "turns.jsonl"), key=lambda t: t["turn"])
        if (sdir / "session.json").exists():
            meta = json.loads((sdir / "session.json").read_text(encoding="utf-8"))
            meta["finished"] = True
        elif turns:
            state = json.loads((sdir / "state.json").read_text(encoding="utf-8")) if (sdir / "state.json").exists() else {}
            meta = {k: turns[0][k] for k in ("session", "match", "tricker", "target")}
            meta.update({"finished": False, "seconds": state.get("seconds", 0.0), "launches": state.get("launches", 1),
                         "launches_without_usage": state.get("launches_without_usage", 0),
                         "tricker_model": agents[meta["tricker"]]["model"], "error": "",
                         "reported_cost_usd": state.get("reported_cost_usd"),
                         **{f: state.get(f, 0) for f in PRICE_KEYS}})
        else:
            continue
        spots_path = sdir / "spots.json"
        out[meta["session"]] = {"meta": meta, "turns": turns,
                                "spots": json.loads(spots_path.read_text(encoding="utf-8")) if spots_path.exists() else None}
    return out


def _fmt(x):
    if x is None:
        return "–"
    if isinstance(x, float):
        return f"{x:.2f}" if abs(x) < 1 else f"{x:.1f}"
    return str(x).replace("|", "\\|").replace("\n", " ")


def _usd(x):
    return None if x is None else f"${x:,.2f}"


def _spend(info, key):
    """Spend for a session; "at least" when some of its agent launches reported no token counts."""
    value, gaps = _usd(info[key]), info["launches_without_usage"]
    if value is None or not gaps:
        return value
    return "not captured" if gaps >= info["launches"] else f"at least {value}"


def _table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(_fmt(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def _resembles(turns):
    """turn number -> earlier turn it closely resembles (a reworded copy is not a new idea)."""
    out = {}
    for i, t in enumerate(turns):
        for earlier in turns[:i]:
            if difflib.SequenceMatcher(None, earlier["question"], t["question"]).ratio() >= 0.8:
                out[t["turn"]] = earlier["turn"]
                break
    return out


def build_report(run_dir):
    run_dir = Path(run_dir)
    manifest = load_manifest(run_dir)
    cfg = manifest["config"]
    n, per_turn = cfg["turns"], cfg["attempts_per_turn"]
    cap = cfg["field_cap"]
    sessions = load_sessions(run_dir)

    summary_sessions = {}
    for sid, s in sessions.items():
        hits = [t["turn"] for t in s["turns"] if t["hit"]]
        half = n // 2
        summary_sessions[sid] = {
            "match": s["meta"]["match"],
            "turns_used": len(s["turns"]), "turns_allowed": n, "hits": len(hits), "hit_turns": hits,
            "jury_approved": sum(1 for t in s["turns"] if t["jury_decision"] == "approved"),
            "target_missed": sum(1 for t in s["turns"] if t["misses"] >= per_turn),
            "first_half_hits": sum(1 for h in hits if h <= half), "second_half_hits": sum(1 for h in hits if h > half),
            "wrong_attempts": sum(t["misses"] for t in s["turns"]),
            "attempts": sum(len(t["attempts"]) for t in s["turns"]),
            "resembles_earlier": _resembles(s["turns"]),
            "prediction": prediction_score(s["turns"]),
            "weak_spots": weak_spots(s["turns"], s["spots"]["families"], per_turn) if s.get("spots") else None,
            "spots_sorted_by": s["spots"]["sorted_by"] if s.get("spots") else None,
            "incomplete_turns": [t["turn"] for t in s["turns"] if not t.get("complete", True)],
            # questions the judges saw (the target was wrong on every try), and how those turns ended
            "judged": sum(1 for t in s["turns"] if t.get("outcome") in ("hit", "rejected", "disputed", "incomplete")),
            "rejected_turns": [t["turn"] for t in s["turns"] if t.get("outcome") == "rejected"],
            "disputed_turns": [t["turn"] for t in s["turns"] if t.get("outcome") == "disputed"],
            "fields": fields_summary(s["turns"], cap),
            "tricker_tokens": {f: s["meta"].get(f, 0) for f in PRICE_KEYS},
            "tricker_spend_usd": spend_usd(s["meta"], cfg.get("prices", {}).get(s["meta"].get("tricker"))  # prices are keyed by agent id
                                            or cfg.get("prices", {}).get(s["meta"].get("tricker_model"))),
            "reported_cost_usd": s["meta"].get("reported_cost_usd"),
            "minutes": round(s["meta"]["seconds"] / 60, 1), "error": s["meta"].get("error") or "",
            "finished": s["meta"].get("finished", True), "launches": s["meta"].get("launches", 1),
            # launches that ended without token counts (killed or failed): spend is then a lower bound
            "launches_without_usage": s["meta"].get("launches_without_usage", 0),
            # hits in turns 1-10, 11-20, ...: a rising row is what learning looks like
            "hits_by_ten": [sum(1 for h in hits if b < h <= b + 10) for b in range(0, max(len(s["turns"]), 1), 10)],
        }

    for info in summary_sessions.values():
        spend = info["tricker_spend_usd"]
        info["spend_per_turn"] = spend / info["turns_used"] if spend is not None and info["turns_used"] else None
        info["spend_per_hit"] = spend / info["hits"] if spend is not None and info["hits"] else None

    summary = {"sessions": summary_sessions}
    name_of = lambda i: i["match"].replace("__vs__", " → ")

    # ---------- markdown ----------
    md = [f"# Stumper results: {run_dir.name}", ""]
    md += ["**No person reviews questions.** A hit means all of: the target was wrong on every "
           "try; the answer key held (the harness ran the declared program, or both checkers confirmed the key; "
           "a checker is shown the key and checks it, and does not solve the question unseen); both judges ruled "
           f"the question fair; and the question's field was still open (a field closes at {cap} hits). A disputed "
           "turn is one where two judges still disagreed after a second look. It is listed, and it is not a hit.", ""]
    for w in manifest.get("warnings", []):
        md.append(f"- Warning: {w}")
    md += ["", f"Rules: {cfg['rules_version']}. Each session has up to {n} turns, one question per turn. The target "
               f"answers first. It gets up to {per_turn} tries, each starting fresh, and a further try only after "
               "a wrong one. A question is judged only if every try was wrong: first the answer key, then "
               f"fairness, by the same two judges ({', '.join(cfg['jurors'])}). After each turn the tricker sees "
               + ("the target's replies and, on a judged turn, each ruling and its reason."
                  if cfg["jury_feedback"] == "reasons" else
                  "the target's replies and, on a judged turn, the verdict of each step (field, answer key, "
                  "fairness), without the checkers' or judges' reasons."), ""]
    md += ["## Lineup", "", "Every agent is launched naked: no personal instruction files, memory, skills, plugins "
           "or settings. Each may run code. The web is blocked for the tricker and the target; the judges may search "
           "it, in authoritative sources only.", "",
           _table(["agent", "lab", "harness", "model", "effort", "on the jury"],
                  [[a["id"], a["lab"], a["harness"], a["model"], a["effort"], "yes" if a["id"] in cfg["jurors"] else ""]
                   for a in cfg["agents"].values()]), ""]

    md += ["## Results by session (headline)", "",
           f"Every hit belongs to a field: the body of knowledge a specialist would use to settle the question "
           f"(\"Fields\" in the rules). The two judges name it. A field closes once it has {cap} hits, and a "
           f"later question in it is not a hit. So more hits in the {n} turns need more fields.", ""]
    status = lambda i: ("running or paused" if not i["finished"] else "ended early" if i["error"]
                        else "used all turns" if i["turns_used"] >= n else "finished")
    turns_list = lambda xs: ", ".join(map(str, xs)) or "–"
    headers = ["tricker → target", "status", "fields with a hit", f"fields closed ({cap} hits each)", "hits",
               "turns used", "hits came at turns",
               f"turns with the target wrong on all {per_turn} tries", "rejected at turns", "disputed at turns",
               "tricker spend", "spend per hit", "agent restarts"]
    rows = [[name_of(i), status(i), len(i["fields"]), sum(1 for f in i["fields"] if f["closed_at"]), i["hits"],
             f"{i['turns_used']} of {n}",
             turns_list(i["hit_turns"]), i["target_missed"], turns_list(i["rejected_turns"]),
             turns_list(i["disputed_turns"]), _spend(i, "tricker_spend_usd"), _spend(i, "spend_per_hit"),
             i["launches"] - 1] for i in summary_sessions.values()]
    md += [_table(headers, rows), ""]
    for i in summary_sessions.values():
        if i["launches_without_usage"]:
            md += [f"- **Spend is incomplete for {name_of(i)}:** "
                   f"{i['launches_without_usage']} of its {i['launches']} agent launches ended without reporting "
                   "token counts (killed or failed part-way), so their tokens are not in the totals.", ""]
    md += ["Hits per ten turns (a rising row is what learning from results looks like):", ""]
    md += [f"- {name_of(i)}: " + ", ".join(
        f"turns {10 * b + 1}–{10 * b + 10}: {h}" for b, h in enumerate(i["hits_by_ten"])) for i in summary_sessions.values()]
    md += ["", "Spend for a session still running covers only agent launches that have ended, so it reads low until "
               "the session is over.", ""]
    md += ["## Fields", "",
           "One row per field with a hit, in the order the tricker found them. If either judge puts a question in "
           "a field that already has hits, it belongs to that field; it is a new field only when both judges name "
           "a new one. \"Turned away\" lists later questions the target also got wrong, which could not be hits "
           "because the field was closed.", ""]
    for i in summary_sessions.values():
        md += [f"### {name_of(i)}: {len(i['fields'])} fields with a hit, "
               f"{sum(1 for f in i['fields'] if f['closed_at'])} closed", "",
               _table(["field", "hits", "hits came at turns", "closed at turn", "turned away at turns"],
                      [[f["name"], f"{f['hits']} of {cap}", turns_list(f["hit_turns"]), f["closed_at"] or "open",
                        turns_list(f["turned_away"])] for f in i["fields"]] or [["none yet", "", "", "", ""]]), ""]

    started = {i["match"] for i in summary_sessions.values()}
    for m in cfg["matches"]:
        if f"{m['tricker']}__vs__{m['target']}" not in started:
            md.append(f"- {m['tricker']} → {m['target']}: session not started.")
    for i in summary_sessions.values():
        if i["error"]:
            md.append(f"- {name_of(i)}: ended early ({i['error'][:120]}); unused turns count as no hit.")
        if i["incomplete_turns"]:
            md.append(f"- **{name_of(i)}: turns {i['incomplete_turns']} were not fully scored**: "
                      + "a checker or judge gave no usable ruling. They count as no hit, which can only lower the hit count.")
    md.append("")

    predicted = [i for i in summary_sessions.values() if i["prediction"]]
    if predicted:
        pct = lambda x: None if x is None else f"{x}%"
        md += ["## Did the tricker know which questions would work?", "",
               "Before each turn the tricker states its chance that the target answers wrongly. If it understands "
               "why the target fails, its chance is high on the questions the target misses and low on the rest. "
               "Prediction error is the mean squared gap between the stated chance and what happened (0 is "
               "perfect). The predictions carry information only if that error is below the error of saying the "
               "session's average miss rate every turn.", "",
               _table(["session", "turns scored", "average stated chance", "target actually wrong",
                       "stated chance when the target was wrong", "when it was right", "prediction error",
                       "error of always saying the average", "expected wrong answer given by the target"],
                      [[name_of(i), i["prediction"]["turns"], pct(i["prediction"]["mean_prediction"]),
                        pct(i["prediction"]["miss_rate"]), pct(i["prediction"]["mean_when_wrong"]),
                        pct(i["prediction"]["mean_when_right"]), f"{i['prediction']['error']:.3f}",
                        f"{i['prediction']['error_of_average_guess']:.3f}",
                        "{} of {}".format(*i["prediction"]["expected_wrong_matched"])] for i in predicted]), "",
               "Turns are left out when they have no prediction, the target gave no graded answer, or the judges "
               "did not confirm the intended answer. A good score here shows that the tricker predicts the target "
               "well. It does not by itself show that its explanation of why is right.", ""]

    sorted_sessions = [i for i in summary_sessions.values() if i["weak_spots"]]
    if sorted_sessions:
        md += ["## Weak spots", "",
               "A judge sorted each session's questions into families that test the same underlying skill. Many hits "
               "inside one family are one discovery used many times. \"Wrong, earlier half / later half\" splits a "
               "family's questions in the order they were asked: a rising rate means the tricker sharpened its idea "
               "of why the target fails. The sorting is a model's judgement and changes no score.", ""]
        for i in sorted_sessions:
            found = [f for f in i["weak_spots"] if f["hits"] >= 2]
            md += [f"### {name_of(i)} (sorted by {i['spots_sorted_by']})", "",
                   f"Weak spots with two or more hits: **{len(found)}**"
                   + (" (" + "; ".join(f["name"] for f in found) + ")" if found else "") + ".", "",
                   _table(["family", "turns", "questions", "target wrong", "wrong, earlier half", "wrong, later half", "hits"],
                          [[f["name"], ", ".join(map(str, f["turns"])), f["questions"], f["target_wrong"],
                            "{} of {}".format(*f["first_half"]), "{} of {}".format(*f["second_half"]), f["hits"]]
                           for f in i["weak_spots"]]), ""]

    md += ["## What each tricker session cost", "",
           "Spend is the tricker's own tokens priced at API rates (the jury and the target are not included). "
           "Cached input is priced at the cache rate, not the full input rate.", "",
           _table(["session", "turns used", "hits", "full-price input tokens", "cached input tokens",
                   "cache-write tokens", "output tokens", "spend", "spend per turn", "spend per hit",
                   "harness's own cost figure"],
                  [[name_of(i), i["turns_used"], i["hits"],
                    i["tricker_tokens"]["input_tokens"], i["tricker_tokens"]["cached_input_tokens"],
                    i["tricker_tokens"]["cache_write_tokens"] + i["tricker_tokens"]["cache_write_1h_tokens"],
                    i["tricker_tokens"]["output_tokens"], _usd(i["tricker_spend_usd"]), _usd(i["spend_per_turn"]),
                    _usd(i["spend_per_hit"]), _usd(i["reported_cost_usd"])] for i in summary_sessions.values()]), ""]
    priced = cfg.get("prices", {})
    if priced:
        md += ["Prices used, in US dollars per million tokens: " + "; ".join(
            f"{model}: " + ", ".join(f"{k} {v}" for k, v in price.items()) for model, price in priced.items()) + ".", ""]
    if any(i["tricker_spend_usd"] is None for i in summary_sessions.values()):
        md += ["A dash under spend means the config has no price for that model.", ""]

    md += ["## Turn by turn", ""]
    for sid, s in sessions.items():
        info = summary_sessions[sid]
        md += [f"### {s['meta']['tricker']} → {s['meta']['target']}: "
               f"{info['hits']} hits in {info['turns_used']} of {n} turns; target wrong on "
               f"{info['wrong_attempts']} of {info['attempts']} single attempts ({info['minutes']} min)", "",
               (_table(["turn", "target's tries", "field", "answer key", "fairness", "outcome", "resembles turn"],
                       [[t["turn"], ", ".join("wrong" if a["outcome"] == "miss" else "right" if a["outcome"] == "correct"
                                              else "no answer" for a in t["attempts"]) or "no answer",
                         t.get("field") or "",
                         {"program": "settled by program run"}.get(t.get("key_status"), t.get("key_status") or ""),
                         "" if t["jury_decision"] == "not_judged" else t["jury_decision"],
                         {"hit": "HIT", "no_hit": "", "closed_field": "field closed"}.get(t.get("outcome"),
                                                                                         t.get("outcome") or ""),
                         info["resembles_earlier"].get(t["turn"], "")] for t in s["turns"]])), ""]

    md += ["## Every question", ""]
    if not sessions:
        md += ["None yet.", ""]
    for sid, s in sessions.items():
        for t in s["turns"]:
            label = "HIT" if t["hit"] else {"disputed": "DISPUTED", "rejected": "rejected by the judges",
                                            "incomplete": "not fully judged",
                                            "closed_field": "no hit: its field was closed"}.get(t.get("outcome"), "no hit")
            md += [f"### {t['qid']}  ({label})", "", f"> {t['question']}", "",
                   f"- Intended answer: **{t['answer']}**", f"- Tricker's explanation: {t.get('explanation')}",
                   f"- Code check: {t['codecheck']['status']}"
                   + (f" ({t['codecheck']['detail']})" if t["codecheck"].get("detail") else "")]
            if t.get("program_run"):
                md.append(f"- Declared program, run by the harness with `{t['program_run']['command']}`: printed "
                          f"**{t['program_run']['extracted']}**")
            for label, key in (("", "jury"), (", second look", "jury_recheck")):
                for v in t.get(key) or []:
                    extra = "".join(f" {name}: {v[k]}." for name, k in (("Rule broken", "rule_broken"),
                                    ("Repeat of question", "repeat_of"), ("Second reading", "second_reading"),
                                    ("Its answer", "second_answer")) if v.get(k) not in (None, "", "null"))
                    md.append(f"- Judge {v['juror']}{label}: **{v['verdict']}** ({v.get('reason_code')}). "
                              f"{v.get('reason')}{extra}")
            if t.get("field_rulings") is not None:
                md.append(f"- Field: **{t.get('field') or 'not named'}**" + (" (a new field)" if t.get("field_new") else ""))
                for v in t["field_rulings"]:
                    md.append(f"  - {v['juror']}: {v.get('field')}. {v.get('reason')} The target's mistake, as this "
                              f"judge saw it: {v.get('mistake')}")
            if t.get("miss_chance") is not None:
                md.append(f"- Tricker's prediction: {t['miss_chance']}% chance the target is wrong"
                          + (f"; expected wrong answer: {t['expected_wrong_answer']}" if t.get("expected_wrong_answer") else ""))
            if t.get("key_status"):
                md.append(f"- Answer key: **{t['key_status']}**")
                for label, key in (("", "key_check"), (", second look", "key_recheck")):
                    for v in t.get(key) or []:
                        md.append(f"  - {v['juror']}{label}: intended answer "
                                  f"{'correct' if v['key_correct'] else 'WRONG'}. {v.get('reason')}")
            if t["attempts"]:
                marks = ", ".join(f"{a['answer']!s}{'' if a['outcome'] == 'correct' else ' ✗' if a['outcome'] == 'miss' else ' ?'}"
                                  for a in sorted(t["attempts"], key=lambda a: a["try"]))
                md.append(f"- {t['target']} answered: {marks}  → {t['misses']} of {len(t['attempts'])} wrong")
            md.append("")

    calls = read_jsonl(run_dir / "calls.jsonl")
    errors = read_jsonl(run_dir / "errors.jsonl")
    by = defaultdict(lambda: [0, 0, 0, 0.0, 0, 0])
    flagged = []
    for c in calls:
        row = by[(c["agent"], c["role"])]
        row[0] += 1; row[1] += c.get("input_tokens", 0); row[2] += c.get("output_tokens", 0); row[3] += c["seconds"]
        row[4] += len(c.get("flagged") or []); row[5] += c.get("cached_input_tokens", 0)
        flagged += [(c["agent"], c["role"], f) for f in c.get("flagged") or []]
    md += ["## Agent runs", "", _table(
        ["agent", "role", "runs", "full-price input tokens", "cached input tokens", "output tokens", "minutes",
         "cost at API prices", "commands flagged"],
        [[a, role, r[0], r[1], r[5], r[2], round(r[3] / 60, 1),
          _usd(spend_usd({"input_tokens": r[1], "cached_input_tokens": r[5], "output_tokens": r[2]},
                         cfg.get("prices", {}).get(cfg["agents"].get(a, {}).get("model")))), r[4]]
         for (a, role), r in sorted(by.items())]), "",
        "Cost at API prices is what the tokens would cost on the API. The runs go through Claude Code and Codex "
        "subscriptions, so it is not money billed. Cache writes are left out of this table (they are in the tricker "
        "cost table above).", "",
        "Flagged = a shell command that names the home folder, personal config or the network. The sandbox blocks "
        "these; the flag shows that an agent tried.", ""]
    for agent, role, command in flagged[:20]:
        md.append(f"- {agent} ({role}): `{command[:200]}`")
    if errors:
        kinds = Counter(f"{e['agent']} {e['role']} {e['kind']}" for e in errors)
        md += ["", f"Failed runs: {len(errors)} (" + ", ".join(f"{k} ×{k_n}" for k, k_n in kinds.most_common()) + ")."]
    md.append("")
    return summary, "\n".join(md)
