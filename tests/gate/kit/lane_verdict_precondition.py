"""The scenarios of tests/gate/kit/test_lane_verdict_precondition.py (its items), this file their
command (testkit.main): a precondition comes before recovery (issue-lifecycle
#lanes-review-findings, #acceptance-finding-recover-seen, #acceptance-finding-round-count; design
#1586 section B; #1590). `octo-feather-lane verdict` refuses a robustness block asking `fix:
recover` with no `seen: <url>`, naming a refusal of that state as the fix to ask for; and when a
posted round blocks on a robustness class the round before it also blocked on, it tells the
director to narrow the precondition (class, rounds, PR) once, logging a `precondition` line.

The recorded case is lane gh1459 (PR #1475, merged into main as 1cd60b46): its code-review rounds
168605ef, 3268846e, f7ca2bb1, 4d578bdb, 3d2cf2a1, c17f28b3 and 3782edb9, a chain of deltas from
bfc27bc1 to 7b7f2d50 on the kit repo's own commits, read through a scratch repo whose object
store borrows the kit's (git alternates), origin/main at bfc27bc1 (so the first is a full round).
Each report is the gh1459 replay's (evidence/gh1586-replay/gh1459/<id>.md: the reviewer's
original, then its blocks as Finding lines; evidence/gh1586-replay/replay.py); where verdict
refuses a recover block, the reviewer's answer is that line asking `fix: refuse` (and OWNED). The PR
is in the fake gh's store (testkit/gh.py) at head 7b7f2d50, base main. The supervisor runs verdict
from its pane w1:p1 (lane gh1459's record names it), the director at w0:p0, in the testkit's
Herdr (testkit/herdr.py, its FAKE_HERDR world), whose `prompts` shows what was sent.

  recover_seen    168605ef as posted is refused before any gh call, naming the recover block and
           a refusal of its state as the fix; with a seen line that is no URL, the same; with
           `seen: <url>` it posts.
  round_count     168605ef (fix: refuse) posts round 1, nothing sent; 3268846e, round 2 on
           partial-promotion again: the director gets one message naming the class, 2 rounds and
           PR #1475, the lane log one precondition line; its rerun sends and logs nothing more.
  replay_gh1459   the seven rounds in order, each refusal and message printed (the replay's
           evidence: evidence/gh1586-replay/gh1459.precondition.md).
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import TYPE_CHECKING

from herdr_messaging import agent, herdr_world
from testkit import ROOT, Ran, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

PR = 1475
BASE = "bfc27bc1c173c8542b2ee09f036c09d821f40a84"
HEAD = "7b7f2d508788d7f99fa5cc61c8fb562b641f964e"
REPORTS = ROOT / "evidence" / "gh1586-replay" / "gh1459"
ROUNDS = ("168605ef", "3268846e", "f7ca2bb1", "4d578bdb", "3d2cf2a1", "c17f28b3", "3782edb9")
DIRECTOR, SUPERVISOR = "w0:p0", "w1:p1"
CLASS = "partial-promotion"
SEEN = "https://github.com/0xTomDaniel/octo-feather/issues/1462"  # a link, as the form asks
# 168605ef's two check lines name their owner `(#1476 option (b))`, which today's check form reads
# as no owner (nested parentheses): written as the reviewer would answer that refusal.
OWNED = ("(#1476 option (b))", "(#1476, option b)")
REFUSED = (
    "asks `fix: recover` with no `seen: <url>` linking a real occurrence of its starting state: "
    "a precondition comes before recovery (issue-lifecycle #lanes-review-findings); ask `fix: "
    "refuse`"
)


class Lane:
    """The scratch repo at gh1459's reviewed heads, PR #1475 in the fake gh, the Herdr world."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.prepare("lane-verdict-precondition", Lane.build)
        s.gh.put(
            PR,
            {
                "number": PR,
                "baseRefName": "main",
                "headRefName": "gh1459",
                "headRefOid": HEAD,
                "comments": [],
            },
        )
        self.herdr = herdr_world(
            s,
            {
                DIRECTOR: agent(DIRECTOR, "director", "idle"),
                SUPERVISOR: agent(SUPERVISOR, "gh1459", "idle"),
            },
        )
        s.env.pop("XDG_STATE_HOME", None)
        s.env.pop("HERDR_SESSION", None)
        state = s.home / ".local" / "state" / "octo-feather"
        (state / "lanes").mkdir(parents=True)
        (state / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        (state / "lanes" / "gh1459.toml").write_text(f'supervisor = "{SUPERVISOR}"\ngoal = "g"\n')
        self.log = state / "lanes" / "gh1459.handoffs.jsonl"
        s.env |= {
            "OCTO_FEATHER_ROLE": "supervisor",
            "OCTO_FEATHER_PARENT": DIRECTOR,
            "HERDR_PANE_ID": SUPERVISOR,
            "HERDR_WORKSPACE_ID": "w1",
        }

    @staticmethod
    def build(s: Scratch) -> None:
        r = s.root / "repo"
        r.mkdir()
        objects = (
            s.run(
                ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"]
            ).out
            + "/objects"
        )
        s.run(["git", "init", "-q", "-b", "gh1459", str(r)])
        (r / ".git" / "objects" / "info" / "alternates").write_text(objects + "\n")
        has = subprocess.run(  # git from PATH
            ["git", "-C", str(r), "cat-file", "-e", f"{HEAD}^{{commit}}"],  # noqa: S607
            check=False,
        )
        assert has.returncode == 0, f"the kit repo lacks PR #{PR}'s commits: git fetch origin main"
        s.run(["git", "-C", str(r), "update-ref", "refs/remotes/origin/main", BASE])
        s.run(["git", "-C", str(r), "update-ref", "refs/heads/gh1459", HEAD])

    def report(self, rid: str, old: str = "", new: str = "") -> Path:
        """Round RID's report, OLD replaced by NEW in its Finding lines (its owners: OWNED)."""
        text = (REPORTS / f"{rid}.md").read_text().replace(*OWNED)
        cut = text.index("\nFinding: ")
        p = self.s.root / f"{rid}.md"
        p.write_text(text[:cut] + text[cut:].replace(old, new))
        return p

    def verdict(self, rid: str, want: int = 0, old: str = "", new: str = "") -> Ran:
        """`verdict` of round RID's report at the head its Range ends on."""
        p = self.report(rid, old, new)
        end = next(x for x in p.read_text().splitlines() if x.startswith("Range: "))
        head = end.rsplit("..", 1)[1][:12]
        return self.s.run(
            [kit("octo-feather-lane"), "verdict", str(PR), head, str(p)], want=want, cwd=self.r
        )

    def told(self) -> list[str]:
        """Every message the director received."""
        p = self.herdr / "prompts"
        lines = p.read_text().splitlines() if p.exists() else []
        return [x.split("\t", 1)[1] for x in lines if x.split("\t", 1)[0] == DIRECTOR]

    def logged(self) -> list[dict[str, object]]:
        """The lane log's precondition lines, `at` aside."""
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        found = [json.loads(x) for x in lines]
        told = [x for x in found if x["kind"] == "precondition"]
        return [{k: v for k, v in x.items() if k != "at"} for x in told]

    def comment(self) -> str:
        return str(self.s.gh.pr(PR)["comments"][0]["body"])


def show(line: str) -> None:
    sys.stdout.write(line + "\n")


def recover_seen(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-recover-seen (the module docstring)."""
    lane = Lane(s)
    r = lane.verdict("168605ef", 1)
    named = "finding 1 (class partial-promotion) `Finding: block | class: partial-promotion"
    assert named in r.err, r.err
    assert REFUSED in r.err, r.err
    r = lane.verdict("168605ef", 1, "fix: recover", "fix: recover | seen: the lane log")
    assert REFUSED in r.err, r.err
    assert s.gh.log() == [], f"a refused verdict called gh: {s.gh.log()}"
    r = lane.verdict("168605ef", 0, "fix: recover", f"fix: recover | seen: {SEEN}")
    assert r.out == f"https://github.com/o/r/pull/{PR}#issuecomment-1001", r.out
    assert f"| fix: recover | seen: {SEEN}\n" in lane.comment(), lane.comment()


def round_count(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-round-count (the module docstring)."""
    lane = Lane(s)
    lane.verdict("168605ef", 0, "fix: recover", "fix: refuse")
    assert lane.told() == [], lane.told()
    assert lane.logged() == [], lane.logged()
    assert f"\n  - Robustness blocks: {CLASS}\n" in lane.comment(), lane.comment()
    lane.verdict("3268846e")
    want = f"narrow the precondition: class {CLASS}, 2 rounds, PR #{PR}"
    assert [x.split(" (", 1)[0] for x in lane.told()] == [want], lane.told()
    line = {"kind": "precondition", "pr": PR, "class": CLASS, "rounds": 2}
    assert lane.logged() == [line | {"head": "ab77d79f3a1d066d64676b0edeec2e709b5b48df"}], (
        lane.logged()
    )
    rounds = lane.comment().split("\n### Rounds\n", 1)[1].split("\n### Findings\n", 1)[0]
    assert rounds.count(f"  - Robustness blocks: {CLASS}\n") == 2, rounds
    lane.verdict("3268846e")
    assert len(lane.told()) == 1, lane.told()
    assert len(lane.logged()) == 1, lane.logged()


def replay_gh1459(s: Scratch) -> None:
    """The seven rounds in order (the module docstring), each observation printed."""
    lane = Lane(s)
    for n, rid in enumerate(ROUNDS, 1):
        asks = "| fix: recover" in lane.report(rid).read_text().split("\nFinding: ", 1)[1]
        r = lane.verdict(rid, int(asks))
        if r.rc:
            assert REFUSED in r.err, r.err
            show(f"round {n} {rid}: refused (B1): {r.err.strip()[:600]}")
            r = lane.verdict(rid, 0, "fix: recover", "fix: refuse")
            show(f"round {n} {rid}: posted with fix: refuse")
        else:
            show(f"round {n} {rid}: posted as written")
        told = lane.told()
        assert len(told) == max(0, n - 1), told
        if n > 1:
            assert told[-1].startswith(f"narrow the precondition: class {CLASS}, {n} rounds"), told
            show(f"round {n} {rid}: the director told (B2): {told[-1]}")
    show(f"precondition lines in the lane log: {json.dumps(lane.logged())}")


if __name__ == "__main__":
    main(recover_seen, round_count, replay_gh1459)
