"""Command line.

  python -m stumper naked-check --config config/opus_vs_opus.toml   # prove the harness runs are naked
  python -m stumper check       --config config/opus_vs_opus.toml   # is every agent signed in and answering?
  python -m stumper run         --config config/opus_vs_opus.toml --run-id my_run
  python -m stumper report      --run runs/my_run                   # rebuild report.md from the stored turns
  python -m stumper spots       --config config/opus_vs_opus.toml --run runs/my_run   # sort questions into weak spots
"""
import argparse
import datetime
import shutil
from pathlib import Path

from . import harness, nakedcheck, pipeline, programs, score, spots
from .config import load_config

CANARY_SOURCE = "canary file planted in the work folder"


def cmd_naked_check(args):
    cfg = load_config(args.config)
    all_ok, seen = True, set()
    # A judge is launched with its harness's web tools and everyone else without them, so each agent is checked
    # the way it will run: a judge must be offered the web tools, a player must not be.
    players = {m[k] for m in cfg.matches for k in ("tricker", "target")}
    runs = [(a, False) for a in cfg.agents.values() if a.id in players or a.id not in cfg.jurors]
    runs += [(a, True) for a in cfg.agents.values() if a.id in cfg.jurors]
    for a, web in runs:
        if (a.harness, a.model, web) in seen:
            continue
        seen.add((a.harness, a.model, web))
        naked = nakedcheck.capture_run(a.harness, a.model, naked=True, web=web)
        control = nakedcheck.capture_run(a.harness, a.model, naked=False)
        problems = []
        if not naked["model_requests"]:
            problems.append("no request was captured: " + naked["cli_tail"])
        if naked["leaked_files"]:
            problems.append(f"personal content reached the model: {naked['leaked_files']}")
        web_tools = harness.JUDGE_WEB_TOOLS.get(a.harness, set())
        extra = sorted(set(naked["tools"]) - harness.ALLOWED_TOOLS[a.harness] - (web_tools if web else set()))
        if extra:
            problems.append(f"unexpected tools offered: {extra}")
        missing = sorted(web_tools - set(naked["tools"])) if web else []
        note = ""
        if missing and a.harness == "codex":
            # Codex runs some models in code mode, where web search is added on OpenAI's side, so the capture
            # cannot show it. The launch flag is the same (web_search="live"), and a real judging call made
            # with it does search.
            note = f"web search is not visible in the capture for this model ({missing}); see the comment here"
        elif missing:
            problems.append(f"a judge was not offered its web tools {missing}")
        if CANARY_SOURCE not in control["leaked_files"]:
            problems.append("the control run did not show the planted file, so this check could not have seen a leak")
        all_ok &= not problems
        print(f"{'PASS' if not problems else 'FAIL'}  {a.harness} / {a.model}"
              f"{' as a judge with web search' if web else ''}: what the model is sent")
        print(f"      naked run:   tools {naked['tools']}; personal files found: {naked['leaked_files'] or 'none'}")
        print(f"      control run: {len(control['tools'])} tools; personal files found: "
              f"{ {k: v for k, v in control['leaked_files'].items()} or 'none'}")
        if note:
            print(f"      note: {note}")
        for p in problems:
            print(f"      problem: {p}")
    for h_name in sorted({a.harness for a in cfg.agents.values()} & set(harness.ALLOWED_TOOLS)):
        probe = nakedcheck.sandbox_probe_claude() if h_name == "claude_code" else nakedcheck.sandbox_probe_codex()
        text = probe["bash_probe"]
        problems = nakedcheck.probe_failures(text)
        if h_name == "claude_code" and "blockReadsOutsideWorkingDirectories" not in probe["read_tool_on_home_file"]:
            problems.append("the Read tool was not blocked on ~/CLAUDE.md: " + probe["read_tool_on_home_file"][:120])
        all_ok &= not problems
        print(f"{'PASS' if not problems else 'FAIL'}  {h_name}: what its shell can reach "
              "(home folder, personal config, network and the user's shell setup must be blocked; own folder, "
              "Python and the run tag must work)")
        for line in text.splitlines():
            if "=" in line and line[:2] in ("A_", "B_", "C_", "D_", "E_", "F_", "G_", "H_"):
                print(f"      {line}")
            elif line.startswith("I_tag="):
                print(f"      I_tag={'present' if len(line) > 6 else 'MISSING'}")
        for p in problems:
            print(f"      problem: {p}")
    return 0 if all_ok else 1


def cmd_check(args):
    cfg = load_config(args.config)
    for w in cfg.warnings():
        print(f"warning: {w}")
    all_ok = True
    for a in cfg.agents.values():
        workdir = harness.new_workdir("stumper_check_")
        try:
            r = harness.RUNNERS[a.harness](a, "Reply with the single word: pong", workdir, 300, "check", None)
        finally:
            shutil.rmtree(workdir, ignore_errors=True)
        all_ok &= not r.error
        if r.error:
            print(f"FAIL  {a.id:<18} {a.harness:<12} {r.error_kind}: {r.error[:200]}")
        else:
            print(f"ok    {a.id:<18} {a.harness:<12} {r.seconds:5.1f}s  -> {r.text.strip()[:40]!r}")
    found = programs.available()
    print(f"programs the harness can run in its sandbox ({len(found)} of {len(programs.RUNTIMES)}): "
          + ", ".join(f"{name} ({info['version']})" for name, info in found.items()))
    missing = sorted(set(programs.RUNTIMES) - set(found))
    if missing:
        print(f"warning: not available, so not offered to a tricker: {', '.join(missing)}")
    return 0 if all_ok else 1


def write_report(run_dir):
    _, markdown = score.build_report(run_dir)
    path = Path(run_dir) / "report.md"
    path.write_text(markdown, encoding="utf-8")
    return path, markdown


def cmd_run(args):
    cfg = load_config(args.config)
    for w in cfg.warnings():
        print(f"warning: {w}")
    run_dir = Path("runs") / (args.run_id or datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    pipeline.run(cfg, run_dir)
    path, markdown = write_report(run_dir)
    print("\n" + markdown + f"\n\nReport written to {path}")
    return 0


def cmd_report(args):
    path, markdown = write_report(args.run)
    print(markdown + f"\n\nReport written to {path}")
    return 0


def cmd_spots(args):
    """Have a judge sort each session's questions into families, then refresh the report."""
    for path in spots.label_run(load_config(args.config), args.run):
        print(f"Wrote {path}")
    path, _ = write_report(args.run)
    print(f"Report refreshed: {path}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="stumper", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, fn in (("naked-check", cmd_naked_check), ("check", cmd_check)):
        p = sub.add_parser(name); p.add_argument("--config", required=True); p.set_defaults(fn=fn)
    p = sub.add_parser("run"); p.add_argument("--config", required=True); p.add_argument("--run-id")
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("report"); p.add_argument("--run", required=True); p.set_defaults(fn=cmd_report)
    p = sub.add_parser("spots"); p.add_argument("--config", required=True); p.add_argument("--run", required=True)
    p.set_defaults(fn=cmd_spots)
    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
