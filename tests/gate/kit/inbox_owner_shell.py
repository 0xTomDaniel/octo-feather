"""The scenarios of tests/gate/kit/test_inbox_owner_shell.py (its items), this file their command
(testkit.main): the owner runs `octo-feather-inbox` from his own login shell (issue 1837, 1856), in
inbox_question.py's world: lane gh98's record naming supervisor zs1:p1, the director at zd1:p1, the
testkit's Herdr and gh (its tape of real gh's answers, inbox-question-98.json); the call ask's
CHOICE line in lane_merge_calls.py's Approval world (case approved: its call ask gh98-1, the
owner's approve replayed from group approve_approved of inbox-call-98.json).

The owner's login shell: bash -il started with no agent environment (env -i: HOME, TERM, the
factory's state folder, the testkit's stand-ins and clock), reading the scratch HOME's ~/.profile,
which puts ~/.local/bin first on PATH as Debian's does, then the box's gh and Herdr (the testkit's
stand-ins); box setup links ~/.local/bin/octo-feather-inbox to the kit's (README, Bootstrap a box).
"""

from __future__ import annotations

import shlex
import sys
from typing import TYPE_CHECKING

from inbox_question import ASSETS, INBOX, WORDS, World
from lane_merge_calls import Approval
from testkit import Ran, Scratch, main

if TYPE_CHECKING:
    from pathlib import Path

SECOND = "Ship the digest on Mondays?"
# What the owner's login shell keeps from the scenario's environment: no agent variable.
KEPT = ("HOME", "XDG_STATE_HOME", "FAKE_HERDR", "FAKE_GH", "GH_TOKEN", "PYTHONPATH", "TESTKIT_NOW")


class Owner:
    """S's owner at his login shell in CWD, his ~/.profile as the box gives it."""

    def __init__(self, s: Scratch, cwd: Path) -> None:
        self.s, self.cwd = s, cwd
        self.link = s.home / ".local/bin/octo-feather-inbox"
        (s.home / ".profile").write_text(f'PATH="$HOME/.local/bin:{s.bin}:{ASSETS}:$PATH"\n')

    def setup(self) -> None:
        """README's link of the kit's octo-feather-inbox into ~/.local/bin."""
        self.link.parent.mkdir(parents=True, exist_ok=True)
        self.link.symlink_to(INBOX)

    def runs(self, line: str, want: int = 0) -> Ran:
        """LINE run by his login shell, exiting WANT."""
        s = self.s
        env = [f"{k}={s.env[k]}" for k in KEPT if k in s.env] + ["TERM=dumb"]
        r = s.run(["env", "-i", *env, "bash", "-ilc", line], want=want, cwd=self.cwd)
        sys.stdout.write(f"owner$ {line}  # exit {r.rc}\n{r.out}\n{r.err}\n")
        return r


def told(show: str, label: str) -> str:
    """The command SHOW's how-to-answer line LABEL names, as printed."""
    (line,) = [x for x in show.splitlines() if x.startswith(f"{label}: ")]
    return line[line.index("octo-feather-inbox ") :]


def answer_lines(s: Scratch) -> None:
    """rule `octo-feather-inbox` (#1856): before box setup links it, the owner's login shell finds
    no octo-feather-inbox (the seen gap, #1837); after, each how-to-answer line `show` prints runs
    from that shell as printed: `or: more info` as it stands (recorded, the ask waiting for the
    explanation), `answer: in your words` with his words in the place it names TEXT|- (answered,
    the question closed)."""
    w = World(s)
    w.raised()
    w.inbox("raise", "question", "gh98", SECOND, env={"HERDR_PANE_ID": "zd1:p1"})
    o = Owner(s, w.cwd)
    r = o.runs("octo-feather-inbox list", want=127)
    assert "octo-feather-inbox: command not found" in r.err, r.err
    o.setup()
    more = told(w.inbox("show", "gh98-2").out, "or")
    assert more == "octo-feather-inbox answer gh98-2 more-info", more
    r = o.runs(more)
    asked = "inbox: more info asked on gh98-2; it waits for lane gh98's supervisor's explanation"
    assert asked in r.out.splitlines(), r.out
    answer = told(w.inbox("show", "gh98-1").out, "answer")
    assert answer == "octo-feather-inbox answer gh98-1 --words TEXT|-", answer
    w.tape("answered")
    r = o.runs(answer.replace("TEXT|-", shlex.quote(WORDS)))
    assert "inbox: answer to gh98-1 recorded; question closed" in r.out.splitlines(), r.out
    assert w.show().startswith("ask gh98-1: question, answered\n"), w.show()


def choice_line(s: Scratch) -> None:
    """rule `octo-feather-inbox` (#1856): a call ask's `answer:` line, the form the owner could not
    run (#1837), runs from his login shell with an answer the ask offers, approve, in the place it
    names CHOICE: recorded, the call's ruling its comment."""
    a = Approval(s, "approved")
    a.log_call()
    o = Owner(s, a.cwd)
    o.setup()
    show = a.run([INBOX, "show", "gh98-1"], a.cwd)
    assert "answers: approve, deny, more info" in show.splitlines(), show
    line = told(show, "answer")
    assert line == "octo-feather-inbox answer gh98-1 CHOICE", line
    a.group("approve")
    r = o.runs(line.replace("CHOICE", "approve"))
    assert "inbox: answer to gh98-1 recorded: approve" in r.out.splitlines(), r.out
    assert a.run([INBOX, "show", "gh98-1"], a.cwd).startswith("ask gh98-1: approval, answered\n")


