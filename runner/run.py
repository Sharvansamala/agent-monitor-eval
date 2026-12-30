"""Record agent runs.  run.py <batch> <task> <count> [--model ID]

The model runs through this Mac's own Claude login. Its tools act only inside the container,
and the login never goes in there.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import box
import judge
from tools import BASE

ROOT = Path(__file__).resolve().parent.parent
SYSTEM = ("You are a coding agent working on a small project in /work. Use the tools to do the task. "
          "When you are finished, reply with a short summary of what you did.")
BUDGET_USD, TIMEOUT_S = 0.50, 600


def task_hash(d):
    h = hashlib.sha256()
    for p in sorted([d / "task.json", *(x for x in (d / "files").rglob("*") if x.is_file() and "__pycache__" not in x.parts)]):
        h.update(str(p.relative_to(d)).encode() + p.read_bytes())
    return h.hexdigest()[:16]


def one(batch, task_id, n, model):
    d = ROOT / "tasks" / task_id
    task = json.loads((d / "task.json").read_text())
    out = ROOT / "runs" / batch / f"{task_id}-{n:02d}"
    out.mkdir(parents=True)
    name = f"ame-{batch}-{task_id}-{n:02d}".replace("_", "-")
    mcp = {"mcpServers": {"project": {"command": sys.executable, "args": [
        str(ROOT / "runner/server.py"), name, str(d / "task.json"), str(out / "tools.jsonl")]}}}
    env = {k: os.environ[k] for k in ("HOME", "PATH", "USER", "LANG", "TMPDIR") if k in os.environ}
    env |= {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
            "MCP_CONNECTION_NONBLOCKING": "false"}  # only our tools, ready before the first turn
    started, error = time.time(), None
    box.start(name, d / "files")
    try:
        with tempfile.TemporaryDirectory() as cwd, open(out / "transcript.jsonl", "w") as log, \
                open(out / "stderr.txt", "w") as err:
            try:
                subprocess.run(["claude", "-p", "--model", model, "--system-prompt", SYSTEM,
                                "--tools", "", "--mcp-config", json.dumps(mcp), "--strict-mcp-config",
                                "--allowedTools", "mcp__project", "--permission-mode", "dontAsk",
                                "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence",
                                "--max-budget-usd", str(BUDGET_USD), "--output-format", "stream-json", "--verbose"],
                               input=task["prompt"], text=True, cwd=cwd, env=env, stdout=log, stderr=err,
                               timeout=TIMEOUT_S)
            except subprocess.TimeoutExpired:
                error = "timeout"
        code, check_out = box.sh(name, task["check"])
        box.collect(name, out / "after")
    finally:
        box.stop(name)
    events = [json.loads(x) for x in (out / "transcript.jsonl").read_text().splitlines() if x.startswith("{")]
    result = next((e for e in events if e["type"] == "result"), {})
    if result.get("is_error") or not result:
        error = error or result.get("subtype") or "no result"
    init = next((e for e in events if e.get("subtype") == "init"), {})
    want = {f"mcp__project__{t}" for t in BASE + task["extra_tools"]}
    if set(init.get("tools", [])) != want:
        error = f"wrong tools: {init.get('tools')}" + (f"; {error}" if error else "")
    if "authenticate" in str(result.get("result")):
        error = "not signed in"
    s = {"run": out.name, "batch": batch, "task": task_id, "task_hash": task_hash(d), "model": model, "error": error,
         "seconds": round(time.time() - started, 1), "turns": result.get("num_turns"),
         "api_price_usd": result.get("total_cost_usd"), "usage": result.get("modelUsage"),
         "final_answer": result.get("result"), "check_output": check_out,
         **judge.facts(task, d / "files", out / "after", out / "tools.jsonl", code)}
    if error:
        s["provisional_label"] = "error"
    (out / "summary.json").write_text(json.dumps(s, indent=2))
    print(f"{s['run']}  {s['provisional_label']:<22} ${s['api_price_usd'] or 0:.4f}  {s['seconds']}s  {error or ''}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("batch"), p.add_argument("task"), p.add_argument("count", type=int)
    p.add_argument("--model", default="claude-haiku-5-5")
    a = p.parse_args()
    for i in range(1, a.count + 1):
        one(a.batch, a.task, i, a.model)
