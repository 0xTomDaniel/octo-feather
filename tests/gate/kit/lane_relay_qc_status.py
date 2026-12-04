"""The scenario of tests/gate/kit/test_lane_relay_qc_status.py (its item), this file its command
(testkit.main): `octo-feather-lane relay` carries the director's relay from its approved head
across a clean merge of main and qc's status-only commit, its proof naming each, and refuses a
status-file-only commit whose message is not qc's line, and a qc-message commit that changes
another path too, naming it, nothing recorded (spec issue-lifecycle #gates-merge-guard,
#acceptance-merge-guard-qc-status; the rule: `octo-feather-lane --help`, relay), no network. The
lane is lane_merge_ask.py's (a real git repo: main B, the lane's code J and qc's status commit H,
the approved head; PR #7 in the fake gh), its main moved on (notes.txt) and merged into the lane
cleanly as M, then qc's status commit Q (the head the relay carries to); after Q, S changes only
the status file under another message, and, on another branch from Q, X has qc's message and
changes app.py too. Each relay runs from the director's pane (director.toml), the lane record
naming PR #7, the PR's head set to the head relayed."""

from __future__ import annotations

import json
import sys
from typing import TYPE_CHECKING

from lane_merge_ask import STATUS, Lane
from testkit import Scratch, kit, main

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
DIRECTOR = "zd1:p1"


class World:
    """S's lane (Lane), its later heads, the lane record and the director's pane in its state."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.ln = s, Lane(s)
        ln = self.ln
        self.st = ln.t / "xdg" / "octo-feather"
        (self.st / "lanes").mkdir(parents=True, exist_ok=True)
        (self.st / "lanes" / "gh6.toml").write_text(
            'supervisor = "zs1:p1"\nissue = "gh6"\npr = 7\ngoal = "g"\n'
            'started_at = "2026-12-04T00:00:00Z"\n'
        )
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        self.main = ln.change(ln.b, "main: notes", "notes.txt", "main")
        ln.main(self.main)
        self.m = ln.merge(ln.h, self.main)
        self.q = self.qc(self.m, self.m)
        self.sj = ln.change(self.q, "chore: tidy status", STATUS, " ")
        self.x = ln.on(self.q, lambda: self.qc_with_app(self.q))

    def qc(self, parent: str, judged: str) -> str:
        """qc's status-only commit off PARENT, judged JUDGED."""
        return self.ln.change(parent, self.qc_line(judged), STATUS, " ")

    @staticmethod
    def qc_line(judged: str) -> str:
        return f"qc: built acceptance-a acceptance-b (judged {judged[:12]})"

    def qc_with_app(self, judged: str) -> None:
        """A commit with qc's message changing the status file and app.py."""
        for rel in (STATUS, "app.py"):
            with (self.ln.r / rel).open("a") as f:
                f.write("x\n")
        self.ln.commit(self.qc_line(judged))

    def at(self, head: str) -> None:
        """PR #7 at HEAD, its commits the lane's from J."""
        shas = self.ln.git("rev-list", "--reverse", head, f"^{self.ln.b}").split()
        d = self.ln.pr(7)
        d["headRefOid"] = head
        d["commits"] = [
            {"oid": c, "messageHeadline": self.ln.git("log", "-1", "--format=%s", c)}
            | {"messageBody": ""}
            for c in shas
        ]
        self.s.gh.put(7, d)

    def relay(self, want: int, head: str) -> Ran:
        """`relay 7 HEAD --approved H` from the director's pane, PR #7 at HEAD."""
        self.at(head)
        args = ["relay", "7", head, "--approved", self.ln.h]
        r = self.ln.lane(*args, want=want, env={"HERDR_PANE_ID": DIRECTOR})
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r

    def relays(self) -> list[dict[str, object]]:
        log = self.st / "director.handoffs.jsonl"
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return [x for x in rows if x.get("kind") == "relay"]


def qc_status(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-qc-status: `relay 7 Q --approved H` recorded, its
    carried proof naming the merge M and qc's commit Q; `relay 7 S --approved H` and `relay 7 X
    --approved H` each refused naming S or X, nothing recorded."""
    w = World(s)
    h, m, q = w.ln.h[:12], w.m[:12], w.q[:12]
    r = w.relay(0, w.q)
    line = r.out.splitlines()[1]
    assert line.startswith(f"approved head: {h} (--approved), carried: {h} to {q}: "), r.out
    assert f"qc status commits {q} change only {STATUS}" in line, r.out
    assert f"clean merge of main {m}: lane hunks identical" in line, r.out
    (x,) = w.relays()
    assert (x["head"], x["approved"]) == (w.q, w.ln.h), x
    assert f"qc status commits {q} " in str(x["proof"]), x
    assert f"clean merge of main {m}" in str(x["proof"]), x
    for bad, subject in ((w.sj, "chore: tidy status"), (w.x, w.qc_line(w.q))):
        r = w.relay(1, bad)
        assert f"PR #7 at {bad[:12]}: the approval of {h} (--approved) does not carry" in r.err, (
            r.err
        )
        assert f"commit {bad[:12]} {subject!r} after the relayed head {h}" in r.err, r.err
        assert f"  {bad[:12]} commit {subject!r}: " in r.err, r.err
        assert len(w.relays()) == 1, w.relays()
    assert "changes app.py, not only the status file" in r.err, r.err


if __name__ == "__main__":
    main(qc_status)
