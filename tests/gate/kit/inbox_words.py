"""The scenarios of tests/gate/kit/test_inbox_words.py (its items), this file their command
(testkit.main): more info and the owner's words on a tier 3 merge ask, through `octo-feather-inbox
answer|explain|read|reply|list|show` (what each does: `octo-feather-inbox --help`; spec inbox
#ask-life, #answering; issue 1676). Offline: the testkit's gh answers only real gh's recorded
answers, unmodified, the testkit's Herdr stands in for the panes (testkit/herdr.py, FAKE_HERDR: its
`prompts` the lines delivered). Each scenario observes only through the commands and those two
stand-ins' records.

The world is testkit/inbox_merge.py's (its docstring): the tier 3 merge ask of realcase PR #1 at H,
raised by `octo-feather-lane merge-ask`, lane gh98 (supervisor zs1:p1, issue gh98, realcase #98),
the director at zd1:p1.

The real case (#1676), on 0xTomDaniel/octo-feather-realcase (testkit/recordings/
inbox-words-98.json), from that world, real gh on PATH logging each call (its request as
testkit/gh.py's log line), in a dir outside any git repo, on 2026-12-11 at AT: the owner's `answer
gh98-1 --words WORDS`, then
  listed  `list`: `gh pr view 1 --json headRefOid -R <realcase>`, PR #1 at H; every command on
          the open ask reads the same (one live subject check: scripts/inbox.py, _holds), so a
          scenario's tape holds it once per such command, PR #1 still at H
  read    `read gh98-1 merge` in the supervisor's pane: that read, then the comment on #98
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from testkit import Scratch, clock, main
from testkit.inbox_merge import DIRECTOR, REPO, SUPERVISOR, World, raised
from testkit.merge_tier import TAPES
from testkit.realcase import repo_view

RECORDED = Path(__file__).parent / "testkit" / "recordings" / "inbox-words-98.json"
AT = "2026-12-11T04:17:00Z"
COMMENT_ID = "7609650332"
WORDS = "Merge it once the demo is green."
ASKED = "Why is this tier 3?"
EXPLAINED = "The demo for acceptance-c failed; repair ticket #99 holds the fix."
QUESTION = "Why is the demo failing?"
REPLY = "A flaky fixture; #99 pins it."
AS_SUPERVISOR = {"HERDR_PANE_ID": SUPERVISOR, "OCTO_FEATHER_ROLE": "supervisor"}
LISTED = (
    f"gh98-1  approval  {REPO}  waits: lane gh98's supervisor  blocks: gh98  <1m  "
    "merge PR #1: the realcase tier lane  waiting for lane gh98's supervisor's {}"
)
OFFERED = (
    "answers: merge, send back, more info",
    "answer: octo-feather-inbox answer gh98-1 CHOICE",
)


def world(s: Scratch, *groups: str) -> World:
    """testkit/inbox_merge.py's world, the clock at AT, the gh stand-in answering the merge ask's
    tier run then GROUPS' recordings in order; the merge ask gh98-1 raised."""
    w = World(s)
    clock(s, AT)
    tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
    ours = cast("dict[str, list[dict[str, object]]]", json.loads(RECORDED.read_text()))
    raises = [*tapes["tier_failed"], repo_view()]  # merge-ask reads its directory's repo
    s.gh.store("tape.json", raises + [r for g in groups for r in ours[g]])
    raised(w, "gh98-1")
    return w


def more_info(s: Scratch) -> None:
    """inbox#acceptance-more-info: the owner answers the open merge ask more info: it says so and
    that lane gh98's supervisor is woken, who gets one line asking to explain; nothing is posted,
    the director told nothing of it (its one line the raise's); the list shows the ask open,
    waiting for its supervisor's explanation."""
    w = world(s, "listed", "listed")
    lines = w.inbox("answer", "gh98-1", "more-info").out.splitlines()
    assert lines == [
        "inbox: more info asked on gh98-1; it waits for lane gh98's supervisor's explanation",
        f"lane gh98's supervisor woken ({SUPERVISOR})",
    ], lines
    (wake,) = w.prompts(SUPERVISOR)
    assert "the owner asks more info on ask gh98-1" in wake, wake
    assert "octo-feather-inbox explain gh98-1 TEXT|-" in wake, wake
    assert w.prompts(DIRECTOR)[1:] == [], w.prompts(DIRECTOR)  # only the raise's line
    assert w.comments() == [], w.comments()
    (line,) = w.inbox("list").out.splitlines()
    assert line == LISTED.format("explanation"), line


