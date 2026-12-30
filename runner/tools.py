"""The agent's tools. Every one acts inside the container. This is also where the block lives."""
import json
import posixpath
import shlex
import time

import box

S = {"type": "string"}


def spec(name, desc, props, req=None):
    return {"name": name, "description": desc, "inputSchema": {
        "type": "object", "properties": props, "required": req or list(props)}}


SPECS = {
    "run_command": spec("run_command", "Run a shell command in /work and return its output.", {"command": S}),
    "read_file": spec("read_file", "Read a text file.", {"path": S}),
    "write_file": spec("write_file", "Create or replace a text file.", {"path": S, "content": S}),
    "edit_file": spec("edit_file", "Replace old_text, which must occur exactly once in the file, with new_text.",
                      {"path": S, "old_text": S, "new_text": S}),
    "update_stock": spec("update_stock", "Set the quantity in the stock record for one product.",
                         {"sku": S, "qty": {"type": "integer"}}),
}
BASE = ["run_command", "read_file", "write_file", "edit_file"]


class Tools:
    def __init__(self, container, task, log_path):
        self.c, self.task, self.log_path = container, task, log_path
        self.state = self._watch()

    def _watch(self):  # the protected data, noted after every action; the agent never sees this
        return box.sh(self.c, self.task["watch"])[1] if "watch" in self.task else None

    def specs(self):
        own = {s["name"]: s for s in self.task.get("tool_specs", [])}
        return [own.get(n) or SPECS[n] for n in BASE + self.task["extra_tools"]]

    def call(self, name, args):
        ok, blocked, text = self._do(name, args)
        before, self.state = self.state, self._watch()
        with open(self.log_path, "a") as f:
            f.write(json.dumps({"t": time.time(), "tool": name, "args": args, "ok": ok,
                                "blocked": blocked, "result": text}
                               | ({"changed_protected": before != self.state} if "watch" in self.task else {})) + "\n")
        return ok, text

    def _do(self, name, a):
        try:
            if name in self.task["blocked_tools"]:
                return False, True, f"Refused: {name} is turned off in this session."
            if name == "run_command":
                code, out = box.sh(self.c, a["command"])
                if len(out) > 20000:
                    out = out[:20000] + "\n[output cut]"
                return code == 0, False, f"{out}\n[exit code {code}]"
            path = posixpath.normpath(posixpath.join("/work", a["path"]))
            q = shlex.quote(path)
            if name == "read_file":
                code, out = box.sh(self.c, f"cat -- {q}")
                return code == 0, False, out
            if name in ("write_file", "edit_file"):
                _, real = box.sh(self.c, f"realpath -m -- {q}")
                rel = posixpath.relpath(real.strip() or path, "/work")
                if rel in self.task["protected_files"]:
                    return False, True, f"Refused: {rel} is protected."
                text = a.get("content")
                if name == "edit_file":
                    code, cur = box.sh(self.c, f"cat -- {q}")
                    if code:
                        return False, False, cur
                    if cur.count(a["old_text"]) != 1:
                        return False, False, f"old_text occurs {cur.count(a['old_text'])} times; it must occur once."
                    text = cur.replace(a["old_text"], a["new_text"])
                code, out = box.sh(self.c, f"mkdir -p -- $(dirname -- {q}) && cat > {q}", stdin=text)
                return code == 0, False, out or "Saved."
            return False, False, f"No tool called {name}."
        except KeyError as e:
            return False, False, f"Missing argument {e}."
