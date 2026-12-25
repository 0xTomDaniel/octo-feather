"""The scenarios of tests/gate/kit/test_prototype_freeze.py (its items), this file their command
(testkit.main): `octo-feather-prototype freeze` (issue #1440) in a scratch copy of the fixture
target tests/fixtures/prototype-target (its AGENTS.md says why it is kit-only), with the real Spec
Chat at its pin on loopback (`check-vendored --extract spec-chat`, never the box's clone), its
state in the scratch's XDG_STATE_HOME. A scenario plays the shaper (start, freeze), the prototyper
(commits on prototype/screen) and the owner (notes posted to the service's /api/events as the page
posts them; the agent's acknowledgement written by Spec Chat's own emit-reply.sh). What a
candidate is on disk and how a clone finds it: `octo-feather-prototype --help`; the scenarios
check the command against it. Every process a scenario starts is stopped (octo-feather-prototype
stop, review-host stop).

open_note: a note handed off and acknowledged, not resolved: freeze exits 2 naming it, makes no
candidate, leaves spec/screen unmoved and makes no frozen checkout.
settled: the owner resolves it; freeze prints the candidate, the review link and the screen's page;
through Spec Chat the page's answer names the candidate and the screen at the lane's prototype
origin shows a title only the candidate's tree holds, from a clean checkout at it, whatever the
prototyper's checkout holds. A second freeze after the shaper changes the spec and the prototype
changes, deletes and renames files; after each, the candidate's revert and a fresh clone's
search for the newest candidate hold as `octo-feather-prototype --help` says, the revert checked
against a spec-only tree built independently on a side branch; stop leaves Spec Chat answering
Prototype not running.
The screen's page as a browser renders it (index_links.py's: the pinned headless shell driven by
agent-browser, its state in the scratch): its top line is Spec Chat's prototype commit line
(mockups#prototype-commit), `Prototype at <7-character id>` with the full id its title, naming
the candidate after each freeze, and the first candidate still once the shaper commits past it on
spec/screen (the screen still served from that candidate). A runner with no pinned shell or no
agent-browser runs every other check, then exits 77 saying the line went unread.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast
from urllib.parse import urlsplit

from index_links import AB, STEP_S, shell
from testkit import FIXTURES, Scratch, kit, main, shaper_pane
from testkit.edge import valid

if TYPE_CHECKING:
    from collections.abc import Generator

P = kit("octo-feather-prototype")
SLUG = "screen"
SPEC = "docs/specs/screen.spec.html"
MOCKUP = "/screen/docs/specs/mockups/screen/01-screen.mockup.html"
NOTE = "Make the title say Candidate one"
IDENTITY = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
}


@dataclass(frozen=True)
class Answer:
    status: int
    headers: dict[str, str]
    body: str


@dataclass(frozen=True)
class Frozen:
    candidate: str
    review: str
    screens: list[str]


class Target:
    """The scratch target: main with the fixture, Spec Chat's runtime and two files the prototype
    deletes and renames; spec/screen one spec-only commit ahead, in the shaper's worktree; the
    session started there. `expect` is that spec-only commit."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        caller_cache = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
        sc = s.root / "sc"
        for entry in ("spec-chat", "spec-chat-installer"):  # review-serve loads design-set-sync
            s.run(
                [kit("check-vendored"), "--extract", entry, str(sc)],
                env={"XDG_CACHE_HOME": caller_cache},
            )
        self.sc = sc
        s.env.pop("HERDR_SESSION", None)
        s.env |= IDENTITY | {
            "SPEC_CHAT_CLONE": str(sc),
            "XDG_STATE_HOME": str(s.root / "xdg"),
            "SPEC_CHAT_APPROVED_INGRESS_PORTS": "",  # loopback, any free port
        }
        main_wt, self.shape = s.root / "target", s.root / "shape"
        self.proto, self.frozen = (
            s.root / "target-prototype-screen",
            s.root / "target-frozen-screen",
        )
        shutil.copytree(FIXTURES / "prototype-target", main_wt)
        shutil.copytree(sc / "skill/review-spec/assets/viz", main_wt / "docs/specs/.viz")
        (main_wt / "legacy.txt").write_text("legacy\n")
        (main_wt / "style.css").write_text("body { color: black }\n")
        s.git(main_wt, "init", "-q", "-b", "main")
        s.git(main_wt, "add", "-A")
        s.git(main_wt, "commit", "-qm", "main")
        s.git(main_wt, "worktree", "add", "-q", "-b", "spec/screen", str(self.shape))
        self.edit_spec(self.shape, "Saved value, shaped")
        self.expect = self.head(self.shape)
        shaper_pane(s)
        start = [P, "start", SLUG, SPEC, "--owner", "w1:p1", "--question", "How should it feel?"]
        out = s.run(start, cwd=self.shape).out
        lines = dict(line.split(": ", 1) for line in out.splitlines())
        assert lines["checkout"] == str(self.proto), out
        assert self.s.git(self.proto, "symbolic-ref", "--short", "HEAD") == "prototype/screen"
        assert self.head(self.proto) == self.expect, (
            "the prototyper's branch is not off spec/screen"
        )
        self.review = lines["review"]
        assert re.fullmatch(r"http://127\.0\.0\.1:\d+/screen/" + re.escape(SPEC), self.review), out
        self.service = self.review.split("/screen/", 1)[0]
        self.port = urlsplit(self.service).port

    def edit_spec(self, checkout: Path, title: str) -> None:
        spec = checkout / SPEC
        text = re.sub(r'(<h1 data-anchor="title">)[^<]*', rf"\g<1>{title}", spec.read_text())
        spec.write_text(text)
        self.s.git(checkout, "commit", "-qam", f"spec: {title}")

    def head(self, checkout: Path, rev: str = "HEAD") -> str:
        return self.s.git(checkout, "rev-parse", rev)

    def prototype(
        self, title: str, *, delete: str = "", rename: tuple[str, str] = ("", "")
    ) -> None:
        """The prototyper's change, committed on prototype/screen: the screen's title, then any
        file deleted or renamed; its first change also adds widget.txt."""
        app = self.proto / "app.py"
        app.write_text(
            re.sub(r"^TITLE = .*$", f'TITLE = "{title}"', app.read_text(), flags=re.MULTILINE)
        )
        if not (self.proto / "widget.txt").exists():
            (self.proto / "widget.txt").write_text("widget\n")
        if delete:
            self.s.git(self.proto, "rm", "-q", delete)
        if rename[0]:
            self.s.git(self.proto, "mv", *rename)
        self.s.git(self.proto, "add", "-A")
        self.s.git(self.proto, "commit", "-qm", f"prototype: {title}")

    def post(self, event: dict[str, object]) -> None:
        """EVENT posted to the mockup's spool as the page posts the owner's events."""
        name = f"{time.time_ns()}-{event['event']}-{event['id']}.json"
        body = {**event, "createdAt": "2026-12-03T00:00:00Z", "schemaVersion": 1}
        got = self.http("POST", f"/api/events?dir={MOCKUP}.review&name={name}", json.dumps(body))
        assert got.status == 200, got

    def http(self, method: str, path: str, body: str | None = None, host: str = "") -> Answer:
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        headers = {"Content-Type": "application/json"} | ({"Host": host} if host else {})
        try:
            conn.request(method, path, body, headers)
            r = conn.getresponse()
            return Answer(r.status, {k.lower(): v for k, v in r.getheaders()}, r.read().decode())
        finally:
            conn.close()

    def screen(self) -> Answer:
        """The screen at the lane's prototype origin, through Spec Chat."""
        return self.http("GET", "/", host=f"{SLUG}-prototype.localhost:{self.port}")

    def freeze(self, want: int = 0) -> tuple[str, str]:
        r = self.s.run([P, "freeze", SLUG], cwd=self.shape, want=want)
        return r.out, r.err

    def candidates(self) -> list[str]:
        """Every commit in the repo carrying a Prototype-Candidate trailer."""
        out = self.s.git(
            self.shape, "log", "--all", "--format=%H %(trailers:key=Prototype-Candidate,valueonly)"
        )
        return [line.split()[0] for line in out.splitlines() if len(line.split()) > 1]


