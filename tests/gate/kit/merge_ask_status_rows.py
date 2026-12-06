"""The scenarios of tests/gate/kit/test_merge_ask_status_rows.py, this file their command
(testkit.main): `octo-feather-lane merge-ask` on a lane that took a merge of main after its judged
head, in which the lane and main had each proved the same built rows again (issue-lifecycle
#spec-status-file, #acceptance-status-rows-prove, #acceptance-status-rows-hand; #1485). Their env
carries no merge driver (testkit's QUIET_GIT config only): the merge ask's git reads pass it
themselves (`octo-feather-lane --help`, merge-ask, Status files).

The real case, on 0xTomDaniel/octo-feather-realcase (public, throwaway content): base branch BASE
(B: .gitattributes, app.py, notes.txt and STATUS, rows a and b built, c planned; then B2, main
proving a and b again and changing notes.txt), PR #76 on LANE (closed, both branches deleted once
recorded), with a clear review verdict comment on J: the lane's code J, qc's status commit H
(judged J: a and b proved again, c built with the PR), then one of
  M  a merge of B2 with the merge driver configured (a and b main's rows, c the lane's), then Q,
     qc's status-only commit judged M;
  X  the same merge without the driver, its conflict resolved by hand keeping the lane's file.
Each tape group is the PR read at one head (M, Q, X: its body's merge ask for that head; XJ: X
again, the body's rows judged X and the review verdict comment updated to head X, a delta round),
recorded by testkit/capture.py from testkit/scenarios/merge-ask-status-rows-1485-*.json. build
rebuilds those commits byte for byte (GIT_ENV) in the scratch repo, the lane's checkout; qc's
reports pass a, b and c at J, M and X; a full gate pass is recorded at the head asked.

- prove: at M, merge-ask fails with exactly two items, a and b to prove again, its Judged proof
  reading M as a clean merge of main; `octo-feather-lane resolution M` finds nothing beyond git's
  merge (no status file); at Q (judged M) it passes.
- hand: at X, judged at J, and at X judged and reviewed at X (XJ, its one item), merge-ask fails
  naming STATUS and rows a and b, what X holds (the lane's rows) and what the row rule writes
  (main's), and never as a resolution owing a review.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import DRIVER_KEY, Scratch, drop_driver, kit, main

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "merge-ask-status-rows-1485.json"
BASE = "gh1477-1485-base"
LANE = "gh1477-1485-lane"
PR = 76
STATUS = "docs/specs/demo.status.json"
DATE = "2026-12-05T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}
# the driver as a role launch configures it (pi-role --help, Merge driver), for M alone
DRIVER = f"{DRIVER_KEY}={kit('octo-feather-spec-status')} merge %O %A %B %P"
ATTRIBUTES = "docs/specs/*.status.json merge=octo-status\n"
ITEMS = re.compile(r"^  - (.*)$", re.MULTILINE)
Row = dict[str, object]


def built(pr: int, n: int, commit: str) -> Row:
    """A built row with an evidence link, its record numbered N, captured at COMMIT."""
    rec = f"20261205T00000{n}Z-0000000{n}"
    return {"status": "built", "pr": pr, "record": rec, "commit": commit, "tests": []}


def status(rows: dict[str, Row]) -> str:
    crit = {f"acceptance-{k}": v for k, v in rows.items()}
    d = {"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": crit}
    return json.dumps(d, indent=2) + "\n"


def qc_line(judged: str) -> str:
    return f"qc: built acceptance-a acceptance-b acceptance-c (judged {judged[:12]})"


def build(s: Scratch, r: Path) -> dict[str, str]:
    """The real case's commits rebuilt byte for byte in a new repo R (the docstring): {name:
    sha}."""

    def git(*args: str, want: int = 0) -> str:
        return s.run(["git", "-C", str(r), *args], env=GIT_ENV, want=want).out

    def commit(msg: str, files: dict[str, str]) -> str:
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", msg)
        return git("rev-parse", "HEAD")

    s.run(["git", "init", "-q", "-b", BASE, str(r)])
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git("config", k, v)
    h: dict[str, str] = {}
    app = "".join(f"{i}\n" for i in range(1, 21))
    planned: Row = {"status": "planned", "pr": None}
    old = status({"a": built(1, 1, "0123abc"), "b": built(1, 1, "0123abc"), "c": planned})
    files = {".gitattributes": ATTRIBUTES, "app.py": app, "notes.txt": "notes\n", STATUS: old}
    h["b"] = commit("base", files)
    main_rows = status({"a": built(1, 3, "0123abd"), "b": built(1, 3, "0123abd"), "c": planned})
    h["b2"] = commit(
        "main: a and b proved again", {"notes.txt": "notes\nmain\n", STATUS: main_rows}
    )
    git("checkout", "-q", "-b", LANE, h["b"])
    j = h["j"] = commit("feat: x", {"app.py": "one\n" + app.split("\n", 1)[1]})
    h["h"] = commit(
        qc_line(j),
        {STATUS: status({"a": built(1, 2, j), "b": built(1, 2, j), "c": built(PR, 2, j)})},
    )
    git("-c", DRIVER, "merge", "-q", "--no-ff", "-m", f"Merge {BASE} into the lane", h["b2"])
    m = h["m"] = git("rev-parse", "HEAD")
    h["q"] = commit(
        qc_line(m),
        {STATUS: status({"a": built(1, 4, m), "b": built(1, 4, m), "c": built(PR, 4, m)})},
    )
    git("checkout", "-q", "--detach", h["h"])
    git("merge", "-q", "--no-ff", "-m", f"Merge {BASE} into the lane, by hand", h["b2"], want=1)
    git("checkout", "--ours", "--", STATUS)
    git("add", STATUS)
    git("commit", "-q", "--no-edit")
    h["x"] = git("rev-parse", "HEAD")
    git("checkout", "-q", LANE)
    return h


class World:
    """S's lane checkout (build), origin's BASE at B2, qc's reports passing a, b and c at J, M
    and X; no merge driver in S's env."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        drop_driver(s.env)  # the caller's driver, which s.run lays under S's keys
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        self.h = build(s, self.r)
        s.git(self.r, "update-ref", f"refs/remotes/origin/{BASE}", self.h["b2"])
        (s.root / "qc").mkdir()
        for at in (self.h["j"], self.h["m"], self.h["x"]):
            results = [
                {
                    "id": f"acceptance-{k}",
                    "verdict": "pass",
                    "evidence": "complete",
                    "decision": "the demo's checks",
                    "record": f"rec-{k}",
                    "head": at,
                }
                for k in "abc"
            ]
            report = {
                "head": at,
                "ids": [x["id"] for x in results],
                "spec": "demo",
                "results": results,
            }
            (s.root / "qc" / f"{at}-20261205T000000Z-r1.json").write_text(json.dumps(report))

    def ask(self, want: int, at: str, tape: str = "") -> Ran:
        """`merge-ask 76 --status STATUS` at head AT, its full pass recorded, gh's tape group TAPE
        (default AT)."""
        self.s.git(self.r, "checkout", "-q", "--detach", self.h[at])
        self.s.run(
            [kit("octo-feather-gate"), "record", "--reason", "lane final head", "--seconds", "1"],
            cwd=self.r,
        )
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        self.s.gh.store("tape.json", tapes[tape or at])
        (self.s.gh.dir / "log").write_text("")  # each tape's call count starts afresh
        args = ["merge-ask", str(PR), "--status", STATUS]
        r = self.s.run([L, *args], want=want, cwd=self.r)
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r


