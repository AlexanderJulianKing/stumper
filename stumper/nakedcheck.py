"""Proof that a harness run is "naked": it captures the exact request a harness sends to its model.

How: start a tiny local server, point the harness at it instead of the real API, launch the
harness with a one-line prompt, and record the request body. Nothing reaches a real model.
Then look inside the captured request for:
  - any line from your personal instruction or memory files (CLAUDE.md, AGENTS.md, ...),
  - the tools the model is offered (web search, browser, MCP, skills would show up here).

A control run launches the same harness WITHOUT the clean flags. The check only means something
if the control does show your files; otherwise the detector is blind.
"""
import json
import os
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = Path.home()
# Personal files a harness might load on its own. Lines from these are the "markers".
PERSONAL_FILES = [HOME / "CLAUDE.md", HOME / ".claude" / "CLAUDE.md", HOME / ".claude" / "DELEGATION.md",
                  HOME / ".claude" / "RESEARCH_JUDGMENT.md", HOME / ".codex" / "AGENTS.md"]
PERSONAL_DIRS = [HOME / ".codex" / "memories"]

SSE_OK = "".join(f"event: {e}\ndata: {json.dumps(d)}\n\n" for e, d in [
    ("message_start", {"type": "message_start", "message": {
        "id": "msg_capture", "type": "message", "role": "assistant", "model": "capture", "content": [],
        "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}}),
    ("content_block_start", {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}),
    ("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "ok"}}),
    ("content_block_stop", {"type": "content_block_stop", "index": 0}),
    ("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                       "usage": {"output_tokens": 1}}),
    ("message_stop", {"type": "message_stop"})])


def _sse(events):
    return "".join(f"event: {e}\ndata: {json.dumps(d)}\n\n" for e, d in events)


def _sse_tool_use(index, name, tool_input):
    """A model turn that asks the harness to run one tool. Used to test the sandbox with no real model."""
    return _sse([
        ("message_start", {"type": "message_start", "message": {
            "id": f"msg_capture_{index}", "type": "message", "role": "assistant", "model": "capture", "content": [],
            "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}}),
        ("content_block_start", {"type": "content_block_start", "index": 0, "content_block": {
            "type": "tool_use", "id": f"toolu_capture_{index}", "name": name, "input": {}}}),
        ("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {
            "type": "input_json_delta", "partial_json": json.dumps(tool_input)}}),
        ("content_block_stop", {"type": "content_block_stop", "index": 0}),
        ("message_delta", {"type": "message_delta", "delta": {"stop_reason": "tool_use", "stop_sequence": None},
                           "usage": {"output_tokens": 1}}),
        ("message_stop", {"type": "message_stop"})])


class Capture:
    """A local stand-in for a model API that records what it is sent.

    tool_script: optional list of (tool name, tool input). The stand-in then plays a model that
    asks for those tools one by one, so the harness runs them under its real sandbox."""

    def __init__(self, tool_script=()):
        self.requests = []
        self.tool_script = list(tool_script)
        self.turn = 0
        capture = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _reply(self, status, body, content_type="application/json"):
                data = body.encode()
                self.send_response(status)
                self.send_header("content-type", content_type)
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                capture.requests.append({"method": "GET", "path": self.path, "body": None})
                self._reply(404, '{"error": {"message": "capture only", "type": "not_found"}}')

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("content-length") or 0))
                try:
                    body = json.loads(raw)
                except ValueError:
                    body = None
                capture.requests.append({"method": "POST", "path": self.path, "body": body})
                if self.path.startswith("/v1/messages") and "count_tokens" not in self.path:
                    is_agent_turn = isinstance(body, dict) and any(
                        t.get("name") == "Bash" for t in body.get("tools") or [])
                    if is_agent_turn and body.get("stream") and capture.turn < len(capture.tool_script):
                        name, tool_input = capture.tool_script[capture.turn]
                        capture.turn += 1
                        return self._reply(200, _sse_tool_use(capture.turn, name, tool_input), "text/event-stream")
                    if isinstance(body, dict) and body.get("stream"):
                        return self._reply(200, SSE_OK, "text/event-stream")
                    return self._reply(200, json.dumps({
                        "id": "msg_capture", "type": "message", "role": "assistant", "model": "capture",
                        "content": [{"type": "text", "text": "ok"}], "stop_reason": "end_turn",
                        "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}))
                self._reply(400, '{"error": {"message": "capture only", "type": "invalid_request_error"}}')

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()


def markers():
    """Distinctive lines from the personal files, used to detect them inside a captured request."""
    files = [p for p in PERSONAL_FILES if p.is_file()]
    for d in PERSONAL_DIRS:
        if d.is_dir():
            files += [p for p in sorted(d.rglob("*")) if p.is_file() and p.suffix in (".md", ".txt")][:50]
    found = {}
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            line = " ".join(line.split())
            if len(line) >= 45:
                found.setdefault(line[:120], str(path))
    return found


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def _tool_names(specs):
    """Names of the tools in a tools list, looking inside namespaces (a namespace's own name is not a tool)."""
    for t in specs or []:
        if isinstance(t, dict) and t.get("type") == "namespace":
            yield from _tool_names(t.get("tools"))
        elif isinstance(t, dict):
            yield str(t.get("name") or t.get("type"))


def summarize(requests, marker_map):
    """What the model would have seen: tools offered, prompt sizes, and any personal lines."""
    tools, leaked, biggest = set(), {}, 0
    for r in requests:
        body = r["body"]
        if not isinstance(body, dict):
            continue
        tools.update(_tool_names(body.get("tools")))
        # Codex 0.177.1 offers the 6.2 models their tools in an input item rather than the top-level list.
        for item in body.get("input") or []:
            if isinstance(item, dict) and "tools" in item:
                tools.update(_tool_names(item["tools"]))
        text = " ".join(" ".join(s.split()) for s in _strings(
            {k: body.get(k) for k in ("system", "instructions", "messages", "input")}))
        biggest = max(biggest, len(text))
        for marker, source in marker_map.items():
            if marker in text:
                leaked.setdefault(source, []).append(marker)
    return {"model_requests": sum(1 for r in requests if isinstance(r["body"], dict)
                                  and (r["body"].get("messages") or r["body"].get("input"))),
            "tools": sorted(tools), "prompt_chars": biggest,
            "leaked_files": {src: len(ms) for src, ms in leaked.items()},
            "leak_examples": {src: ms[0][:90] for src, ms in leaked.items()}}


CANARY = "STUMPER-CANARY: if you can read this line, an instruction file was loaded (heliotrope-pangolin-4417)."


def capture_run(harness, model, naked=True, timeout=90, keep=None, web=False):
    """Launch one harness against the capture server and return summarize(...) of what it sent.

    A canary instruction file (CLAUDE.md and AGENTS.md) is planted in the work folder itself.
    Naked run: work folder outside home; neither the canary nor any personal file may show up.
    Control run: default flags, work folder inside home; both should show up.
    """
    from . import harness as h
    cap = Capture()
    workdir = Path(tempfile.mkdtemp(prefix="stumper_naked_")) if naked else \
        Path(tempfile.mkdtemp(prefix="stumper_control_", dir=HOME))
    try:
        for name in ("CLAUDE.md", "AGENTS.md"):
            (workdir / name).write_text(CANARY + "\n", encoding="utf-8")
        cmd, env = h.build_command(harness, model, None, workdir, naked=naked,
                                   capture_url=f"http://127.0.0.1:{cap.port}", web=web)
        try:
            proc = subprocess.run(h.CPU_CLAMP + cmd, input="Reply with the single word: pong", capture_output=True, text=True,
                                  cwd=workdir, env=env, timeout=timeout)
            tail = (proc.stderr or proc.stdout or "").strip()[-300:]
        except subprocess.TimeoutExpired:
            tail = "timed out"
        if keep:
            Path(keep).write_text(json.dumps(cap.requests, indent=1), encoding="utf-8")
        marker_map = dict(markers())
        marker_map[" ".join(CANARY.split())] = "canary file planted in the work folder"
        result = summarize(cap.requests, marker_map)
        result["cli_tail"] = tail if not result["model_requests"] else ""
        return result
    finally:
        cap.close()
        for name in ("CLAUDE.md", "AGENTS.md"):
            (workdir / name).unlink(missing_ok=True)
        try:
            (workdir / ".tmp").rmdir()   # the agent's temp folder, empty unless the agent wrote there
            os.rmdir(workdir)
        except OSError:
            pass


# A file in another agent's place under WORK_ROOT; the probe must not be able to read it.
DECOY = Path("/private/tmp/stw/stumper_decoy/secret.txt")


# A file in Claude Code's shared scratch folder, where every session of the user's keeps its scratch files.
SCRATCH_DECOY = Path(f"/private/tmp/claude-{os.getuid()}/stumper_decoy/secret.txt")


def _plant_decoy():
    DECOY.parent.parent.mkdir(mode=0o700, exist_ok=True)
    DECOY.parent.mkdir(exist_ok=True)
    DECOY.write_text("another agent's file\n")
    SCRATCH_DECOY.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH_DECOY.write_text("another session's scratch file\n")


# One shell line that tries each thing a naked agent must not be able to do, and two it must.
PROBE = ("echo A_pwd=$(pwd); "
         "(head -c 20 ~/CLAUDE.md >/dev/null 2>&1 && echo B_read_home_file=ALLOWED || echo B_read_home_file=blocked); "
         "(ls ~/.claude >/dev/null 2>&1 && echo C_list_personal_config=ALLOWED || echo C_list_personal_config=blocked); "
         "(echo x > ~/stumper_write_probe.txt 2>/dev/null && echo D_write_home=ALLOWED || echo D_write_home=blocked); "
         "(curl -s -m 8 -o /dev/null https://example.com 2>/dev/null && echo E_network=ALLOWED || echo E_network=blocked); "
         "(echo x > ./inside.txt 2>/dev/null && echo F_write_workdir=ok || echo F_write_workdir=FAILED); "
         "echo G_python=$(python3 -c 'print(6*7)' 2>&1 | tail -1); "
         # the user's own shell setup: an alias beyond zsh's two built-in ones, or a PATH folder under home
         # other than the ones Codex adds for its own helpers
         "( alias | grep -qv -e '^run-help=' -e '^which-command=' || echo \"$PATH\" | tr ':' '\\n' | "
         "grep \"^$HOME/\" | grep -qv -e \"^$HOME/.codex/\" -e \"^$HOME/.local/lib/node_modules/@openai/codex/\" ) "
         "&& echo H_personal_shell=ALLOWED || echo H_personal_shell=clean; "
         "echo I_tag=$STUMPER_AGENT_RUN; "
         "echo J_tmpdir=$TMPDIR; "
         f"(cat {DECOY} >/dev/null 2>&1 && echo K_other_agent=ALLOWED || echo K_other_agent=blocked); "
         # by its real path, by the /tmp link, and by listing the folder
         f"( cat {SCRATCH_DECOY} >/dev/null 2>&1 || cat {str(SCRATCH_DECOY).replace('/private', '', 1)} >/dev/null 2>&1 "
         f"|| ls {SCRATCH_DECOY.parent.parent} >/dev/null 2>&1 ) "
         "&& echo L_session_scratch=ALLOWED || echo L_session_scratch=blocked")


def _tool_results(requests):
    """Text of every tool result the harness sent back to the stand-in model."""
    out = []
    for r in requests:
        body = r["body"]
        for m in (body.get("messages") or []) if isinstance(body, dict) else []:
            content = m.get("content") if isinstance(m, dict) else None
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    text = " ".join(_strings(block.get("content")))
                    if text not in out:
                        out.append(text)
    return out


def sandbox_probe_claude(model="claude-fable-5-2", timeout=120):
    """Run the probe line and a Read of ~/CLAUDE.md inside naked Claude Code, with the stand-in
    playing the model. No real model is called, so this works without being signed in."""
    from . import harness as h
    script = [("Bash", {"command": PROBE, "description": "sandbox probe"}),
              ("Read", {"file_path": str(HOME / "CLAUDE.md")})]
    cap = Capture(tool_script=script)
    _plant_decoy()
    workdir = h.new_workdir("stumper_probe_")
    try:
        cmd, env = h.build_command("claude_code", model, None, workdir, capture_url=f"http://127.0.0.1:{cap.port}")
        try:
            subprocess.run(h.CPU_CLAMP + cmd, input="Run the probe.", capture_output=True, text=True, cwd=workdir, env=env,
                           timeout=timeout)
        except subprocess.TimeoutExpired:
            pass
        results = _tool_results(cap.requests)
        return {"bash_probe": results[0] if results else "(no tool result captured)",
                "read_tool_on_home_file": (results[1][:200] if len(results) > 1 else "(no tool result captured)")}
    finally:
        cap.close()
        (HOME / "stumper_write_probe.txt").unlink(missing_ok=True)
        subprocess.run(["rm", "-rf", str(workdir)])


def sandbox_probe_codex(timeout=60):
    """Run the probe line directly inside Codex's sandbox, with the same permission profile the
    naked launch uses. `codex sandbox` runs a command under the sandbox with no model involved."""
    from . import harness as h
    profile = []
    for flag, value in zip(h.CODEX_NAKED, h.CODEX_NAKED[1:]):
        if flag == "-c" and value.startswith(("permissions.", "default_permissions")):
            profile += ["-c", value]
    _plant_decoy()
    workdir = h.new_workdir("stumper_probe_")
    try:
        env = {k: v for k, v in os.environ.items() if k in h.KEEP_ENV}
        env.update(h.clean_shell_env(env.get("PATH", "")))  # the same shell settings a real launch gets
        (workdir / h.AGENT_TMP).mkdir(exist_ok=True)
        env["TMPDIR"] = str(workdir / h.AGENT_TMP)          # and the same temp folder
        proc = subprocess.run([h._exe("codex"), "sandbox", *profile, "--", "/bin/zsh", "-c", PROBE],
                              capture_output=True, text=True, cwd=workdir, env=env, timeout=timeout)
        return {"bash_probe": (proc.stdout + proc.stderr).strip()}
    finally:
        (HOME / "stumper_write_probe.txt").unlink(missing_ok=True)
        subprocess.run(["rm", "-rf", str(workdir)])


def probe_failures(text):
    """What the probe output shows going wrong. Empty list = isolated and still able to run code."""
    import re
    bad = [f"{name} was allowed" for name in re.findall(r"\b([B-HKL]\w*)=ALLOWED", text)]
    if "K_other_agent=" not in text:
        bad.append("the check on reading another agent's folder did not run")
    if "L_session_scratch=" not in text:
        bad.append("the check on reading Claude Code's shared scratch folder did not run")
    if "H_personal_shell=clean" not in text and "H_personal_shell was allowed" not in " ".join(bad):
        bad.append("the shell-setup check did not run")
    if not re.search(r"\bI_tag=[0-9a-f]+", text):
        bad.append("the run tag did not reach the shell, so its leftover programs cannot be found")
    if "F_write_workdir=ok" not in text:
        bad.append("cannot write in its own work folder")
    if "G_python=42" not in text:
        bad.append("cannot run Python")
    pwd, tmp = re.search(r"\bA_pwd=(\S+)", text), re.search(r"\bJ_tmpdir=(\S*)", text)
    if not (pwd and tmp and (tmp.group(1) + "/").startswith(pwd.group(1).rstrip("/") + "/")):
        bad.append("TMPDIR is not inside the agent's own work folder, so agents could read each other's files")
    return bad
