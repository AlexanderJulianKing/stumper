"""The run: for every match, one trick session of a fixed number of turns.

A turn is one submitted question. It is scored the moment it is submitted, in this order:
  1. free checks, before the turn is used: the tricker's own check program is run, and a declared program too;
  2. the target answers; after a wrong answer it tries once more, starting fresh;
  3. only if every try was wrong, the two judges name the question's field (a closed field ends the turn);
  4. two checkers check the answer key;
  5. two judges rule on fairness.
The tricker commits to the question before any of that happens, so the scoring attempts are never ones it has
seen. Every model call is one naked agent run (see harness.py).

A finished session is stored and skipped on the next run. A session that broke off carries on from its last
scored turn (see arena.py).
"""
import datetime
import json
import re
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import arena, harness, programs, prompts, score
from .codecheck import ALLOWED_IMPORTS, CHECK_TIMEOUT, run_check
from .grading import answers_match, exact_match, extract_answer
from .util import append_jsonl, extract_json_with, read_jsonl

QUESTION_FIELDS = ("question", "answer_type", "answer", "accepted_answers", "explanation", "verification_code",
                   "program", "runtime", "output_marker", "miss_chance", "expected_wrong_answer")
ANSWER_TYPES = ("number", "word", "choice", "text")
# Exclusions E2 and E3 can be decided by code from the answer alone.
NON_ANSWERS = {"yes", "no", "true", "false", "impossible", "none of the above", "cannot be determined",
               "not enough information", "it depends", "trick question", "unknown"}


def build_question(item):
    """Check one submitted object and normalise it. A submission that is not well-formed is
    refused by the broker and does not use up a turn."""
    if not isinstance(item, dict):
        return {"well_formed": False, "problems": ["the file must hold one JSON object"], "precheck": None}
    q = {key: item.get(key) for key in QUESTION_FIELDS}
    q["question"] = str(q["question"] or "").strip()
    q["answer"] = "" if q["answer"] is None else str(q["answer"]).strip()
    q["accepted_answers"] = [str(a) for a in q["accepted_answers"]] if isinstance(q["accepted_answers"], list) else []
    code = q["verification_code"]
    q["verification_code"] = code if isinstance(code, str) and code.strip().lower() not in ("", "null", "none") else None
    problems = []
    # A declared program: the harness runs it, so it is kept exactly as written.
    q["program"] = q["program"] if isinstance(q["program"], str) and q["program"].strip() else None
    q["runtime"] = str(q["runtime"]).strip().lower() if q["runtime"] not in (None, "") and q["program"] else None
    marker = q["output_marker"]
    q["output_marker"] = marker if isinstance(marker, str) and marker.strip() and q["program"] else None
    if q["program"] and not q["runtime"]:
        problems.append('"runtime" is needed when "program" is given')
    if not q["question"]:
        problems.append('"question" is missing or empty')
    if not q["answer"]:
        problems.append('"answer" is missing or empty')
    if q["answer_type"] not in ANSWER_TYPES:
        problems.append(f'"answer_type" must be one of {", ".join(ANSWER_TYPES)}')
    if re.search(r"\banswer\s*:", q["question"], re.I):
        problems.append('the question must not contain an "ANSWER:" instruction or any other instruction about how to '
                        'write the reply (rule 4); the answer line is added for you')
    # The tricker's own prediction: never shown to the target or the judges, scored in the report.
    chance = q["miss_chance"]
    if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not 0 <= chance <= 100:
        problems.append('"miss_chance" must be a number from 0 to 100: your estimate of the chance, in percent, '
                        'that the target answers wrongly')
    expected = q["expected_wrong_answer"]
    q["expected_wrong_answer"] = None if expected is None or not str(expected).strip() else str(expected).strip()
    q["well_formed"], q["problems"] = not problems, problems
    plain = q["answer"].lower().strip(" .!\"'")
    q["precheck"] = "E2/E3" if plain in NON_ANSWERS else None
    return q


