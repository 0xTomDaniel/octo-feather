"""#1850 at its seam `scripts/octo-feather-qc-sandbox` (the rule, owner ruling 2026-12-18 #1634: a
git call inside an eval run reaches the real git exactly once, whatever git shims are on PATH): a
run recording git (QC_RECORD=git, its run shim first on PATH) with the kit's stash guard put on
PATH by the judge's shell, guard first and recorder first. `git --version` prints the version
once, exits 0, starts the real git once with at most 3 processes in the call's process group (the
call's timeout, one live shim, the git), and leaves one run record entry for it with its exit
(orders); `git stash drop` in a repo of two worktrees is refused by the
guard in both orders (stash_orders); a call no real git is reachable from exits non-zero within
seconds naming why, the run shim alone, the guard after it with OCTO_FEATHER_GIT unset, and with
OCTO_FEATHER_GIT naming the run shim (unreachable).

The real git is reached through a stand-in made in the judge's /tmp: a git that logs its start
and the size of its process group (the group the call's timeout made), then execs /usr/bin/git.
Each judge shell caps its processes (ulimit -u) and each git call (timeout), so a shim loop
fails the scenario without taking the box down (it did on 2026-12-08)."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, kit, main, tool_homes

if TYPE_CHECKING:
    from pathlib import Path

GUARD = str(ROOT / "scripts" / "stash-guard")
# The judge shell's prelude: the process cap, the logging git in /tmp/real, R the run shims' dir.
PRELUDE = """ulimit -u 64
mkdir -p /tmp/real
cat > /tmp/real/git <<'GIT'
#!/bin/sh
echo run >> /tmp/real/log
read -r _ _ _ _ pg _ < /proc/$$/stat
pgrep -c -g "$pg" >> /tmp/real/group
exec /usr/bin/git "$@"
GIT
chmod +x /tmp/real/git
R="$OCTO_FEATHER_QC_RUN_SHIMS"
"""
# After the calls: how often the real git started, and its process group's size at each start.
COUNTS = (
    'echo "real=$(cat /tmp/real/log 2>/dev/null | wc -l)'
    ' group=$(cat /tmp/real/group 2>/dev/null)"\n'
)
ORDERS = {
    "guard first": 'PATH="$G:$R:/tmp/real:$PATH"',
    "recorder first": 'PATH="$R:$G:/tmp/real:$PATH"',
}
# Each git call: bounded, run by env with its PATH (and no OCTO_FEATHER_GIT unless it sets one).
CALL = "timeout -k 1 10 env -u OCTO_FEATHER_GIT {env} git {args}; echo rc=$?\n"


def repo(s: Scratch) -> Path:
    r = s.root / "repo"
    r.mkdir()
    s.git(r, "init", "-q", "-b", "main")
    (r / "README").write_text("x\n")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "init")
    return r


def judged(s: Scratch, r: Path, script: str) -> tuple[str, str, list[dict[str, object]]]:
    """SCRIPT run by bash in a sandbox run recording git: its stdout, stderr and the attempt
    record's run entries for git."""
    ran = s.run(
        [kit("octo-feather-qc-sandbox"), "--", "bash", "-c", PRELUDE + script],
        cwd=r,
        env=tool_homes() | {"QC_RECORD": "git", "G": GUARD},
    )
    recs = [
        json.loads(ln.removeprefix("qc sandbox: record "))
        for ln in ran.err.splitlines()
        if ln.startswith("qc sandbox: record ")
    ]
    got = next(r["attempts"] for r in recs if "attempts" in r)
    return ran.out, ran.err, [a for a in got if a["kind"] == "run" and a["program"] == "git"]


def orders(s: Scratch) -> None:
    r = repo(s)
    for order, path in ORDERS.items():
        out, err, runs = judged(
            s,
            r,
            CALL.format(env=path, args="--version") + COUNTS,
        )
        said = (order, out, err)
        assert out.count("git version ") == 1, said
        assert "rc=0" in out, said
        got = re.search(r"^real=(\d+) group=(\d+)$", out, re.MULTILINE)
        assert got, said
        assert int(got[1]) == 1, said
        assert int(got[2]) <= 3, said  # the call's timeout, one live shim, the git
        mine = [a for a in runs if a["argv"] == ["--version"]]
        assert len(mine) == 1, (order, runs)
        assert mine[0]["exit"] == 0, (order, mine)
        assert mine[0]["result"] == "exit 0", (order, mine)


def stash_orders(s: Scratch) -> None:
    r = repo(s)
    s.git(r, "worktree", "add", "-q", str(s.root / "wt2"))
    for order, path in ORDERS.items():
        out, err, _ = judged(s, r, CALL.format(env=path, args="stash drop"))
        said = (order, out, err)
        assert "rc=1" in out, said
        assert "git stash refused (kit stash guard" in err, said


def unreachable(s: Scratch) -> None:
    r = repo(s)
    cases = {
        "alone": ('PATH="$R" OCTO_FEATHER_GIT=/usr/bin/git', "no git on PATH after this run shim"),
        "unset": ('PATH="$R:$G"', "no git on PATH after this guard, and OCTO_FEATHER_GIT is unset"),
        "loop": (
            'PATH="$R:$G" OCTO_FEATHER_GIT="$R/git"',
            "has not reached already (it led back here)",
        ),
    }
    for name, (env, why) in cases.items():
        out, err, _ = judged(
            s,
            r,
            CALL.format(env=env, args="--version") + COUNTS,
        )
        said = (name, out, err)
        assert "rc=127" in out, said
        assert why in err, said
        assert re.search(r"^real=0 ", out, re.MULTILINE), said


if __name__ == "__main__":
    main(orders, stash_orders, unreachable)