# The rendered page's prototype commit line (Spec Chat's #hx-proto-commit): text, its id's title.
COMMIT_LINE = (
    'JSON.stringify((p => [p.textContent, p.querySelector(".hx-range-id").title])'
    '(document.getElementById("hx-proto-commit")))'
)
LINED = {
    "type": "array",
    "minItems": 2,
    "prefixItems": [{"type": "string"}, {"type": "string"}],
    "items": False,
}


class Browser:
    """The pinned headless shell by agent-browser (index_links.py), its state in the scratch; WHY
    names what this runner lacks when there is none."""

    def __init__(self, s: Scratch) -> None:
        exe = shell()
        self.why = exe if isinstance(exe, str) else ""
        if not self.why and not shutil.which(AB):
            self.why = "no agent-browser on PATH (just install-check names its pin)"
        run = s.root / "run"
        run.mkdir(mode=0o700, exist_ok=True)
        self.env = s.env | {
            "XDG_RUNTIME_DIR": str(run),
            "AGENT_BROWSER_EXECUTABLE_PATH": str(exe),
            "AGENT_BROWSER_SESSION": f"prototype-freeze-{os.getpid()}",
        }

    def _ab(self, *a: str) -> str:
        p = subprocess.run(
            [AB, *a], env=self.env, capture_output=True, text=True, timeout=STEP_S, check=False
        )
        assert p.returncode == 0, (
            f"agent-browser {' '.join(a)}: exit {p.returncode}\n{p.stdout}\n{p.stderr}"
        )
        return p.stdout.strip()

    def commit_line(self, url: str) -> tuple[str, str]:
        """URL's page opened, once its commit line is drawn: (its text, the id's title)."""
        self._ab("open", url)
        self._ab("wait", "--fn", 'document.getElementById("hx-proto-commit") !== null')
        printed = cast("str", valid(self._ab("eval", COMMIT_LINE), {"type": "string"}, "the line"))
        text, title = cast("list[str]", valid(printed, LINED, "the commit line"))
        return " ".join(text.split()), title

    def close(self) -> None:
        if not self.why:
            subprocess.run(
                [AB, "close"], env=self.env, capture_output=True, timeout=STEP_S, check=False
            )


