"""The scenarios of tests/gate/kit/test_inbox_merge_ask.py (its items), this file their command
(testkit.main): a passing tier 3 `octo-feather-lane merge-ask` raises its ask in the owner's
inbox, saying so and that it waits for the owner with its reasons (issue-lifecycle
#acceptance-tier-three-waits, issue 1689), which `octo-feather-inbox list|show|answer` lists,
opens and answers merge (what each does: `octo-feather-inbox --help`, `octo-feather-lane --help`,
merge-ask; spec inbox #kinds, #ask, #answering, #tell; issue 1674). Offline: the testkit's gh
answers only real gh's recorded answers, unmodified, the testkit's Herdr stands in for the panes
(testkit/herdr.py, FAKE_HERDR: its `prompts` the lines delivered). Each scenario observes only
through the commands and those two stand-ins' records.

The merge ask is lane_merge_tier.py's tier_failed run (the world: testkit/inbox_merge.py) (realcase
PR #1 at H, `Failed:` listing demo#acceptance-c: tier 3; testkit/recordings/merge-tier-1257.json,
tier_failed), in its RealCase repo. The lane record gh98 names that PR (`pr = 1`), supervisor
zs1:p1, issue gh98 (realcase #98) and the realcase; the director is at zd1:p1. spec_pr_raised swaps
that record for an open spec PR record of PR #1 (#1614's merge_lane fallback): the same merge
ask, raised under spec-gh1612-ask, its answer commented on PR #1 itself.

The real case (#1674), on 0xTomDaniel/octo-feather-realcase (testkit/recordings/
inbox-merge-ask-98.json), from that world, real gh on PATH logging each call (its request as
testkit/gh.py's log line), in a dir outside any git repo, on 2026-12-11 at AT:
  listed    `list`: `gh pr view 1 --json headRefOid -R <realcase>`, PR #1 at H (show on the open
            ask reads the same: one live subject check, scripts/inbox.py, _holds)
  unread    that read with a token GitHub refuses (GH_TOKEN=bad): HTTP 401, the forge unread
  answered  `answer gh98-1 merge` as the owner: that read, then the comment on #98
  spec_answered  (2026-12-18, lane gh1612) `answer spec-gh1612-ask-1 merge` as the owner: that
            read, then `gh pr comment 1` on PR #1 itself (a spec PR has no tracker issue)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from testkit import Ran, Scratch, clock, main
from testkit.inbox_merge import (
    AT,
    DIRECTOR,
    EARLIER,
    GOAL,
    RAISED,
    REPO,
    SUPERVISOR,
    World,
    raised,
)
from testkit.merge_tier import FAILED, H, block

COMMENT_ID = "7607429381"
QUESTION = "Ship the inbox on Fridays?"


def tier_three_waits(s: Scratch) -> None:
    """issue-lifecycle#acceptance-tier-three-waits: the supervisor's merge ask reading tier 3 says
    the ask is in the owner's inbox (the stderr line naming it and who waits), waits for the
    owner and names its reason (the tier block: `Tier: 3`, the failed criterion, `Waits for: the
    owner`)."""
    w = World(s)
    w.tape()
    r = w.merge_ask()
    assert RAISED.format(id="gh98-1") in r.err.splitlines(), r.err
    assert block(r.out) == ["Tier: 3", FAILED, "Waits for: the owner"], r.out


def spec_pr_raised(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-relay-merge (#1614, main's owner-answer guard, choice
    A'): PR #1 with no open lane record, only an open spec PR record (spec-prs/gh1612-ask.toml):
    the tier 3 merge ask raises its ask in the owner's inbox under spec-gh1612-ask, who waits its
    supervisor; the owner's answer merge comments on the spec PR itself through `gh pr comment`
    (no tracker issue), is recorded, and wakes the spec PR's supervisor."""
    w = World(s)
    w.tape("spec_answered")
    st = Path(s.env["XDG_STATE_HOME"]) / "octo-feather"
    (st / "lanes" / "gh98.toml").unlink()
    (st / "spec-prs").mkdir()
    (st / "spec-prs" / "gh1612-ask.toml").write_text(
        f'slug = "gh1612-ask"\npr = 1\nrepository = "{REPO}"\nbranch = "spec/gh1612-ask"\n'
        f'head = "{H}"\nopened_at = "{AT}"\nsupervisor = "{SUPERVISOR}"\n'
    )
    r = w.merge_ask()
    assert block(r.out) == ["Tier: 3", FAILED, "Waits for: the owner"], r.out
    want = RAISED.format(id="spec-gh1612-ask-1").replace("lane gh98's", "lane spec-gh1612-ask's")
    assert want in r.err.splitlines(), r.err
    calls = len(s.gh.log())
    a = w.inbox("answer", "spec-gh1612-ask-1", "merge")
    assert "Traceback" not in a.err, a.err
    log = s.gh.log()[calls:]
    assert [x.split(" --body-file ")[0] for x in log] == [
        f"pr view 1 --json headRefOid -R {REPO}",
        f"pr comment 1 -R {REPO}",
    ], log
    assert not w.comments(), w.comments()
    woken = w.prompts(SUPERVISOR)
    assert len(woken) == 1, woken
    assert woken[0].startswith("inbox: the owner answered ask spec-gh1612-ask-1 "), woken


