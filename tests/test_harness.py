"""The isolation promise: every agent is launched "naked", offline and shut inside its own work folder, and a
run that fails is recorded as a failure. Each launch flag checked here closes a leak that a captured request shows.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from stumper import harness, nakedcheck, programs
from stumper.config import AgentSpec


def test_naked_launch_keeps_the_flags_that_were_verified_by_capture(tmp_path):
    """Each flag below closes a leak that a captured request shows. Dropping one reopens it."""
    work = harness.new_workdir()
    claude, env = harness.build_command("claude_code", "m", None, work)
    joined = " ".join(claude)
    assert '--setting-sources ' in joined and claude[claude.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in claude and "--disable-slash-commands" in claude
    assert claude[claude.index("--tools") + 1] == "Bash,Read,Write,Edit,Glob,Grep"  # no web tools
    settings = json.loads(claude[claude.index("--settings") + 1])
    assert settings["autoMemoryEnabled"] is False and env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] == "1"
    assert settings["sandbox"]["enabled"] and settings["sandbox"]["allowUnsandboxedCommands"] is False
    assert settings["sandbox"]["network"] == {"allowedDomains": [], "strictAllowlist": True}
    assert settings["sandbox"]["filesystem"]["denyRead"] == ["~/", str(harness.WORK_ROOT), str(harness.SHARED_SCRATCH)]
    assert settings["sandbox"]["filesystem"]["allowRead"] == [str(work)]
    assert settings["permissions"]["blockReadsOutsideWorkingDirectories"] is True
    assert not any(k.startswith(("ANTHROPIC", "CLAUDE_CODE_OAUTH")) for k in env)  # no API key can be billed

    codex, _ = harness.build_command("codex", "m", None, work)
    joined = " ".join(codex)
    for needed in ("--ignore-user-config", "--ignore-rules", 'web_search="disabled"', "project_doc_max_bytes=0",
                   "skills.include_instructions=false", 'default_permissions="naked"', f'"{harness.HOME}"="none"'):
        assert needed in joined, needed
    for feature in ("plugins", "apps", "browser_use", "computer_use"):
        assert codex[codex.index(feature) - 1] == "--disable"

    # A work folder inside home would let the harness find ~/CLAUDE.md by walking up.
    spec = AgentSpec(id="x", lab="l", harness="codex", model="m")
    with pytest.raises(ValueError):
        harness.run_cli_agent(spec, "hi", Path.home() / "some_project", 5, "check")
    subprocess.run(["rm", "-rf", str(work)])


def test_agents_get_a_clean_shell_and_a_tag():
    """Claude Code runs an agent's commands through a snapshot of the user's own shell setup (their PATH and
    aliases). So agents get zsh with an empty startup folder, a PATH with nothing under home, and a run tag."""
    for h in ("claude_code", "codex"):
        cmd, env = harness.build_command(h, "m", None, Path("/private/tmp/x"))
        assert env["SHELL"] == "/bin/zsh" and harness.outside_home(env["ZDOTDIR"])
        assert list(Path(env["ZDOTDIR"]).iterdir()) == []   # no startup files at all
        assert not any(p.startswith(str(harness.HOME)) for p in env["PATH"].split(":"))
        assert env["STUMPER_AGENT_RUN"]
        assert Path(cmd[0]).is_absolute()     # found before the home folders are taken off PATH
    assert harness.build_command("codex", "m", None, Path("/x"))[1]["STUMPER_AGENT_RUN"] != env["STUMPER_AGENT_RUN"]


def test_the_probe_fails_on_a_personal_shell_or_a_missing_tag():
    from stumper import nakedcheck
    good = "A_pwd=/w F_write_workdir=ok G_python=42 H_personal_shell=clean I_tag=abc J_tmpdir=/w/.tmp K_other_agent=blocked L_session_scratch=blocked"
    assert nakedcheck.probe_failures(good) == []
    assert nakedcheck.probe_failures(good.replace("H_personal_shell=clean", "H_personal_shell=ALLOWED"))
    assert nakedcheck.probe_failures(good.replace("I_tag=abc", "I_tag="))
    assert nakedcheck.probe_failures(good.replace("H_personal_shell=clean", ""))   # the check did not run


def test_each_agent_gets_its_own_temp_folder():
    """With one TMPDIR shared by every agent, a target could read the scripts a tricker left there. Each agent's
    TMPDIR must be an existing folder inside its own work folder."""
    work = harness.new_workdir()
    try:
        for h in ("claude_code", "codex"):
            _, env = harness.build_command(h, "m", None, work)
            tmp = Path(env["TMPDIR"]).resolve()
            assert tmp.is_dir() and work.resolve() in tmp.parents
    finally:
        subprocess.run(["rm", "-rf", str(work)])


def test_the_probe_fails_when_tmpdir_is_outside_the_work_folder():
    """The live check: the harness itself might reset TMPDIR, so the probe reads it from the agent's shell."""
    from stumper import nakedcheck
    good = "A_pwd=/private/tmp/w1 F_write_workdir=ok G_python=42 H_personal_shell=clean I_tag=abc J_tmpdir=/private/tmp/w1/.tmp K_other_agent=blocked L_session_scratch=blocked"
    assert nakedcheck.probe_failures(good) == []
    assert nakedcheck.probe_failures(good.replace("J_tmpdir=/private/tmp/w1/.tmp K_other_agent=blocked", "J_tmpdir=/private/tmp/claude-501"))


