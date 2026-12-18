"""The scenarios of tests/gate/kit/test_inbox_question.py (its items), this file their command
(testkit.main): `octo-feather-inbox list|raise|answer` (what each does: `octo-feather-inbox --help`;
spec inbox #ask-life, #answering, #who-raises; issue 1673), offline: the testkit's gh answers only
real gh's recorded answers, unmodified (testkit/recordings/inbox-question-98.json), the testkit's
Herdr stands in for the panes (testkit/herdr.py, FAKE_HERDR: its `prompts` the lines delivered).

The real case (#1673), on 0xTomDaniel/octo-feather-realcase (public, throwaway content): issue
#98, lane gh98's issue. From a scratch state whose lane record gh98 names supervisor zs1:p1, issue
gh98 and the realcase, the director at zd1:p1, real gh on PATH logging each call (its request as
testkit/gh.py's log line), these ran on 2026-12-11 00:10 UTC (AT), in a dir outside any git repo
(the default tracker, github-issues):
  answered  `raise question gh98 "Ship the inbox on Fridays?"` in the director's pane, then
            `answer gh98-1 --words "Yes, Fridays are fine."` with no agent variable set:
            recorded, comment 7604965172 on #98
  comment_refused  the same at 02:04 UTC (REFUSED_AT), the lane record's issue gh99999, no issue
            on the repo: gh's issue comment fails (GraphQL: Could not resolve ...)
Each scenario rebuilds that state; the clock stands at the minute recorded.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path
from typing import cast

from testkit import ROOT, Ran, Scratch, clock, kit, main

INBOX = kit("octo-feather-inbox")
ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"  # the kit's herdr-say
TAPES = Path(__file__).parent / "testkit" / "recordings" / "inbox-question-98.json"
REPO = "0xTomDaniel/octo-feather-realcase"
DIRECTOR, SUPERVISOR = "zd1:p1", "zs1:p1"
AT = "2026-12-11T00:10:30Z"
REFUSED_AT = "2026-12-11T02:04:17Z"
COMMENT_ID = "7604965172"
QUESTION = "Ship the inbox on Fridays?"
WORDS = "Yes, Fridays are fine."
EMPTY = "inbox: nothing needs the owner"
# The variables an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
AGENT = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")


class World:
    """S's factory: lane gh98's record and log, director.toml, Herdr's director and supervisor."""

    def __init__(self, s: Scratch, issue: str = "gh98", at: str = AT) -> None:
        self.s = s
        for k in (*AGENT, "HERDR_SESSION"):
            s.env.pop(k, None)
        st = s.root / "xdg" / "octo-feather"
        s.env["XDG_STATE_HOME"] = str(st.parent)
        self.lanes = st / "lanes"
        self.lanes.mkdir(parents=True)
        (self.lanes / "gh98.toml").write_text(
            f'supervisor = "{SUPERVISOR}"\nrepository = "{REPO}"\nissue = "{issue}"\n'
            'goal = "g"\nstarted_at = "2026-12-10T00:00:00Z"\n'
        )
        (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        self.herdr = s.root / "herdr"
        self.herdr.mkdir()
        agents = {
            p: {"name": n, "pane_id": p, "workspace_id": p.split(":")[0], "agent_status": "idle"}
            | {"tab_id": p.replace(":p", ":t")}
            for p, n in ((DIRECTOR, "director"), (SUPERVISOR, "gh98"))
        }
        (self.herdr / "agents.json").write_text(json.dumps(agents))
        s.env |= {"FAKE_HERDR": str(self.herdr), "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}"}
        self.cwd = s.root / "cwd"  # outside any git repo: the default tracker
        self.cwd.mkdir()
        clock(s, at)

    def inbox(self, *args: str, want: int = 0, env: dict[str, str] | None = None) -> Ran:
        r = self.s.run([INBOX, *args], want=want, cwd=self.cwd, env=env)
        sys.stdout.write(
            f"$ octo-feather-inbox {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}\n"
        )
        return r

    def raised(self) -> Ran:
        """The director's question for lane gh98, raised in the director's pane."""
        return self.inbox("raise", "question", "gh98", QUESTION, env={"HERDR_PANE_ID": DIRECTOR})

    def tape(self, group: str) -> None:
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        self.s.gh.store("tape.json", tapes[group])

    def prompts(self) -> list[str]:
        p = self.herdr / "prompts"
        return p.read_text().splitlines() if p.exists() else []

    def show(self) -> str:
        return self.inbox("show", "gh98-1").out


def inbox_empty(s: Scratch) -> None:
    """inbox#acceptance-inbox-empty: no open ask nor notice, a hand-written gate line from before
    the inbox (no ask id) beside: `list` says nothing needs the owner, reading no forge."""
    w = World(s)
    legacy = {"at": AT, "kind": "gate", "gate": "merge", "event": "asked", "answer": ""}
    (w.lanes / "gh98.handoffs.jsonl").write_text(json.dumps(legacy) + "\n")
    r = w.inbox("list")
    assert r.out == EMPTY, r.out
    assert s.gh.log() == [], s.gh.log()


def inbox_empty_no_state(s: Scratch) -> None:
    """inbox#acceptance-inbox-empty on a factory whose state directory is not there yet (no lane
    started, nothing raised): `list` says nothing needs the owner, reading no forge."""
    w = World(s)
    shutil.rmtree(s.root / "xdg")
    r = w.inbox("list")
    assert r.out == EMPTY, r.out
    assert s.gh.log() == [], s.gh.log()


def director_question(s: Scratch) -> None:
    """inbox#acceptance-director-question: from the supervisor's pane `raise question` is refused,
    nothing raised; from the director's, the question is in the owner's inbox with lane gh98's
    supervisor as who waits, listed so; raised again it is the same one ask."""
    w = World(s)
    r = w.inbox("raise", "question", "gh98", QUESTION, want=1, env={"HERDR_PANE_ID": SUPERVISOR})
    assert "only the director raises a question to the owner" in r.err, r.err
    assert "no question raised" in r.err, r.err
    assert w.inbox("list").out == EMPTY
    r = w.raised()
    want = "inbox: question gh98-1 is in the owner's inbox; who waits: lane gh98's supervisor"
    want += f" ({SUPERVISOR})"
    assert r.out == want, r.out
    r = w.raised()
    assert r.out == want.replace(" is in ", " is already in "), r.out
    (line,) = w.inbox("list").out.splitlines()
    for part in (
        "gh98-1",
        "question",
        REPO,
        "waits: lane gh98's supervisor",
        "blocks: gh98",
        QUESTION,
    ):
        assert part in line, f"{part!r} not in {line!r}"
    assert w.show().startswith(f"ask gh98-1: question, open\ntitle: {QUESTION}\n"), w.show()
    assert s.gh.log() == [], s.gh.log()


def question_answered(s: Scratch) -> None:
    """inbox#acceptance-question-answered: the owner answers the open question in words: recorded,
    question closed, lane gh98's supervisor woken with one line naming the ask and the words, the
    lane's issue commented quoting the words with the time and the question, the director told one
    line; the list then says nothing needs the owner, and a second answer is refused showing the
    first."""
    w = World(s)
    w.raised()
    w.tape("answered")
    r = w.inbox("answer", "gh98-1", "--words", WORDS)
    lines = r.out.splitlines()
    assert lines[0] == "inbox: answer to gh98-1 recorded; question closed", r.out
    link = f"https://github.com/{REPO}/issues/98#issuecomment-{COMMENT_ID}"
    assert lines[1] == f"comment: {link}", r.out
    assert lines[2] == f"lane gh98's supervisor woken ({SUPERVISOR})", r.out
    assert len(lines) == 3, r.out  # nothing more: the director was told
    (post,) = [x for x in s.gh.log() if " issue comment " in f" {x}"]
    head, _, raw = post.partition(" --body-file ")
    assert head == f"GH_REPO={REPO} issue comment 98", head
    body = cast("str", json.loads(raw))
    for part in ("Owner answer (2026-12-11 00:10 UTC, in the terminal)", "ask gh98-1", QUESTION):
        assert part in body, f"{part!r} not in {body!r}"
    assert f"\n> {WORDS}\n" in body, body
    sup = [p.split("\t", 1)[1] for p in w.prompts() if p.startswith(f"{SUPERVISOR}\t")]
    assert len(sup) == 1, w.prompts()
    assert "gh98-1" in sup[0], sup
    assert WORDS in sup[0], sup
    told = [p.split("\t", 1)[1] for p in w.prompts() if p.startswith(f"{DIRECTOR}\t")]
    assert len(told) == 1, w.prompts()
    assert "gh98-1" in told[0], told
    assert "woken" in told[0], told
    assert w.inbox("list").out == EMPTY
    r = w.inbox("answer", "gh98-1", "--words", "No, wait.", want=1)
    assert "ask gh98-1 is answered already" in r.err, r.err
    assert WORDS in r.err, r.err
    assert len(w.prompts()) == 2, w.prompts()


def comment_refused(s: Scratch) -> None:
    """inbox#acceptance-question-answered, its one fixed effect (inbox #answering): the comment on
    the lane's issue failing, the answer is refused naming why, nothing recorded: nobody woken, the
    question still open, listed and shown so."""
    w = World(s, issue="gh99999", at=REFUSED_AT)
    w.raised()
    w.tape("comment_refused")
    r = w.inbox("answer", "gh98-1", "--words", WORDS, want=1)
    assert "the comment on issue 99999 failed" in r.err, r.err
    assert "Could not resolve to an issue or pull request with the number of 99999" in r.err, r.err
    assert "ask gh98-1 is still open, nothing recorded" in r.err, r.err
    assert r.out == "", r.out
    assert w.prompts() == [], w.prompts()
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-1  question"), line
    assert w.show().endswith(
        "answer: in your words, octo-feather-inbox answer gh98-1 --words TEXT|-\n"
        "or: more info, octo-feather-inbox answer gh98-1 more-info"
    )


def agent_refused(s: Scratch) -> None:
    """inbox#acceptance-agent-refused: `answer` from a pane declaring an agent (OCTO_FEATHER_ROLE,
    or Pi's PI_CODING_AGENT) is refused, only the owner answers an ask, the ask named still open;
    nothing posted, nobody woken, the question still listed."""
    w = World(s)
    w.raised()
    for env in ({"OCTO_FEATHER_ROLE": "supervisor"}, {"PI_CODING_AGENT": "true"}):
        r = w.inbox("answer", "gh98-1", "--words", WORDS, want=1, env=env)
        assert "only the owner answers an ask" in r.err, r.err
        assert "ask gh98-1 is still open" in r.err, r.err
    assert s.gh.log() == [], s.gh.log()
    assert w.prompts() == [], w.prompts()
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-1  question"), line


if __name__ == "__main__":
    main(
        inbox_empty,
        inbox_empty_no_state,
        director_question,
        question_answered,
        comment_refused,
        agent_refused,
    )