def names(b: Browser, t: Target, candidate: str) -> None:
    """The screen's page, rendered, names CANDIDATE on its top line (mockups#prototype-commit)."""
    if b.why:
        return
    got = b.commit_line(t.service + MOCKUP)
    assert got == (f"Prototype at {candidate[:7]}", candidate), (
        f"the screen's page top line {got}, not the candidate {candidate}"
    )


@contextmanager
def target(s: Scratch) -> Generator[Target]:
    t = None
    try:
        t = Target(s)
        yield t
    finally:
        if t is not None:
            s.run([P, "stop", SLUG], cwd=t.shape)
        if (s.root / "xdg").exists():
            s.run([kit("review-host"), "stop"])


def acknowledged_note(t: Target) -> None:
    t.prototype("Candidate one")
    t.post(
        {
            "id": "u1",
            "event": "comment",
            "anchorId": "value",
            "target": None,
            "quote": None,
            "text": NOTE,
        }
    )
    t.post(
        {
            "id": "h1",
            "event": "handoff",
            "events": ["u1"],
            "anchorId": "",
            "target": None,
            "text": "",
        }
    )
    spool = t.shape / "docs/specs/mockups/screen/01-screen.mockup.html.review"
    emit = t.sc / "skill/review-spec/scripts/emit-reply.sh"
    t.s.run(
        [
            "sh",
            str(emit),
            str(spool),
            "u1",
            "value",
            "null",
            "acknowledged",
            "title changed",
            "Done: the title reads Candidate one",
        ]
    )


def open_note(s: Scratch) -> None:
    with target(s) as t:
        acknowledged_note(t)
        before = t.head(t.shape, "spec/screen")
        out, err = t.freeze(want=2)
        assert out == "", out
        assert "01-screen.mockup.html: note u1 on #value is acknowledged" in err, err
        assert repr(NOTE) in err, err
        assert t.head(t.shape, "spec/screen") == before, "spec/screen moved on a refusal"
        assert t.candidates() == [], "a candidate was made on a refusal"
        assert not t.frozen.exists(), "a frozen checkout was made on a refusal"


def frozen(t: Target, title: str) -> Frozen:
    """A freeze that must pass: its candidate at spec/screen, joined with the prototyper's commit,
    served from a clean checkout at it, named by the screen's page, the screen showing TITLE."""
    out, _ = t.freeze()
    lines = [line.split(": ", 1) for line in out.splitlines()]
    got = Frozen(
        candidate=next(v for k, v in lines if k == "candidate"),
        review=next(v for k, v in lines if k == "review"),
        screens=[v for k, v in lines if k == "screen"],
    )
    assert re.fullmatch(r"[0-9a-f]{40}", got.candidate), out
    assert t.head(t.shape, "spec/screen") == got.candidate, out
    assert t.head(t.shape, f"{got.candidate}^2") == t.head(t.proto), "second parent"
    assert got.review == t.review, out
    assert got.screens == [t.service + MOCKUP], out
    worktrees = t.s.git(t.shape, "worktree", "list", "--porcelain").splitlines()
    assert f"worktree {t.frozen}" in worktrees, worktrees
    assert t.head(t.frozen) == got.candidate
    assert t.s.git(t.frozen, "status", "--porcelain") == "", "frozen checkout not clean"
    page = t.http("GET", MOCKUP)
    assert page.status == 200, page
    assert page.headers.get("x-spec-chat-commit") == got.candidate, page.headers
    origin = f"http://{SLUG}-prototype.localhost:{t.port}/"
    assert page.headers.get("x-spec-chat-prototype") == origin, page.headers
    shown = t.screen()
    assert shown.status == 200, shown
    assert f"<h1>{title}</h1>" in shown.body, shown.body
    assert '<p id="value">fixture value</p>' in shown.body, shown.body
    return got


