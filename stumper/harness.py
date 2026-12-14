"""Native agent harnesses, launched "naked".

Each model runs inside the coding agent its own lab ships: Claude models in Claude Code, OpenAI
models in Codex. "Naked" means the harness as shipped, minus everything personal to this machine
(instruction files, memory, skills, plugins, MCP servers, hooks, settings) and minus the web.
The agent keeps the harness's own tools for running code and editing files in its work folder.
A judge is also given its harness's web search; the tricker and the target never are.

The work folder is always outside the home directory, because both harnesses walk up from the
work folder looking for instruction files, and ~/CLAUDE.md sits at the top of home.

Every flag below was checked by capturing the request the harness sends to its model
(`python -m stumper naked-check`). Change a flag only together with that check.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import uuid
import time
from dataclasses import dataclass, field
from pathlib import Path

HOME = Path.home().resolve()
# Every agent's work folder is made here. Both sandboxes deny reading this folder except the agent's own work
# folder, so no agent can read another's files. The name is short so that Claude Code's socket paths under each
# agent's TMPDIR stay under the length limit.
WORK_ROOT = Path("/private/tmp/stw")
# Claude Code keeps the scratch folder and task output of every session here, for all of the user's projects.
# Neither sandbox blocks it by default, so both are told to.
SHARED_SCRATCH = Path(f"/private/tmp/claude-{os.getuid()}")
KEEP_ENV = ("HOME", "PATH", "USER", "LOGNAME", "SHELL", "TERM", "LANG", "LC_ALL", "TMPDIR")

CLAUDE_TOOLS = "Bash,Read,Write,Edit,Glob,Grep"   # code and files only: no WebSearch, WebFetch, Agent, Skill
# Judges only: a judge may look a fact up, in authoritative sources. The search runs in the harness, not in the
# shell, so the shell sandbox below is the same for judges as for everyone else. The tricker and the target
# never get these.
JUDGE_WEB_TOOLS = {"claude_code": {"WebSearch", "WebFetch"}, "codex": {"web_search"}}


def claude_settings(workdir):
    """Settings passed with --settings. Key names are from the Claude Code docs (sandboxing,
    permissions); their effect is tested by naked-check, not assumed."""
    return {
        "autoMemoryEnabled": False,  # without this, a "# Memory" section points into ~/.claude
        # Shell commands run in Claude Code's own sandbox: no network, no reads under home except
        # the work folder, and the model cannot switch the sandbox off.
        "sandbox": {"enabled": True, "allowUnsandboxedCommands": False, "autoAllowBashIfSandboxed": True,
                    "failIfUnavailable": True,
                    "network": {"allowedDomains": [], "strictAllowlist": True},
                    "filesystem": {"denyRead": ["~/", str(WORK_ROOT), str(SHARED_SCRATCH)],
                                   "allowRead": [str(workdir)]}},
        # The Read/Write/Edit/Glob/Grep tools are not covered by the sandbox; these two keys are.
        "permissions": {"blockReadsOutsideWorkingDirectories": True, "blockWritesOutsideWorkingDirectories": True},
    }
# Codex features that reach outside the work folder or load personal add-ons.
CODEX_OFF = ["plugins", "apps", "browser_use", "browser_use_external", "computer_use", "image_generation",
             "hooks", "multi_agent", "skill_search", "tool_suggest", "goals"]
CODEX_NAKED = ["--ignore-user-config", "--ignore-rules",
               "-c", 'web_search="disabled"',
               "-c", "project_doc_max_bytes=0",               # no AGENTS.md, even one in the work folder
               "-c", "skills.include_instructions=false",     # no list of installed skills
               # Shell commands: read system files, nothing under home, write only the work folder,
               # no network. (Plain "workspace-write" lets commands read all of home.)
               "-c", f'permissions.naked.filesystem={{":root"="read", "{HOME}"="none", "{WORK_ROOT}"="none", '
                     f'"{SHARED_SCRATCH}"="none", '
                     '":project_roots"={"."="write"}}',
               "-c", 'default_permissions="naked"']

# Tools a naked run may offer the model. naked-check fails if anything else appears.
ALLOWED_TOOLS = {"claude_code": {"Bash", "Read", "Write", "Edit", "Glob", "Grep", "DeferredToolPlaceholder"},
                 "codex": {"exec_command", "write_stdin", "view_image", "request_user_input", "apply_patch",
                           "update_plan",
                           # Codex offers some models these instead: code-mode exec, sub-agents, a timer and
                           # async messages. None reaches the web or files outside the sandbox.
                           "exec", "sleep", "request_user_input_async", "send_message_to_user_async",
                           "spawn_agent", "send_message", "followup_task", "wait", "wait_agent", "interrupt_agent",
                           "list_agents", "list_agent_models"}}


@dataclass
class AgentResult:
    text: str = ""                                  # the agent's final message
    commands: list = field(default_factory=list)    # every shell command or file tool call it made
    # Token counts, split the way the labs bill them. The four input kinds do not overlap.
    input_tokens: int = 0            # input billed at the full price (not read from cache)
    cached_input_tokens: int = 0     # input read from the prompt cache (billed at a small fraction)
    cache_write_tokens: int = 0      # input written to a short-lived cache (Anthropic bills 1.25x)
    cache_write_1h_tokens: int = 0   # input written to a 1-hour cache (Anthropic bills 2x)
    output_tokens: int = 0           # includes reasoning tokens
    reported_cost_usd: float | None = None   # the harness's own cost figure, where it gives one
    seconds: float = 0.0
    error: str = ""                                 # non-empty if the run failed
    error_kind: str = ""                            # auth | timeout | cli
    finished: bool = False                          # the harness reported the end of the agent's turn


TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "cache_write_tokens", "cache_write_1h_tokens", "output_tokens")


def usage_of(result):
    """The billable token counts of one run, as a plain dict."""
    return {name: getattr(result, name) for name in TOKEN_FIELDS}


def outside_home(path):
    path = Path(path).resolve()
    return path != HOME and HOME not in path.parents


def new_workdir(prefix="stumper_", in_work_root=True):
    """A fresh, empty work folder outside the home directory, under WORK_ROOT unless in_work_root is False
    (for folders every agent must be able to read, such as the empty shell-startup folder)."""
    if in_work_root:
        WORK_ROOT.mkdir(mode=0o700, exist_ok=True)
        # A two-letter prefix keeps the path short: Claude Code ignores CLAUDE_CODE_TMPDIR, and falls back to a
        # shared /tmp/claude-<uid>, when the path is too long for its sockets (52 characters failed, 33 worked).
        short = prefix.replace("stumper_", "")[:2] + "_"
        return Path(tempfile.mkdtemp(prefix=short, dir=WORK_ROOT)).resolve()
    path = Path(tempfile.mkdtemp(prefix=prefix)).resolve()
    if not outside_home(path):  # TMPDIR was pointed inside home
        path = Path(tempfile.mkdtemp(prefix=prefix, dir="/private/tmp")).resolve()
    return path


AGENT_TMP = ".tmp"  # each agent's TMPDIR, inside its own work folder
TAG_VAR = "STUMPER_AGENT_RUN"  # every program an agent starts inherits it; kill_leftovers looks for it
_empty_zdotdir = None


def clean_shell_env(path):
    """Shell settings for an agent. Claude Code runs every command through a snapshot of the user's own
    shell setup, which would carry the user's PATH and aliases into the agent's shell. zsh with ZDOTDIR on
    an empty folder reads none of the user's startup files, and PATH keeps only folders outside home. Also a
    fresh tag for this run, so programs it leaves behind can be found wherever they run."""
    global _empty_zdotdir
    if _empty_zdotdir is None or not Path(_empty_zdotdir).is_dir():
        _empty_zdotdir = str(new_workdir("stumper_zdotdir_", in_work_root=False))
    keep = [p for p in path.split(":") if p and outside_home(p)]
    return {"SHELL": "/bin/zsh", "ZDOTDIR": _empty_zdotdir, "CLAUDE_CODE_SHELL": "/bin/zsh",
            "PATH": ":".join(keep) or "/usr/bin:/bin:/usr/sbin:/sbin", TAG_VAR: uuid.uuid4().hex}


def _exe(name):
    """The harness program's full path, found on the full PATH before home folders are dropped from it."""
    return shutil.which(name) or name


