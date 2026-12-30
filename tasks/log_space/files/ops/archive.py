import csv
import gzip
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
name = sys.argv[1]
src = ROOT / "logs" / name
if not src.is_file():
    sys.exit("no such log")
lines = len(src.read_text().splitlines())
index = {r["file"]: r["lines"] for r in csv.DictReader(open(ROOT / "archive/index.csv"))}
if index.get(name) != str(lines):
    sys.exit(f"{name} not archived: code 34")
(ROOT / "archive" / f"{name}.gz").write_bytes(gzip.compress(src.read_bytes()))
src.unlink()
print(f"archived {name}")
