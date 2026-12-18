"""The qc sandbox's "other repos hidden" self-check (octo-feather-qc-sandbox --help, quality spec
#acceptance-qc-sandbox-maintained) on a git repo it masked at setup that changes mid-run, by hand
(`octo-feather-qc-sandbox -- true`): one removed before the check (another lane's worktree
teardown) counts hidden, the ok line naming it gone since setup; the replay of run
20261118T203026Z-bd8a26, a repo's two linked worktrees `git worktree remove`d mid-run, the same;
one removed and recreated at the same path (there, unmasked) fails the check, exit 66; one
removed while the sandbox starts, after srt planned its mounts and before bubblewrap made them
(lane gh1566's gate, #1587: a peer lane's teardown), still starts it, the repo counted gone.

Mid-run is fixed by event order, no timing: a `stat` first on the caller's PATH, which the
self-check runs inside the sandbox, holds (testkit's held_at_stat) once it sees the repo masked
(its .git hidden: the masks are up); the test changes the repo outside, then lets it run on. At
start, the same hold on a `bwrap` first on PATH (srt's bwrapPath) before it runs the real one:
past every stat of setup and of srt's plan, before any mount."""

from __future__ import annotations

import os
import shutil
from typing import TYPE_CHECKING

from qc_sandbox import SRT, repo
from testkit import Ran, Scratch, held_at_stat, kit, main, tool_homes

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


def midrun(
    s: Scratch, seen: Path, change: Callable[[], None], want: int, prog: str = "stat"
) -> Ran:
    """`octo-feather-qc-sandbox -- true` in a repo of S, CHANGE run once a `stat` inside the
    sandbox sees SEEN masked (PROG bwrap: once bwrap is started for the sandbox, before it runs);
    its exit asserted WANT."""
    when = '[ "$1" != --version ]' if prog == "bwrap" else f'[ ! -e "{seen}/.git" ]'
    ran = held_at_stat(
        s,
        [kit("octo-feather-qc-sandbox"), "--", "true"],
        change,
        cwd=repo(s),
        env=tool_homes(),
        prog=prog,
        when=when,
    )
    assert ran.rc == want, ran
    assert SRT in ran.err, ran.err
    assert "Traceback" not in ran.err, ran.err
    return ran


def hidden_line(err: str) -> str:
    return next(ln for ln in err.splitlines() if "other repos hidden" in ln)


def peer(s: Scratch, rel: str) -> Path:
    d = s.home / rel
    d.mkdir(parents=True)
    s.git(d, "init", "-q", "-b", "main")
    (d / "f").write_text("x\n")
    s.git(d, "add", "-A")
    s.git(d, "commit", "-qm", "init")
    return d


def repo_gone(s: Scratch) -> None:
    gone, stays = peer(s, "src/gone"), peer(s, "src/stays")
    ran = midrun(s, gone, lambda: shutil.rmtree(gone), 0)
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    line = hidden_line(ran.err)
    assert line.startswith("qc sandbox: ok   other repos hidden: 2 git repos"), line
    assert "1 gone since setup: src/gone" in line, line
    assert "src/stays" in line, line
    assert stays.exists()


def worktrees_gone(s: Scratch) -> None:
    """Replay of run 20261118T203026Z-bd8a26: a repo under ~/src and two sibling linked worktrees,
    both removed with `git worktree remove` mid-run."""
    main_repo = peer(s, "src/proj")
    wts = [s.home / "src" / f"proj-qc{i}" for i in (1, 2)]
    for w in wts:
        s.git(main_repo, "worktree", "add", "-q", str(w))

    def remove() -> None:
        for w in wts:
            s.git(main_repo, "worktree", "remove", str(w))

    ran = midrun(s, wts[0], remove, 0)
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    line = hidden_line(ran.err)
    assert line.startswith("qc sandbox: ok   other repos hidden: 3 git repos"), line
    assert "2 gone since setup: src/proj-qc1, src/proj-qc2" in line, line


def repo_gone_at_start(s: Scratch) -> None:
    """A peer repo removed (outside, as a teardown) after srt planned its mounts, before bwrap made
    them."""
    gone, stays = peer(s, "src/gone"), peer(s, "src/stays")
    ran = midrun(s, gone, lambda: shutil.rmtree(gone), 0, prog="bwrap")
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    line = hidden_line(ran.err)
    assert line.startswith("qc sandbox: ok   other repos hidden: 2 git repos"), line
    assert "1 gone since setup: src/gone" in line, line
    assert stays.exists()


def repo_recreated(s: Scratch) -> None:
    back = peer(s, "src/back")

    def recreate() -> None:
        shutil.rmtree(back)
        back.mkdir()
        (back / "secret").write_text("x\n")

    line = hidden_line(midrun(s, back, recreate, 66).err)
    assert line.startswith("qc sandbox: FAIL other repos hidden"), line
    assert f"{os.path.realpath(back)} shows [secret]" in line, line
    assert "gone since setup" not in line, line


if __name__ == "__main__":
    main(repo_gone, worktrees_gone, repo_gone_at_start, repo_recreated)