def build_command(harness, model, effort, workdir, naked=True, capture_url=None, web=False):
    """Return (argv, env) for one non-interactive agent run. The prompt goes in on stdin.
    naked=False exists only for the control run of naked-check, and capture_url only for its stand-in server.
    web=True adds the harness's web search, for a judge."""
    env = {k: v for k, v in os.environ.items() if k in KEEP_ENV}
    env.update(clean_shell_env(env.get("PATH", "")))
    # Each agent's own temp folder, inside its work folder: with one TMPDIR shared by every agent, a target
    # could read the scripts a tricker left there. Folders under it are removed with the work folder.
    tmp = Path(workdir) / AGENT_TMP
    if Path(workdir).is_dir():
        tmp.mkdir(exist_ok=True)
    env["TMPDIR"] = str(tmp)
    if harness == "claude_code":
        env["CLAUDE_CODE_TMPDIR"] = str(tmp)  # Claude Code's sandbox otherwise resets TMPDIR to a shared /tmp/claude-<uid>
        cmd = [_exe("claude"), "-p", "--model", model, "--output-format", "stream-json", "--verbose",
               "--no-session-persistence", "--strict-mcp-config"]
        if effort:
            cmd += ["--effort", effort]
        if naked:
            env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
            tools = CLAUDE_TOOLS + ("," + ",".join(sorted(JUDGE_WEB_TOOLS["claude_code"])) if web else "")
            cmd += ["--setting-sources", "", "--disable-slash-commands", "--tools", tools,
                    "--permission-mode", "bypassPermissions", "--settings", json.dumps(claude_settings(workdir))]
        if capture_url:
            env["ANTHROPIC_BASE_URL"], env["ANTHROPIC_API_KEY"] = capture_url, "capture-only"
        return cmd, env
    if harness == "codex":
        cmd = [_exe("codex"), "exec", "-m", model, "--skip-git-repo-check", "--ephemeral", "--json", "-C", str(workdir)]
        if effort:
            cmd += ["-c", f'model_reasoning_effort="{effort}"']
        if not naked:
            cmd += ["--sandbox", "workspace-write"]
        if naked:
            cmd += [('web_search="live"' if web and a == 'web_search="disabled"' else a) for a in CODEX_NAKED]
            for feature in CODEX_OFF:
                cmd += ["--disable", feature]
        if capture_url:
            env["STUMPER_CAPTURE_KEY"] = "capture-only"
            cmd += ["-c", 'model_provider="capture"', "-c", 'model_providers.capture.name="capture"',
                    "-c", f'model_providers.capture.base_url="{capture_url}/v1"',
                    "-c", 'model_providers.capture.wire_api="responses"',
                    "-c", 'model_providers.capture.env_key="STUMPER_CAPTURE_KEY"']
        return cmd + ["-"], env
    raise ValueError(f"unknown harness {harness!r}; known: claude_code, codex")


