"""The scenarios of tests/gate/kit/test_inbox_stale.py (its items), this file their command
(testkit.main): a tier 3 merge ask whose PR head moved is withdrawn when the owner answers or lists
it, and a merge ask raised again at a later head replaces the earlier (what each does:
`octo-feather-inbox --help`, list and answer; the rule: scripts/inbox.py, its docstring; spec inbox
#ask-life, #answering; issue 1675). Offline as tests/gate/kit/testkit/inbox_merge.py's World is: the
testkit's gh answers only real gh's recorded answers, unmodified; each scenario observes only
through the commands and the stand-ins' records.

The real case (#1675), on 0xTomDaniel/octo-feather-realcase (testkit/recordings/
inbox-stale-99.json), PR #99, a fixture lane on gh1255-1675-stale over base gh1255-1257-base: J
(PR #1's feat commit), then H1 (qc's status commit, a and b built with PR #99), its merge ask
section as PR #1's tier_failed one (`Failed:` listing demo#acceptance-c: tier 3), its review
verdict PR #1's; then H2 pushed (qc's status-only commit again, empty) and the section moved to it;
closed once recorded. Recorded from World(pr=99) with real gh on PATH logging each call, the lane
record gh98 naming PR #99:
  asked_h    `octo-feather-lane merge-ask 99` with the PR at H1: tier 3, raises gh98-1
  moved      `octo-feather-inbox list` with the PR at H2: `gh pr view 99 --json headRefOid`
  asked_h2   `octo-feather-lane merge-ask 99` at H2: tier 3, raises gh98-2
  listed_h2  `octo-feather-inbox list` after it: that read again, PR #99 at H2
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from testkit import Scratch, main
from testkit.inbox_merge import GOAL, REPO, World
from testkit.merge_tier import GIT_ENV, STATUS, J, status
from testkit.realcase import repo_view

RECORDED = Path(__file__).parent / "testkit" / "recordings" / "inbox-stale-99.json"
H1 = "773f03e222355d012dba015347d5a753324b237c"
H2 = "11ab7afcf27d18d85c3e3f767070be8688ea5a0d"
QC = "qc: built acceptance-a acceptance-b (judged 0eba0fe0257d)"


class Lane(World):
    """World with lane gh98 on PR #99, its checkout at H1, gh answering GROUPS' recordings."""

    def __init__(self, s: Scratch, *groups: str) -> None:
        super().__init__(s, pr=99)
        r = self.case.r
        s.git(r, "checkout", "-q", "-B", "gh1255-1675-stale", J)
        (r / STATUS).write_text(status(99))
        s.git(r, "add", "-A")
        s.run(["git", "-C", str(r), "commit", "-q", "-m", QC], env=GIT_ENV)
        assert s.git(r, "rev-parse", "HEAD") == H1, "H1 rebuilt"
        ours = cast("dict[str, list[dict[str, object]]]", json.loads(RECORDED.read_text()))
        raises = [repo_view()] * 2  # each merge ask reads its directory's repo before it raises
        s.gh.store("tape.json", raises + [x for g in groups for x in ours[g]])

    def ask(self, aid: str, head: str) -> None:
        """The supervisor's merge ask of PR #99 at HEAD (the checkout's), raising AID."""
        r = self.merge_ask(99)
        assert "Tier: 3" in r.out, r.out
        want = (
            f"inbox: merge ask {aid} (PR #99 at {head[:12]}) is in the owner's inbox; who waits: "
            "lane gh98's supervisor (zs1:p1)"
        )
        assert want in r.err.splitlines(), r.err

    def push_h2(self) -> None:
        """The lane's next qc status commit, H2, checked out."""
        r = self.case.r
        self.s.run(["git", "-C", str(r), "commit", "-q", "--allow-empty", "-m", QC], env=GIT_ENV)
        assert self.s.git(r, "rev-parse", "HEAD") == H2, "H2 rebuilt"


def answer_stale(s: Scratch) -> None:
    """inbox#acceptance-answer-stale: the merge ask raised at H1, the PR since at H2: answering it
    merge is refused, saying the head moved and the ask is withdrawn; no comment, nobody woken."""
    w = Lane(s, "asked_h", "moved")
    w.ask("gh98-1", H1)
    r = w.inbox("answer", "gh98-1", "merge", want=1)
    want = (
        "octo-feather-inbox answer: PR #99: head moved since the ask (now 11ab7afcf27d), asked at "
        "773f03e22235; ask gh98-1 is withdrawn (head moved), the answer not recorded"
    )
    assert r.err.splitlines() == [want], r.err
    assert w.comments() == [], w.comments()
    assert w.prompts("zs1:p1") == [], w.prompts("zs1:p1")
    assert w.inbox("show", "gh98-1").out.splitlines()[0] == "ask gh98-1: approval, withdrawn"


def stale_not_listed(s: Scratch) -> None:
    """inbox#acceptance-stale-not-listed: the one open ask, a merge ask raised at H1, the PR since
    at H2: the list says nothing needs the owner."""
    w = Lane(s, "asked_h", "moved")
    w.ask("gh98-1", H1)
    assert w.inbox("list").out.splitlines() == ["inbox: nothing needs the owner"]


def ask_replaced(s: Scratch) -> None:
    """inbox#acceptance-ask-replaced: merge asks of PR #99 at H1 then at H2: the list shows the
    later one as the one open ask for that PR; the earlier withdrawn, replaced by it."""
    w = Lane(s, "asked_h", "asked_h2", "listed_h2")
    w.ask("gh98-1", H1)
    w.push_h2()
    w.ask("gh98-2", H2)
    want = (
        f"gh98-2  approval  {REPO}  waits: lane gh98's supervisor  blocks: gh98  <1m  "
        f"merge PR #99: {GOAL}  answers: merge, send back, more info"
    )
    assert w.inbox("list").out.splitlines() == [want]
    shown = w.inbox("show", "gh98-1").out.splitlines()
    assert shown[0] == "ask gh98-1: approval, withdrawn", shown
    assert "> replaced by gh98-2" in shown, shown


if __name__ == "__main__":
    main(answer_stale, stale_not_listed, ask_replaced)