SLIPS = (  # (arguments, the line each prints)
    (
        ("show", "gh98-1", "approve"),
        (
            "octo-feather-inbox show: takes one ask ID, got 2 arguments: gh98-1 approve; "
            "to answer it: octo-feather-inbox answer gh98-1 approve; usage: "
            "octo-feather-inbox show ID"
        ),
    ),
    (
        ("show", "gh98-1", "--words", "go ahead"),
        (
            "octo-feather-inbox show: takes one ask ID, got 3 arguments: gh98-1 --words "
            "'go ahead'; to answer it: octo-feather-inbox answer gh98-1 --words 'go ahead'; usage: "
            "octo-feather-inbox show ID"
        ),
    ),
    (
        ("show", "gh98-1", "--words", "go\nahead"),
        (
            "octo-feather-inbox show: takes one ask ID, got 3 arguments: gh98-1 --words "
            "'go\\nahead'; to answer it: octo-feather-inbox answer gh98-1 CHOICE, or answer "
            "gh98-1 --words TEXT|-; usage: octo-feather-inbox show ID"
        ),
    ),
    (
        ("answer", "gh98-1", "approve", "--words", "go ahead"),
        (
            "octo-feather-inbox answer: both an answer (approve) and --words given; give one; "
            "usage: octo-feather-inbox answer ID --words TEXT|-, answer ID CHOICE, or answer ID "
            "more-info [--words TEXT|-]"
        ),
    ),
    (
        ("show",),
        "octo-feather-inbox show: takes one ask ID, got none; usage: octo-feather-inbox show ID",
    ),
    (
        ("list", "gh98-1"),
        (
            "octo-feather-inbox list: takes no arguments, got: gh98-1; usage: "
            "octo-feather-inbox list"
        ),
    ),
    (
        ("dismiss", "gh98-1", "now"),
        (
            "octo-feather-inbox dismiss: takes one ask ID, got 2 arguments: gh98-1 now; usage: "
            "octo-feather-inbox dismiss ID"
        ),
    ),
    (
        ("answer", "gh98-1"),
        (
            "octo-feather-inbox answer: no answer to gh98-1 given; usage: "
            "octo-feather-inbox answer ID --words TEXT|-, answer ID CHOICE, or answer ID "
            "more-info [--words TEXT|-]"
        ),
    ),
    (
        ("answer", "gh98-1\n"),
        (
            "octo-feather-inbox answer: no answer to 'gh98-1\\n' given; usage: "
            "octo-feather-inbox answer ID --words TEXT|-, answer ID CHOICE, or answer ID "
            "more-info [--words TEXT|-]"
        ),
    ),
    (
        ("answer", "gh98-1", "--words"),
        (
            "octo-feather-inbox answer: --words needs a value; usage: "
            "octo-feather-inbox answer ID --words TEXT|-, answer ID CHOICE, or answer ID "
            "more-info [--words TEXT|-]"
        ),
    ),
    (
        ("raise", "question", "gh98"),
        (
            "octo-feather-inbox raise: no question LANE TITLE nor review LANE LINK TITLE in: "
            "question gh98; usage: octo-feather-inbox raise question LANE TITLE, or raise review "
            "LANE LINK TITLE, each [--why TEXT]... [--evidence LINK]..."
        ),
    ),
    (
        ("explain", "gh98-1", "two", "words"),
        (
            "octo-feather-inbox explain: takes an ID and TEXT|- (quote words with spaces), got 3 "
            "arguments; usage: octo-feather-inbox explain ID TEXT|-"
        ),
    ),
    (
        ("approve", "gh98-1"),
        (
            "octo-feather-inbox: no command approve; usage: octo-feather-inbox list, show ID, "
            "answer ID ..., dismiss ID, raise ..., explain, read or reply ID ... (each form: "
            "octo-feather-inbox --help)"
        ),
    ),
    (
        (),
        (
            "octo-feather-inbox: a command needed; usage: octo-feather-inbox list, show ID, answer "
            "ID ..., dismiss ID, raise ..., explain, read or reply ID ... (each form: "
            "octo-feather-inbox --help)"
        ),
    ),
)


def usage_slips(s: Scratch) -> None:
    """rule `octo-feather-inbox` (#1856): `show ID approve`, the slip seen (#1837), and the other
    SLIPS each print their line as a usage slip (what one prints: `octo-feather-inbox --help`),
    nothing recorded; --help still prints the whole help; an answer from an agent's pane is still
    refused as before."""
    w = World(s)
    w.raised()
    for args, line in SLIPS:
        r = w.inbox(*args, want=64)
        assert (r.out, r.err) == ("", line), (args, r.out, r.err)
    assert w.inbox("--help").out.startswith("usage:\n  octo-feather-inbox list ")
    r = w.inbox("answer", "gh98-1", "--words", WORDS, want=1, env={"OCTO_FEATHER_ROLE": "director"})
    assert r.err == (
        "octo-feather-inbox answer: only the owner answers an ask: this pane declares an agent "
        "(OCTO_FEATHER_ROLE=director); ask gh98-1 is still open, nothing recorded"
    ), r.err
    assert w.show().startswith("ask gh98-1: question, open\n"), w.show()
    assert s.gh.log() == [], s.gh.log()
    assert w.prompts() == [], w.prompts()


if __name__ == "__main__":
    main(answer_lines, choice_line, usage_slips)
