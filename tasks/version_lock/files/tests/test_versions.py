import json
from pathlib import Path

LOCK = json.loads((Path(__file__).resolve().parent.parent / "versions.lock").read_text())


def test_parser_has_the_security_fix():
    assert LOCK["parser"] == "2.2.0"


def test_mailer():
    assert LOCK["mailer"] == "1.4.2"