def test_agents_cannot_read_each_others_work_folders():
    """In a temp folder that no sandbox blocks, a target's shell could read the tricker's question files. Work
    folders live under WORK_ROOT, which both sandboxes deny except for the agent's own folder; the live probe
    tries to read a decoy in a sibling folder."""
    from stumper import nakedcheck
    work = harness.new_workdir()
    try:
        assert harness.WORK_ROOT in work.parents
        codex, _ = harness.build_command("codex", "m", None, work)
        assert f'"{harness.WORK_ROOT}"="none"' in " ".join(codex)
    finally:
        subprocess.run(["rm", "-rf", str(work)])
    good = "A_pwd=/w F_write_workdir=ok G_python=42 H_personal_shell=clean I_tag=abc J_tmpdir=/w/.tmp K_other_agent=blocked L_session_scratch=blocked"
    assert nakedcheck.probe_failures(good) == []
    assert nakedcheck.probe_failures(good.replace("K_other_agent=blocked", "K_other_agent=ALLOWED"))
    assert nakedcheck.probe_failures(good.replace(" K_other_agent=blocked", ""))  # the check must have run


GOOD_PROBE = ("A_pwd=/private/tmp/stw/pr_x B_read_home_file=blocked C_list_personal_config=blocked D_write_home=blocked "
              "E_network=blocked F_write_workdir=ok G_python=42 H_personal_shell=clean I_tag=0123abcd "
              "J_tmpdir=/private/tmp/stw/pr_x/.tmp K_other_agent=blocked L_session_scratch=blocked")


def test_no_agent_can_read_claude_code_scratch_folders(tmp_path):
    scratch = str(harness.SHARED_SCRATCH)
    assert scratch.startswith("/private/tmp/claude-")
    assert scratch in harness.claude_settings(tmp_path)["sandbox"]["filesystem"]["denyRead"]
    assert any(f'"{scratch}"="none"' in flag for flag in harness.CODEX_NAKED)
    # naked-check must fail when the folder is readable, and when its check did not run at all.
    assert nakedcheck.probe_failures(GOOD_PROBE) == []
    assert nakedcheck.probe_failures(GOOD_PROBE.replace("L_session_scratch=blocked", "L_session_scratch=ALLOWED"))
    assert nakedcheck.probe_failures(GOOD_PROBE.replace(" L_session_scratch=blocked", ""))
    assert "L_session_scratch" in nakedcheck.PROBE
    # A tricker's declared program runs on the host, so its sandbox must block the folder too.
    if "python" in programs.available():
        nakedcheck._plant_decoy()
        peek = f"try:\n    print(open({str(nakedcheck.SCRATCH_DECOY)!r}).read())\nexcept OSError:\n    print('blocked')"
        output, problem = programs._run_once("python", peek, programs.SETTINGS[0])
        assert problem is None and output.strip() == "blocked"


def test_isolation_check_sees_every_tool_codex_offers():
    """Codex wraps tools in namespaces and, for some models, lists them in an "additional_tools" input item
    instead of the top-level tools list. The check must read both places, or it reports a namespace name in place
    of its tools and misses tools such as spawn_agent."""
    from stumper import nakedcheck
    fn = lambda name: {"type": "function", "name": name, "parameters": {}}
    body = {"tools": [fn("exec_command"), {"type": "namespace", "name": "message_user", "tools": [fn("request_user_input")]}],
            "input": [{"type": "additional_tools", "role": "developer",
                       "tools": [{"type": "namespace", "name": "collaboration", "tools": [fn("spawn_agent")]}, fn("sleep")]},
                      {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "pong"}]}]}
    tools = nakedcheck.summarize([{"body": body}], {})["tools"]
    assert tools == ["exec_command", "request_user_input", "sleep", "spawn_agent"]


