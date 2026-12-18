"""The scenarios of tests/gate/kit/test_inbox_merge_ask.py (its items), this file their command
(testkit.main): a passing tier 3 `octo-feather-lane merge-ask` raises its ask in the owner's
inbox, saying so and that it waits for the owner with its reasons (issue-lifecycle
#acceptance-tier-three-waits, issue 1689), which `octo-feather-inbox list|show|answer` lists,
opens and answers merge (what each does: `octo-feather-inbox --help`, `octo-feather-lane --help`,
merge-ask; spec inbox #kinds, #ask, #answering, #tell; issue 1674). Offline: the testkit's gh
answers only real gh's recorded answers, unmodified, the testkit's Herdr stands in for the panes
(testkit/herdr.py, FAKE_HERDR: its `prompts` the lines delivered). Each scenario observes only
through the commands and those two stand-ins' records.

The merge ask is lane_merge_tier.py's tier_failed run (realcase PR #1 at H, `Failed:` listing
demo#acceptance-c: tier 3; testkit/recordings/merge-tier-1257.json, tier_failed), in its RealCase
repo. The lane record gh98 names that PR (`pr = 1`), supervisor zs1:p1, issue gh98 (realcase #98)
and the realcase; the director is at zd1:p1. spec_pr_refused swaps that record for an open spec
PR record of PR #1 (#1614's merge_lane fallback): the same merge ask, no ask raised.

The real case (#1674), on 0xTomDaniel/octo-feather-realcase (testkit/recordings/
inbox-merge-ask-98.json), from that world, real gh on PATH logging each call (its request as
testkit/gh.py's log line), in a dir outside any git repo, on 2026-12-11 at AT:
  listed    `list`: `gh pr view 1 --json headRefOid -R <realcase>`, PR #1 at H
  unread    that read with a token GitHub refuses (GH_TOKEN=bad): HTTP 401, the forge unread
  answered  `answer gh98-1 merge` as the owner: that read, then the comment on #98
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import cast

from lane_merge_tier import FAILED, TAPES, H, RealCase, block
from testkit import ROOT, Ran, Scratch, clock, kit, main

INBOX = kit("octo-feather-inbox")
ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"  # the kit's herdr-say
RECORDED = Path(__file__).parent / "testkit" / "recordings" / "inbox-merge-ask-98.json"
REPO = "0xTomDaniel/octo-feather-realcase"
DIRECTOR, SUPERVISOR = "zd1:p1", "zs1:p1"
EARLIER = "2026-12-10T22:15:52Z"  # the director's question, two hours before
AT = "2026-12-11T02:15:52Z"
COMMENT_ID = "7607429381"
GOAL = "the realcase tier lane"
QUESTION = "Ship the inbox on Fridays?"
RAISED = (
    "inbox: merge ask {id} (PR #1 at e8bfbde9214f) is in the owner's inbox; who waits: lane "
    f"gh98's supervisor ({SUPERVISOR})"
)
# The variables an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
AGENT = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")


class World:
    """S's factory: RealCase's repo, lane gh98's record naming PR (#1 by default), director.toml,
    Herdr's director and (unless GONE) supervisor panes."""

    def __init__(self, s: Scratch, *, gone: bool = False, pr: int = 1) -> None:
        self.s = s
        self.case = RealCase(s)
        for k in (*AGENT, "HERDR_SESSION"):
            s.env.pop(k, None)
        st = Path(s.env["XDG_STATE_HOME"]) / "octo-feather"
        lanes = st / "lanes"
        lanes.mkdir(parents=True)
        (lanes / "gh98.toml").write_text(
            f'supervisor = "{SUPERVISOR}"\nrepository = "{REPO}"\nissue = "gh98"\npr = {pr}\n'
            f'goal = "{GOAL}"\nstarted_at = "2026-12-10T00:00:00Z"\n'
        )
        (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        self.herdr = s.root / "herdr"
        self.herdr.mkdir()
        panes = [(DIRECTOR, "director")] + ([] if gone else [(SUPERVISOR, "gh98")])
        agents = {
            p: {"name": n, "pane_id": p, "workspace_id": p.split(":")[0], "agent_status": "idle"}
            | {"tab_id": p.replace(":p", ":t")}
            for p, n in panes
        }
        (self.herdr / "agents.json").write_text(json.dumps(agents))
        s.env |= {"FAKE_HERDR": str(self.herdr), "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}"}
        self.cwd = s.root / "cwd"  # the owner's terminal: outside any git repo
        self.cwd.mkdir()
        clock(s, AT)

    def tape(self, *groups: str) -> None:
        """The gh stand-in answering tier_failed's merge ask, then GROUPS' recordings in order."""
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        ours = cast("dict[str, list[dict[str, object]]]", json.loads(RECORDED.read_text()))
        self.s.gh.store("tape.json", tapes["tier_failed"] + [r for g in groups for r in ours[g]])

    def merge_ask(self, pr: int = 1) -> Ran:
        """The supervisor's merge ask of PR in the lane's checkout: tier 3, passing."""
        st = ["--status", "docs/specs/demo.status.json"]
        r = self.s.run(
            [kit("octo-feather-lane"), "merge-ask", str(pr), *st],
            cwd=self.case.r,
            env={"HERDR_PANE_ID": SUPERVISOR, "OCTO_FEATHER_ROLE": "supervisor"},
        )
        sys.stdout.write(f"$ octo-feather-lane merge-ask {pr}  # exit {r.rc}\n{r.err}\n")
        return r

    def inbox(self, *args: str, want: int = 0, env: dict[str, str] | None = None) -> Ran:
        r = self.s.run([INBOX, *args], want=want, cwd=self.cwd, env=env)
        sys.stdout.write(
            f"$ octo-feather-inbox {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}\n"
        )
        return r

    def prompts(self, pane: str) -> list[str]:
        p = self.herdr / "prompts"
        got = p.read_text().splitlines() if p.exists() else []
        return [x.split("\t", 1)[1] for x in got if x.startswith(f"{pane}\t")]

    def comments(self) -> list[str]:
        return [x for x in self.s.gh.log() if " issue comment " in f" {x}"]


def raised(w: World, aid: str) -> None:
    r = w.merge_ask()
    assert "Tier: 3" in r.out, r.out
    assert RAISED.format(id=aid) in r.err.splitlines(), r.err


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


def spec_pr_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-tier-three-waits: PR #1 with no open lane record, only an open
    spec PR record (spec-prs/gh1612-ask.toml): the tier 3 merge ask still passes, and stderr says
    no ask was raised, refused as no open lane record naming the spec PR; the inbox stays empty."""
    w = World(s)
    w.tape()
    st = Path(s.env["XDG_STATE_HOME"]) / "octo-feather"
    (st / "lanes" / "gh98.toml").unlink()
    (st / "spec-prs").mkdir()
    (st / "spec-prs" / "gh1612-ask.toml").write_text(
        f'slug = "gh1612-ask"\npr = 1\nrepository = "{REPO}"\nbranch = "spec/gh1612-ask"\n'
        f'head = "{H}"\nopened_at = "{AT}"\nsupervisor = "{SUPERVISOR}"\n'
    )
    r = w.merge_ask()
    assert block(r.out) == ["Tier: 3", FAILED, "Waits for: the owner"], r.out
    want = (
        f"inbox: no ask raised in the owner's inbox: no open lane record in {st / 'lanes'} "
        "has pr = 1 (PR #1 is spec PR gh1612-ask): a spec PR has no lane issue; the owner's "
        "approval of its merge reaches it as the director's `octo-feather-lane relay 1 <head>` "
        "(octo-feather-lane --help, relay); no ask raised"
    )
    assert any(x.startswith(want) for x in r.err.splitlines()), r.err
    assert "Traceback" not in r.err, r.err
    listed = w.inbox("list")
    assert "inbox: nothing needs the owner" in listed.out + listed.err, listed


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
    assert merge == f"gh98-2  approval{want}<1m  merge PR #1: {GOAL}", merge
    assert question == f"gh98-1  question{want}4h  {QUESTION}", question
    merge, question2 = w.inbox("list").out.splitlines()
    unread = (
        f"gh98-2  approval{want}<1m  merge PR #1: {GOAL}  head not checked (gh pr view 1 failed"
    )
    assert merge.startswith(unread), merge
    assert question2 == question, question2


def ask_shown(s: Scratch) -> None:
    """inbox#acceptance-ask-shown: `show` on the raised merge ask: its title, why (the tier
    reason), evidence links (the PR, the review verdict), the PR and head, and the answers merge,
    send back and more info; read from the record alone, no gh call."""
    w = World(s)
    w.tape()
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
    assert len(s.gh.log()) == calls, s.gh.log()[calls:]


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
    assert len(w.prompts(DIRECTOR)) == 1, w.prompts(DIRECTOR)


def director_told(s: Scratch) -> None:
    """inbox#acceptance-director-told: the answer merge tells the director's pane one line naming
    the PR, the answer and the head."""
    w = World(s)
    answered(w)
    (line,) = w.prompts(DIRECTOR)
    for part in ("PR #1", "answered merge", "head e8bfbde9214f"):
        assert part in line, f"{part!r} not in {line!r}"


if __name__ == "__main__":
    main(
        tier_three_waits,
        spec_pr_refused,
        inbox_lists,
        ask_shown,
        answer_choice,
        answer_comment,
        answer_unreached,
        answer_twice,
        director_told,
    )
