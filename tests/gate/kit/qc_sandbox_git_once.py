"""#1850 at its seam `scripts/octo-feather-qc-sandbox` (the rule, owner ruling 2026-12-18 #1634: a
git call inside an eval run reaches the real git exactly once, whatever git shims are on PATH): a
run recording git (QC_RECORD=git, its run shim first on PATH) with the kit's stash guard put on
PATH by the judge's shell, guard first and recorder first. `git --version` prints the version
once, exits 0, starts the real git once with one shim process live, and leaves one run record
entry for it with its exit (orders); `git stash drop` in a repo of two worktrees is refused by the
guard in both orders (stash_orders); a call no real git is reachable from exits non-zero within
seconds naming why, the run shim alone, the guard after it with OCTO_FEATHER_GIT unset, and with
OCTO_FEATHER_GIT naming the run shim (unreachable).

The real git is reached through a stand-in made in the judge's /tmp: a git that logs its start
and the live shim processes (argv holding rbin/git or stash-guard/git), then execs /usr/bin/git.
Each judge shell caps its processes (ulimit -u) and each git call (timeout), so a shim loop
fails the scenario without taking the box down (it did on 2026-12-08)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, kit, main, tool_homes

if TYPE_CHECKING:
    from pathlib import Path

GUARD = str(ROOT / "scripts" / "stash-guard")
# The judge shell's prelude: the process cap, the logging git in /tmp/real, R the run shims' dir.
PRELUDE = (
    "ulimit -u 64\n"
    "mkdir -p /tmp/real\n"
    "printf '%s\\n' '#!/bin/sh' 'echo run >> /tmp/real/log' "
    "'pgrep -fc \"[r]bin/git|[s]tash-guard/git\" >> /tmp/real/shims' "
    "'exec /usr/bin/git \"$@\"' > /tmp/real/git\n"
    "chmod +x /tmp/real/git\n"
    'R="$OCTO_FEATHER_QC_RUN_SHIMS"\n'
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
    rec = next(ln for ln in ran.err.splitlines() if ln.startswith('qc sandbox: record {"attempts"'))
    got = json.loads(rec.split("record ", 1)[1])["attempts"]
    return ran.out, ran.err, [a for a in got if a["kind"] == "run" and a["program"] == "git"]


def orders(s: Scratch) -> None:
    r = repo(s)
    for order, path in ORDERS.items():
        out, err, runs = judged(
            s,
            r,
            CALL.format(env=path, args="--version")
            + 'echo "real $(wc -l < /tmp/real/log) shims $(cat /tmp/real/shims)"\n',
        )
        said = (order, out, err)
        assert out.count("git version ") == 1, said
        assert "rc=0" in out, said
        assert "real 1 shims 1" in out, said  # one real git, the one live recorder its parent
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
        "loop": ('PATH="$R:$G" OCTO_FEATHER_GIT="$R/git"', "already ran in this git call"),
    }
    for name, (env, why) in cases.items():
        out, err, _ = judged(
            s,
            r,
            CALL.format(env=env, args="--version")
            + "echo real $(cat /tmp/real/log 2>/dev/null | wc -l)\n",
        )
        said = (name, out, err)
        assert "rc=127" in out, said
        assert why in err, said
        assert "real 0" in out, said


if __name__ == "__main__":
    main(orders, stash_orders, unreachable)