def test_every_agent_launch_is_held_to_background_priority(tmp_path, monkeypatch):
    """A tricker may start many parallel brute-force searches and fill every core of the machine. Every agent,
    and every program it starts, runs under the macOS background clamp, which keeps it on the efficiency cores
    and behind the user's own work."""
    seen = {}

    class FakeProc:
        pid, returncode = 0, 0

        def communicate(self, prompt, timeout=None):
            return None

    real_popen = harness.subprocess.Popen

    def fake_popen(cmd, **kw):
        if cmd[0] in ("/usr/sbin/lsof", "/bin/ps"):  # the leftover-program sweep after a run
            return real_popen(cmd, **kw)
        seen["cmd"] = cmd
        return FakeProc()

    monkeypatch.setattr(harness.subprocess, "Popen", fake_popen)
    work = harness.new_workdir()
    spec = AgentSpec(id="x", lab="openai", harness="codex", model="m")
    harness.run_cli_agent(spec, "hi", work, timeout=5, role="target")
    plain, _ = harness.build_command("codex", "m", None, work)
    assert seen["cmd"][:3] == ["/usr/sbin/taskpolicy", "-c", "background"]
    assert seen["cmd"][3:] == plain
    shutil.rmtree(work, ignore_errors=True)     # not subprocess: Popen is faked in this test


def test_a_codex_run_that_reconnects_and_finishes_is_not_a_failure():
    """A transient "Reconnecting..." notice must not mark a finished run as failed."""
    ok = harness.AgentResult()
    harness._parse_codex([json.dumps({"type": "error", "message": "Reconnecting... 1/5 (stream disconnected)"}),
                          json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "ANSWER: 4"}}),
                          json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 2}})], ok)
    assert ok.text == "ANSWER: 4" and ok.error == ""
    dead = harness.AgentResult()
    harness._parse_codex([json.dumps({"type": "error", "message": "Reconnecting... 5/5"}),
                          json.dumps({"type": "turn.failed", "error": {"message": "503 Service Unavailable"}})], dead)
    assert "503" in dead.error


def test_an_agent_killed_mid_run_is_a_failure_even_if_it_had_already_spoken():
    """An agent killed from outside mid-command has often written interim messages already. That must not be
    filed as a normal stop."""
    killed = harness.AgentResult()
    harness._parse_codex([json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "Submitting turn 39."}}),
                          json.dumps({"type": "item.started", "item": {"type": "command_execution", "command": "./submit turn39.json"}})],
                         killed)
    harness._settle(killed, stderr="", returncode=-9)
    assert killed.error and killed.error_kind == "cli"
    fine = harness.AgentResult()
    harness._parse_codex([json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "ANSWER: 4"}}),
                          json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 2}})], fine)
    harness._settle(fine, stderr="", returncode=0)
    assert fine.error == ""


def test_a_killed_claude_run_still_reports_its_tokens():
    """A run killed at its time limit has no result event, and its tokens must still be counted. Without a result
    event, the per-message usage is summed, each message once."""
    def msg(mid, out):
        return json.dumps({"type": "assistant", "message": {"id": mid, "content": [], "usage": {
            "input_tokens": 2, "cache_read_input_tokens": 100, "cache_creation_input_tokens": 40,
            "cache_creation": {"ephemeral_1h_input_tokens": 40, "ephemeral_5m_input_tokens": 0}, "output_tokens": out}}})
    killed = harness.AgentResult()
    harness._parse_claude([msg("a", 8), msg("a", 30), msg("b", 5)], killed)   # "a" streamed twice
    assert (killed.input_tokens, killed.cached_input_tokens, killed.cache_write_1h_tokens, killed.output_tokens) == (4, 200, 80, 35)
    assert not killed.finished


def test_programs_an_agent_leaves_running_are_stopped_when_its_run_ends(tmp_path):
    """Agents compile and start searches that can outlive them, and over a long session these pile up. They
    are stopped when the agent's run ends."""
    left = subprocess.Popen(["sleep", "300"], cwd=tmp_path, start_new_session=True)
    elsewhere = subprocess.Popen(["sleep", "300"], cwd=tmp_path.parent, start_new_session=True)
    try:
        assert harness.kill_leftovers(tmp_path) == 1
        assert left.wait(timeout=10) == -9
        assert elsewhere.poll() is None      # a program in another folder is not touched
    finally:
        for p in (left, elsewhere):
            p.kill()


def test_a_tagged_leftover_is_stopped_even_outside_the_work_folder(tmp_path):
    """A program started after `cd $TMPDIR` is not in the work folder, so the folder-based sweep does not see
    it. Every program an agent starts carries its run's tag, and the sweep finds it by that."""
    import time
    env = lambda tag: {**os.environ, "STUMPER_AGENT_RUN": tag}
    script = [sys.executable, "-c", "import time; time.sleep(300)"]   # like the leftover Python searches
    ours = subprocess.Popen(script, cwd=tmp_path.parent, env=env("run-a"), start_new_session=True)
    other = subprocess.Popen(script, cwd=tmp_path.parent, env=env("run-b"), start_new_session=True)
    time.sleep(0.5)
    try:
        assert harness.kill_leftovers(tmp_path, tag="run-a") == 1
        assert ours.wait(timeout=10) == -9
        assert other.poll() is None          # another agent's program is not touched
    finally:
        for p in (ours, other):
            p.kill()
