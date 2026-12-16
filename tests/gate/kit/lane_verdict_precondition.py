"""The scenarios of tests/gate/kit/test_lane_verdict_precondition.py (its items), this file their
command (testkit.main): a precondition comes before recovery (issue-lifecycle
#lanes-review-findings, #acceptance-finding-recover-seen, #acceptance-finding-round-count; design
#1586 section B; #1590). `octo-feather-lane verdict` refuses a robustness block asking `fix:
recover` with no `seen: <url>`, naming a refusal of that state as the fix to ask for; and when a
posted round blocks on a robustness class the round before it also blocked on, it tells the
director to narrow the precondition (class, rounds, PR) once, logging a `precondition` line.

The items' world is tests/gate/kit/lane_review_resolution.py's, PR #946 (its docstring): main B,
the lane's code J, qc's status commit H, the PR head H2. Its tape is built from real gh's recorded
answers (testkit/recordings/lane-review-resolution.json: the scratch PR's verdict comment posted,
viewed and edited), rewritten where this scenario sends other text, as
tests/gate/kit/lane_verdict_severe.py rewrites them: the verdict comments' request bodies and the
views echoing them; every other byte as recorded. The robustness block is lane gh1459's first
partial-promotion block (report 168605ef, as evidence/gh1586-replay/gh1459.labels.json labels it),
`at:` this world's app.py. Round 1 reviews B..J, round 2 the delta J..H. The supervisor runs verdict
from its pane w9:p1 (lane gh930's record names it), the director at w0:p1, in the testkit's Herdr
(testkit/herdr.py, its FAKE_HERDR world), whose `prompts` shows what was sent.

  recover_seen    the block as written (`fix: recover`, no seen) is refused before any gh call,
           naming it and a refusal of its state as the fix; with a seen line that is no URL, the
           same; with `seen: <url>` it posts, labelling no would-be note (`Shadow: 0 of 1`).
  round_count     round 1 (the block asking `fix: refuse`, the reviewer's answer to the refusal)
           posts, nothing sent; round 2 blocking on partial-promotion again: the director gets one
           message naming the class, 2 rounds and PR #946, the lane log one precondition line; the
           rerun of round 2 sends and logs nothing more.

  replay_gh1459   no gate item (it drives the fake gh's store, frozen by check-fake-gh): lane
           gh1459's own seven rounds 168605ef..3782edb9 in order, on the kit repo's commits (a
           scratch repo borrowing the kit's objects, origin/main at bfc27bc1), each report the
           replay's (evidence/gh1586-replay/gh1459/<id>.md), a refused recover block reposted asking
           `fix: refuse`; each refusal and message printed: evidence/gh1586-replay/
           gh1459.precondition.md.
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import TYPE_CHECKING, cast

from herdr_messaging import agent, herdr_world
from lane_review_resolution import PR, Lane, build
from lane_verdict_severe import Tape
from testkit import ROOT, Ran, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

DIRECTOR, SUPERVISOR = "w0:p1", "w9:p1"
CLASS = "partial-promotion"
BLOCK = (
    f"Finding: block | class: {CLASS} | kind: robustness | at: app.py | from: a clean lane whose "
    "promotion is killed inside the final checkout | planted: a slow smudge filter on z.txt and a "
    "SIGKILL of the promote process group | fix: {fix}"
)
SEEN = "https://github.com/0xTomDaniel/octo-feather/issues/1462"  # a link, as the form asks
REFUSED = (
    "asks `fix: recover` with no `seen: <url>` linking a real occurrence of its starting state: "
    "a precondition comes before recovery (issue-lifecycle #lanes-review-findings); ask `fix: "
    "refuse`"
)
REASON = (
    "state set by hand: a slow smudge filter on z.txt and a SIGKILL of the promote process group; "
    "no public command produces its starting state"
)
SHADOW = f"Would be note: {CLASS} ({REASON})\nShadow: 1 of 1 blocks would be notes\n"
# A block linking a state seen for real is no would-be note (issue-lifecycle
# #lanes-review-findings).
SEEN_SHADOW = "Shadow: 0 of 1 blocks would be notes\n"


def findings(fix: str) -> str:
    return f"Findings: an interrupted promotion is left half done.\n{BLOCK.format(fix=fix)}\n"


class World:
    """PR #946's lane (lane_review_resolution's build), its tape, the Herdr world and lane log."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.lane = s, Lane(s)
        build(self.lane)
        self.h, self.tape = self.lane.h, Tape(self.lane)
        self.herdr = herdr_world(
            s,
            {
                DIRECTOR: agent(DIRECTOR, "director", "idle"),
                SUPERVISOR: agent(SUPERVISOR, "gh930", "idle"),
            },
        )
        state = s.root / "xdg" / "octo-feather"
        (state / "lanes").mkdir(parents=True)
        (state / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        (state / "lanes" / "gh930.toml").write_text(f'supervisor = "{SUPERVISOR}"\n')
        self.log = state / "lanes" / "gh930.handoffs.jsonl"
        s.env |= {
            "OCTO_FEATHER_ROLE": "supervisor",
            "OCTO_FEATHER_PARENT": DIRECTOR,
            "HERDR_PANE_ID": SUPERVISOR,
            "HERDR_WORKSPACE_ID": "w9",
        }

    def report(self, name: str, text: str, start: str, end: str) -> Path:
        p = self.s.root / name
        h = self.h
        p.write_text(f"{text}Checks: none\nVerdict: blocking\nRange: {h[start]}..{h[end]}\n")
        return p

    def verdict(self, want: int, head: str, report: Path) -> Ran:
        return self.lane.lane(want, "verdict", str(PR), self.h[head], str(report))

    def comment(self, head: str, report: str, rounds: list[tuple[str, str]]) -> str:
        """The verdict comment on HEAD, its last round's REPORT, ROUNDS (from, to) each blocking on
        CLASS; its shadow SHADOW, none would-be when the block links a state seen for real."""
        h, shadow = self.h, SEEN_SHADOW if "| seen: " in report else SHADOW
        lines = "".join(
            f"- Round {n}: {h[a]}..{h[b]}, {'full' if n == 1 else 'delta'}, verdict blocking\n"
            f"  - Checks: none\n  - Robustness blocks: {CLASS}\n"
            for n, (a, b) in enumerate(rounds, 1)
        )
        a, b = rounds[-1]
        return (
            f"<!-- octo-feather-review-verdict -->\n## Code review verdict\n\nHead: {h[head]}\n"
            f"PR head: {h['h2']}\nVerdict: blocking\nChecks: none\n{shadow}\n### Rounds\n\n{lines}"
            f"\n### Findings\n\n{report}Checks: none\nVerdict: blocking\nRange: {h[a]}..{h[b]}\n"
        )

    def told(self) -> list[str]:
        """Every message the director received."""
        p = self.herdr / "prompts"
        got = p.read_text().splitlines() if p.exists() else []
        return [x.split("\t", 1)[1] for x in got if x.split("\t", 1)[0] == DIRECTOR]

    def logged(self) -> list[dict[str, object]]:
        """The lane log's precondition lines, `at` aside."""
        got = self.log.read_text().splitlines() if self.log.exists() else []
        lines = [cast("dict[str, object]", json.loads(x)) for x in got]
        return [
            {k: v for k, v in x.items() if k != "at"} for x in lines if x["kind"] == "precondition"
        ]


def recover_seen(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-recover-seen (the module docstring)."""
    w = World(s)
    seen = findings(f"recover | seen: {SEEN}")
    w.tape.verdict(w.comment("j", seen, [("b", "j")]), None)
    w.tape.play()
    r = w.verdict(1, "j", w.report("recover", findings("recover"), "b", "j"))
    named = f"finding 1 (class {CLASS}) `{BLOCK.format(fix='recover')}`"
    assert named in r.err, r.err
    assert REFUSED in r.err, r.err
    r = w.verdict(1, "j", w.report("no-url", findings("recover | seen: the lane log"), "b", "j"))
    assert REFUSED in r.err, r.err
    assert s.gh.log() == [], f"a refused verdict called gh: {s.gh.log()}"
    w.verdict(0, "j", w.report("seen", seen, "b", "j"))
    assert s.gh.log() == [x["request"] for x in w.tape.out], s.gh.log()
    assert w.told() == [], w.told()


def round_count(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-round-count (the module docstring)."""
    w = World(s)
    refuse = findings("refuse")
    one = w.comment("j", refuse, [("b", "j")])
    two = w.comment("h", refuse, [("b", "j"), ("j", "h")])
    w.tape.verdict(one, None)
    w.tape.verdict(two, one)
    w.tape.add(3, out=w.tape.view(3, two))  # the rerun's view: the comment unchanged, no write
    w.tape.play()
    w.verdict(0, "j", w.report("round-1", refuse, "b", "j"))
    assert w.told() == [], w.told()
    assert w.logged() == [], w.logged()
    w.verdict(0, "h", w.report("round-2", refuse, "j", "h"))
    want = f"narrow the precondition: class {CLASS}, 2 rounds, PR #{PR}"
    assert [x.split(" (", 1)[0] for x in w.told()] == [want], w.told()
    line = {"kind": "precondition", "pr": PR, "class": CLASS, "rounds": 2, "head": w.h["h"]}
    assert w.logged() == [line], w.logged()
    r = w.verdict(0, "h", s.root / "round-2")
    assert "unchanged" in r.err, r.err
    assert len(w.told()) == 1, w.told()
    assert w.logged() == [line], w.logged()
    assert s.gh.log() == [x["request"] for x in w.tape.out], s.gh.log()


# --- replay_gh1459: evidence only, no gate item (the module docstring) ---

PR_1459 = 1475
BASE_1459 = "bfc27bc1c173c8542b2ee09f036c09d821f40a84"
HEAD_1459 = "7b7f2d508788d7f99fa5cc61c8fb562b641f964e"
REPORTS = ROOT / "evidence" / "gh1586-replay" / "gh1459"
ROUNDS = ("168605ef", "3268846e", "f7ca2bb1", "4d578bdb", "3d2cf2a1", "c17f28b3", "3782edb9")
# 168605ef's two check lines name their owner `(#1476 option (b))`, which today's check form reads
# as no owner (nested parentheses): written as the reviewer would answer that refusal.
OWNED = ("(#1476 option (b))", "(#1476, option b)")


def world_1459(s: Scratch) -> tuple[Path, Path, Path]:
    """Lane gh1459's repo, Herdr world and state dir (the module docstring)."""
    r = s.root / "repo"
    r.mkdir()
    git_dir = ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"]
    s.run(["git", "init", "-q", "-b", "gh1459", str(r)])
    (r / ".git" / "objects" / "info" / "alternates").write_text(f"{s.run(git_dir).out}/objects\n")
    has = subprocess.run(  # git from PATH
        ["git", "-C", str(r), "cat-file", "-e", f"{HEAD_1459}^{{commit}}"],  # noqa: S607
        check=False,
    )
    assert has.returncode == 0, "the kit repo lacks gh1459's commits: git fetch origin main"
    s.run(["git", "-C", str(r), "update-ref", "refs/remotes/origin/main", BASE_1459])
    s.run(["git", "-C", str(r), "update-ref", "refs/heads/gh1459", HEAD_1459])
    comments: list[object] = []
    view = {"number": PR_1459, "baseRefName": "main", "headRefOid": HEAD_1459, "comments": comments}
    s.gh.put(PR_1459, view)
    agents = {
        "w0:p0": agent("w0:p0", "director", "idle"),
        "w1:p1": agent("w1:p1", "gh1459", "idle"),
    }
    herdr = herdr_world(s, agents)
    s.env.pop("XDG_STATE_HOME", None)
    s.env.pop("HERDR_SESSION", None)
    state = s.home / ".local" / "state" / "octo-feather"
    (state / "lanes").mkdir(parents=True)
    (state / "director.toml").write_text('pane = "w0:p0"\n')
    (state / "lanes" / "gh1459.toml").write_text('supervisor = "w1:p1"\n')
    s.env |= {
        "OCTO_FEATHER_ROLE": "supervisor",
        "OCTO_FEATHER_PARENT": "w0:p0",
        "HERDR_PANE_ID": "w1:p1",
        "HERDR_WORKSPACE_ID": "w1",
    }
    return r, herdr, state


def replay_gh1459(s: Scratch) -> None:
    """The seven rounds in order (the module docstring), each observation printed."""
    r, herdr, state = world_1459(s)

    def verdict(rid: str, want: int, fix: str) -> Ran:
        text = (REPORTS / f"{rid}.md").read_text().replace(*OWNED)
        cut = text.index("\nFinding: ")
        p = s.root / f"{rid}.md"
        p.write_text(text[:cut] + text[cut:].replace("fix: recover", f"fix: {fix}"))
        end = next(x for x in text.splitlines() if x.startswith("Range: ")).rsplit("..", 1)[1]
        cmd = [kit("octo-feather-lane"), "verdict", str(PR_1459), end[:12], str(p)]
        return s.run(cmd, want=want, cwd=r)

    def told() -> list[str]:
        p = herdr / "prompts"
        got = p.read_text().splitlines() if p.exists() else []
        return [x.split("\t", 1)[1] for x in got if x.startswith("w0:p0\t")]

    for n, rid in enumerate(ROUNDS, 1):
        asks = "| fix: recover" in (REPORTS / f"{rid}.md").read_text().split("\nFinding: ", 1)[1]
        if asks:
            err = verdict(rid, 1, "recover").err
            assert REFUSED in err, err
            show(f"round {n} {rid}: refused (B1): {err.strip()[:600]}")
            verdict(rid, 0, "refuse")
            show(f"round {n} {rid}: posted with fix: refuse")
        else:
            verdict(rid, 0, "recover")
            show(f"round {n} {rid}: posted as written")
        got = told()
        assert len(got) == max(0, n - 1), got
        if n > 1:
            assert got[-1].startswith(f"narrow the precondition: class {CLASS}, {n} rounds"), got
            show(f"round {n} {rid}: the director told (B2): {got[-1]}")
    log = (state / "lanes" / "gh1459.handoffs.jsonl").read_text().splitlines()
    lines = [cast("dict[str, object]", json.loads(x)) for x in log]
    told_lines = [x for x in lines if x["kind"] == "precondition"]
    show(f"precondition lines in the lane log: {len(told_lines)}")
    for x in told_lines:
        show(json.dumps({k: v for k, v in x.items() if k != "at"}))


def show(line: str) -> None:
    sys.stdout.write(line + "\n")


if __name__ == "__main__":
    main(recover_seen, round_count, replay_gh1459)