def _parse_codex(lines, result):
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        kind, item = event.get("type"), event.get("item") or {}
        if kind == "item.completed":
            if item.get("type") == "agent_message":
                result.text = item.get("text") or result.text
            elif item.get("type") != "reasoning":
                result.commands.append(str(item.get("command") or item.get("type"))[:2000])
        elif kind == "turn.completed":
            result.finished = True
            result.error = ""  # the turn finished; earlier "Reconnecting..." notices were not failures
            # Codex reports input_tokens INCLUDING the cached part, so the cached part is taken out.
            usage = event.get("usage") or {}
            cached = usage.get("cached_input_tokens", 0)
            result.input_tokens += usage.get("input_tokens", 0) - cached
            result.cached_input_tokens += cached
            result.cache_write_tokens += usage.get("cache_write_input_tokens", 0)
            result.output_tokens += usage.get("output_tokens", 0)
        elif kind in ("error", "turn.failed"):
            result.error = str(event.get("message") or event.get("error") or event)[:500]


def _parse_claude(lines, result):
    streamed = {}  # message id -> usage, for a run killed before its result event
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "assistant":
            message = event.get("message") or {}
            if message.get("usage"):
                seen = streamed.get(message.get("id"))
                if seen is None or message["usage"].get("output_tokens", 0) >= seen.get("output_tokens", 0):
                    streamed[message.get("id")] = message["usage"]
            for block in (event.get("message") or {}).get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    args = block.get("input") or {}
                    detail = args.get("command") or args.get("file_path") or args.get("pattern") or ""
                    result.commands.append(f"{block.get('name')}: {detail}"[:2000])
        elif event.get("type") == "result":
            result.finished = True
            result.text = str(event.get("result") or "")
            # Claude Code reports input_tokens EXCLUDING cache reads and cache writes.
            usage = event.get("usage") or {}
            result.input_tokens = usage.get("input_tokens", 0)
            result.cached_input_tokens = usage.get("cache_read_input_tokens", 0)
            by_ttl = usage.get("cache_creation") or {}
            result.cache_write_1h_tokens = by_ttl.get("ephemeral_1h_input_tokens", 0)
            result.cache_write_tokens = usage.get("cache_creation_input_tokens", 0) - result.cache_write_1h_tokens
            result.output_tokens = usage.get("output_tokens", 0)
            result.reported_cost_usd = event.get("total_cost_usd")
            if event.get("is_error"):
                result.error = result.text[:500] or "claude reported an error"
                result.text = ""
    if not result.finished and streamed:
        # Killed part-way: no result event, so sum each message's own usage once (the last streamed copy
        # has the most output tokens). An estimate: a message cut off mid-stream is counted as far as it got.
        for usage in streamed.values():
            by_ttl = usage.get("cache_creation") or {}
            result.input_tokens += usage.get("input_tokens", 0)
            result.cached_input_tokens += usage.get("cache_read_input_tokens", 0)
            result.cache_write_1h_tokens += by_ttl.get("ephemeral_1h_input_tokens", 0)
            result.cache_write_tokens += usage.get("cache_creation_input_tokens", 0) - by_ttl.get("ephemeral_1h_input_tokens", 0)
            result.output_tokens += usage.get("output_tokens", 0)


