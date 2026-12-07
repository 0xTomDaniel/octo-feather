"""The correction filer's rules, in-process at its interface, `file_corrections` of
scripts/correction_lanes.py (its module docstring; ticket #1083, seams agreed on it before any
test): what counts, when a class is due, refiling, recurrence (legacy duplicate issues included,
#1068), reflection-missed, where each files (the tracker of the repository owning its route,
#1004) and what it quotes, and the `target:` records refused. The rule: spec comms
#reflection-correction, issue-lifecycle #lanes-correction.

Each test writes a scratch state dir's lanes/ (lane_correction.py's helpers) and calls
file_corrections on it: the real github-issues scripts and gh calls over the testkit's gh
(testkit/gh.py, its store: each tracker its repository's issues and comments, every request in
its log), the scratch's environment and directory the process's for the call. No reflector
runs: what the lane and director reflections append, the commands' part (octo-feather-lane
archive, reflect; their wiring: test_lane_correction.py), is written as their finding lines,
dated NOW, the run's clock. Each test is the command scenario of the same name it replaced
(parity: tests/parity/lane-correction-*/), its facts the filer's: the lines the command prints
are each Outcome's text.

Deviations: lifecycle, other_lane, routed and counts replayed real gh's recordings of filing in
0xTomDaniel/spec-chat (the lanes' target) until #1004; under the route-owner rule they file in the
kit's tracker, which no tape recorded, and a tape is never recorded by filing a real issue, so they
run on the store (the tape, testkit/recordings/lane-correction.json, gone with them): the keys are
the store's, the lifecycle's first issue closed by the test at the closedAt the tape held, the
classes the fresh names the recordings needed (restated-rule, restated-rule-other, stale-doc,
judged-qc). A reflection-missed finding a reflection gives is dated by the run's clock, so
missed_at_once always ran on the store (director ruling, round 3).

The criterion-tagged tests run their scenario as its own command through `case`
(tests/gate/kit/lane_correction_filer.py, beside World), so the gate's qc capture records them:
it captures only a command run (tests/gate/conftest.py docstring, qc_command), never an
in-process call; their facts and assertions are as before.
"""

from __future__ import annotations

import json
import os
import re
from typing import TYPE_CHECKING

import pytest
from lane_correction import (
    CHANGES,
    CLOSED_AT,
    GH5_AT,
    HERE,
    KIT,
    LEGACY,
    MISSED,
    OLD,
    PRIV,
    TARGET,
    VIEW,
    comments,
    cr,
    created,
    director,
    filed,
    finding,
    gap,
    gh_issue,
    issue,
    issues,
    lane,
    put,
    quotes,
    rf,
    sent,
    target_lane,
    two,
)
from lane_correction_filer import (
    World,
    legacy_duplicates,
    legacy_quote,
    recurrence,
    reflection_missed,
    route_owner,
)
from testkit import Scratch

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    Case = Callable[..., None]


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    """A World whose scratch environment (the testkit's gh first on PATH, its store) and
    directory are this process's while the test runs."""
    s = Scratch(tmp_path)
    for k in [k for k in os.environ if k not in s.env]:
        monkeypatch.delenv(k)
    for k, v in s.env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.chdir(s.root)
    return World(s)


@pytest.mark.criterion("comms#acceptance-reflect-files-route-owner")
def test_lane_correction_route_owner(case: Case) -> None:
    case(route_owner)


def test_lane_correction_refusal(world: World) -> None:
    """A `target:` route whose lane record's repository was re-created after the lane started
    (0xTomDaniel/spec-chat, gh's recorded answer), renamed, or not named: refused naming the
    record to fix, nothing filed in any tracker."""
    s, top = world.s, world.top
    (rec,) = json.loads(VIEW.read_text())
    s.gh.store(f"api/repos/{TARGET}.json", json.loads(rec["out"]))
    created(s, "owner/old", "2026-10-01T00:00:00Z", "owner/new")
    created(s, PRIV, "2026-10-01T00:00:00Z")
    target_lane(top, "s1", cr("2026-11-02T00:00:00Z", "own-rule", "s1 a"), archived=True)
    target_lane(top, "s2", cr("2026-11-03T00:00:00Z", "own-rule", "s2 b"))
    world.reflected("s2", "class: own-rule | question: undetected-rule | route: target: "
                    "src/rule.py | summary: s2 own rule")  # fmt: skip
    for repo, why in (
        (TARGET, "created 2026-11-13T03:20:54Z, after the lane started"),
        ("owner/old", "is now owner/new"),
        ("", "names no repository"),
    ):
        target_lane(top, "s2", cr("2026-11-03T00:00:00Z", "own-rule", "s2 b"), repo=repo)
        world.reflected("s2", "class: own-rule | question: undetected-rule | route: target: "
                        "src/rule.py | summary: s2 own rule")  # fmt: skip
        out = world.refused()
        assert str(top / "lanes" / "s2.toml") in out, (repo, out)
        assert why in out, (repo, out)
        for r in (KIT, PRIV, TARGET, "owner/old", "owner/new", HERE):
            assert issues(s, r) == [], (repo, r, out)


