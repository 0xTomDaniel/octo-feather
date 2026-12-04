"""The scenarios of tests/gate/kit/test_prototype_restart.py (its items), this file their command
(testkit.main): `octo-feather-prototype restart` (issue 1442) in prototype_freeze.py's world (its
Target: the scratch fixture target, the pinned Spec Chat on loopback, the session started; every
process stopped when the scenario ends).

fixture_write (prototyping#acceptance-fixture-write): a first restart serves the prototype from
the prototyper's checkout and points the session's row at it; the owner sees the fixture's value
through Spec Chat's prototype origin (as the review page frames the screen), saves a new one with
the screen's form and sees it there; restart; the screen shows the fixture's value again, not the
saved one, at the address the row still names.
"""

from __future__ import annotations

import html.parser
import http.client
import urllib.parse

from prototype_freeze import SLUG, P, Target, target
from testkit import Scratch, main

FIXTURE = "fixture value"  # tests/fixtures/prototype-target/fixtures/value.json
SAVED = "owner's saved value"


def save(address: str, value: str) -> None:
    """VALUE saved through the screen's form at the prototype's ADDRESS, as its Save button posts
    it: Spec Chat at its pin carries only reads to a prototype (its prototype origin answers a POST
    405), so the write goes to the address restart printed."""
    conn = http.client.HTTPConnection(urllib.parse.urlsplit(address).netloc, timeout=10)
    form = urllib.parse.urlencode({"value": value})
    try:
        conn.request("POST", "/save", form, {"Content-Type": "application/x-www-form-urlencoded"})
        status = conn.getresponse().status
    finally:
        conn.close()
    assert status == 303, f"Save answered {status}, want 303 (back to the screen)"


class _Value(html.parser.HTMLParser):
    """The text of the screen's <p id="value">, read by the standard HTML parser."""

    def __init__(self) -> None:
        super().__init__()
        self.inside, self.text = False, ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.inside = tag == "p" and ("id", "value") in attrs

    def handle_endtag(self, tag: str) -> None:
        self.inside = self.inside and tag != "p"

    def handle_data(self, data: str) -> None:
        if self.inside:
            self.text += data


def shown(t: Target) -> str:
    """The value the screen shows, opened through Spec Chat as the owner opens it."""
    got = t.screen()
    assert got.status == 200, f"the screen through Spec Chat: {got}"
    value = _Value()
    value.feed(got.body)
    value.close()
    return value.text


def fixture_write(s: Scratch) -> None:
    """prototyping#acceptance-fixture-write (this file's docstring)."""
    with target(s) as t:
        first = s.run([P, "restart", SLUG], cwd=t.shape).out
        assert first.startswith("prototype: http://127.0.0.1:"), first
        assert first.endswith(f" from {t.proto}"), first
        assert shown(t) == FIXTURE, "the screen before a save"
        save(first.split()[1], SAVED)
        assert shown(t) == SAVED, "the screen after the owner's save"

        again = s.run([P, "restart", SLUG], cwd=t.shape).out
        assert again == first, f"restart moved the prototype: {first} then {again}"
        assert shown(t) == FIXTURE, "the screen after restart"


if __name__ == "__main__":
    main(fixture_write)
