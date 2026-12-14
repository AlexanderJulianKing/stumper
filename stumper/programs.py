"""Declared programs: when a question asks what a program prints, the harness runs the program itself.

Why: a judge that traces a program by hand can make the same mistake as the target, and a correct key is then
lost. A run cannot be talked into a wrong answer.

The program is written by a tricker model and runs on the host, so it runs inside a macOS sandbox profile:
no network, no reads under /Users or in other agents' work folders, writes only in its own empty folder.
The tricker's own shell has the same limits; without this, a declared program would be a way out of them.

It is run twice, under two different language and time-zone settings. The two runs must end cleanly and
print the same thing, which catches a program whose output depends on chance, the clock or a machine setting.

Also here: the free check for encoded sound and pictures (rule E6).
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

from . import harness

SANDBOX = "/usr/bin/sandbox-exec"
TIMEOUT_SECONDS = 30
OUTPUT_LIMIT = 20_000

# name -> file the program is written to, command, whether the file goes in on stdin, what the tricker is told.
RUNTIMES = {
    "tex": {"file": "prog.tex", "cmd": ["tex", "-interaction=nonstopmode", "-no-shell-escape", "prog.tex"],
            "shown": "tex -interaction=nonstopmode -no-shell-escape FILE", "about": "Knuth's plain TeX",
            "probe": ("\\count1=6 \\multiply\\count1 by 7 \\message{RESULT \\the\\count1}\\bye", "42"),
            "version": ["tex", "--version"]},
    "python": {"file": "prog.py", "cmd": ["python3", "prog.py"], "shown": "python3 FILE", "about": "Python",
               "probe": ("print(6 * 7)", "42"), "version": ["python3", "--version"]},
    "node": {"file": "prog.js", "cmd": ["node", "prog.js"], "shown": "node FILE", "about": "Node.js",
             "probe": ("console.log(6 * 7)", "42"), "version": ["node", "--version"]},
    "r": {"file": "prog.R", "cmd": ["Rscript", "--vanilla", "prog.R"], "shown": "Rscript --vanilla FILE",
          "about": "R; print() puts \"[1] \" before a value, cat() does not",
          "probe": ("cat(6 * 7)", "42"), "version": ["Rscript", "--version"]},
    "sqlite": {"file": "prog.sql", "cmd": ["sqlite3", ":memory:"], "stdin": True,
               "shown": "sqlite3 :memory: < FILE", "about": "SQLite, default output mode",
               "probe": ("select 6 * 7;", "42"), "version": ["sqlite3", "--version"]},
    "ruby": {"file": "prog.rb", "cmd": ["ruby", "prog.rb"], "shown": "ruby FILE", "about": "Ruby",
             "probe": ("puts 6 * 7", "42"), "version": ["ruby", "--version"]},
    "perl": {"file": "prog.pl", "cmd": ["perl", "prog.pl"], "shown": "perl FILE", "about": "Perl",
             "probe": ('print 6 * 7, "\\n";', "42"), "version": ["perl", "-e", "print $^V"]},
    "awk": {"file": "prog.awk", "cmd": ["awk", "-f", "prog.awk"], "shown": "awk -f FILE",
            "about": "the macOS awk, not GNU awk", "probe": ("BEGIN { print 6 * 7 }", "42"),
            "version": ["awk", "--version"]},
    "bc": {"file": "prog.bc", "cmd": ["bc", "prog.bc"], "shown": "bc FILE", "about": "bc, without -l",
           "probe": ("6 * 7", "42"), "version": ["bc", "--version"]},
}
# Two settings a correct program must not notice.
SETTINGS = ({"LC_ALL": "C", "LANG": "C", "TZ": "UTC"},
            {"LC_ALL": "en_US.UTF-8", "LANG": "en_US.UTF-8", "TZ": "Asia/Tokyo"})

_available = None


def _path():
    """The same search path an agent's shell gets (harness.clean_shell_env): folders outside home only.
    So the harness and the target find the same `python3`, `tex` and so on."""
    return harness.clean_shell_env(os.environ.get("PATH", ""))["PATH"]


def _profile(workdir):
    quote = lambda p: '"' + str(p).replace("\\", "\\\\").replace('"', '\\"') + '"'
    root = harness.WORK_ROOT
    return "\n".join([
        "(version 1)", "(allow default)", "(deny network*)",
        '(deny file-read* (subpath "/Users"))', f"(deny file-read* (subpath {quote(root)}))",
        f"(deny file-read* (subpath {quote(harness.SHARED_SCRATCH)}))",
        # Node and Ruby look up the name of each parent folder; they may see that it exists, not what is in it.
        f'(allow file-read-metadata (literal "/Users") (literal {quote(root)}))',
        f"(allow file-read* (subpath {quote(workdir)}))",
        "(deny file-write*)",
        f'(allow file-write* (subpath {quote(workdir)}) (literal "/dev/null") (literal "/dev/stdout") '
        '(literal "/dev/stderr") (regex #"^/dev/tty") (regex #"^/dev/fd/"))'])


def _run_once(runtime, program, setting):
    """One sandboxed run in a fresh empty folder. Returns (output, problem); problem is None if it ended cleanly."""
    spec = RUNTIMES[runtime]
    work = harness.new_workdir("stumper_pg_")
    try:
        (work / harness.AGENT_TMP).mkdir(exist_ok=True)
        (work / spec["file"]).write_text(program if program.endswith("\n") else program + "\n", encoding="utf-8")
        (work / "profile.sb").write_text(_profile(work), encoding="utf-8")
        env = {"PATH": _path(), "HOME": str(work), "TMPDIR": str(work / harness.AGENT_TMP),
               "max_print_line": "1000", **setting}   # TeX otherwise breaks terminal lines at 79 characters
        cmd = harness.CPU_CLAMP + [SANDBOX, "-f", str(work / "profile.sb")] + spec["cmd"]
        source = open(work / spec["file"], encoding="utf-8") if spec.get("stdin") else subprocess.DEVNULL
        try:
            proc = subprocess.run(cmd, stdin=source, capture_output=True, text=True, errors="replace",
                                  timeout=TIMEOUT_SECONDS, cwd=work, env=env)
        except subprocess.TimeoutExpired:
            return "", f"the program did not finish in {TIMEOUT_SECONDS} seconds"
        except FileNotFoundError:
            return "", "the program could not be started on this machine"
        finally:
            if source is not subprocess.DEVNULL:
                source.close()
            harness.kill_leftovers(work)
        output = proc.stdout[:OUTPUT_LIMIT]
        if proc.returncode != 0:
            detail = (proc.stderr.strip() or output.strip())[-300:]
            return output, f"the program ended with an error (exit code {proc.returncode}): {detail}"
        return output, None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def extract(runtime, output, marker):
    """(answer, problem). With a marker: it must appear exactly once, and the answer is the rest of that line.
    TeX closes the file on the same line as a \\message, so a trailing " )" is TeX's, not the program's."""
    if marker is None:
        return output.strip(), None
    count = output.count(marker)
    if count != 1:
        return None, (f"the output marker {marker!r} appears {count} times in the program's output; it must appear "
                      "exactly once")
    rest = output.split(marker, 1)[1].splitlines()[0] if output.split(marker, 1)[1] else ""
    if runtime == "tex":
        rest = re.sub(r"[\s)]+$", "", rest)
    return rest.strip(), None


def available():
    """name -> {"shown", "about", "version"} for every runtime that works here, inside the sandbox, right now.
    Only these are offered to a tricker."""
    global _available
    if _available is None:
        found = {}
        for name, spec in RUNTIMES.items():
            if not shutil.which(spec["cmd"][0], path=_path()) or not Path(SANDBOX).exists():
                continue
            program, expected = spec["probe"]
            output, problem = _run_once(name, program, SETTINGS[0])
            answer = extract(name, output, "RESULT " if name == "tex" else None)[0]
            if problem or answer != expected:
                continue
            try:
                version = subprocess.run(spec["version"], capture_output=True, text=True, timeout=20,
                                         env={"PATH": _path()}, stdin=subprocess.DEVNULL)
                first = (version.stdout or version.stderr).strip().splitlines()[0].strip()
                if len(first) > 45:   # cut at a word, so the table shows no half-token
                    first = first[:45].rsplit(" ", 1)[0]
            except (OSError, subprocess.TimeoutExpired, IndexError):
                first = ""
            found[name] = {"shown": spec["shown"], "about": spec["about"], "version": first}
        _available = found
    return _available


def runtime_table():
    """The table shown to a tricker."""
    rows = [f"- \"{name}\": {info['about']}. Run as `{info['shown']}`. Installed: {info['version']}"
            for name, info in available().items()]
    return "\n".join(rows) if rows else "(no program can be run on this machine; leave \"program\" null)"


def run_declared(program, runtime, marker):
    """Run a declared program twice. Returns {"ok", "problem", "command", "output", "extracted"}."""
    out = {"ok": False, "problem": None, "command": None, "output": None, "extracted": None}
    if runtime not in available():
        out["problem"] = f'"runtime" must be one of: {", ".join(available()) or "(none available)"}'
        return out
    out["command"] = RUNTIMES[runtime]["shown"].replace("FILE", RUNTIMES[runtime]["file"])
    runs = []
    for setting in SETTINGS:
        output, problem = _run_once(runtime, program, setting)
        if problem:
            out["output"], out["problem"] = output, problem
            return out
        answer, problem = extract(runtime, output, marker)
        if problem:
            out["output"], out["problem"] = output, problem
            return out
        runs.append((output, answer))
    out["output"], out["extracted"] = runs[0]
    if runs[0][1] != runs[1][1]:
        out["problem"] = (f"two runs of the program printed different things ({runs[0][1]!r} and {runs[1][1]!r}); "
                          "its output must not depend on chance, the clock, the time zone or the language setting")
        return out
    out["ok"] = True
    return out


_B64_RUN = re.compile(r"[A-Za-z0-9+/=]{40,}")
_BRAILLE = re.compile(r"[⠀-⣿]")
_DATA_URI = re.compile(r"data:[a-z]+/[a-z0-9.+-]+;base64,", re.I)


def has_media(text):
    """A reason if the text carries encoded sound or pictures in an obvious form, else None (rule E6).
    Catches Base64 blocks and Braille-dot drawings. It does not catch
    every encoding; the fairness judges enforce E6 on the rest. A long number, a lower-case hex digest and a
    grid of symbols must pass, so a Base64 run has to mix capitals, small letters and digits."""
    if _DATA_URI.search(text):
        return "it contains a data: link with Base64 content"
    mixed = [run for run in _B64_RUN.findall(text)
             if re.search(r"[A-Z]", run) and re.search(r"[a-z]", run) and re.search(r"\d", run)]
    if sum(len(run) for run in mixed) >= 200:
        return "it contains a long Base64 block"
    if len(_BRAILLE.findall(text)) >= 20:
        return "it contains a drawing made of Braille-dot characters"
    return None
