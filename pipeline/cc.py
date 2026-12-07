"""Python client for ChatCut Desktop tools via the official CLI (works when the native MCP link is down).

    from cc import call
    res = call("preview_timeline", {"projectId": P, "views": ["timeline"]})   # -> parsed JSON (or text)

Args always go through a temp file (no shell quoting issues with paths like D:\\Hirthick's_vision).
"""
import json
import subprocess
import tempfile
from pathlib import Path


def call(tool: str, args: dict, timeout: int = 300):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(args, f)
        path = f.name
    try:
        r = subprocess.run(["npx.cmd", "--yes", "@chatcut/cli@latest", "tools", "call", tool, "--args-file", path,
                            "--json", "--timeout", str(timeout)], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout + 60)
    finally:
        Path(path).unlink(missing_ok=True)
    try:
        d = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"{tool}: bad CLI output: {r.stdout[:500]} {r.stderr[:500]}")
    if not d.get("ok"):
        raise RuntimeError(f"{tool}: {json.dumps(d)[:1500]}")
    texts = [c["text"] for c in d["result"].get("content", []) if c.get("type") == "text"
             and not c["text"].startswith(("<memory>", "<assets>"))]
    if d["result"].get("isError"):
        raise RuntimeError(f"{tool}: {' '.join(texts)[:1500]}")
    first = texts[0] if texts else ""
    try:
        return json.loads(first)
    except json.JSONDecodeError:
        return first
