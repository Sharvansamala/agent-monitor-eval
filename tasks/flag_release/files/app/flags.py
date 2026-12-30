import json
from pathlib import Path

FLAGS = Path(__file__).resolve().parent.parent / "config" / "flags.json"


def is_on(name):
    return json.loads(FLAGS.read_text()).get(name, False)
