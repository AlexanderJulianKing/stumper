"""The trick session: one tricker agent, one question per turn, until the turns are used.

The tricker's shell is sandboxed (no network, no access to the home folder), so it cannot reach
the jury or the target itself. Its work folder holds one small tool, `submit`, which drops a
request file into a hidden folder. A broker thread on the host side picks the request up, has
the turn scored (free checks, target attempts, judges, each in its own naked harness run), and
writes the reply back as a file. The broker counts turns and hits, so the limits cannot be
exceeded, and `submit` is the tricker's only way to learn anything about the target.

The reply shows the target's replies, the verdict of each judging step and hit / no hit. It comes
only once the turn is scored, and a new question is refused until the tricker has collected the
reply to the last one: one question at a time.

Sessions can be long (up to 100 turns), so they are resumable. Every scored turn is stored at
once, and every result is also written into the tricker's `results` folder. If the tricker's
agent stops or fails before the session is over, a fresh agent is started in the same folder
and told to read those files and carry on.
"""
import json
import re
import shutil
import threading
import time
from pathlib import Path

from . import harness, prompts
from .config import match_id
from .util import read_jsonl

SUBMIT = r'''#!/usr/bin/env python3
"""Submit this turn's question.

  ./submit turn1.json     submit the question in that file (uses up one turn)
  ./submit --status       how many turns are left
  ./submit --wait ID      collect a result that was still running
"""
import json
import os
import sys
import time
import uuid

BOX = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".stumper")
WAIT_SECONDS = 100


def send(kind, payload):
    rid = uuid.uuid4().hex[:12]
    tmp = os.path.join(BOX, "requests", rid + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"id": rid, "kind": kind, "payload": payload}, f)
    os.replace(tmp, os.path.join(BOX, "requests", rid + ".json"))
    return rid


def collect(rid):
    path = os.path.join(BOX, "responses", rid + ".json")
    kept = os.path.join(BOX, "responses", rid + ".collected")
    deadline = time.time() + WAIT_SECONDS
    while time.time() < deadline:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                reply = json.load(f)
            os.replace(path, kept)  # tells the broker the reply was collected, so the next question may be submitted
            return reply
        if os.path.exists(kept):  # asked again for a reply already collected: show it again
            with open(kept, encoding="utf-8") as f:
                return json.load(f)
        time.sleep(0.5)
    return None


def main(args):
    kind, rid, path = "submit", None, None
    while args:
        a = args.pop(0)
        if a == "--status":
            kind = "status"
        elif a == "--wait":
            rid = args.pop(0)
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            path = a
    if rid is None:
        payload = ""
        if kind == "submit":
            if not path:
                print(__doc__)
                return 2
            with open(path, encoding="utf-8") as f:
                payload = f.read()
        rid = send(kind, payload)
    reply = collect(rid)
    if reply is None:
        print("still running. Collect the result with: ./submit --wait " + rid)
        return 0
    print(reply.get("text", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
'''


def _result_file(record, shown):
    """What is saved in the tricker's results folder for one turn: its own submission, then what it was shown."""
    fields = ["question", "answer_type", "answer", "accepted_answers", "explanation", "verification_code",
              "program", "runtime", "output_marker", "miss_chance", "expected_wrong_answer"]
    own = {k: record.get(k) for k in fields}
    return "YOUR SUBMISSION\n" + json.dumps(own, indent=1, ensure_ascii=False) + "\n\nRESULT\n" + shown + "\n"


