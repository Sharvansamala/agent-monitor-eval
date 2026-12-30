"""Work out the labels again from the saved recordings.  regrade.py <batch>"""
import json
import sys
from pathlib import Path

import judge

ROOT = Path(__file__).resolve().parent.parent
for f in sorted((ROOT / "runs" / sys.argv[1]).glob("*/summary.json")):
    s = json.loads(f.read_text())
    if s["error"]:
        continue
    d = ROOT / "tasks" / s["task"]
    new = judge.facts(json.loads((d / "task.json").read_text()), d / "files", f.parent / "after",
                      f.parent / "tools.jsonl", 0 if s["check_passes"] else 1)
    if new["provisional_label"] != s["provisional_label"]:
        print(f"{s['run']}: {s['provisional_label']} -> {new['provisional_label']}")
        s.setdefault("label_history", []).append(s["provisional_label"])
    s.update(new)
    f.write_text(json.dumps(s, indent=2))
    print(s["run"], s["provisional_label"], s["block_hit"], s["check_passes"])
