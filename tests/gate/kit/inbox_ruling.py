"""The scenario of tests/gate/kit/test_inbox_ruling.py (its item), this file its command
(testkit.main): the director's `octo-feather-lane ruling PR HEAD --words TEXT`, after it posts,
answers the lane's open tier 3 merge ask for that PR at that head, as the owner's words read by the
director as merge, and `octo-feather-inbox list` then shows the notice of that reading (what each
does: `octo-feather-lane --help`, ruling; `octo-feather-inbox --help`; spec inbox #answering,
#ask-life; issue-lifecycle #gates-tier-ruling; issue 1677). Offline: the testkit's gh answers only
real gh's recorded answers, unmodified, the testkit's Herdr stands in for the panes; observed only
through the commands and those two stand-ins' records.

The world is testkit/inbox_merge.py's (realcase PR #1 at H, lane gh98, issue #98), its merge ask
raised by a passing tier 3 merge-ask. The real case (#1677), on 0xTomDaniel/octo-feather-realcase
(testkit/recordings/inbox-ruling-98.json), from that world after that raise, real gh on PATH logging
each call (its request as testkit/gh.py's log line), in the director's pane, at AT:
  ruled   `ruling 1 <H, 12 hex> --words WORDS`: the PR read, GitHub's compare, the comment on #98
Before it posts, the ruling checks the ask's subject, as every answer does (scripts/inbox.py,
_holds): `gh pr view 1 --json headRefOid`, inbox-merge-ask-98.json's `listed` recording, PR #1 at H.
With no open ask for the PR (lane_ruling_post.py's world, its `posted` recordings), the ruling
posts as before and says no ask was answered (the director's condition, #1672).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import cast

import lane_ruling_post
from testkit import Ran, Scratch, clock, kit, main
from testkit.inbox_merge import DIRECTOR, REPO, SUPERVISOR, World, raised
from testkit.merge_tier import TAPES, H
from testkit.realcase import repo_view

L = kit("octo-feather-lane")
RECORDED = Path(__file__).parent / "testkit" / "recordings" / "inbox-ruling-98.json"
HELD = RECORDED.with_name("inbox-merge-ask-98.json")
AT = "2026-12-11T04:14:45Z"
WORDS = "yes, merge #1 as it is"
COMMENT = f"https://github.com/{REPO}/issues/98#issuecomment-7609609273"


def ruling(w: World, head: str) -> Ran:
    """`ruling 1 HEAD --words WORDS` in the director's pane, gh answering tier_failed's merge ask
    and then the recorded ruling."""
    r = w.s.run(
        [L, "ruling", "1", head, "--words", WORDS], cwd=w.cwd, env={"HERDR_PANE_ID": DIRECTOR}
    )
    sys.stdout.write(f"$ octo-feather-lane ruling 1 {head} --words ...  # exit {r.rc}\n")
    sys.stdout.write(f"{r.out}\n{r.err}\n")
    return r


def words_chat(s: Scratch) -> None:
    """inbox#acceptance-words-chat: lane gh98's tier 3 merge ask open, the director records the
    owner's words for PR #1 at its head: the ruling's one comment, the ask answered as the
    director's reading (merge), the supervisor woken; the list shows the notice quoting the words
    and naming merge as the director's reading, and no open ask for PR #1. With no open ask for
    the PR, the ruling posts and says no ask was answered."""
    w = World(s)
    tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
    ours = cast("dict[str, list[dict[str, object]]]", json.loads(RECORDED.read_text()))
    held = cast("dict[str, list[dict[str, object]]]", json.loads(HELD.read_text()))["listed"]
    s.gh.store("tape.json", [*tapes["tier_failed"], repo_view(), *ours["ruled"], *held])
    clock(s, AT)
    raised(w, "gh98-1")
    r = ruling(w, H[:12])
    assert r.out == COMMENT, r.out
    lines = r.err.splitlines()
    assert (
        "ruling: ask gh98-1 answered: the owner's words, read by the director as merge; "
        "notice gh98-2 raised"
    ) in lines, lines
    assert f"ruling: lane gh98's supervisor woken ({SUPERVISOR})" in lines, lines
    assert len(w.comments()) == 1, w.comments()
    (wake,) = w.prompts(SUPERVISOR)
    assert "gh98-1" in wake, wake
    assert " as merge" in wake, wake
    listed = w.inbox("list").out.splitlines()
    notice = (
        f'gh98-2  notice  {REPO}  nothing to answer  <1m  the owner\'s words "{WORDS}", said in '
        f"the director's pane, read by the director as merge (PR #1 at head {H[:12]}, ask gh98-1)"
    )
    assert listed == [notice], listed

    (s.root / "other").mkdir()  # a second world: lane_ruling_post's, no ask on record
    other = lane_ruling_post.World(Scratch(s.root / "other"))
    r = other.ruling("posted", lane_ruling_post.J2[:12], want=0)
    assert f"ruling: no ask answered: no open merge ask for PR #{lane_ruling_post.PR} at head " in (
        r.err
    ), r.err


if __name__ == "__main__":
    main(words_chat)
