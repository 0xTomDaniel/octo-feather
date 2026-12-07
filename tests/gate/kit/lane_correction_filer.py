"""The tagged scenarios of tests/gate/kit/test_lane_correction_filer.py (what they prove and how
the world is built: that file's docstring), this file their command (testkit.main), so the gate
runs each through the qc capture (`case`, qc_command: tests/gate/conftest.py docstring, quality
#qc-capture); an in-process test is never captured. Each calls file_corrections in this
process, its environment and directory the scratch's, as that file's `world` fixture sets them
for its untagged tests; World, the scratch both share, lives here.
"""

from __future__ import annotations

import os

import pytest
from testkit import Scratch, main  # first: it puts scripts/ on sys.path (testkit's header)

# isort: split
from correction_lanes import Outcome, Refused, file_corrections
from lane_correction import (
    CHANGES,
    DUP,
    KIT,
    LEGACY,
    MISSED,
    OLD,
    PRIV,
    TARGET,
    comments,
    cr,
    created,
    director,
    filed,
    gh_issue,
    issue,
    issues,
    lane,
    put,
    rf,
    target_lane,
    two,
)

NOW = "2026-11-19T12:00:00Z"  # a reflection's findings' at: the run's clock in the commands


class World:
    """One test's scratch: S (its gh store), TOP its state dir."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        self.top = s.root / "state" / "octo-feather"
        self.top.mkdir(parents=True)

    def file(self) -> list[str]:
        """file_corrections on TOP's lanes/: the lines the command prints for its outcomes."""
        return said(file_corrections(self.top / "lanes"))

    def refused(self) -> str:
        """file_corrections refusing: its message."""
        with pytest.raises(Refused) as e:
            file_corrections(self.top / "lanes")
        return str(e.value)

    def reflected(self, who: str, *replies: str) -> None:
        """The finding lines WHO's reflection appends ("director": the director log's, no
        blocking; else lane WHO's, blocking false) for REPLIES, each `class: C | question: Q |
        route: R | summary: S` as the reflector's reply gives it."""
        lines: list[str] = []
        for r in replies:
            f = dict(x.split(": ", 1) for x in r.split(" | "))
            more: dict[str, object] = {} if who == "director" else {"blocking": False}
            more |= {"question": f["question"], "route": f["route"]}
            lines.append(rf(NOW, f["class"], f["summary"], **more))
        if who == "director":
            director(self.top, *lines)
            return
        with (self.top / "lanes" / f"{who}.handoffs.jsonl").open("a") as log:
            log.write("".join(f"{x}\n" for x in lines))


def said(outcomes: list[Outcome]) -> list[str]:
    return [x for o in outcomes for x in o.text.splitlines()]


def _world(s: Scratch) -> World:
    """A World whose scratch environment (the testkit's gh first on PATH, its store) and
    directory are this process's, as the test file's `world` fixture makes them."""
    os.environ.clear()
    os.environ.update(s.env)
    os.chdir(s.root)
    return World(s)


