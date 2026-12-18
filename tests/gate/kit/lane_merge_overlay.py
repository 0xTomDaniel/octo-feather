"""The scenario of tests/gate/kit/test_lane_merge_overlay.py (its item), this file its command
(testkit.main): the merge ask check names each role the box ran off its committed default while
the lane ran (roles spec #role-overlay, #acceptance-overlay-merge-ask; #1773).

The recorded lane of tests/gate/kit/lane_review_resolution.py (its docstring: the scratch lane, PR
946 and the tape of real gh's answers), replayed as tests/gate/kit/lane_merge_review_facts.py
replays it: two failing merge asks (no resolution verdict yet, then no Reviewed proof), then the
one that passes. The lane
gh930's record in the session state names the PR and its started_at. Then the box's director log
holds the overlay lines box_config.logged writes (as a launch logs them): the implementer's
thinking set low before the lane started, xhigh, then high while it ran; and the box's overlay for
the implementer (the scratch XDG_CONFIG_HOME's octo-feather/agents/implementer.md) sets thinking
high now, and its overlay for the code reviewer sets a model of the implementer's family, which
the launcher refuses. Each ask names the implementer as run off default with the thinking level,
each value and the overlay file, and the code reviewer's overlay as refused at launch, never in
effect; its verdict (exit, section and every other line, failing or passing) is
the same as without them: the ask with them replays the same recorded answers as the one without
(the call log as it stood before it, so the Nth call of each request is the same: testkit/gh.py).
"""

from __future__ import annotations

import json
import re

from lane_review_resolution import PR, ST, Lane, build
from testkit import ROOT, Ran, Scratch, main, tool_homes

HEADING = (
    "Roles run off default while the lane ran (roles #role-overlay; shown only: the check passes "
    "or fails the same without it):"
)
# a model of the implementer's family (its role file's, anthropic): a code reviewer overlay setting
# it is one the launcher refuses (pi-role overlay, docs/adr/0007), so never in effect
SAME_FAMILY = "anthropic/claude-sonnet-5-5"
STARTED, BEFORE, T1, T2 = (
    "2026-12-10T09:00:00Z",
    "2026-12-09T09:00:00Z",
    "2026-12-11T09:00:00Z",
    "2026-12-12T09:00:00Z",
)


def cut(text: str) -> tuple[list[str], str]:
    """TEXT's roles off default block (its `- ` lines), and TEXT with the block, its heading and
    the blank line before it cut."""
    ls = text.split("\n")
    i = ls.index(HEADING)
    j = i + 1
    while j < len(ls) and ls[j].startswith("- "):
        j += 1
    return ls[i + 1 : j], "\n".join(ls[: i - 1] + ls[j:])


def streams(r: Ran, failed: int) -> tuple[str, str]:
    """R's (stream with the block, other): a failing ask's stderr, a passing one's stdout."""
    return (r.err, r.out) if failed else (r.out, r.err)


def named(block: list[str], want: list[str], refused: str) -> None:
    """BLOCK is WANT, then the one line naming the code reviewer's overlay refused (REFUSED)."""
    assert block[:2] == want, block
    assert len(block) == 3, f"the reviewer's overlay named once, refused: {block}"
    assert block[2].startswith(refused), f"the reviewer's overlay not refused: {block}"


def overlay_merge_ask(s: Scratch) -> None:
    """roles#acceptance-overlay-merge-ask: a lane during which the box's overlay set the
    implementer's thinking off its role file's: merge-ask names the implementer as run off
    default, with the thinking level, its values and the overlay file; without them the same ask
    fails, then passes, the same."""
    lane = Lane(s)
    build(lane)
    s.env |= tool_homes()  # pi-role reads an overlay with the kit's uv (scripts/box_config.py)
    role_file = (ROOT / "agents" / "implementer.md").read_text()
    default = re.findall(r"^thinking: *(\S+)$", role_file, re.MULTILINE)
    assert default == ["medium"], f"the fixture needs the implementer's at medium: {default}"
    h, clear = lane.h, str(s.root / "clear")
    m12 = h["m"][:12]
    state = s.root / "xdg" / "octo-feather"
    (state / "lanes").mkdir(parents=True, exist_ok=True)
    (state / "lanes" / "gh930.toml").write_text(
        f'supervisor = "w9:p1"\nrepository = "o/r"\npr = {PR}\nstarted_at = "{STARTED}"\n'
    )
    f = s.root / "config" / "octo-feather" / "agents" / "implementer.md"
    cr = f.with_name("code-reviewer.md")
    refused = (
        f"- refused at launch: code-reviewer: role overlay {cr}: the reviewer must use a different "
        "family from the implementer's"
    )
    mark = {"kind": "overlay", "role": "implementer", "key": "thinking", "file": str(f)}
    logged = [
        {"at": BEFORE, **mark, "value": "low", "previous": "medium"},
        {"at": T1, **mark, "value": "xhigh", "previous": "low"},
        {"at": T2, **mark, "value": "high", "previous": "xhigh"},
    ]
    want = [
        (
            f"- implementer: thinking high (role file: medium), role overlay {f}; in effect now, "
            f"logged {T2}"
        ),
        f"- implementer: thinking xhigh (role file: medium), role overlay {f}; logged {T1}",
    ]

    def both(want_exit: int) -> None:
        """merge-ask on a box that ran every role on its defaults, then on one whose overlay set
        the implementer's thinking while the lane ran: both exit WANT_EXIT, the second names the
        implementer (want), and is otherwise the first."""
        s.env["XDG_CONFIG_HOME"] = str(s.root / "plain-config")
        (state / "director.handoffs.jsonl").unlink(missing_ok=True)
        calls = (s.gh.dir / "log").read_text()
        plain = lane.lane(want_exit, "merge-ask", str(PR), *ST)
        (s.gh.dir / "log").write_text(calls)  # the tape answers the second ask as the first
        assert HEADING not in plain.out + plain.err, plain.out + plain.err
        s.env["XDG_CONFIG_HOME"] = str(s.root / "config")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("---\n# a deeper think on this box\nthinking: high\n---\n")
        cr.write_text(f"---\nmodel: {SAME_FAMILY}\n---\n")  # pi-role refuses it (family)
        (state / "director.handoffs.jsonl").write_text(
            "".join(json.dumps(d) + "\n" for d in logged)
        )
        off = lane.lane(want_exit, "merge-ask", str(PR), *ST)
        f.unlink()
        cr.unlink()
        block, rest = cut(streams(off, want_exit)[0])
        assert (rest, streams(off, want_exit)[1]) == streams(plain, want_exit), "differs"
        named(block, want, refused)

    lane.setpr(h["h2"], "")
    j_report = s.root / "clear-j"
    j_report.write_text(f"{(s.root / 'clear').read_text()}Range: {h['b']}..{h['j']}\n")
    h["url"] = lane.lane(0, "verdict", str(PR), h["j"], str(j_report)).out
    lane.setpr(h["h2"], lane.body(h["h2"], h["m"]))
    both(1)  # no resolution verdict on the merge: it fails
    rurl = lane.lane(0, "verdict", str(PR), m12, clear, "--resolution").out
    both(1)  # the Reviewed proof missing: it fails
    reviewed = (
        f"Reviewed: {h['j'][:12]} to {m12}: qc status commits {h['h'][:12]} change only "
        f"{ST[1]}; resolution of merge {m12} (app.py) reviewed clear: {rurl}"
    )
    lane.setpr(h["h2"], lane.body(h["h2"], h["m"], reviewed + "\n"))
    both(0)


if __name__ == "__main__":
    main(overlay_merge_ask)
