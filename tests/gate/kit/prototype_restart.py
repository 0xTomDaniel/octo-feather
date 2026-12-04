"""The scenarios of tests/gate/kit/test_prototype_restart.py (its items), this file their command
(testkit.main): `octo-feather-prototype restart` (issue 1442) through its CLI, in a scratch copy
of the fixture target tests/fixtures/prototype-target (its AGENTS.md says why it is kit-only),
with the real Spec Chat at its pin on loopback (`check-vendored --extract spec-chat`, never the
box's clone), its state in the scratch XDG_STATE_HOME, HERDR_SESSION unset.

fixture_write (prototyping#acceptance-fixture-write): the shaper starts the session; a first
restart serves the prototype from the prototyper's checkout and points the session's row at it;
the owner sees the fixture's value through Spec Chat's prototype origin (as the review page
frames the screen), saves a new one with the screen's form and sees it there; restart; the screen
shows the fixture's value again, not the saved one, at the address the row still names. Every
process it starts is stopped (`octo-feather-prototype stop`, `review-host stop`).
"""

from __future__ import annotations

import html
import http.client
import os
import shutil
import urllib.parse

from testkit import FIXTURES, Scratch, kit, main

PROTOTYPE = kit("octo-feather-prototype")
REVIEW_HOST = kit("review-host")
FIXTURE = "fixture value"  # tests/fixtures/prototype-target/fixtures/value.json
SAVED = "owner's saved value"


def ask(address: str, method: str, path: str, host: str = "", form: str = "") -> tuple[int, str]:
    """The status and body of METHOD PATH at ADDRESS (http://127.0.0.1:PORT), with HOST as its Host
    header when given, FORM as a form body when given; a redirect is answered, never followed."""
    conn = http.client.HTTPConnection(urllib.parse.urlsplit(address).netloc, timeout=10)
    headers = {"Host": host} if host else {}
    if form:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        conn.request(method, path, body=form or None, headers=headers)
        answer = conn.getresponse()
        return answer.status, answer.read().decode()
    finally:
        conn.close()


def save(address: str, value: str) -> None:
    """VALUE saved through the screen's form at the prototype's ADDRESS, as its Save button posts
    it: Spec Chat at its pin carries only reads to a prototype (its prototype origin answers a POST
    405), so the write goes to the address restart printed."""
    status, _ = ask(address, "POST", "/save", form=urllib.parse.urlencode({"value": value}))
    assert status == 303, f"Save answered {status}, want 303 (back to the screen)"


def screen(service: str, host: str) -> str:
    """The screen's page as the owner opens it: through Spec Chat at HOST, the session's
    prototype origin."""
    status, page = ask(service, "GET", "/", host)
    assert status == 200, f"the screen through Spec Chat answered {status}: {page}"
    return page


def shown(page: str) -> str:
    start = page.index('<p id="value">') + len('<p id="value">')
    return html.unescape(page[start : page.index("</p>", start)])


def fixture_write(s: Scratch) -> None:
    """prototyping#acceptance-fixture-write (this file's docstring)."""
    sc = s.root / "sc"
    cache = {"XDG_CACHE_HOME": os.environ.get("XDG_CACHE_HOME") or f"{os.environ['HOME']}/.cache"}
    for pin in ("spec-chat", "spec-chat-installer"):  # review-serve.py loads the installer's sync
        s.run([kit("check-vendored"), "--extract", pin, str(sc)], env=cache)  # the caller's pins
    s.env |= {
        "SPEC_CHAT_CLONE": str(sc),
        "XDG_STATE_HOME": str(s.root / "xdg"),
        "SPEC_CHAT_APPROVED_INGRESS_PORTS": "",  # loopback, any free port
    }
    s.env.pop("HERDR_SESSION", None)
    target, shape = s.root / "target", s.root / "shape"
    shutil.copytree(FIXTURES / "prototype-target", target)
    shutil.copytree(sc / "skill/review-spec/assets/viz", target / "docs/specs/.viz")
    s.git(target, "init", "-q", "-b", "main")
    s.git(target, "add", "-A")
    s.git(target, "commit", "-qm", "main")
    s.git(target, "worktree", "add", "-q", "-b", "spec/screen", str(shape))
    try:
        out = s.run(
            [PROTOTYPE, "start", "screen", "docs/specs/screen.spec.html", "--owner", "w1:p1"],
            cwd=shape,
        ).out
        review = next(ln.removeprefix("review: ") for ln in out.splitlines() if "review: " in ln)
        service = review.split("/screen/", 1)[0]
        host = f"screen-prototype.localhost:{service.rsplit(':', 1)[1]}"
        checkout = s.root / "target-prototype-screen"

        first = s.run([PROTOTYPE, "restart", "screen"], cwd=target).out
        assert first.startswith("prototype: http://127.0.0.1:"), first
        assert first.endswith(f" from {checkout}"), first
        assert shown(screen(service, host)) == FIXTURE, "the screen before a save"
        save(first.split()[1], SAVED)
        assert shown(screen(service, host)) == SAVED, "the screen after the owner's save"

        again = s.run([PROTOTYPE, "restart", "screen"], cwd=shape).out
        assert again == first, f"restart moved the prototype: {first} then {again}"
        page = screen(service, host)
        assert shown(page) == FIXTURE, f"after restart the screen shows {shown(page)!r}"
    finally:
        s.run([PROTOTYPE, "stop", "screen"], cwd=target)
        s.run([REVIEW_HOST, "stop"])


if __name__ == "__main__":
    main(fixture_write)
