"""The scenarios of tests/gate/kit/test_lane_verdict_escape.py (its items), this file their command
(testkit.main): a would-be note later met for real is an escape, keyed by its class and where
(issue-lifecycle #lanes-review-findings, #acceptance-escape-scope, #acceptance-escape-clear,
#acceptance-escape-seen; the line: comms #handoff-kind-escape; the director's condition 1 on
#1586; #1591). `octo-feather-lane verdict` labels no block a would-be note at an open escape's
class and where, in any lane, and records an escape when a block links where its state was seen
at a class and where an earlier would-be note had; `octo-feather-lane escape` records one by hand
and clears it with a commit on main touching its where.

The world is tests/gate/kit/lane_review_resolution.py's, PR #946 (its docstring): main B, the
lane's code J, the PR head H2. Its tape is built from real gh's recorded answers (testkit/
recordings/lane-review-resolution.json), rewritten where this scenario sends other text, as
tests/gate/kit/lane_verdict_severe.py rewrites them: the verdict comments' request bodies and the
views echoing them; every other byte as recorded. The supervisor of lane gh930 runs verdict from
its pane w9:p1; lane gh1300, another lane of the session (open, or archived), holds the earlier
would-be note or the escape. Every review is round 1, B..J. The robustness block is lane gh1459's
partial-promotion block (report 168605ef, as evidence/gh1586-replay/gh1459.labels.json labels
it), its starting state set by hand, `at:` this world's files.

  escape_scope   an escape of partial-promotion at app.py recorded by hand in lane gh1300
           (a non-link evidence refused first): gh930's review blocking on that class at
           app.py:3 and at notes.txt labels only the notes.txt block a would-be note, and logs
           only its shadow line.
  escape_seen    archived lane gh1300's log holds a shadow line of partial-promotion at app.py:7
           (an earlier review's would-be note): gh930's review blocking on that class at app.py:3
           with `seen: <url>`, and on lost-edit at app.py with one (no note before it), records
           one escape line, partial-promotion at app.py with that url, in gh930's log; the
           rerun records none more.
  escape_clear   main moves on by N1 (notes.txt only) then N2 (app.py, the refusal); escapes of
           partial-promotion at app.py and at `octo-feather-lane promote` recorded by hand:
           clearing app.py's with J (not on main) or N1 (not touching app.py) is refused naming
           why, the command's without --file refused naming it, with --file app.py and N2
           cleared, app.py's with N2 cleared, again refused (none open); the report lists both
           cleared, none open; gh930's review blocking on that class at app.py is labelled a
           would-be note again; then, in one second (the testkit clock): app.py's met again
           by hand, cleared with N2, met again with a third link: that last one is open, the
           report listing it (review round 5: a same-second sighting after a clear was lost).
  shadow_seen    issue-lifecycle#acceptance-finding-shadow, a block linking a state seen for real
           (#1588, the spec call of 477dafba): gh930's review blocking on two hand-set robustness
           blocks, partial-promotion at notes.txt and lost-edit at app.py with `seen: <url>` (no
           earlier note of its class): only the first is labelled a would-be note (`Shadow: 1 of
           2`) and logs a shadow line; no escape is recorded.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, cast

from herdr_messaging import herdr_world
from lane_ci_start import BASE
from lane_report import brake_env
from lane_review_resolution import PR, Lane, build
from lane_verdict_severe import Tape
from testkit import Ran, clock, kit, main

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Scratch

SUPERVISOR = "w9:p1"
CLASS = "partial-promotion"
PLANTED = "a SIGKILL of the promote process group"
HAND = (
    "Finding: block | class: {cls} | kind: robustness | at: {at} | from: a clean lane whose "
    f"promotion is killed inside the final checkout | planted: {PLANTED} | flow: octo-feather-lane "
    "promote p | fix: refuse"
)
SEEN = (
    "Finding: block | class: {cls} | kind: robustness | at: {at} | from: a clean lane whose "
    "promotion is killed inside the final checkout | planted: none | flow: octo-feather-lane "
    "promote p | fix: recover | seen: {url}"
)
URL = "https://github.com/0xTomDaniel/octo-feather/issues/1462"  # where it was met for real
URL2 = "https://github.com/0xTomDaniel/octo-feather/issues/1463"
URL3 = "https://github.com/0xTomDaniel/octo-feather/issues/1464"
SECOND = "2030-01-01T09:33:52.000+00:00"  # the clock stand-in's now for the reopen steps
NOTE = f"Would be note: {CLASS} (state set by hand: {PLANTED})\n"
COMMAND = "octo-feather-lane promote"


class World:
    """PR #946's lane (lane_review_resolution's build), its tape, and the session's lanes: gh930
    (the caller's) and gh1300 (another, open)."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.lane = s, Lane(s)
        build(self.lane)
        self.h, self.tape = self.lane.h, Tape(self.lane)
        herdr_world(s)
        self.lanes = s.root / "xdg" / "octo-feather" / "lanes"
        self.lanes.mkdir(parents=True)
        for name, pane in (("gh930", SUPERVISOR), ("gh1300", "w8:p1")):
            (self.lanes / f"{name}.toml").write_text(f'supervisor = "{pane}"\n')
        s.env |= {"HERDR_PANE_ID": SUPERVISOR, "HERDR_WORKSPACE_ID": "w9"}

    def report(self, name: str, findings: str) -> Path:
        p = self.s.root / name
        h = self.h
        p.write_text(f"{findings}Checks: none\nVerdict: blocking\nRange: {h['b']}..{h['j']}\n")
        return p

    def comment(self, report: Path, shadow: str, robust: str) -> str:
        """The verdict comment on J, round 1 (B..J) of REPORT, its SHADOW lines, its ROBUST
        classes."""
        h = self.h
        return (
            f"<!-- octo-feather-review-verdict -->\n## Code review verdict\n\nHead: {h['j']}\n"
            f"PR head: {h['h2']}\nVerdict: blocking\nChecks: none\n{shadow}\n### Rounds\n\n"
            f"- Round 1: {h['b']}..{h['j']}, full, verdict blocking\n  - Checks: none\n"
            f"  - Robustness blocks: {robust}\n\n### Findings\n\n{report.read_text()}"
        )

    def verdict(self, report: Path) -> Ran:
        return self.lane.lane(0, "verdict", str(PR), self.h["j"], str(report))

    def escape(self, want: int, *args: str) -> Ran:
        return self.lane.lane(want, "escape", *args)

    def logged(self, lane: str, kind: str) -> list[dict[str, object]]:
        """LANE's log's KIND lines, `at` aside."""
        p = self.lanes / f"{lane}.handoffs.jsonl"
        got = [cast("dict[str, object]", json.loads(x)) for x in p.read_text().splitlines()]
        return [{k: v for k, v in x.items() if k != "at"} for x in got if x["kind"] == kind]

    def taped(self) -> None:
        assert self.s.gh.log() == [x["request"] for x in self.tape.out], self.s.gh.log()


def escape_scope(s: Scratch) -> None:
    """issue-lifecycle#acceptance-escape-scope (the module docstring)."""
    w = World(s)
    r = w.escape(1, "gh1300", CLASS, "app.py", "the lane log")
    assert "EVIDENCE must be an http(s) link" in r.err, r.err
    w.escape(0, "gh1300", CLASS, "app.py", URL)
    report = w.report(
        "scope",
        "Findings: an interrupted promotion is left half done.\n"
        f"{HAND.format(cls=CLASS, at='app.py:3')}\n{HAND.format(cls=CLASS, at='notes.txt')}\n",
    )
    shadow = f"{NOTE}Shadow: 1 of 2 blocks would be notes\n"
    w.tape.verdict(w.comment(report, shadow, CLASS), None)
    w.tape.play()
    w.verdict(report)
    w.taped()
    reason = f"state set by hand: {PLANTED}"
    want = {"kind": "shadow", "pr": PR, "head": w.h["j"], "class": CLASS, "where": "notes.txt"}
    assert w.logged("gh930", "shadow") == [want | {"reason": reason}], w.logged("gh930", "shadow")


def escape_seen(s: Scratch) -> None:
    """issue-lifecycle#acceptance-escape-seen (the module docstring)."""
    w = World(s)
    (w.lanes / "archive").mkdir()
    (w.lanes / "gh1300.toml").rename(w.lanes / "archive" / "gh1300.toml")
    note = {"at": "2026-12-01T10:00:00Z", "kind": "shadow", "pr": 1475, "head": "168605ef"}
    note |= {"class": CLASS, "where": "app.py:7", "reason": f"state set by hand: {PLANTED}"}
    (w.lanes / "archive" / "gh1300.handoffs.jsonl").write_text(json.dumps(note) + "\n")
    report = w.report(
        "seen",
        "Findings: an interrupted promotion is left half done.\n"
        f"{SEEN.format(cls=CLASS, at='app.py:3', url=URL)}\n"
        f"{SEEN.format(cls='lost-edit', at='app.py', url=URL2)}\n",
    )
    body = w.comment(report, "Shadow: 0 of 2 blocks would be notes\n", f"{CLASS} | lost-edit")
    w.tape.verdict(body, None)
    w.tape.add(3, out=w.tape.view(3, body))  # the rerun's view: the comment unchanged, no write
    w.tape.play()
    w.verdict(report)
    want = [{"kind": "escape", "class": CLASS, "where": "app.py", "evidence": URL}]
    assert w.logged("gh930", "escape") == want, w.logged("gh930", "escape")
    r = w.verdict(report)
    assert "unchanged" in r.err, r.err
    assert w.logged("gh930", "escape") == want, w.logged("gh930", "escape")
    w.taped()


def escape_clear(s: Scratch) -> None:
    """issue-lifecycle#acceptance-escape-clear (the module docstring)."""
    w = World(s)
    lane, h, r = w.lane, w.h, w.lane.repo

    def change(path: str, text: str) -> None:
        with (r / path).open("a") as f:
            f.write(text)
        lane.git("commit", "-qam", f"main: {path}")

    h["n1"] = lane.on(h["main"], lambda: change("notes.txt", "more\n"))
    h["n2"] = lane.on(h["n1"], lambda: change("app.py", "refuse\n"))
    lane.main_at(h["n2"])
    lane.git("symbolic-ref", "refs/remotes/origin/HEAD", f"refs/remotes/origin/{BASE}")
    main_ = f"origin/{BASE}"
    w.escape(0, "gh1300", CLASS, "app.py", URL)
    w.escape(0, "gh1300", CLASS, COMMAND, URL2)
    err = w.escape(1, "--clear", CLASS, "app.py", h["j"]).err
    assert f"commit {h['j'][:12]} is not on {main_}, the default branch" in err, err
    err = w.escape(1, "--clear", CLASS, "app.py", h["n1"]).err
    assert f"commit {h['n1'][:12]} does not touch app.py (it changes notes.txt)" in err, err
    err = w.escape(1, "--clear", CLASS, COMMAND, h["n2"]).err
    assert f"{COMMAND} is no path in {h['n2'][:12]}'s tree, so a public command" in err, err
    assert "--file PATH" in err, err
    w.escape(0, "--clear", CLASS, COMMAND, h["n2"], "--file", "app.py")
    w.escape(0, "--clear", CLASS, "app.py", h["n2"])
    err = w.escape(1, "--clear", CLASS, "app.py", h["n2"]).err
    assert f"no open escape of class {CLASS} at app.py" in err, err
    out = s.run([kit("octo-feather-lane"), "report"], env=brake_env(s)).out.split("\n")
    i = out.index("escapes (lanes/*.handoffs.jsonl, lanes/archive/*.handoffs.jsonl):")
    got = [x.split(" (lane ", 1)[0] for x in out[i + 1 : i + 3]]
    by = f"by {h['n2'][:12]}"
    assert got == [
        f"  cleared: class {CLASS} at app.py {by}",
        f"  cleared: class {CLASS} at {COMMAND} {by}",
    ], out
    assert not any(x.startswith("  open: ") for x in out), out
    block = HAND.format(cls=CLASS, at="app.py")
    report = w.report("again", f"Findings: an interrupted promotion is left half done.\n{block}\n")
    w.tape.verdict(w.comment(report, f"{NOTE}Shadow: 1 of 1 blocks would be notes\n", CLASS), None)
    w.tape.play()
    w.verdict(report)
    w.taped()
    # met again, cleared, met again, all in one second (the clock's stand-in): the last sighting,
    # logged after the clear, is open (review round 5 at 54dfc53e, #1591)
    clock(s, SECOND)
    w.escape(0, "gh1300", CLASS, "app.py", URL2)
    w.escape(0, "--clear", CLASS, "app.py", h["n2"])
    w.escape(0, "gh1300", CLASS, "app.py", URL3)
    out = s.run([kit("octo-feather-lane"), "report"], env=brake_env(s)).out.split("\n")
    opened = [x.split(" (lane ", 1)[0] for x in out if x.startswith("  open: ")]
    assert opened == [f"  open: class {CLASS} at app.py, seen {URL3}"], out
    ats = [
        x["at"]
        for x in map(json.loads, (w.lanes / "gh1300.handoffs.jsonl").read_text().splitlines())
    ]
    assert len({a[:19] for a in ats[-3:]}) == 1, f"not one second: {ats}"


def shadow_seen(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-shadow, a block linking a state seen for real (the module
    docstring)."""
    w = World(s)
    seen = HAND.format(cls="lost-edit", at="app.py").replace(
        "fix: refuse", f"fix: recover | seen: {URL2}"
    )
    report = w.report(
        "seen-hand",
        "Findings: an interrupted promotion is left half done.\n"
        f"{HAND.format(cls=CLASS, at='notes.txt')}\n{seen}\n",
    )
    shadow = f"{NOTE}Shadow: 1 of 2 blocks would be notes\n"
    w.tape.verdict(w.comment(report, shadow, f"{CLASS} | lost-edit"), None)
    w.tape.play()
    w.verdict(report)
    w.taped()
    reason = f"state set by hand: {PLANTED}"
    want = {"kind": "shadow", "pr": PR, "head": w.h["j"], "class": CLASS, "where": "notes.txt"}
    assert w.logged("gh930", "shadow") == [want | {"reason": reason}], w.logged("gh930", "shadow")
    assert w.logged("gh930", "escape") == [], w.logged("gh930", "escape")


if __name__ == "__main__":
    main(escape_scope, escape_seen, escape_clear, shadow_seen)