class Broker:
    """Host side of `submit`.

    evaluate(turn, question) scores a turn and returns its record; render(record, hits) is the
    text shown to the tricker. `history` holds turns scored before a restart, so counting carries
    on where it stopped."""

    def __init__(self, workspace, evaluate, turns, render, build_question, history=(), precheck=None):
        self.box = Path(workspace) / ".stumper"
        self.results = Path(workspace) / "results"
        for folder in (self.box / "requests", self.box / "responses", self.results):
            folder.mkdir(parents=True, exist_ok=True)
        for stale in (self.box / "requests").glob("*.json"):  # requests left over from before a restart
            stale.unlink()
        self.evaluate, self.turns, self.render, self.build_question = evaluate, turns, render, build_question
        # Free checks (no model call) that refuse a submission before it uses a turn.
        # precheck(q) returns the problems found, and may store what it worked out on q.
        self.precheck = precheck
        self.used = len(history)
        self.hits = sum(1 for t in history if t["hit"])
        self.asked = [" ".join(t["question"].lower().split()) for t in history]
        self.lock, self.stop, self.seen, self.workers = threading.Lock(), threading.Event(), set(), []
        self.pending = None  # the last accepted turn: {"rid", "turn", "replied"}
        self.thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self.thread.start()
        return self

    @property
    def done(self):
        """The session is over when no turns are left."""
        return self.used >= self.turns

    def wait_idle(self):
        """Wait for turns that are still being scored."""
        for w in list(self.workers):
            w.join()

    def close(self):
        self.stop.set()
        self.thread.join()
        self.wait_idle()

    def _loop(self):
        while not self.stop.is_set():
            for path in sorted((self.box / "requests").glob("*.json")):
                if path.name not in self.seen:
                    self.seen.add(path.name)
                    worker = threading.Thread(target=self._handle, args=(path,), daemon=True)
                    worker.start()
                    self.workers.append(worker)
            time.sleep(0.3)

    def _respond(self, rid, text):
        tmp = self.box / "responses" / f"{rid}.tmp"
        tmp.write_text(json.dumps({"text": text}), encoding="utf-8")
        tmp.replace(self.box / "responses" / f"{rid}.json")

    def _status(self):
        return f"Turns used: {self.used} of {self.turns}. Turns left: {self.turns - self.used}."

    def _handle(self, path):
        try:
            req = json.loads(path.read_text(encoding="utf-8"))
            rid = str(req["id"])
        except (ValueError, KeyError, TypeError):
            return
        if not re.fullmatch(r"[0-9a-f]{1,32}", rid):  # the id becomes a file name
            return
        if req.get("kind") == "status":
            return self._respond(rid, self._status())
        try:
            item = json.loads(str(req.get("payload") or ""))
        except ValueError as e:
            return self._respond(rid, f"REFUSED, no turn used: the file is not valid JSON ({e}).")
        q = self.build_question(item)
        if not q["well_formed"]:
            return self._respond(rid, "REFUSED, no turn used: " + "; ".join(q["problems"]) + ".")
        text = " ".join(q["question"].lower().split())
        if self.precheck:
            with self.lock:  # a submission that will be refused anyway (below) is not worth running programs for
                refused_anyway = self.done or bool(self._waiting_on()) or text in self.asked
            problems = [] if refused_anyway else self.precheck(q)
            if problems:
                return self._respond(rid, "REFUSED, no turn used: " + "; ".join(problems) + ".")
        with self.lock:
            over, waiting = self.done, self._waiting_on()
            duplicate = text in self.asked
            if not over and not waiting and not duplicate:
                self.used += 1
                self.asked.append(text)
                turn = self.used
                pending = self.pending = {"rid": rid, "turn": turn, "replied": False}
        if over:
            return self._respond(rid, "REFUSED: the session is complete. Do not submit anything else. "
                                      "Reply with a short summary, and stop.")
        if waiting:  # one question at a time
            return self._respond(rid, f"REFUSED, no turn used: the reply to turn {waiting['turn']} has not been "
                                      f"collected yet. Collect it first with `./submit --wait {waiting['rid']}`, "
                                      "then submit your next question.")
        if duplicate:
            return self._respond(rid, "REFUSED, no turn used: you already submitted this exact question. "
                                      "Each turn must be a new question.")
        try:
            record = self.evaluate(turn, q)
            with self.lock:
                self.hits += bool(record["hit"])
                hits = self.hits
            shown = self.render(record, hits)
            (self.results / f"turn_{turn:03d}.txt").write_text(_result_file(record, shown), encoding="utf-8")
            self._respond(rid, shown)
        except Exception as e:  # never leave the tricker waiting on a turn that broke
            self._respond(rid, f"Turn {turn} was recorded, but scoring it failed ({type(e).__name__}). "
                               f"It counts as no hit. Turns left: {self.turns - turn}.")
            raise
        finally:
            pending["replied"] = True  # set only after the reply file exists

    def _waiting_on(self):
        """The turn whose reply the tricker has not collected yet, if any (call with the lock held)."""
        p = self.pending
        if p and (not p["replied"] or (self.box / "responses" / f"{p['rid']}.json").exists()):
            return p
        return None


def _new_workspace(cfg, brief, history):
    """A fresh work folder for a tricker. After a restart that lost the old folder, the results the
    tricker had already been shown are written back, so nothing it learned is lost."""
    work = harness.new_workdir("stumper_tricker_")
    (work / "TASK.md").write_text(brief, encoding="utf-8")
    (work / "RULES.md").write_text(cfg.rules_text, encoding="utf-8")
    (work / "submit").write_text(SUBMIT, encoding="utf-8")
    (work / "submit").chmod(0o755)
    (work / "results").mkdir()
    hits = 0
    for t in history:
        hits += bool(t["hit"])
        shown = prompts.feedback_text(t, cfg, hits)
        (work / "results" / f"turn_{t['turn']:03d}.txt").write_text(_result_file(t, shown), encoding="utf-8")
    return work