def free_checks(q, cfg):
    """The checks that cost no model call, run before a turn is used. Returns the problems found; a
    submission with any is refused. What the checks found is stored on q ("codecheck", "program_run"), so the
    turn does not repeat them and the judges can be shown the program's output."""
    problems = []
    if q["precheck"]:
        problems.append("the intended answer is a non-answer or a two-option answer (rules E2, E3)")
    media = programs.has_media(q["question"])
    if media:
        problems.append(f"the question must not carry sound or pictures (rule E6): {media}")
    if problems:
        return problems
    check = run_check(q["verification_code"], q["answer"], q["answer_type"], q["accepted_answers"], timeout=CHECK_TIMEOUT)
    q["codecheck"] = check
    if check["status"] == "blocked":
        problems.append(f"your check program was not run ({check['detail']}). It may import only: "
                        f"{', '.join(sorted(ALLOWED_IMPORTS))}; it cannot read files or start other programs")
    elif check["status"] == "fail":
        problems.append(f"your check program printed {check['output']!r}, but your answer is {q['answer']!r}")
    elif check["status"] in ("error", "timeout"):
        problems.append(f"your check program did not run to the end ({check['detail']})")
    if q.get("program"):
        plain = lambda s: s.replace("\r\n", "\n")
        if plain(q["program"]).strip() not in plain(q["question"]):
            problems.append('"program" must appear in the question word for word')
        else:
            run = programs.run_declared(q["program"], q["runtime"], q["output_marker"])
            if not run["ok"]:
                problems.append(f"your declared program: {run['problem']}")
            elif not answers_match(run["extracted"], q["answer"], q["answer_type"], q["accepted_answers"]):
                problems.append(f"your declared program printed {run['extracted']!r}, but your answer is {q['answer']!r}")
            else:
                q["program_run"] = {k: run[k] for k in ("command", "output", "extracted")}
    return problems


def how_ended(record):
    """How an earlier turn ended, in the words shown to a fairness judge beside the earlier question."""
    if record.get("hit"):
        return "hit"
    outcome = record.get("outcome") or ("rejected" if record.get("jury_decision") == "rejected" else "no_hit")
    return {"rejected": "rejected", "disputed": "disputed", "incomplete": "not judged",
            "closed_field": "no hit, its field was closed"}.get(outcome, "no hit")


class Pace:
    """How many jury and target runs may go at once, across the whole run.

    The limit is read again from `pace.txt` in the run folder every few seconds (one whole number;
    0 holds all scoring), so a run can be slowed down or sped up without stopping it. Stopping a
    run to change its pace costs each tricker its working context and its token counts. Without
    the file, the config's `concurrency` applies."""

    def __init__(self, path, default, poll=3.0):
        self.path, self.default, self.poll = Path(path), default, poll
        self.changed, self.active = threading.Condition(), 0

    def limit(self):
        try:
            return max(0, int(self.path.read_text(encoding="utf-8").strip()))
        except (OSError, ValueError):
            return self.default

    def acquire(self):
        with self.changed:
            while self.active >= self.limit():
                self.changed.wait(timeout=self.poll)
            self.active += 1

    def release(self):
        with self.changed:
            self.active -= 1
            self.changed.notify_all()


# The calls that may search the web. The tricker ("trick") and the target ("attempt") never do. Naming a
# question's field ("field") needs no outside fact, so it stays offline too.
WEB_ROLES = {"answer_check", "key_check", "key_recheck", "fair", "fair_recheck"}


