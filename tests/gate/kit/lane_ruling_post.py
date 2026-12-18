"""The scenarios of tests/gate/kit/test_lane_ruling.py (its items), this file their command
(testkit.main): `octo-feather-lane ruling PR HEAD --words TEXT|-` (what it does: `octo-feather-lane
--help`, ruling; spec issue-lifecycle #gates-tier-ruling, #acceptance-ruling-posted,
#acceptance-ruling-post-refused; issue 1619), offline: the testkit's gh answers only real gh's
recorded answers, unmodified (testkit/recordings/lane-ruling-1619.json, one group per run).

The real case (#1619), on 0xTomDaniel/octo-feather-realcase (public, throwaway content): base
branch gh1535-1619-base at B, PR #89 from gh1535-1619-lane (J1, then J2 its head), the lane's
issue #88, and F, a commit on another branch off B, never on the PR. From a scratch state whose
lane record gh88 names PR 89, issue gh88 and the realcase, in the director's pane, real gh on PATH
logging each call (its request as testkit/gh.py's log line), these ran on 2026-12-08 06:18 UTC:
  posted   `ruling 89 <J2, 12 hex> --words "merge 89"`: posted, comment 7508042633
  earlier  `ruling 89 <J1, 12 hex> --words -`, two lines and a blank on stdin: posted, 7508047673
  foreign  `ruling 89 <F, 12 hex> --words "merge 89"`: refused, GitHub's compare diverged
  unknown  `ruling 89 deadbeef0123 --words "merge 89"`: refused, GitHub's compare 404
Each scenario rebuilds that state and replays its group; the clock stands at the minute recorded.
ruling_spec_pr_refused needs no gh answer: PR 89 matched by a spec PR record alone (#1614's
merge_lane fallback) is refused before any gh call.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import cast

from testkit import Ran, Scratch, clock, kit, main

L = kit("octo-feather-lane")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "lane-ruling-1619.json"
REPO = "0xTomDaniel/octo-feather-realcase"
PR, ISSUE = 89, 88
URL = f"https://github.com/{REPO}/pull/{PR}"
J2 = "e801fac0cb6d15f796d81317802267afef04eaae"  # the PR's head
J1 = "509eb46346b12a1a8910575e5eb00d77b3316dbb"  # the PR's first commit
F = "48ae40e490893a5421671c92534618328da02140"  # another branch's, off the base
DIRECTOR, SUPERVISOR = "zd1:p1", "zs1:p1"
AT = "2026-12-08T06:18:00Z"
# What octo-feather-spec-status takes as a call's ruling: a comment on an issue (its RULING).
COMMENT = re.compile(rf"https://github\.com/{REPO}/issues/{ISSUE}#issuecomment-\d+")


class World:
    """S's director state: lane gh88's record naming PR 89 and the realcase, director.toml."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        s.env.pop("HERDR_SESSION", None)
        st = s.root / "xdg" / "octo-feather"
        s.env["XDG_STATE_HOME"] = str(st.parent)
        (st / "lanes").mkdir(parents=True)
        (st / "lanes" / "gh88.toml").write_text(
            f'supervisor = "{SUPERVISOR}"\nrepository = "{REPO}"\nissue = "gh{ISSUE}"\npr = {PR}\n'
            'goal = "g"\nstarted_at = "2026-12-08T00:00:00Z"\n'
        )
        (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        self.cwd = s.root / "checkout"
        self.cwd.mkdir()
        clock(s, AT)

    def ruling(
        self, group: str, head: str, *, want: int, pane: str = DIRECTOR, stdin: str | None = None
    ) -> Ran:
        """`ruling PR HEAD --words WORDS` from PANE, gh answering from GROUP's recordings: WORDS
        `merge 89`, or `-` with STDIN on standard input."""
        words = "merge 89" if stdin is None else "-"
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        self.s.gh.store("tape.json", tapes[group])
        (self.s.gh.dir / "log").write_text("")  # each group's call count starts afresh
        args = ["ruling", str(PR), head, "--words", words]
        r = self.s.run(
            [L, *args], want=want, cwd=self.cwd, env={"HERDR_PANE_ID": pane}, stdin=stdin
        )
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}\n")
        return r

    def posts(self) -> list[str]:
        """The tracker writes gh was asked for: issue comments."""
        return [x for x in self.s.gh.log() if " issue comment " in f" {x}"]


