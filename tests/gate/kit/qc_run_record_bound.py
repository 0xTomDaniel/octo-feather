"""#1851 at its seam `scripts/octo-feather-qc-sandbox` (the rule, owner ruling 2026-12-18 #1634;
director 2026-12-22: a case's run record stays bounded and readable, its bound told when cut): a
run recording ls and git (QC_RECORD) whose judge runs ls 525 times, 510 exiting 0 then 15
exiting 2, and `git --version` 3 times. The record holds the first 500 ls runs one by one (the
bound per program), then one summary for ls (its 525 runs, 500 kept, exits 0 x510 and 2 x15) and
none for git, whose runs are within the bound, each of the judge's 3 recorded (read by their own
argv: the sandbox's proof may run git too, #1849); the record stays whole (recorded equals its
entries) and the run's stderr names the cut, the bound and the totals (bounded)."""

from __future__ import annotations

import json

from testkit import Scratch, kit, main, tool_homes

JUDGE = (
    "for i in $(seq 510); do ls / >/dev/null; done\n"
    "for i in $(seq 15); do ls /no-such-dir 2>/dev/null; done\n"
    "for i in 1 2 3; do git --version >/dev/null; done\n"
)


def bounded(s: Scratch) -> None:
    r = s.root / "repo"
    r.mkdir()
    s.git(r, "init", "-q", "-b", "main")
    ran = s.run(
        [kit("octo-feather-qc-sandbox"), "--", "bash", "-c", JUDGE],
        cwd=r,
        env=tool_homes() | {"QC_RECORD": "ls\ngit"},
    )
    recs = [
        json.loads(ln.removeprefix("qc sandbox: record "))
        for ln in ran.err.splitlines()
        if ln.startswith("qc sandbox: record ")
    ]
    fin = next(r for r in recs if "attempts" in r)
    att = fin["attempts"]
    assert fin["recorded"] == len(att), fin["recorded"]
    ls = [a for a in att if a["kind"] == "run" and a["program"] == "ls"]
    assert len(ls) == 500, len(ls)
    assert all(a["argv"] == ["/"] and a["exit"] == 0 for a in ls), [a["argv"] for a in ls][:3]
    git = [a for a in att if a["kind"] == "run" and a["program"] == "git"]
    assert [a["exit"] for a in git if a["argv"] == ["--version"]] == [0, 0, 0], git
    sums = [a for a in att if a["kind"] == "run_summary"]
    assert len(sums) == 1, sums
    (g,) = sums
    assert g["program"] == "ls", g
    assert g["runs"] == 525, g
    assert g["kept"] == 500, g
    assert g["exits"] == {"0": 510, "2": 15}, g
    said = [ln for ln in ran.err.splitlines() if ln.startswith("qc sandbox: run record cut: ls ")]
    assert len(said) == 1, ran.err[-3000:]
    assert "525 runs" in said[0], said
    assert "bound 500" in said[0], said
    assert not any("run record cut: git" in ln for ln in ran.err.splitlines()), ran.err[-3000:]


if __name__ == "__main__":
    main(bounded)