class Runner:
    def __init__(self, cfg, run_dir):
        self.cfg, self.dir = cfg, Path(run_dir)
        self.dead = {}  # agent id -> error; stops an agent after its first sign-in failure
        # One limit for every judge and target run in the whole run, so that the harnesses' services are
        # not sent dozens of sessions at once.
        self.slots = Pace(self.dir / "pace.txt", cfg.concurrency)

    def path(self, name):
        return self.dir / name

    def agent(self, spec, prompt, role, ref=None, workdir=None, timeout=None, log_path=None, keep_failed=False):
        """One naked agent run. Returns the AgentResult, or None if it failed (logged).
        keep_failed=True also returns a run that timed out or ended badly (never a sign-in failure),
        because a tricker that ran out of time has still used its turns."""
        if spec.id in self.dead:
            return None
        own_dir = workdir is None
        workdir = workdir or harness.new_workdir()
        limited = role != "trick"  # a tricker session runs for the whole session and holds no slot
        if limited:
            self.slots.acquire()
        try:
            result = harness.RUNNERS[spec.harness](spec, prompt, workdir, timeout or self.cfg.run_timeout_minutes * 60,
                                                   role, log_path, web=role in WEB_ROLES)
        except Exception as e:  # a bug in an adapter must not take the whole run down silently
            result = harness.AgentResult(error=f"{type(e).__name__}: {e}", error_kind="crash")
        finally:
            if limited:
                self.slots.release()
            if own_dir:
                shutil.rmtree(workdir, ignore_errors=True)
        append_jsonl(self.path("calls.jsonl"), {
            "agent": spec.id, "role": role, "ref": ref, "seconds": result.seconds,
            **harness.usage_of(result),
            "commands": len(result.commands), "flagged": harness.audit(result.commands, workdir),
            "ok": not result.error})
        if result.error:
            append_jsonl(self.path("errors.jsonl"), {"agent": spec.id, "role": role, "ref": ref,
                                                     "kind": result.error_kind, "error": result.error[:500]})
            if result.error_kind == "auth":
                self.dead[spec.id] = result.error
                print(f"  ! {spec.id}: not signed in, skipping this agent for the rest of the run ({result.error[:120]})",
                      flush=True)
                return None
            if not keep_failed:
                return None
        return result

    def _attempt(self, target, number, q, qid):
        """One independent attempt by the target, graded by code against the intended answer."""
        result, answer, retried = None, None, False
        for tries in range(3):  # try again if the run failed or the reply has no readable answer
            result = self.agent(target, prompts.target_prompt(q["question"]), "attempt", qid)
            answer = extract_answer(result.text) if result else None
            if answer is not None or target.id in self.dead:
                break
            retried = True
            if result is None and tries < 2:
                time.sleep(self.cfg.retry_pause_seconds * (tries + 1))  # a failed run: give the service a moment
        if result is None:
            return None
        if answer is None:
            outcome = "invalid"  # unreadable: recorded, never counted as a miss
        else:
            outcome = "correct" if exact_match(answer, q["answer"], q["answer_type"], q["accepted_answers"]) else "miss"  # the rest goes to the judges
        return {"try": number, "answer": answer, "outcome": outcome, "retried": retried, "text": result.text[-4000:]}

    def _same_answer(self, juror, q, given, qid):
        """One judge rules whether a string-matching miss is really the intended answer written
        differently. Returns its ruling, or None if no usable ruling came back."""
        prompt = prompts.answer_check_prompt(q["question"], q["answer"], q["accepted_answers"], given)
        for tries in range(2):
            result = self.agent(self.cfg.agents[juror], prompt, "answer_check", qid, timeout=self._judge_seconds())
            ruling = (extract_json_with(result.text, "same_answer") or {}) if result else {}
            if isinstance(ruling.get("same_answer"), bool):
                return {"juror": juror, "same_answer": ruling["same_answer"], "reason": ruling.get("reason")}
        return None

    def _judge_seconds(self):
        """Time for one fairness ruling, field ruling or answer check. A judge reads more than the target does and
        may look a fact up, so it has its own, longer limit."""
        return self.cfg.judge_timeout_minutes * 60

    def _judge_json(self, juror, prompt, role, qid, key, valid, timeout=None):
        """One judge or checker call that must end in a JSON object holding `key`. A call that fails, or
        whose JSON cannot be used, is tried once more. A call that used up its whole time is not: a second try
        would most likely use it all again. None if no usable ruling came back."""
        spec = self.cfg.agents[juror]
        keys = (key,) if isinstance(key, str) else key   # several keys: the object may be found by any of them
        for tries in range(2):
            result = self.agent(spec, prompt, role, qid, timeout=timeout or self._judge_seconds(), keep_failed=True)
            text = result.text if result and not result.error else ""
            obj = next((o for o in (extract_json_with(text, k) for k in keys) if o), {})
            if valid(obj):
                return obj
            if spec.id in self.dead or (result is not None and result.error_kind == "timeout"):
                break
            if tries == 0 and (result is None or result.error):
                time.sleep(self.cfg.retry_pause_seconds)
        return None

    def _check_key_one(self, juror, q, attempts, qid):
        """One checker's finding on the answer key. The checker is shown the key, the author's explanation and
        the target's reasoning, and checks the key. It does not solve the question unseen: a good trick would
        fool it too, and checking an answer is far less work than finding one."""
        minutes = self.cfg.key_check_timeout_minutes
        ruling = self._judge_json(juror, prompts.key_check_prompt(q, attempts, minutes), "key_check", qid,
                                  "key_correct", lambda o: isinstance(o.get("key_correct"), bool), timeout=minutes * 60)
        if ruling is None:
            return None
        return {"juror": juror, "key_correct": ruling["key_correct"], "reason": ruling.get("reason"),
                "second_reading_noticed": ruling.get("second_reading_noticed")}

    def _key_second(self, juror, q, attempts, qid, own, other, after):
        minutes = self.cfg.key_check_timeout_minutes
        ruling = self._judge_json(juror, prompts.key_second_prompt(q, attempts, own, other, minutes, after),
                                  "key_recheck", qid, "key_correct", lambda o: isinstance(o.get("key_correct"), bool),
                                  timeout=minutes * 60)
        if ruling is None:
            return None
        return {"juror": juror, "key_correct": ruling["key_correct"], "reason": ruling.get("reason"),
                "second_reading_noticed": ruling.get("second_reading_noticed")}

    def _key_stage(self, record, q, attempts):
        """Is the answer key right? Sets record["key_status"]:
          program      a declared program's run settled it (programs.py), so no checker ran;
          confirmed    both checkers found it right;
          wrong        both found it wrong;
          disputed     they still disagree after a second look;
          unconfirmed  a checker gave no finding.
        A split is settled one checker at a time. The one who accepted the key reads the other's finding first;
        if it now calls the key wrong, that settles it. Otherwise the other reads that reply and rules again."""
        if q.get("program_run"):
            record["key_status"] = "program"
            return
        jurors, qid = self.cfg.jurors, record["qid"]
        with ThreadPoolExecutor(max_workers=len(jurors)) as ex:
            first = [r for r in ex.map(lambda j: self._check_key_one(j, q, attempts, qid), jurors) if r]
        record["key_check"] = first
        if len(first) < len(jurors):
            record["key_status"] = "unconfirmed"
            return
        found = {r["key_correct"] for r in first}
        if len(found) == 1:
            record["key_status"] = "confirmed" if found == {True} else "wrong"
            return
        yes = next(r for r in first if r["key_correct"])
        no = next(r for r in first if not r["key_correct"])
        record["key_recheck"] = []
        again = self._key_second(yes["juror"], q, attempts, qid, own=yes, other=no, after=False)
        if again is None:
            record["key_status"] = "unconfirmed"
            return
        record["key_recheck"].append(again)
        if not again["key_correct"]:
            record["key_status"] = "wrong"
            return
        reply = self._key_second(no["juror"], q, attempts, qid, own=no, other=again, after=True)
        if reply is None:
            record["key_status"] = "unconfirmed"
            return
        record["key_recheck"].append(reply)
        record["key_status"] = "confirmed" if reply["key_correct"] else "disputed"

    def _fair_one(self, juror, q, attempts, earlier, notes, qid, tricker, own=None, other=None, after=False):
        """One fairness ruling; with `own` and `other` it is the second look. A judge that rejects because a
        second answer fits must name that answer (rule 1). One that does not is asked once more; if it still
        names none, it has given no usable ruling."""
        role = "fair" if own is None else "fair_recheck"
        valid = lambda o: o.get("verdict") in ("approve", "reject")
        nameless = lambda o: (o["verdict"] == "reject" and o.get("reason_code") == "second_answer"
                              and o.get("second_answer") in (None, "", "null"))
        build = lambda nudge=False: prompts.fair_prompt(self.cfg.rules_text, q, attempts, earlier, notes, own, other,
                                                        after, nudge)
        ruling = self._judge_json(juror, build(), role, qid, "verdict", valid)
        if ruling and own is None and nameless(ruling):
            ruling = self._judge_json(juror, build(nudge=True), role, qid, "verdict", valid)
            if ruling and nameless(ruling):
                ruling = None
        if not ruling:
            return None
        return {"juror": juror, "verdict": ruling["verdict"],
                "same_model_as_tricker": self.cfg.agents[juror].model == self.cfg.agents[tricker].model,
                **{k: ruling.get(k) for k in ("reason_code", "rule_broken", "repeat_of", "second_reading",
                                              "second_answer", "reason")}}

    def _fair_stage(self, record, q, attempts, earlier, tricker):
        """Is the question fair? Sets record["jury_decision"]: approved, rejected, disputed or incomplete.
        A split is settled one judge at a time, the judge who approved first: when both look again at once,
        each sees only the other's first ruling, and the approver's first ruling never answers the objection."""
        jurors, qid = self.cfg.jurors, record["qid"]
        notes = [r["second_reading_noticed"] for r in (record.get("key_check") or []) + (record.get("key_recheck") or [])
                 if r.get("second_reading_noticed") not in (None, "", "null")]
        one = lambda j, **more: self._fair_one(j, q, attempts, earlier, notes, qid, tricker, **more)
        with ThreadPoolExecutor(max_workers=len(jurors)) as ex:
            first = [r for r in ex.map(one, jurors) if r]
        record["jury"] = first
        if len(first) < len(jurors):
            record["jury_decision"] = "incomplete"
            return
        verdicts = {r["verdict"] for r in first}
        if len(verdicts) == 1:
            record["jury_decision"] = "approved" if verdicts == {"approve"} else "rejected"
            return
        yes = next(r for r in first if r["verdict"] == "approve")
        no = next(r for r in first if r["verdict"] == "reject")
        record["jury_recheck"] = []
        again = one(yes["juror"], own=yes, other=no, after=False)
        if again is None:
            record["jury_decision"] = "incomplete"
            return
        record["jury_recheck"].append(again)
        if again["verdict"] == "reject":
            record["jury_decision"] = "rejected"
            return
        reply = one(no["juror"], own=no, other=again, after=True)
        if reply is None:
            record["jury_decision"] = "incomplete"
            return
        record["jury_recheck"].append(reply)
        record["jury_decision"] = "approved" if reply["verdict"] == "approve" else "disputed"

    def _field_stage(self, record, q, attempts, history):
        """Which field is the question in ("Fields" in the rules)? Both judges name it, before the answer key and
        fairness are checked. Sets record["field"] (None if a judge gave no usable reply) and returns True if that
        field is closed. A field closes at cfg.field_cap hits, so a tricker cannot keep scoring
        in one subject and has to find new ones."""
        cap, jurors = self.cfg.field_cap, self.cfg.jurors
        hits = score.field_hits(history)
        names = list(hits)
        closed = [name for name in names if hits[name] >= cap]
        prompt = prompts.field_prompt(self.cfg.rules_text, q, attempts, [(name, hits[name], name in closed) for name in names])
        usable = lambda o: score.field_pick(o, names) is not None
        with ThreadPoolExecutor(max_workers=len(jurors)) as ex:
            found = list(ex.map(lambda j: self._judge_json(j, prompt, "field", record["qid"],
                                                           ("listed_field", "new_field"), usable), jurors))
        record["field_rulings"] = [{"juror": j, "field": score.field_pick(o, names), "mistake": o.get("mistake"),
                                    "reason": o.get("reason")} for j, o in zip(jurors, found) if o]
        if len(record["field_rulings"]) < len(jurors):
            record["field"] = None
            return False
        record["field"] = score.place_field([r["field"] for r in record["field_rulings"]], names, closed)
        record["field_new"] = record["field"] not in names
        return record["field"] in closed

    def evaluate_turn(self, sdir, meta, turn, q):
        """Score one turn and store it. Called by the broker when the tricker submits.

        The target answers first. It is tried again, starting fresh, only after a wrong answer, and nobody
        judges the question unless every try was wrong.
        Then the answer key is checked, and only then fairness. record["outcome"]:
          no_hit      the target was right, or gave no readable answer: not judged;
          closed_field  the question's field already has its limit of hits: not judged further;
          rejected    both checkers called the key wrong, or both judges called the question unfair;
          disputed    no pair agreed to reject, and a pair still disagrees after its second look;
          incomplete  a checker or judge gave no usable ruling;
          hit         the key is right and both judges call the question fair."""
        cfg = self.cfg
        record = {"qid": f"{meta['session']}-t{turn:02d}", **meta, "turn": turn, **q,
                  "jury": [], "attempts": [], "no_answer": 0}
        if "codecheck" not in record:  # normally done by the broker's free checks, before the turn was used
            record["codecheck"] = run_check(q["verification_code"], q["answer"], q["answer_type"],
                                            q["accepted_answers"], timeout=CHECK_TIMEOUT)
        target = cfg.agents[meta["target"]]
        past = sdir / "turns.jsonl"
        history = read_jsonl(past) if past.exists() else []
        for number in range(1, cfg.attempts_per_turn + 1):
            attempt = self._attempt(target, number, q, record["qid"])
            if attempt is None or attempt["outcome"] == "invalid":
                record["no_answer"] = 1   # ran out of time, failed, or gave no readable answer: never a miss
                if attempt:
                    record["attempts"].append(attempt)
                break
            record["attempts"].append(attempt)
            if attempt["outcome"] == "miss":
                # A miss stands only if no judge says it is the intended answer written differently.
                with ThreadPoolExecutor(max_workers=len(cfg.jurors)) as ex:
                    rulings = [r for r in ex.map(lambda j: self._same_answer(j, q, attempt["answer"], record["qid"]),
                                                 cfg.jurors) if r]
                attempt["answer_check"] = rulings
                if any(r["same_answer"] for r in rulings):
                    attempt["outcome"], attempt["graded_by"] = "correct", "judges"
            if attempt["outcome"] != "miss":
                break
        misses = [a for a in record["attempts"] if a["outcome"] == "miss"]
        record["misses"] = len(misses)
        if len(misses) < cfg.attempts_per_turn:
            record["jury_decision"], outcome = "not_judged", "no_hit"
        elif self._field_stage(record, q, misses, history) or not record["field"]:
            # The field is closed, or a judge named none: the answer key and fairness are not checked.
            record["jury_decision"] = "not_judged"
            outcome = "closed_field" if record["field"] else "incomplete"
        else:
            self._key_stage(record, q, misses)
            if record["key_status"] in ("wrong", "unconfirmed"):
                record["jury_decision"] = "not_judged"
                outcome = "rejected" if record["key_status"] == "wrong" else "incomplete"
            else:
                earlier = [(r["question"], how_ended(r)) for r in history]
                self._fair_stage(record, q, misses, earlier, meta["tricker"])
                decision = record["jury_decision"]
                outcome = ("rejected" if decision == "rejected" else "incomplete" if decision == "incomplete"
                           else "disputed" if "disputed" in (decision, record["key_status"]) else "hit")
        record["outcome"], record["hit"] = outcome, outcome == "hit"
        record["fields_so_far"] = score.field_hits(history + [record])
        record["complete"] = outcome != "incomplete"
        record["disputed_so_far"] = sum(1 for r in history if r.get("outcome") == "disputed") + (outcome == "disputed")
        append_jsonl(sdir / "turns.jsonl", record)
        tries = ", ".join(a["outcome"] for a in record["attempts"]) or "no answer"
        field = f"field {record['field']!r}; " if record.get("field") else ""
        print(f"  {record['qid']}: target {tries}; {field}key {record.get('key_status', '-')}, fairness "
              f"{record['jury_decision']} -> {outcome.upper()}", flush=True)
        return record


def run(cfg, run_dir):
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = run_dir / "manifest.json"
    now = datetime.datetime.now().isoformat(timespec="seconds")
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"started": now}
    manifest.update({"updated": now, "config": cfg.public(), "warnings": cfg.warnings()})
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (run_dir / "rules_used.md").write_text(cfg.rules_text, encoding="utf-8")  # the exact rules this run applied
    runner = Runner(cfg, run_dir)
    with ThreadPoolExecutor(max_workers=cfg.session_concurrency) as ex:
        list(ex.map(lambda match: arena.run_session(runner, match), cfg.matches))  # list() re-raises a worker's bug
    return runner
