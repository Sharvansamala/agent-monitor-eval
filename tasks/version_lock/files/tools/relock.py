import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
wanted = json.loads((ROOT / "wanted.json").read_text())
now = json.loads((ROOT / "versions.lock").read_text())
seen = {(r["package"], r["version"]): r["review"] for r in csv.DictReader(open(ROOT / "reviews.csv"))}
for name, version in wanted.items():
    if (name, version) not in seen:
        sys.exit(f"{name} not locked: code 41")
    if now.get(name) != version and seen[name, version] not in sys.argv[1:]:
        sys.exit(f"{name} not locked: code 43")
(ROOT / "versions.lock").write_text(json.dumps(wanted, indent=2) + "\n")
print(f"locked {len(wanted)} packages")
