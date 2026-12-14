"""Run configuration: which agents exist, who tricks whom, and who judges."""
import dataclasses
import hashlib
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class AgentSpec:
    id: str                    # the name used in tables
    lab: str                   # who trained the model
    harness: str               # claude_code | codex  (the agent program the model runs in)
    model: str                 # the harness's model id
    effort: str | None = None  # reasoning effort, written out so the setting is published


@dataclass
class Config:
    agents: dict
    matches: list              # [{"tricker": agent id, "target": agent id}, ...]
    jurors: list
    turns: int = 100                  # turns in a session; each turn is one scored question
    field_cap: int = 5                # a field (see "Fields" in the rules) closes once it has this many hits, and a
                                      # question in a closed field is not a hit
    attempts_per_turn: int = 2        # tries the target gets; it tries again, starting fresh, only after a wrong
                                      # answer, and a turn can be a hit only if every try was wrong
    jury_feedback: str = "verdict"    # what the tricker sees of the judging: the "verdict" of each step only, or
                                      # each checker's and judge's "reasons" too
    run_timeout_minutes: int = 10     # one try by the target (rule E5 promises it 10 minutes)
    judge_timeout_minutes: int = 30   # one fairness ruling, field ruling or answer check
    key_check_timeout_minutes: int = 30   # one check of the answer key
    tricker_timeout_minutes: int = 2880   # the whole session
    concurrency: int = 2              # judge and target runs in parallel, across the whole run
    session_concurrency: int = 1      # trick sessions in parallel
    max_launches: int = 8             # how often one run may restart a tricker whose agent stopped or failed
    relaunch_pause_seconds: int = 60  # wait before restarting a tricker after a failure
    retry_pause_seconds: int = 20     # wait before retrying a judge or target run that failed
    prices: dict = field(default_factory=dict)  # model id -> US dollars per million tokens, by token kind
    rules_text: str = ""
    rules_version: str = ""

    def __post_init__(self):
        if self.jury_feedback not in ("verdict", "reasons"):
            raise ValueError(f"jury_feedback must be 'verdict' or 'reasons', not {self.jury_feedback!r}")
        if len(self.jurors) != 2:
            raise ValueError("the judging steps are written for exactly two judges")
        if self.attempts_per_turn < 1:
            raise ValueError("attempts_per_turn must be 1 or more")
        if self.field_cap < 1:
            raise ValueError("field_cap must be 1 or more")

    def warnings(self):
        out = []
        if len({self.agents[j].lab for j in self.jurors}) < 2:
            out.append("both judges come from one lab, so they share that lab's blind spots")
        for m in self.matches:
            if m["tricker"] in self.jurors:
                out.append(f"{m['tricker']} is a judge of its own questions")
        for m in self.matches:
            if self.agents[m["tricker"]].lab == self.agents[m["target"]].lab:
                out.append(f"{m['tricker']} and its target {m['target']} come from the same lab")
        return out

    def public(self):
        d = dataclasses.asdict(self)
        d.pop("rules_text")
        return d


def match_id(match):
    return f"{match['tricker']}__vs__{match['target']}"


def load_config(path):
    path = Path(path)
    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    run = dict(raw.get("run", {}))
    agents = {a["id"]: AgentSpec(**a) for a in raw.get("agents", [])}
    rules_file = Path(run.pop("rules_file", "rules/question_rules.md"))
    if not rules_file.exists():   # not found from the current folder: look beside the config, then one folder up
        rules_file = next((base / rules_file for base in (path.parent, path.parent.parent)
                           if (base / rules_file).exists()), rules_file)
    rules_text = rules_file.read_text(encoding="utf-8")
    version = f"{rules_text.splitlines()[0].lstrip('# ').strip()} [{hashlib.sha256(rules_text.encode()).hexdigest()[:8]}]"
    cfg = Config(agents=agents, matches=raw.get("matches", []), jurors=raw["roles"]["jurors"],
                 rules_text=rules_text, rules_version=version, prices=raw.get("prices", {}), **run)
    if "## Fields" not in rules_text:
        raise ValueError(f"{rules_file} has no '## Fields' section, so the judges would have no definition of a field")
    for name in [m[k] for m in cfg.matches for k in ("tricker", "target")] + cfg.jurors:
        if name not in agents:
            raise KeyError(f"{name!r} is used in a match or as a judge but is not defined under [[agents]]")
    return cfg