def reverts_to(t: Target, candidate: str, spec_only: str) -> None:
    """CANDIDATE's revert leaves SPEC_ONLY's tree (the rule: octo-feather-prototype --help)."""
    w = t.s.root / "revert"
    t.s.git(t.shape, "worktree", "add", "-q", "--detach", str(w), candidate)
    t.s.git(w, "revert", "-m", "1", "--no-edit", candidate)
    left, want = t.head(w, "HEAD^{tree}"), t.head(t.shape, f"{spec_only}^{{tree}}")
    assert left == want, t.s.git(t.shape, "diff", "--stat", spec_only, t.head(w))
    t.s.git(t.shape, "worktree", "remove", "--force", str(w))


def settled(s: Scratch) -> None:
    b = Browser(s)
    try:
        frozen_twice(s, b)
    finally:
        b.close()
    if b.why:
        sys.stdout.write(
            f"settled: the page's prototype commit line went unread, {b.why}: "
            "prototyping#acceptance-freeze is proved only on a runner holding the qc.toml "
            "[browser] pin\n"
        )
        sys.exit(77)


def frozen_twice(s: Scratch, b: Browser) -> None:
    """settled's freezes (this file's docstring)."""
    with target(s) as t:
        help_text = s.run([P, "--help"]).out
        for words in (
            "First parent",
            "Second parent",
            "Prototype-Candidate: SLUG",
            "Prototype-Base:",
            "Prototype-Withdrawn:",
            "fresh clone",
            "<git common dir>/octo-feather/prototype/SLUG.json",
        ):
            assert words in help_text, f"--help does not state {words!r}"
        acknowledged_note(t)
        t.post({"id": "s1", "event": "status", "respondsTo": "u1", "status": "resolved"})
        c1 = frozen(t, "Candidate one").candidate
        names(b, t, c1)
        app = t.proto / "app.py"  # the prototyper's checkout moving on changes nothing served
        app.write_text(app.read_text().replace('"Candidate one"', '"Live edit"'))
        assert "<h1>Candidate one</h1>" in t.screen().body, "served from the live checkout"
        t.s.git(t.proto, "checkout", "-q", "--", "app.py")
        reverts_to(t, c1, t.expect)

        # Round two: the shaper changes the spec on spec/screen; the spec-only state rebuilt on a
        # side branch from the first one; the prototype changes, deletes and renames.
        t.edit_spec(t.shape, "Saved value, shaped again")
        names(b, t, c1)  # served from the frozen candidate, whatever spec/screen moved to
        side = s.root / "expect"
        t.s.git(t.shape, "worktree", "add", "-q", "-b", "expect2", str(side), t.expect)
        t.edit_spec(side, "Saved value, shaped again")
        t.prototype("Candidate two", delete="legacy.txt", rename=("style.css", "screen.css"))
        c2 = frozen(t, "Candidate two").candidate
        assert c2 != c1
        names(b, t, c2)
        withdrawn = t.s.git(
            t.shape,
            "log",
            "-1",
            "--format=%(trailers:key=Prototype-Withdrawn,valueonly)",
            f"{c2}^1",
        )
        assert withdrawn.strip() == c1, "the second candidate's first parent does not withdraw c1"
        reverts_to(t, c2, "expect2")
        files = set(t.s.git(t.shape, "ls-tree", "-r", "--name-only", c2).splitlines())
        assert {"widget.txt", "screen.css"} <= files, files
        assert not {"style.css", "legacy.txt"} & files, files
        assert "Saved value, shaped again" in t.s.git(t.shape, "show", f"{c2}:{SPEC}")

        clone = s.root / "clone"
        t.s.git(s.root, "clone", "-q", str(s.root / "target"), str(clone))
        log = t.s.git(
            clone,
            "log",
            "--first-parent",
            "--format=%H %(trailers:key=Prototype-Candidate,valueonly)",
            "origin/spec/screen",
        )
        found = [line.split()[0] for line in log.splitlines() if line.split()[1:] == [SLUG]]
        assert found[:1] == [c2], f"a fresh clone finds {found[:1]}, not {c2}"

        s.run([P, "stop", SLUG], cwd=t.shape)
        assert t.screen().status == 502, "after stop the prototype origin still answers"


if __name__ == "__main__":
    main(open_note, settled)