def inbox_lists(s: Scratch) -> None:
    """inbox#acceptance-inbox-lists: the director's question raised two hours before, then a
    passing tier 3 merge ask: `list` shows the merge ask above the question, each with its
    factory, who waits, what it blocks and its age. With the forge unreadable, the merge ask is
    still listed, marked `head not checked`, never as current (director's condition, #1672)."""
    w = World(s)
    w.tape("listed", "unread")
    clock(s, EARLIER)
    w.inbox("raise", "question", "gh98", QUESTION, env={"HERDR_PANE_ID": DIRECTOR})
    clock(s, AT)
    raised(w, "gh98-2")
    merge, question = w.inbox("list").out.splitlines()
    want = f"  {REPO}  waits: lane gh98's supervisor  blocks: gh98  "
    offers = "answers: merge, send back, more info"
    assert merge == f"gh98-2  approval{want}<1m  merge PR #1: {GOAL}  {offers}", merge
    assert question == f"gh98-1  question{want}4h  {QUESTION}", question
    merge, question2 = w.inbox("list").out.splitlines()
    unread = (
        f"gh98-2  approval{want}<1m  merge PR #1: {GOAL}  {offers}  head not checked (gh pr view "
        "1 failed"
    )
    assert merge.startswith(unread), merge
    assert question2 == question, question2


def ask_shown(s: Scratch) -> None:
    """inbox#acceptance-ask-shown: `show` on the raised merge ask: its title, why (the tier
    reason), evidence links (the PR, the review verdict), the PR and head, and the answers merge,
    send back and more info; read from the record, the PR's head read first (PR #1 still at H),
    no other gh call."""
    w = World(s)
    w.tape("listed")
    raised(w, "gh98-1")
    calls = len(s.gh.log())
    lines = w.inbox("show", "gh98-1").out.splitlines()
    assert lines[0] == "ask gh98-1: approval, open", lines
    assert lines[1] == f"title: merge PR #1: {GOAL}", lines
    assert f"why: {FAILED.removeprefix('- ')}" in lines, lines
    assert f"evidence: https://github.com/{REPO}/pull/1" in lines, lines
    verdict = [x for x in lines if x.startswith(f"evidence: https://github.com/{REPO}/pull/1#")]
    assert verdict, lines
    assert f"asked about: PR #1 at head {H} ({REPO})" in lines, lines
    assert "answers: merge, send back, more info" in lines, lines
    want = ["pr view 1 --json headRefOid -R 0xTomDaniel/octo-feather-realcase"]
    assert s.gh.log()[calls:] == want, s.gh.log()[calls:]


def answered(w: World) -> Ran:
    """The owner answers the raised merge ask gh98-1 merge, the PR still at H."""
    w.tape("answered")
    raised(w, "gh98-1")
    return w.inbox("answer", "gh98-1", "merge")