def test_lane_correction_lifecycle(world: World) -> None:
    """#acceptance-reflect-files-correction, #acceptance-writer-route-lane: archived gh1 logged one
    restated-rule finding, target lane gh2's review the second, the director reflection routes
    the class to a kit role: filing files it in the kit's tracker (the route's owner, never gh2's
    target), quoting gh1's finding, gh2's by lane, date and class, and the route, the key
    printed. Its issue closed after the class's latest finding: nothing; closed before a newer
    one: files again (an open one, a new finding: recurrence)."""
    s, top = world.s, world.top
    cls, route = "restated-rule", "agents/implementer.md Rules"
    gh12 = ("gh1 restated the merge rule", "gh2 restated the gate rule")
    lane(top, "gh1", cr("2026-10-20T00:00:00Z", cls, gh12[0]), repo=KIT, archived=True)
    lane(top, "gh2", cr("2026-10-21T00:00:00Z", cls, gh12[1]), repo=TARGET)
    why = "summary: 2 code-review findings in gh1, gh2"
    world.reflected("director", f"class: {cls} | question: writer-route | route: {route} | {why}")
    out = world.file()
    assert filed("1", KIT, cls, two(route)) in out, f"filing: {out}"
    (i,) = sent(s)
    gh2 = f"- gh2 2026-10-21T00:00:00Z {cls}"
    quotes(i, KIT, cls, f"Class: {cls}", f"Route: {route}", gh12[0], gh2)
    assert gh12[1] not in i.body, f"quoted a target lane's summary: {i.body}"
    assert "question list" not in i.body, i.body
    assert (issues(s, TARGET), issues(s)) == ([], []), "filed in a contributing lane's tracker"

    lane(top, "gh4", cr("2026-10-23T00:00:00Z", cls, "gh4 again"), repo=KIT)
    put(s, KIT, issue(s, 1, KIT) | {"state": "CLOSED", "closedAt": CLOSED_AT})
    out = world.file()
    assert len(sent(s)) == 1, f"closed after the latest finding: filed again: {out}"
    lane(top, "gh5", cr(GH5_AT, cls, "gh5 after the close"), repo=KIT)
    out = world.file()
    want = filed("2", KIT, cls)
    assert any(x.startswith(want) for x in out), f"closed before the latest finding: {out}"


def test_lane_correction_other_lane(world: World) -> None:
    """Every due class files, whichever lane's reflection runs: archived gh1 and gh2 hold one
    restated-rule-other finding each, filing beside unrelated gh3 files the class in the kit's
    tracker (no route: the kit's) quoting both; a further filing files nothing."""
    s, top = world.s, world.top
    cls = "restated-rule-other"
    gh12 = ("gh1 restated the merge rule", "gh2 restated the gate rule")
    for n, (name, summary) in enumerate(zip(("gh1", "gh2"), gh12, strict=True)):
        at = f"2026-10-2{n}T00:00:00Z"
        lane(top, name, cr(at, cls, summary), repo=KIT, archived=True)
    lane(top, "gh3", repo=KIT)
    out = world.file()
    want = filed("1", KIT, cls, two("none given by a reflection"))
    assert want in out, f"other lane: due class not filed: {out}"
    (i,) = sent(s)
    quotes(i, KIT, cls, *gh12)
    lane(top, "gh4", repo=KIT)
    out = world.file()
    assert out == [], f"other lane: refiled: {out}"
    assert len(sent(s)) == 1, f"other lane: refiled: {sent(s)}"


def test_lane_correction_routed(world: World) -> None:
    """#acceptance-writer-route-lane: the class's findings in lanes, the director routes it: filed
    in the kit's tracker naming the route."""
    s, top = world.s, world.top
    cls, route = "stale-doc", "agents/code-reviewer.md Rules"
    for n, name in enumerate(("gh1", "gh2")):
        at, summary = f"2026-10-2{n}T00:00:00Z", f"{name} check missed a stale doc"
        lane(top, name, cr(at, cls, summary), repo=KIT, archived=True)
    why = "summary: 2 code-review findings in gh1, gh2"
    world.reflected("director", f"class: {cls} | question: writer-route | route: {route} | {why}")
    out = world.file()
    assert filed("1", KIT, cls, two(route)) in out, f"routed: {out}"
    (i,) = sent(s)
    quotes(i, KIT, cls, f"Route: {route}")