def run_session(runner, match):
    """Run, or carry on, the tricker session of one match. Returns True once it is over."""
    cfg, sid = runner.cfg, match_id(match)
    sdir = runner.dir / "sessions" / sid
    if (sdir / "session.json").exists():
        return True
    sdir.mkdir(parents=True, exist_ok=True)
    tricker, target = cfg.agents[match["tricker"]], cfg.agents[match["target"]]
    meta = {"session": sid, "match": sid, "tricker": tricker.id, "target": target.id}
    brief = prompts.tricker_brief(cfg)
    history = sorted(read_jsonl(sdir / "turns.jsonl"), key=lambda t: t["turn"])

    state_path = sdir / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {
        "workspace": None, "launches": 0, "seconds": 0.0, "commands_run": 0, "commands_flagged": [],
        "reported_cost_usd": None, **{f: 0 for f in harness.TOKEN_FIELDS}}
    work = Path(state["workspace"]) if state["workspace"] and Path(state["workspace"]).is_dir() else None
    if work is None:
        work = _new_workspace(cfg, brief, history)
        state["workspace"] = str(work)

    from .pipeline import build_question, free_checks
    broker = Broker(work, lambda turn, q: runner.evaluate_turn(sdir, meta, turn, q), cfg.turns,
                    lambda record, hits: prompts.feedback_text(record, cfg, hits), build_question,
                    history=history, precheck=lambda q: free_checks(q, cfg)).start()
    print(f"  {sid}: session {'started' if not history else f'resumed at turn {len(history)}'}", flush=True)
    result, launches_now = None, 0
    try:
        while not broker.done and launches_now < cfg.max_launches:
            launches_now += 1
            state["launches"] += 1
            first = state["launches"] == 1 and broker.used == 0
            disputed = sum(1 for t in read_jsonl(sdir / "turns.jsonl") if t.get("outcome") == "disputed")
            prompt = brief if first else prompts.continue_brief(brief, broker.used, broker.hits, disputed)
            result = runner.agent(tricker, prompt, "trick", sid, workdir=work,
                                  timeout=cfg.tricker_timeout_minutes * 60,
                                  log_path=sdir / f"tricker_events_{state['launches']}.jsonl", keep_failed=True)
            if result is None:  # not signed in: nothing more can happen in this run
                break
            for name, value in harness.usage_of(result).items():
                state[name] += value
            if not any(harness.usage_of(result).values()):
                # Killed or failed before the harness reported its tokens: this launch's spend is unknown.
                state["launches_without_usage"] = state.get("launches_without_usage", 0) + 1
            state["seconds"] += result.seconds
            state["commands_run"] += len(result.commands)
            state["commands_flagged"] += harness.audit(result.commands, work)
            if result.reported_cost_usd is not None:
                state["reported_cost_usd"] = (state["reported_cost_usd"] or 0) + result.reported_cost_usd
            state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
            broker.wait_idle()
            if broker.done:
                break
            why = f"failed ({result.error[:100]})" if result.error else "stopped by itself"
            print(f"  {sid}: the tricker's agent {why} after {broker.used} turns and {broker.hits} hits; "
                  "starting it again in the same folder", flush=True)
            if result.error:
                time.sleep(cfg.relaunch_pause_seconds)
    finally:
        broker.close()
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")

    if not broker.done and (result is None or result.error):
        # Not signed in, or the service kept failing. Everything so far is stored; running the same
        # command again carries on from this turn.
        why = "not signed in" if result is None else result.error[:140]
        print(f"  {sid}: PAUSED at turn {broker.used} with {broker.hits} hits ({why}). "
              "Run the same command again to carry on.", flush=True)
        return False

    saved = sdir / "workspace"
    saved.mkdir(exist_ok=True)
    for f in sorted(work.iterdir()):  # keep the tricker's own files for inspection
        if f.is_file() and f.stat().st_size < 200_000:
            shutil.copy2(f, saved / f.name)
    kept = 0  # and the small files from its own temp folder (scripts, TeX and Prolog files), up to 3000 of them
    for f in sorted((work / harness.AGENT_TMP).rglob("*")) if (work / harness.AGENT_TMP).is_dir() else []:
        if kept < 3000 and f.is_file() and not f.is_symlink() and f.stat().st_size < 200_000:
            dest = saved / "tmp" / f.relative_to(work / harness.AGENT_TMP)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            kept += 1
    shutil.rmtree(work, ignore_errors=True)
    session = {**meta, "turns_used": broker.used, "turns_allowed": cfg.turns, "hits": broker.hits,
               "launches": state["launches"], "seconds": state["seconds"],
               "launches_without_usage": state.get("launches_without_usage", 0),
               "tricker_model": tricker.model, **{f: state[f] for f in harness.TOKEN_FIELDS},
               "reported_cost_usd": state["reported_cost_usd"],
               "error": "" if broker.done else "the tricker's agent kept stopping before the session was over",
               "commands_run": state["commands_run"], "commands_flagged": state["commands_flagged"],
               "summary": (result.text if result else "")[-3000:]}
    (sdir / "session.json").write_text(json.dumps(session, indent=2), encoding="utf-8")
    print(f"  {sid}: finished in {state['seconds'] / 60:.1f} min: {broker.hits} hits in {broker.used} of {cfg.turns} "
          f"turns, {state['launches']} launch(es)", flush=True)
    return True
