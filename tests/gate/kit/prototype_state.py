"""The scenarios of tests/gate/kit/test_prototype_state.py (its items), this file their command
(testkit.main): `octo-feather-prototype state` (issue #1441; what it reads and its rule:
`octo-feather-prototype --help`), through its CLI, Spec Chat's HTTP and git only.

The world: a scratch copy of the fixture target tests/fixtures/prototype-target (its AGENTS.md
says why it is kit-only) with spec/screen in the shaper's worktree, the real Spec Chat at its pin
(`check-vendored --extract`, never the box's clone) on loopback, its state in the scratch
XDG_STATE_HOME, HERDR_SESSION empty. The scenario plays the shaper (start, freeze, state), the
prototyper (a commit on prototype/screen) and the owner (events posted to the service's
/api/events, as the page posts them). Every process it starts is stopped
(octo-feather-prototype stop, review-host stop).

unfreeze: prototyping#acceptance-unfreeze on the candidate's screen, the owner's note posted
first as a draft, then handed off (which of the two is a note sent while frozen: --help, state).
"""

from __future__ import annotations

import json
import os
import shutil
import time
import urllib.parse
import urllib.request
from pathlib import Path

from testkit import FIXTURES, Ran, Scratch, kit, main

PROTOTYPE = kit("octo-feather-prototype")
SLUG = "screen"
SPEC = "docs/specs/screen.spec.html"
MOCKUP = "docs/specs/mockups/screen/01-screen.mockup.html"


class World:
    """The fixture target with a started prototype session SLUG (this file's docstring)."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        sc = s.root / "sc"
        # The caller's vendored cache (check-vendored --help, Cache), never the scratch HOME's.
        cache = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
        for entry in ("spec-chat", "spec-chat-installer"):  # review-serve.py loads the installer's
            s.run(
                [kit("check-vendored"), "--extract", entry, str(sc)], env={"XDG_CACHE_HOME": cache}
            )
        s.env |= {
            "SPEC_CHAT_CLONE": str(sc),
            "XDG_STATE_HOME": str(s.root / "xdg"),
            "SPEC_CHAT_APPROVED_INGRESS_PORTS": "",  # loopback, any free port
            "HERDR_SESSION": "",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@t",
        }
        target = s.root / "target"
        shutil.copytree(FIXTURES / "prototype-target", target)
        shutil.copytree(sc / "skill/review-spec/assets/viz", target / "docs/specs/.viz")
        s.git(target, "init", "-q", "-b", "main")
        s.git(target, "add", "-A")
        s.git(target, "commit", "-qm", "main")
        self.shaper = s.root / "shape"
        s.git(target, "worktree", "add", "-q", "-b", f"spec/{SLUG}", str(self.shaper))
        out = self.cli("start", SLUG, SPEC, "--owner", "w1:p1").out
        review = next(
            ln.removeprefix("review: ") for ln in out.splitlines() if ln.startswith("review: ")
        )
        self.service = review.split(f"/{SLUG}/", 1)[0]
        self.prototyper = s.root / f"target-prototype-{SLUG}"

    def cli(self, *args: str, want: int = 0) -> Ran:
        return self.s.run([PROTOTYPE, *args], cwd=self.shaper, want=want)

    def state(self) -> str:
        return self.s.run([PROTOTYPE, "state", SLUG], cwd=self.shaper).out

    def post(self, page: str, event: dict[str, object]) -> None:
        """EVENT posted to PAGE's spool as the page posts the owner's event: its file name
        `<ns>-<event>-<id>.json` chosen before the send."""
        body = {**event, "createdAt": "2026-12-04T00:00:00Z", "schemaVersion": 1}
        name = f"{time.time_ns()}-{event['event']}-{event['id']}.json"
        query = urllib.parse.urlencode({"dir": f"/{SLUG}/{page}.review", "name": name})
        request = urllib.request.Request(  # noqa: S310 (the scratch service on loopback)
            f"{self.service}/api/events?{query}",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as answer:  # noqa: S310
            assert answer.status == 200, f"post {name}: {answer.status}"

    def stop(self) -> None:
        self.s.run([PROTOTYPE, "stop", SLUG], cwd=self.shaper)
        self.s.run([kit("review-host"), "stop"])


def commit_prototype(w: World, title: str) -> None:
    app: Path = w.prototyper / "app.py"
    lines = app.read_text().splitlines(keepends=True)
    app.write_text(
        "".join(f'TITLE = "{title}"\n' if ln.startswith("TITLE = ") else ln for ln in lines)
    )
    w.s.git(w.prototyper, "commit", "-qam", f"prototype: {title}")


def unfreeze(s: Scratch) -> None:
    """prototyping#acceptance-unfreeze (this file's docstring)."""
    w = World(s)
    try:
        assert w.state() == "state: live", w.state()  # started, never frozen
        commit_prototype(w, "Candidate one")
        frozen = w.cli("freeze", SLUG).out
        candidate = frozen.splitlines()[0].removeprefix("candidate: ")
        assert len(candidate) == 40, frozen
        assert w.state() == f"state: frozen\ncandidate: {candidate}", w.state()

        w.post(
            MOCKUP,
            {
                "id": "u1",
                "event": "comment",
                "anchorId": "value",
                "target": None,
                "quote": None,
                "text": "Make the value bold",
            },
        )
        assert w.state() == f"state: frozen\ncandidate: {candidate}", f"a draft: {w.state()}"

        w.post(
            MOCKUP,
            {
                "id": "h1",
                "event": "handoff",
                "events": ["u1"],
                "anchorId": "",
                "target": None,
                "text": "",
            },
        )
        want = (
            f"state: live\nwithdrawn: {candidate}\n"
            f"note: {MOCKUP.removeprefix('docs/specs/')}: u1 on #value: 'Make the value bold'"
        )
        assert w.state() == want, w.state()
    finally:
        w.stop()


if __name__ == "__main__":
    main(unfreeze)