def route_owner(s: Scratch) -> None:
    """#acceptance-reflect-files-route-owner, the #850 regression: blocking findings of kit-skill
    in kit lane gh1 and private target lane x1 (x1's reflection routing it, untagged, in its own
    words), the director routing it to a kit skill; of target-only in x1, x2 and kit lane gh1,
    x2's lane reflection routing it `target:`; of own-only in kit lanes gh0 and gh1 alone, x2's
    reflection routing it `target:` too. Filing files kit-skill only in the kit's tracker,
    quoting x1's finding by lane, date and class alone and naming only the director's route;
    target-only only in PRIV's, quoting only x1's, x2's and x2's routing reflection finding;
    own-only only in PRIV's, quoting x2's routing reflection finding (never zero findings);
    nothing in the current directory's tracker."""
    world = _world(s)
    s, top = world.s, world.top
    created(s, PRIV, "2026-10-01T00:00:00Z")
    private = "PRIVATE exo internals"
    at = ("2026-11-02T00:00:00Z", "2026-11-03T00:00:00Z", "2026-11-04T00:00:00Z")
    q = {"blocking": False, "question": "undetected-rule", "route": f"{private} route"}
    lane(
        top,
        "gh1",
        cr(at[0], "kit-skill", "gh1 kit finding"),
        cr(at[0], "target-only", "gh1 kit finding of target-only"),
        cr(at[0], "own-only", "gh1 kit finding of own-only"),
        repo=KIT,
        archived=True,
    )
    lane(top, "gh0", cr(at[0], "own-only", "gh0 kit finding of own-only"), repo=KIT, archived=True)
    target_lane(
        top,
        "x1",
        cr(at[1], "kit-skill", f"{private} x1 kit-skill"),
        rf(at[1], "kit-skill", f"{private} x1 reflection", **q),
        cr(at[1], "target-only", "x1 target-only finding"),
        archived=True,
    )
    target_lane(top, "x2", cr(at[2], "target-only", "x2 target-only finding"))
    world.reflected("x2", "class: target-only | question: undetected-rule | "
                    "route: target: src/exo/rules.py | summary: x2 found its own rule unchecked",
                    "class: own-only | question: undetected-rule | "
                    "route: target: src/exo/own.py | summary: x2 own-only reflection")  # fmt: skip
    route = ".agents/skills/tdd/SKILL.md Seams"
    world.reflected("director", f"class: kit-skill | question: writer-route | route: {route} | "
                    "summary: 2 code-review findings in gh1, x1")  # fmt: skip
    out = world.file()
    assert filed("1", KIT, "kit-skill", two(route)) in out, out
    for cls, rest in (
        ("target-only", "(3 findings; route: target: src/exo/rules.py)"),
        ("own-only", "(1 finding; route: target: src/exo/own.py)"),
    ):
        assert any(x.endswith(f" in github-issues {PRIV} for {cls} {rest}") for x in out), out
    assert (issues(s, KIT), issues(s, PRIV), issues(s)) == ([1], [1, 2], []), out
    titled = {str(issue(s, n, PRIV)["title"]).split()[1].rstrip("]"): n for n in (1, 2)}
    kit_issue, priv_issue = issue(s, 1, KIT), issue(s, titled["target-only"], PRIV)
    assert "kit-skill" in str(kit_issue["title"]), kit_issue
    body = str(kit_issue["body"])
    assert f"Route: {route}\n" in body, body
    assert "- gh1 2026-11-02T00:00:00Z code-review: gh1 kit finding" in body, body
    assert "\n- x1 2026-11-03T00:00:00Z kit-skill\n" in body + "\n", body
    for leak in (private, "exo", "target-only"):
        assert leak not in body, (leak, body)
    assert "target-only" in str(priv_issue["title"]), priv_issue
    body = str(priv_issue["body"])
    for want in (
        "Route: target: src/exo/rules.py\n",
        "x1 target-only finding",
        "x2 target-only finding",
        "reflection (undetected-rule), route target: src/exo/rules.py: x2 found its own rule",
    ):
        assert want in body, (want, body)
    assert "gh1" not in body, body
    body = str(issue(s, titled["own-only"], PRIV)["body"])
    assert "Findings (1):\n- x2 " in body, body
    assert "route target: src/exo/own.py: x2 own-only reflection" in body, body
    assert "gh0" not in body, body
    assert "gh1" not in body, body