def test_lane_correction_counts(world: World) -> None:
    """What counts: two reflection findings of a class in two lanes, two blocking ones in one
    lane, a non-blocking review finding beside a blocking one, or the director log's: none due; a
    blocking product-judge (qc) finding counts."""
    s, top = world.s, world.top
    q = {"blocking": False, "question": "undetected-rule", "route": "r"}
    lane(
        top,
        "gh1",
        rf("2026-10-20T00:00:00Z", "refl-only", "gh1 reflection", **q),
        cr("2026-10-20T00:00:00Z", "one-lane", "gh1 a"),
        cr("2026-10-20T01:00:00Z", "one-lane", "gh1 b"),
        cr("2026-10-20T02:00:00Z", "judged-qc", "gh1 review"),
        repo=KIT,
        archived=True,
    )
    lane(
        top,
        "gh2",
        rf("2026-10-21T00:00:00Z", "refl-only", "gh2 reflection", **q),
        cr("2026-10-21T01:00:00Z", "one-lane", "gh2 note", blocking=False),
        cr("2026-10-21T02:00:00Z", "judged-qc", "gh2 judge", "qc"),
        repo=KIT,
        archived=True,
    )
    director(top, finding("2026-10-22T00:00:00Z", "one-lane", "director saw it"))
    lane(top, "gh3", repo=KIT)
    out = world.file()
    want = filed("1", KIT, "judged-qc", "(2 findings; ")
    assert any(x.startswith(want) for x in out), f"counts: want judged-qc filed: {out}"
    assert len(sent(s)) == 1, f"counts: want only judged-qc filed: {sent(s)}"


def test_lane_correction_missed_at_once(world: World) -> None:
    """#acceptance-reflection-missed-lane: lane gh6's reflection and the director reflection each
    give a reflection-missed finding: both file at once in the kit's tracker (every
    reflection-missed finding's), not gh6's target, one issue titled MISSED naming the question
    list, quoting the director's finding and gh6's by lane, date and class only; owner-caught
    findings twice in the director log file nothing. Filing again, no new finding: nothing filed
    or commented."""
    s, top = world.s, world.top
    caught = "owner-caught-stale-pr"
    director(
        top,
        finding("2026-10-25T00:00:00Z", caught, "a"),
        finding("2026-10-25T01:00:00Z", caught, "b"),
    )
    lane(top, "gh6", repo=TARGET)
    mine = "gh1 reflection found no gap; gh6 review found the rule broken; reword undetected-rule"
    theirs = "owner caught a stale PR after the last reflection; add a stale-PR question"
    world.reflected("gh6", "class: reflection-missed | question: reflection-missed | route: "
                    f"reflection/questions.json undetected-rule | summary: {mine}")  # fmt: skip
    world.reflected("director", "class: reflection-missed | question: director-reflection-missed"
                    " | route: reflection/questions.json owner-asked | summary: "
                    f"{theirs}")  # fmt: skip
    out = world.file()
    want = filed(
        "1", KIT, "reflection-missed", "(2 findings; route: reflection/questions.json owner-asked)"
    )
    assert want in out, f"not filed in the kit: {out}"
    assert (issues(s, KIT), issues(s, TARGET), issues(s)) == ([1], [], []), out
    d = issue(s, 1, KIT)
    assert d["title"] == MISSED, d
    body = str(d["body"])
    for q in (CHANGES, theirs, "\n- gh6 "):
        assert q in body, (q, d)
    assert re.search(r"(?m)^- gh6 \S+ reflection-missed$", body), body
    for leak in (mine, "undetected-rule"):
        assert leak not in body, (leak, body)
    out = world.file()
    assert out == [], f"refiled: {out}"
    assert (issues(s, KIT), comments(s, 1, KIT)) == ([1], []), f"wrote again: {out}"


@pytest.mark.criterion("comms#acceptance-reflect-recurrence-comments")
def test_lane_correction_recurrence(case: Case) -> None:
    case(recurrence)


@pytest.mark.criterion("comms#acceptance-reflect-recurrence-comments")
def test_lane_correction_legacy_quote(case: Case) -> None:
    case(legacy_quote)


@pytest.mark.criterion("comms#acceptance-reflect-recurrence-comments")
def test_lane_correction_legacy_duplicates(case: Case) -> None:
    case(legacy_duplicates)