def answer_choice(s: Scratch) -> None:
    """inbox#acceptance-answer-choice: with the forge unreadable the answer is refused, the ask
    still open, nobody woken (director's condition, #1672); with the PR at the asked head, it says
    recorded and lane gh98's supervisor woken, who gets one line naming the ask and the answer."""
    w = World(s)
    w.tape("unread", "answered")
    raised(w, "gh98-1")
    r = w.inbox("answer", "gh98-1", "merge", want=1)
    assert "head not checked (" in r.err, r.err
    assert "ask gh98-1 is still open" in r.err, r.err
    assert w.prompts(SUPERVISOR) == [], w.prompts(SUPERVISOR)
    lines = w.inbox("answer", "gh98-1", "merge").out.splitlines()
    assert lines[0] == "inbox: answer to gh98-1 recorded: merge", lines
    assert lines[2] == f"lane gh98's supervisor woken ({SUPERVISOR})", lines
    (wake,) = w.prompts(SUPERVISOR)
    assert "gh98-1" in wake, wake
    assert ": merge, for PR #1 " in wake, wake


def answer_comment(s: Scratch) -> None:
    """inbox#acceptance-answer-comment: the answer merge leaves one comment on the lane's issue
    (realcase #98), quoting the answer with the PR, the full head and the time."""
    w = World(s)
    r = answered(w)
    link = f"https://github.com/{REPO}/issues/98#issuecomment-{COMMENT_ID}"
    assert f"comment: {link}" in r.out.splitlines(), r.out
    (post,) = w.comments()
    head, _, raw = post.partition(" --body-file ")
    assert head == f"GH_REPO={REPO} issue comment 98", head
    body = cast("str", json.loads(raw))
    for part in ("Owner answer (2026-12-11 02:15 UTC, in the terminal)", "PR #1 ", f"head {H}"):
        assert part in body, f"{part!r} not in {body!r}"
    assert "\n> merge\n" in body, body


def answer_unreached(s: Scratch) -> None:
    """inbox#acceptance-answer-unreached: lane gh98's supervisor pane gone (none in Herdr, no parked
    line names it): the answer merge is recorded, and the supervisor not reached, with
    herdr-say's reason."""
    w = World(s, gone=True)
    lines = answered(w).out.splitlines()
    assert lines[0] == "inbox: answer to gh98-1 recorded: merge", lines
    want = f"lane gh98's supervisor not reached: herdr-say: {SUPERVISOR} is gone (agent_not_found"
    assert lines[2].startswith(want), lines
    assert w.prompts(SUPERVISOR) == [], w.prompts(SUPERVISOR)
    assert w.inbox("show", "gh98-1").out.splitlines()[0] == "ask gh98-1: approval, answered"


def answer_twice(s: Scratch) -> None:
    """inbox#acceptance-answer-twice: answered merge, a second answer (send back) is refused,
    showing the answer on record; no second comment, nobody woken again."""
    w = World(s)
    answered(w)
    r = w.inbox("answer", "gh98-1", "send", "back", want=1)
    assert "ask gh98-1 is answered already (2026-12-11T02:15:" in r.err, r.err
    assert ": merge); nothing recorded" in r.err, r.err
    assert len(w.comments()) == 1, w.comments()
    assert len(w.prompts(SUPERVISOR)) == 1, w.prompts(SUPERVISOR)
    assert len(w.prompts(DIRECTOR)) == 2, w.prompts(DIRECTOR)  # the raise's line, the answer's


def director_told(s: Scratch) -> None:
    """inbox#acceptance-director-told: the answer merge tells the director's pane one line naming
    the PR, the answer and the head."""
    w = World(s)
    answered(w)
    raised, line = w.prompts(DIRECTOR)  # the raise's line first (inbox #raise-director-told)
    assert raised.startswith("inbox: ask gh98-1 raised in the owner's inbox "), raised
    for part in ("PR #1", "answered merge", "head e8bfbde9214f"):
        assert part in line, f"{part!r} not in {line!r}"


if __name__ == "__main__":
    main(
        tier_three_waits,
        spec_pr_raised,
        inbox_lists,
        ask_shown,
        answer_choice,
        answer_comment,
        answer_unreached,
        answer_twice,
        director_told,
    )