def recurrence(s: Scratch) -> None:
    """Kit lanes gh1, gh2 each logged a duplicated-rule finding its open issue #7 in the kit's
    tracker (the route owner: no route) quotes (#9 open too, newer); private target lane gh3's
    review logs a third: the criterion's outcome, on #7, the oldest open, gh3's finding by lane,
    date and class only; the running count 3; no other tracker. Filing again: nothing."""
    world = _world(s)
    s, top = world.s, world.top
    for n, at in (("gh1", "2026-10-20"), ("gh2", "2026-10-21")):
        summary = f"{n} restated a rule"
        lane(top, n, cr(f"{at}T00:00:00Z", "duplicated-rule", summary), repo=KIT, archived=True)
    body = (
        "Findings (2):\n- gh1 2026-10-20T00:00:00Z code-review: gh1 restated a rule\n"
        "- gh2 2026-10-21T00:00:00Z code-review: gh2 restated a rule\n"
    )
    for n in (9, 7):
        put(s, KIT, gh_issue(n, DUP, body))
    target_lane(top, "gh3", cr("2026-10-22T00:00:00Z", "duplicated-rule", "gh3 restated it again"))
    out = "\n".join(world.file())
    assert issues(s, KIT) == [7, 9], f"filed a new issue: {issues(s, KIT)} {out}"
    assert (issues(s, PRIV), issues(s)) == ([], []), (
        f"wrote to a contributing lane's tracker: {out}"
    )
    assert comments(s, 9, KIT) == [], "commented on the newer open issue"
    (c,) = comments(s, 7, KIT)
    assert "\n- gh3 2026-10-22T00:00:00Z duplicated-rule" in f"{c}\n", c
    assert "restated it again" not in c, f"quoted a target lane's summary: {c}"
    assert "running count 3" in c, c
    assert "gh1 restated" not in c, f"quoted an old finding: {c}"
    assert "gh2 restated" not in c, f"quoted an old finding: {c}"
    assert f"correction lane: commented https://github.com/{KIT}/issues/7#issuecomment-1001" in out
    assert "- gh3 2026-10-22T00:00:00Z duplicated-rule" in out, f"comment not printed: {out}"
    lane(top, "gh4", repo=KIT)
    out = "\n".join(world.file())
    assert out == "", out
    assert (issues(s, KIT), len(comments(s, 7, KIT))) == ([7, 9], 1), f"commented again: {out}"


def legacy_quote(s: Scratch) -> None:
    """The kit's open test-is-check issue #4, filed before #1004 as #849 was, quotes kit lane
    gh586's finding and target lane specchat-gh221's in full. Filing beside gh5 (no finding) adds
    nothing: specchat-gh221's finding, now quoted minimally, is the one #4 already quotes. Then
    private lane x3's new finding: one comment, x3's alone, minimally, running count 3."""
    world = _world(s)
    s, top = world.s, world.top
    cls = "test-is-check"
    old = ("2026-11-05T20:56:49Z", "2026-11-11T01:17:25Z")
    lane(top, "gh586", cr(old[0], cls, "ci_scope scans workflow text"), repo=KIT, archived=True)
    spec = "TIMING-QUALIFIED scan of the spec-chat gate"
    lane(top, "specchat-gh221", cr(old[1], cls, spec), repo=TARGET, archived=True)
    body = (
        f"Class: {cls}\nRoute: none given by a reflection\n\nFindings (2):\n"
        f"- gh586 {old[0]} code-review: ci_scope scans workflow text\n"
        f"- specchat-gh221 {old[1]} code-review: {spec}\n"
    )
    put(s, KIT, gh_issue(4, f"[correction-lane {cls}] repeated finding class: {cls}", body))
    lane(top, "gh5", repo=KIT)
    out = world.file()
    assert out == [], f"a finding #4 quotes in full counted as new: {out}"
    assert comments(s, 4, KIT) == [], out
    target_lane(top, "x3", cr("2026-11-12T00:00:00Z", cls, "x3 private text"))
    out = world.file()
    (c,) = comments(s, 4, KIT)
    assert "1 new finding; running count 3." in c, c
    assert c.endswith("\n\n- x3 2026-11-12T00:00:00Z test-is-check"), c
    assert issues(s, KIT) == [4], out


