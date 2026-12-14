"""The prompts page must show what the code sends."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_prompts_page_matches_the_code():
    """docs/prompts.md is generated from stumper/prompts.py. A reader who checks the wording there must be
    reading what the models are sent, so a prompt edit without a fresh page fails here."""
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "render_prompts.py"), "--check"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