@pytest.mark.criterion("issue-lifecycle#acceptance-reflection-missed-lane")
def test_lane_correction_reflection_missed(case: Case) -> None:
    case(reflection_missed)


def test_lane_correction_malformed(world: World) -> None:
    """gh's issue list printing an issue not in its form (each field below wrong or missing):
    refused naming the issue and the fix, nothing written."""
    s, top = world.s, world.top
    (top / "director.handoffs.jsonl").write_text(
        '{"at":"2026-11-05T01:02:03Z","kind":"finding","class":"reflection-missed",'
        '"question":"director-reflection-missed","route":"r","summary":"old gap"}\n'
    )
    good = gh_issue(1, LEGACY, OLD)
    for bad in (
        {"comments": ""},
        {"comments": None},
        {"comments": [1]},
        {"comments": [{"body": 2}]},
        {"comments": [{"author": {"login": "x"}}]},
        {"body": None},
        {"title": 5},
        {"state": None},
        {"closedAt": 3},
        {"number": "1"},
        {"number": True},
    ):
        put(s, KIT, good | bad, 1)
        out = world.refused()
        for want in ("item 1", "is not gh's issue JSON", "update gh, then rerun"):
            assert want in out, (bad, out)
        assert issues(s, KIT) == [1], (bad, issues(s, KIT))
        assert issue(s, 1, KIT) == good | bad, (bad, out)


def test_lane_correction_two_targets(world: World) -> None:
    """Archived gh1 (owner/target-a) and gh2 (owner/target-b) each logged a reflection-missed
    gap: the kit's tracker (every reflection-missed finding's) holds one issue, quoting each by
    lane, date and class only; neither target's tracker holds one."""
    s, top = world.s, world.top
    lane(top, "gh1", gap(1, "gap in target A"), repo="owner/target-a", archived=True)
    lane(top, "gh2", gap(2, "gap in target B"), repo="owner/target-b")
    world.file()
    assert issues(s, KIT) == [1], issues(s, KIT)
    body = str(issue(s, 1, KIT)["body"])
    for want in (
        "- gh1 2026-11-01T00:00:00Z reflection-missed",
        "- gh2 2026-11-02T00:00:00Z reflection-missed",
    ):
        assert want in body, (want, body)
    for leak in ("gap in target", "target-a", "target-b"):
        assert leak not in body, (leak, body)
    for repo in ("owner/target-a", "owner/target-b", HERE):
        assert issues(s, repo) == [], (repo, issues(s, repo))


def test_lane_correction_one_target(world: World) -> None:
    """Archived gh1 and gh2, both of owner/target, each logged a reflection-missed gap no issue
    quotes; the kit's tracker holds an open legacy issue #5: filing adds exactly one comment on
    #5, quoting both by lane, date and class only, files none, and writes nothing in
    owner/target's tracker; filing beside gh3 then adds nothing."""
    s, top = world.s, world.top
    put(s, KIT, gh_issue(5, LEGACY, OLD))
    lane(top, "gh1", gap(1, "first new gap"), repo="owner/target", archived=True)
    lane(top, "gh2", gap(2, "second new gap"), repo="owner/target")
    world.file()
    assert (issues(s, KIT), issues(s, "owner/target")) == ([5], []), issues(s, KIT)
    (c,) = comments(s, 5, KIT)
    assert "- gh1 2026-11-01T00:00:00Z reflection-missed\n" in c, c
    assert c.endswith("- gh2 2026-11-02T00:00:00Z reflection-missed"), c
    assert "new gap" not in c, c
    assert "running count 3" in c, c
    lane(top, "gh3", repo="owner/target")
    world.file()
    assert len(comments(s, 5, KIT)) == 1, comments(s, 5, KIT)


def test_lane_correction_kit_lane(world: World) -> None:
    """A lane of the kit itself (its tracker the director's), its lane and director reflections
    each finding a reflection-missed gap: the kit's tracker holds one issue, quoting both."""
    s, top = world.s, world.top
    lane(top, "gh5", repo=KIT)
    world.reflected("gh5", "class: reflection-missed | question: reflection-missed | route: r1 | "
                    "summary: lane gap")  # fmt: skip
    world.reflected("director", "class: reflection-missed | question: director-reflection-missed"
                    " | route: r2 | summary: director gap")  # fmt: skip
    world.file()
    assert issues(s, KIT) == [1], issues(s, KIT)
    body = str(issue(s, 1, KIT)["body"])
    assert "route r1: lane gap" in body, body
    assert "route r2: director gap" in body, body
    assert comments(s, 1, KIT) == [], "commented on the issue it just filed"
