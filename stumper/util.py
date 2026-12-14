"""Small shared helpers: finding a JSON ruling in a reply, and JSONL storage."""
import json
import re
import threading
from pathlib import Path

_write_lock = threading.Lock()


def extract_json_with(text, key):
    """The last JSON object in the text that has `key`. An agent's final message may show other
    JSON first (code output, examples), so the ruling is the last object that looks like one."""
    found = None
    decoder = json.JSONDecoder()
    for m in re.finditer(r"\{", text or ""):
        try:
            obj, _ = decoder.raw_decode(text[m.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and key in obj:
            found = obj
    return found


def append_jsonl(path, record):
    with _write_lock:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path):
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