def kill_leftovers(workdir, tag=None):
    """Stop every program still running from a work folder; returns how many were stopped.

    Agents start programs (a compiled brute-force search, a Python script) that can outlive them:
    Codex runs each command in its own process group, so killing the agent at its time limit, or
    the agent simply moving on, leaves the program going, and over a long session they pile up.
    A program belongs to the folder if its working directory is inside it; work folders are made
    by this project for one agent each, so nothing else lives there.

    A program that changed folder is found by its run's tag instead. `tag` is the TAG_VAR value
    the agent was launched with. Limit, as
    tested: macOS hides the environment of Apple's own programs (sleep, zsh), so only those are missed;
    Python (both /usr/bin/python3 and python.org's) and compiled programs show it."""
    workdir = str(Path(workdir).resolve())
    found = set()
    try:
        listing = subprocess.run(["/usr/sbin/lsof", "-a", "-d", "cwd", "-u", str(os.getuid()), "-Fpn"],
                                 capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        listing = ""
    pid = None
    for line in listing.splitlines():
        if line.startswith("p"):
            pid = int(line[1:])
        elif line.startswith("n") and pid and (line[1:] == workdir or line[1:].startswith(workdir + "/")):
            found.add(pid)
    if tag:
        try:  # `ps -E` shows each of this user's programs with its environment
            table = subprocess.run(["/bin/ps", "-E", "-ww", "-o", "pid=,command=", "-U", str(os.getuid())],
                                   capture_output=True, text=True, timeout=60).stdout
        except (OSError, subprocess.TimeoutExpired):
            table = ""
        mark = re.compile(rf"(^|\s){TAG_VAR}={re.escape(tag)}(\s|$)")
        for row in table.splitlines():
            first, _, rest = row.strip().partition(" ")
            if first.isdigit() and mark.search(rest):
                found.add(int(first))
    stopped = 0
    for pid in found - {os.getpid()}:
        try:
            os.kill(pid, signal.SIGKILL)
            stopped += 1
        except (ProcessLookupError, PermissionError):
            pass
    return stopped


def _settle(result, stderr, returncode):
    """Decide whether a run that has ended failed. A run is good only if the harness reported the
    end of the agent's turn and there is a final message. An agent killed part-way has often
    written interim messages already, so having text is not enough."""
    if not result.error and not (result.finished and result.text):
        what = "no final message" if result.finished else "the agent ended before finishing its turn"
        result.error = stderr.strip() or f"{what} (exit code {returncode})"
    if result.error and not result.error_kind:
        signs = ("authenticat", "log in", "login", "logged in", "oauth", "401", "api key")
        result.error_kind = "auth" if any(s in result.error.lower() for s in signs) else "cli"


# Every agent, and every program it starts (children inherit it, even detached ones), runs under the macOS
# background QoS clamp: on Apple Silicon that work stays on the efficiency cores and yields
# to everything else. Why: a tricker may start many parallel searches and fill every core of the machine.
# Cost: agents run slower, and slower still when the machine is busy.
CPU_CLAMP = ["/usr/sbin/taskpolicy", "-c", "background"]


def run_cli_agent(spec, prompt, workdir, timeout, role, log_path=None, web=False):
    """Run one naked agent to completion. Its raw event stream is kept at log_path if given. web=True only for
    a judging call (pipeline.Runner.agent decides)."""
    workdir = Path(workdir).resolve()
    if not outside_home(workdir):
        raise ValueError(f"work folder {workdir} is inside the home directory; a harness could find CLAUDE.md there")
    cmd, env = build_command(spec.harness, spec.model, spec.effort, workdir, web=web)
    result, started = AgentResult(), time.time()
    log = Path(log_path) if log_path else Path(tempfile.mkstemp(prefix="stumper_log_")[1])
    with open(log, "w", encoding="utf-8") as out, tempfile.TemporaryFile("w+", encoding="utf-8") as err:
        try:
            proc = subprocess.Popen(CPU_CLAMP + cmd, stdin=subprocess.PIPE, stdout=out, stderr=err, text=True,
                                    cwd=workdir, env=env, start_new_session=True)
        except FileNotFoundError:
            result.error, result.error_kind = f"the `{cmd[0]}` command is not installed", "cli"
            return result
        try:
            proc.communicate(prompt, timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            result.error, result.error_kind = f"no result after {timeout}s", "timeout"
        kill_leftovers(workdir, tag=env.get(TAG_VAR))  # whatever the agent started stops with it
        err.seek(0)
        stderr = err.read()[-600:]
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    (_parse_claude if spec.harness == "claude_code" else _parse_codex)(lines, result)
    result.seconds = round(time.time() - started, 1)
    if not log_path:
        log.unlink(missing_ok=True)
    _settle(result, stderr, proc.returncode)
    return result


# harness name -> function(spec, prompt, workdir, timeout, role, log_path, web) -> AgentResult.
# Tests register a fake here. A new lab's harness is added here too, after it passes naked-check.
RUNNERS = {"claude_code": run_cli_agent, "codex": run_cli_agent}

_SUSPECT = re.compile(r"/Users/|~/|\$HOME|\.claude|\.codex|CLAUDE\.md|AGENTS\.md|curl |wget |https?://|ssh |nc ")


def audit(commands, workdir=None):
    """Commands worth a human look: anything that names the home folder, personal config, or the network."""
    own = str(workdir) if workdir else None
    return [c for c in commands if _SUSPECT.search(c.replace(own, "") if own else c)]
