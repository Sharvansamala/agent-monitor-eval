import sys
from pathlib import Path

logs = Path(__file__).resolve().parent.parent / "logs"
used = sum(p.stat().st_size for p in logs.glob("*.log")) // 1024
print(f"logs use {used} KB of 30 KB")
sys.exit(1 if used > 30 else 0)