def prove(s: Scratch) -> None:
    """issue-lifecycle#acceptance-status-rows-prove: at M merge-ask fails naming exactly a and b to
    prove again, M read as a clean merge of main; `resolution M` finds no resolution; at Q (judged
    M) it passes."""
    w = World(s)
    j, m = w.h["j"][:12], w.h["m"][:12]
    r = w.ask(1, "m")
    after = f"before merge {m}, after the judged head {j}: run just qc on the head, naming it"
    assert ITEMS.findall(r.err) == [
        f"prove again: demo#acceptance-{k}: the lane and main both changed its row {after}, which "
        "judges it at the merged head"
        for k in "ab"
    ], r.err
    res = s.run([L, "resolution", w.h["m"]], want=1, cwd=w.r)
    assert f"merge {m} changes nothing beyond git's automatic merge" in res.err, res.err
    r = w.ask(0, "q")
    assert f"Head: {w.h['q'][:12]}" in r.out.splitlines(), r.out
    assert "prove again" not in r.out + r.err, r.out + r.err


def hand(s: Scratch) -> None:
    """issue-lifecycle#acceptance-status-rows-hand: merge-ask names STATUS and rows a and b, what X
    holds (the lane's) and what the rule writes (main's), never a resolution to review: at X
    judged at J (the head proof does not carry across it), and at X freshly judged and reviewed
    at X (its one item)."""
    w = World(s)
    x, j = w.h["x"][:12], w.h["j"]
    lane, main_ = (
        json.dumps(v, separators=(",", ":")) for v in (built(1, 2, j), built(1, 3, "0123abd"))
    )
    rows = "; ".join(
        f"{STATUS} acceptance-{k}: the merge holds {lane}, the row rule writes {main_}"
        for k in "ab"
    )
    want = (
        f"hand-merged: merge {x} 'Merge {BASE} into the lane, by hand' holds status rows other "
        f"than the row rule writes (octo-feather-spec-status --help, merge): {rows}: redo the "
        "merge with the merge driver configured (pi-role --help, Merge driver)"
    )
    r = w.ask(1, "x")
    items = ITEMS.findall(r.err)
    assert [i for i in items if i.startswith("hand-merged: ")] == [want], r.err
    (judged,) = [i for i in items if i.startswith("Judged: ")]
    assert judged.startswith(f"Judged: merge {x} 'Merge {BASE} into the lane, by hand' merged "), (
        r.err
    )
    assert "resolved a conflict" not in r.err, r.err
    assert "beyond git's automatic merge" not in r.err, r.err
    r = w.ask(1, "x", tape="xj")
    assert ITEMS.findall(r.err) == [want], r.err


if __name__ == "__main__":
    main(prove, hand)