def posted_body(w: World) -> str:
    """The body of the one comment gh was asked to post (a `--body-file -` request's JSON)."""
    (post,) = w.posts()
    head, _, raw = post.partition(" --body-file ")
    assert head == f"GH_REPO={REPO} issue comment {ISSUE}", head
    return cast("str", json.loads(raw))


def ruling_posted(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ruling-posted: at the PR's head, one comment on the lane's issue
    #88 quoting the owner's words with the PR, the head and the time, its link printed alone on
    stdout; at an earlier head of the PR, the words from stdin, the same, each line quoted."""
    w = World(s)
    r = w.ruling("posted", J2[:12], want=0)
    assert COMMENT.fullmatch(r.out), r.out
    assert r.out == f"https://github.com/{REPO}/issues/{ISSUE}#issuecomment-7508042633", r.out
    body = posted_body(w)
    for want in (
        "Owner ruling (2026-12-08 06:18 UTC, to the director)",
        f"on PR #{PR} ({URL}) at head {J2} (lane gh88)",
        "\n> merge 89\n",
    ):
        assert want in body, f"{want!r} not in the body:\n{body}"
    assert f"PR #{PR} at {J2[:12]} (lane gh88) posted on issue {ISSUE}" in r.err, r.err

    said = "ok 89 at its first change\n\nthe second one can wait\n"
    r = w.ruling("earlier", J1[:12], want=0, stdin=said)
    assert r.out == f"https://github.com/{REPO}/issues/{ISSUE}#issuecomment-7508047673", r.out
    body = posted_body(w)
    assert f"at head {J1} (lane gh88)" in body, body
    assert "\n> ok 89 at its first change\n>\n> the second one can wait\n" in body, body


def ruling_post_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ruling-post-refused: F (not on the PR) and a commit GitHub does
    not know are refused naming the head and the PR, no comment asked for; from the supervisor's
    pane refused before any gh call, `only the director records an owner's ruling`."""
    w = World(s)
    for group, head in (("foreign", F[:12]), ("unknown", "deadbeef0123")):
        r = w.ruling(group, head, want=1)
        assert f"head {head} is not" in r.err, r.err
        assert f"PR #{PR} ({URL})" in r.err, r.err
        assert "no comment posted" in r.err, r.err
        assert not w.posts(), s.gh.log()
        assert len(s.gh.log()) == 2, s.gh.log()  # the PR read and the compare only
        assert r.out == "", r.out
    r = w.ruling("posted", J2[:12], want=1, pane=SUPERVISOR)
    assert "only the director records an owner's ruling" in r.err, r.err
    assert "no comment posted" in r.err, r.err
    assert s.gh.log() == [], s.gh.log()


def ruling_spec_pr_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ruling-post-refused: PR 89 with no open lane record, only an
    open spec PR record (spec-prs/gh1612-ruling.toml), is refused as no open lane record, naming
    the spec PR and where the owner answers its merge ask (his inbox); no gh call, no comment
    asked for."""
    w = World(s)
    st = s.root / "xdg" / "octo-feather"
    (st / "lanes" / "gh88.toml").unlink()
    (st / "spec-prs").mkdir()
    (st / "spec-prs" / "gh1612-ruling.toml").write_text(
        f'slug = "gh1612-ruling"\npr = {PR}\nrepository = "{REPO}"\nbranch = "spec/gh1612-ruling"\n'
        f'head = "{J2}"\nopened_at = "{AT}"\nsupervisor = ""\n'
    )
    r = w.ruling("posted", J2[:12], want=1)
    assert f"no open lane record in {st / 'lanes'} has pr = {PR}" in r.err, r.err
    said = f"(PR #{PR} is spec PR gh1612-ruling): a spec PR has no lane issue; the owner answers"
    assert said in r.err, r.err
    assert f"`octo-feather-lane merge-ask {PR}`, in his inbox (octo-feather-inbox)" in r.err
    assert "no comment posted" in r.err, r.err
    assert "Traceback" not in r.err, r.err
    assert s.gh.log() == [], s.gh.log()
    assert r.out == "", r.out


if __name__ == "__main__":
    main(ruling_posted, ruling_post_refused, ruling_spec_pr_refused)