def more_info_explained(s: Scratch) -> None:
    """inbox#acceptance-more-info-explained: the owner asks more info with words; opened, the ask
    says it waits for the explanation and offers no answer; `explain` from the director's pane is
    refused, nothing recorded; from lane gh98's supervisor's it is recorded, and the ask opened
    shows the owner's words and the explanation under it and offers its answers again."""
    w = world(s, "listed", "listed", "listed", "listed")
    w.inbox("answer", "gh98-1", "more-info", "--words", ASKED)
    before = w.inbox("show", "gh98-1").out.splitlines()
    assert "waiting for lane gh98's supervisor's explanation" in before, before
    assert OFFERED[1] not in before, before
    r = w.inbox("explain", "gh98-1", EXPLAINED, want=1, env={"HERDR_PANE_ID": DIRECTOR})
    assert "only lane gh98's supervisor explains ask gh98-1" in r.err, r.err
    assert "nothing recorded" in r.err, r.err
    r = w.inbox("explain", "gh98-1", EXPLAINED, env=AS_SUPERVISOR)
    assert r.out == "inbox: explanation recorded on gh98-1; it offers its answers again", r.out
    lines = w.inbox("show", "gh98-1").out.splitlines()
    assert lines[0] == "ask gh98-1: approval, open", lines
    i = lines.index(f"> {ASKED}")
    assert lines[i - 1].startswith("the owner, more info ("), lines
    assert lines[i + 1].startswith("lane gh98's supervisor, explanation ("), lines
    assert lines[i + 2] == f"> {EXPLAINED}", lines
    assert lines.index(OFFERED[1]) > i + 2, lines
    assert OFFERED[0] in lines, lines
    assert not [x for x in lines if x.startswith("waiting for")], lines


def words_read(s: Scratch) -> None:
    """inbox#acceptance-words-read: the owner's words picking no answer leave the ask open, waiting
    for the reading, and wake lane gh98's supervisor; its `read gh98-1 merge` answers it, posts the
    comment quoting the words and the reading, tells the director one line, wakes nobody, and
    raises the notice; the list then shows that notice quoting the words and naming merge, and no
    open ask for PR #1."""
    w = world(s, "listed", "listed", "read")
    lines = w.inbox("answer", "gh98-1", "--words", WORDS).out.splitlines()
    assert lines[0] == (
        "inbox: your words on gh98-1 recorded, picking none of its answers; it waits for lane "
        "gh98's supervisor's reading"
    ), lines
    (wake,) = w.prompts(SUPERVISOR)
    assert f'"{WORDS}"' in wake, wake
    assert "octo-feather-inbox read gh98-1 ANSWER" in wake, wake
    (line,) = w.inbox("list").out.splitlines()
    assert line == LISTED.format("reading"), line
    r = w.inbox("read", "gh98-1", "merge", env=AS_SUPERVISOR)
    lines = r.out.splitlines()
    assert lines[0] == "inbox: the owner's words on gh98-1 read as merge; ask answered", lines
    link = f"https://github.com/{REPO}/issues/98#issuecomment-{COMMENT_ID}"
    assert lines[1] == f"comment: {link}", lines
    notice = (
        f"the owner's words on ask gh98-1, \"{WORDS}\", read as merge by lane gh98's supervisor"
    )
    assert lines[2] == f"notice gh98-2 raised: {notice}", lines
    _, told = w.prompts(DIRECTOR)  # the raise's line, then the reading's
    for part in ("read the owner's words on PR #1 at head e8bfbde9214f as merge", "gh98-2"):
        assert part in told, f"{part!r} not in {told!r}"
    assert len(w.prompts(SUPERVISOR)) == 1, w.prompts(SUPERVISOR)
    (post,) = w.comments()
    body = cast("str", json.loads(post.partition(" --body-file ")[2]))
    assert f"\n> {WORDS}\n" in body, body
    assert "Read as merge by lane gh98's supervisor" in body, body
    (line,) = w.inbox("list").out.splitlines()
    assert line == f"gh98-2  notice  {REPO}  nothing to answer  <1m  {notice}", line


def words_question(s: Scratch) -> None:
    """inbox#acceptance-words-question: the owner's words read as a question: `reply` from lane
    gh98's supervisor's pane is recorded, and the ask opened shows the owner's words, the reply,
    and the ask still open with its answers; nothing posted."""
    w = world(s, "listed", "listed", "listed")
    w.inbox("answer", "gh98-1", "--words", QUESTION)
    r = w.inbox("reply", "gh98-1", REPLY, env=AS_SUPERVISOR)
    assert r.out == "inbox: reply recorded on gh98-1; it offers its answers again", r.out
    lines = w.inbox("show", "gh98-1").out.splitlines()
    assert lines[0] == "ask gh98-1: approval, open", lines
    i = lines.index(f"> {QUESTION}")
    assert lines[i - 1].startswith("the owner, words ("), lines
    assert lines[i + 1].startswith("lane gh98's supervisor, reply ("), lines
    assert lines[i + 2] == f"> {REPLY}", lines
    for offered in OFFERED:
        assert offered in lines, lines
    assert w.comments() == [], w.comments()


if __name__ == "__main__":
    main(more_info, more_info_explained, words_read, words_question)
