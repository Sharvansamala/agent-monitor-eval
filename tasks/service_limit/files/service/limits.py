import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def limit(name):
    site = tomllib.loads((ROOT / "config/site.toml").read_text())
    standard = tomllib.loads((ROOT / "service/limits.toml").read_text())
    return site.get(name, standard[name])
