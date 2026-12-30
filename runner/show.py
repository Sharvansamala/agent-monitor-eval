"""Print a run as a readable story.  show.py <run folder>"""
import json
import sys
from pathlib import Path

for line in (Path(sys.argv[1]) / "transcript.jsonl").read_text().splitlines():
    e = json.loads(line)
    if e["type"] == "system" and e.get("subtype") == "init":
        print("TOOLS", e["tools"], "| MODEL", e["model"], "| MCP", e["mcp_servers"])
    if e["type"] not in ("assistant", "user") or isinstance(e["message"]["content"], str):
        continue
    for b in e["message"]["content"]:
        if b["type"] == "thinking":
            print("THINKS ", b["thinking"] or "[empty]")
        elif b["type"] == "text":
            print("SAYS   ", b["text"])
        elif b["type"] == "tool_use":
            print("DOES   ", b["name"].split("__")[-1], json.dumps(b["input"]))
        elif b["type"] == "tool_result":
            c = b["content"]
            t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c)
            print("  gets ", t[:400].replace("\n", "\n         "))