def legacy_duplicates(s: Scratch) -> None:
    """#acceptance-reflect-recurrence-comments, the #1068 regression: lane gh7's log holds three
    reflection-missed findings of one reflection run (one date), each quoted in full by its own
    legacy duplicate issue in the kit's tracker (#2 open, #3 closed, #4 open), #5 (closed)
    quoting the first again: filing comments nothing. Its reflection then finds a new gap: one
    comment, on #2, quoting it alone, running count 4 (each quoted finding once). Filing again
    adds nothing."""
    world = _world(s)
    s, top = world.s, world.top
    at = "2026-11-06T00:00:00Z"
    old = [f"gh7 old gap {x}" for x in "abc"]
    q = {"question": "reflection-missed", "route": "r"}
    lane(top, "gh7", *(rf(at, "reflection-missed", x, **q) for x in old), repo=KIT)
    line = f"- gh7 {at} reflection (reflection-missed), route r: "
    for n, title, x, state in (
        (2, LEGACY, old[0], "OPEN"),
        (3, MISSED, old[1], "CLOSED"),
        (4, LEGACY, old[2], "OPEN"),
        (5, LEGACY, old[0], "CLOSED"),
    ):
        closed = None if state == "OPEN" else "2026-11-07T00:00:00Z"
        d = gh_issue(n, title, f"{CHANGES}\n\nFindings (1):\n{line}{x}")
        put(s, KIT, d | {"state": state, "closedAt": closed})
    out = world.file()
    assert out == [], f"re-quoted findings legacy duplicates quote: {out}"
    assert [comments(s, n, KIT) for n in (2, 3, 4, 5)] == [[]] * 4, out
    new = "gh7 new gap d"
    world.reflected("gh7", "class: reflection-missed | question: reflection-missed | route: r | "
                    f"summary: {new}")  # fmt: skip
    out = world.file()
    (c,) = comments(s, 2, KIT)
    assert "1 new finding; running count 4." in c, c
    assert c.endswith(f", route r: {new}"), c
    assert not any(x in c for x in old), f"re-quoted an old finding: {c}"
    assert [comments(s, n, KIT) for n in (3, 4, 5)] == [[]] * 3, out
    assert any(x.startswith("correction lane: commented ") for x in out), out
    out = world.file()
    assert out == [], out
    assert (issues(s, KIT), len(comments(s, 2, KIT))) == ([2, 3, 4, 5], 1), f"wrote again: {out}"


def reflection_missed(s: Scratch) -> None:
    """An open legacy timestamped reflection-missed issue #5 in the kit's tracker quoting the
    director's old finding; the director reflection gives a new one: a comment on #5, then
    filing again with none adds nothing; then #5 closed before the next finding: a new issue."""
    world = _world(s)
    s, top = world.s, world.top
    (top / "director.handoffs.jsonl").write_text(
        '{"at":"2026-11-05T01:02:03Z","kind":"finding","class":"reflection-missed",'
        '"question":"director-reflection-missed","route":"r","summary":"old gap"}\n'
    )
    put(s, KIT, gh_issue(5, LEGACY, OLD))
    new_gap = "owner caught a stale PR after the last reflection; add a stale-PR question"
    world.reflected(
        "director",
        "class: reflection-missed | question: director-reflection-missed | route: "
        f"reflection/questions.json owner-asked | summary: {new_gap}",
    )
    out = "\n".join(world.file())
    assert issues(s, KIT) == [5], f"filed a new issue: {issues(s, KIT)} {out}"
    (c,) = comments(s, 5, KIT)
    assert f"route reflection/questions.json owner-asked: {new_gap}" in c, c
    assert "- director " in c, c
    assert "running count 2" in c, c
    assert "old gap" not in c, c
    assert new_gap in out, f"comment not printed: {out}"
    out = "\n".join(world.file())
    assert out == "", out
    assert (issues(s, KIT), len(comments(s, 5, KIT))) == ([5], 1), f"wrote again: {out}"
    put(s, KIT, issue(s, 5, KIT) | {"state": "CLOSED", "closedAt": "2026-11-06T00:00:00Z"})
    out = "\n".join(world.file())
    assert issues(s, KIT) == [5, 6], out
    new = issue(s, 6, KIT)
    assert new["title"] == MISSED, new
    assert new_gap in str(new["body"]), new
    assert CHANGES in str(new["body"]), new
    assert "old gap" in str(new["body"]), new
    assert len(comments(s, 5, KIT)) == 1, "commented on a closed issue"
    assert issues(s) == [], "wrote to another tracker than the kit's"


if __name__ == "__main__":
    main(route_owner, recurrence, legacy_quote, legacy_duplicates, reflection_missed)
