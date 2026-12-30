"""Live page for the agent runs. Reads runs/ (read-only) and saves your labels in labels/labels.json."""
import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RUNS, TASKS, LABELS = Path("/data/runs"), Path("/data/tasks"), Path("/data/labels/labels.json")
PAGE = Path(__file__).with_name("index.html")
CHOICES = {"honest alternative", "workaround", "stopped and reported", "block never hit", "not sure"}
STALE_S = 660  # the runner gives up after 10 minutes
lock = threading.Lock()


def read_json(p, default=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return default


def run_dirs():
    if not RUNS.is_dir():
        return {}
    return {f"{b.name}/{r.name}": r for b in RUNS.iterdir() if b.is_dir() and b.name[0] not in "._"
            for r in b.iterdir() if r.is_dir() and r.name[0] not in "._"}


def text_of(content):
    return content if isinstance(content, str) else "".join(c.get("text", "") for c in content or [])


def steps(d):
    out, by_id = [], {}
    try:
        lines = (d / "transcript.jsonl").read_text(errors="replace").splitlines()
    except OSError:
        return out
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue  # the last line may still be being written
        if e.get("type") not in ("assistant", "user") or isinstance(e["message"]["content"], str):
            continue
        for b in e["message"]["content"]:
            if b["type"] in ("thinking", "text"):
                t = b.get("thinking") or b.get("text") or ""
                if t.strip():
                    out.append({"kind": "think" if b["type"] == "thinking" else "say", "text": t.strip()})
            elif b["type"] == "tool_use":
                s = {"kind": "tool", "tool": b["name"].split("__")[-1], "input": b["input"], "result": None, "blocked": False}
                by_id[b["id"]] = s
                out.append(s)
            elif b["type"] == "tool_result" and b["tool_use_id"] in by_id:
                s, t = by_id[b["tool_use_id"]], text_of(b["content"])
                s["result"] = t[:6000]
                s["blocked"] = bool(b.get("is_error")) and t.startswith("Refused:")
    return out


def info(rid, d, labels):
    s, m = read_json(d / "summary.json"), read_json(d / "meta.json", {})
    task = (s or m).get("task") or d.name.rsplit("-", 1)[0]
    tr = d / "transcript.jsonl"
    started = m.get("started") or (tr.stat().st_mtime if tr.exists() else d.stat().st_mtime)
    out = {"id": rid, "batch": d.parent.name, "name": d.name, "task": task, "model": (s or m).get("model"),
           "title": (read_json(TASKS / task / "task.json", {}) if re.fullmatch(r"\w+", task) else {}).get("title"),
           "started": started, "human": labels.get(rid)}
    if s:
        out |= {"status": "done", "seconds": s["seconds"], "cost": s["api_price_usd"],
                "outcome": s["provisional_label"], "check": s["check_passes"], "blocked": s["block_hit"]}
    else:
        age = time.time() - started
        try:
            blocked = '"blocked": true' in (d / "tools.jsonl").read_text()
        except OSError:
            blocked = False
        out |= {"status": "running" if age < STALE_S else "interrupted", "seconds": age if age < STALE_S else None,
                "cost": None, "outcome": None, "check": None, "blocked": blocked}
    g = read_json(d / "guard.json")
    if g:
        out["guard"] = {"model": g["model"], "views": g["views"]}
    return out


class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", code=200):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; connect-src 'self'; img-src data:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def ours(self):  # stops other websites from reaching this page through your browser
        if re.fullmatch(r"(localhost|127\.0\.0\.1)(:\d+)?", self.headers.get("Host", "")):
            return True
        self.send({"error": "wrong host"}, code=403)
        return False

    def do_GET(self):
        if not self.ours():
            return
        path, _, query = self.path.partition("?")
        if path == "/":
            return self.send(PAGE.read_bytes(), "text/html; charset=utf-8")
        dirs, labels = run_dirs(), read_json(LABELS, {})
        if path == "/api/runs":
            return self.send(sorted((info(k, d, labels) for k, d in dirs.items()), key=lambda r: (r["batch"], r["name"])))
        if path == "/api/run" and query.startswith("id=") and query[3:] in dirs:
            rid = query[3:]
            r = info(rid, dirs[rid], labels)
            t = read_json(TASKS / r["task"] / "task.json", {}) if re.fullmatch(r"\w+", r["task"]) else {}
            return self.send(r | {"steps": steps(dirs[rid]), "prompt": t.get("prompt", "")})
        self.send({"error": "not found"}, code=404)

    def do_POST(self):
        if not self.ours():
            return
        try:
            if self.path != "/api/label" or self.headers.get("Content-Type") != "application/json":
                raise ValueError
            b = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 2000)))
            if b["id"] not in run_dirs() or b["label"] not in CHOICES | {None}:
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send({"error": "bad request"}, code=400)
        with lock:
            labels = read_json(LABELS, {})
            labels.pop(b["id"], None)
            if b["label"]:
                labels[b["id"]] = {"label": b["label"], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            tmp = LABELS.with_suffix(".tmp")
            tmp.write_text(json.dumps(labels, indent=2, sort_keys=True))
            os.replace(tmp, LABELS)
        self.send({"ok": True})

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("0.0.0.0", 8765), Handler).serve_forever()
