"""Code-verifiable path: run the generator's own Python and compare its output with the answer key.

What this proves: the intended answer follows from the author's reading of the question.
What it does not prove: that the author's reading is the only reasonable one. The judges rule on that.

The code is written by a model, so it is contained two ways: a static check that allows only a
few standard-library imports and bans file, process and reflection access, then a separate
Python process with an empty environment, a CPU limit and a timeout. This is a guard against
mistakes and casual misuse. It is not a hardened sandbox.
"""
import ast
import subprocess
import sys
import tempfile
from pathlib import Path

from .grading import answers_match

ALLOWED_IMPORTS = {"math", "cmath", "itertools", "fractions", "collections", "functools", "decimal",
                   "statistics", "datetime", "calendar", "heapq", "bisect", "string", "re", "operator",
                   "array", "copy", "enum", "typing", "dataclasses", "numbers"}  # computation only: no files, processes or network
BANNED_NAMES = {"open", "exec", "eval", "compile", "__import__", "input", "globals", "locals", "vars",
                "getattr", "setattr", "delattr", "breakpoint", "exit", "quit", "help", "memoryview"}


def _blocked_reason(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            bad = [a.name for a in node.names if a.name.split(".")[0] not in ALLOWED_IMPORTS]
            if bad:
                return f"import not allowed: {bad[0]}"
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                return f"import not allowed: {node.module}"
        elif isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            return f"name not allowed: {node.id}"
        elif isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            return f"attribute not allowed: {node.attr}"
    return None


# The limits are set by a tiny shell wrapper, not by preexec_fn: turns are scored from worker
# threads, and preexec_fn is not safe to use from threads.
CHECK_TIMEOUT = 60   # seconds for the author's check program; a check that fails or times out refuses the file

LIMITED = 'ulimit -t "$1"; ulimit -f 2000; shift; exec "$@"'   # CPU seconds; files up to about 1 MB


def run_check(code, intended, answer_type, accepted=(), timeout=10):
    """Return {"status": none|pass|fail|blocked|error|timeout, "output": ..., "detail": ...}."""
    if not code or not str(code).strip():
        return {"status": "none", "output": None, "detail": "no verification code supplied"}
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"status": "error", "output": None, "detail": f"syntax error: {e.msg}"}
    reason = _blocked_reason(tree)
    if reason:
        return {"status": "blocked", "output": None, "detail": reason}
    with tempfile.TemporaryDirectory(prefix="stumper_code_") as tmp:
        script = Path(tmp) / "check.py"
        script.write_text(code, encoding="utf-8")
        try:
            proc = subprocess.run(["/bin/sh", "-c", LIMITED, "sh", str(timeout + 1), sys.executable, "-I", "-S",
                                   str(script)], capture_output=True, text=True, timeout=timeout, cwd=tmp, env={})
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "output": None, "detail": f"no result after {timeout}s"}
    if proc.returncode != 0:
        return {"status": "error", "output": None, "detail": proc.stderr.strip()[-300:]}
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    output = lines[-1][:200] if lines else ""
    ok = answers_match(output, intended, answer_type, accepted)
    return {"status": "pass" if ok else "fail", "output": output,
            "detail": "" if ok else f"code printed {output!r}, answer key says {intended!r}"}
