"""The scenarios of tests/gate/kit/test_prototype_disposable.py (its items), this file their command
(testkit.main): a spike's and a throwaway prototype's session (prototyping #kinds,
#kinds-disposable) through `octo-feather-prototype start spike|throwaway SLUG` and `end SLUG`, in a
scratch copy of the fixture target tests/fixtures/prototype-target (its AGENTS.md says why it is
kit-only): main, and spec/q checked out in the shaper's worktree, where start runs. Where the
checkout lives and why: the command's --help; these read it only from start's output.

spike_outside: start spike q prints its checkout, outside every worktree of the target and
absent from `git worktree list`; the prototyper commits code there, which no ref of the target
reaches; end q removes the checkout, and `git branch -a` and `git worktree list` in the target
show main and the shaping branch spec/q only, with none of the spike's code in any of them or in
the target's objects. throwaway_ends: a throwaway session refuses freeze (no candidate) and a
second start of its slug, each exit 2 changing nothing; restart serves it from its checkout (the
fixture's prototype command), and end stops that and removes its checkout; a second end refuses.
"""

from __future__ import annotations

import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from testkit import FIXTURES, Scratch, kit, main

PROTOTYPE = kit("octo-feather-prototype")


class Target:
    """The fixture target at ROOT/target on main, spec/q checked out in ROOT/shape."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        self.main = s.root / "target"
        self.shape = s.root / "shape"
        shutil.copytree(FIXTURES / "prototype-target", self.main)
        s.git(self.main, "-c", "init.defaultBranch=main", "init", "-q")
        s.git(self.main, "add", "-A")
        s.git(self.main, "commit", "-qm", "main")
        s.git(self.main, "worktree", "add", "-q", "-b", "spec/q", str(self.shape))

    def start(self, kind: str) -> Path:
        out = self.s.run([PROTOTYPE, "start", kind, "q"], cwd=self.shape).out.splitlines()
        named = [ln.removeprefix("checkout: ") for ln in out if ln.startswith("checkout: ")]
        assert len(named) == 1, f"start {kind} named no one checkout: {out}"
        return Path(named[0])

    def worktrees(self) -> list[Path]:
        lines = self.s.git(self.main, "worktree", "list", "--porcelain").splitlines()
        return [Path(ln.removeprefix("worktree ")) for ln in lines if ln.startswith("worktree ")]

    def branches(self) -> list[str]:
        listed = self.s.git(self.main, "branch", "-a", "--format=%(refname:short)").splitlines()
        return sorted(listed)

    def lacks(self, commit: str) -> None:
        """The target's objects do not hold COMMIT at all, so no ref of it reaches COMMIT."""
        peel = f"{commit}^{{commit}}"
        self.s.run(["git", "-C", str(self.main), "rev-parse", "--verify", "-q", peel], want=1)


def answers(address: str) -> bool:
    try:
        with urllib.request.urlopen(address + "/", timeout=5):  # noqa: S310 (a loopback address)
            return True
    except urllib.error.HTTPError:
        return True
    except OSError:
        return False


def outside(checkout: Path, worktrees: list[Path]) -> None:
    for tree in worktrees:
        assert tree != checkout, f"{checkout} is a worktree of the target"
        assert tree not in checkout.parents, f"{checkout} lies inside the target's worktree {tree}"


def spike_outside(s: Scratch) -> None:
    """prototyping#acceptance-disposable-outside (this file's docstring)."""
    t = Target(s)
    checkout = t.start("spike")
    assert checkout.is_dir(), f"start printed {checkout}, no directory there"
    worktrees = t.worktrees()
    assert worktrees == [t.main, t.shape], f"start changed the target's worktrees: {worktrees}"
    outside(checkout, worktrees)

    (checkout / "spike.py").write_text("ANSWER = 42\n")
    s.git(checkout, "add", "spike.py")
    s.git(checkout, "commit", "-qm", "spike: can it work")
    spike = s.git(checkout, "rev-parse", "HEAD")
    t.lacks(spike)  # while the session runs

    s.run([PROTOTYPE, "end", "q"], cwd=t.shape)
    assert not checkout.exists(), f"end left the spike's checkout {checkout}"
    assert t.branches() == ["main", "spec/q"], f"git branch -a: {t.branches()}"
    assert t.worktrees() == [t.main, t.shape], f"git worktree list: {t.worktrees()}"
    t.lacks(spike)
    touched = s.git(t.main, "log", "--all", "--format=", "--name-only").splitlines()
    assert "spike.py" not in touched, "a ref of the target reaches the spike's code"


def throwaway_ends(s: Scratch) -> None:
    """A throwaway session has no candidate and one end (this file's docstring)."""
    t = Target(s)
    checkout = t.start("throwaway")
    outside(checkout, t.worktrees())
    spec_q = s.git(t.shape, "rev-parse", "HEAD")

    r = s.run([PROTOTYPE, "freeze", "q"], cwd=t.shape, want=2)
    assert "no candidate" in r.err, r.err
    assert s.git(t.shape, "rev-parse", "HEAD") == spec_q, "freeze moved spec/q"
    r = s.run([PROTOTYPE, "start", "throwaway", "q"], cwd=t.shape, want=2)
    assert checkout.is_dir(), "a refused start removed the live checkout"

    served = s.run([PROTOTYPE, "restart", "q"], cwd=t.shape).out  # the owner sees the throwaway
    address = served.removeprefix("prototype: ").split(" ", 1)[0]
    assert served == f"prototype: {address} from {checkout}", served
    assert answers(address), f"restart printed {address}, nothing answers there"
    try:
        s.run([PROTOTYPE, "end", "q"], cwd=t.main)
    finally:
        stop = [PROTOTYPE, "stop", "q"]  # a no-op once end ran; stops the throwaway when it did not
        subprocess.run(stop, cwd=t.main, env=s.env, capture_output=True, check=False)
    assert not checkout.exists(), f"end left the throwaway's checkout {checkout}"
    assert not answers(address), f"end left the throwaway served at {address}"
    s.run([PROTOTYPE, "end", "q"], cwd=t.main, want=2)
    assert t.branches() == ["main", "spec/q"], f"git branch -a: {t.branches()}"


if __name__ == "__main__":
    main(spike_outside, throwaway_ends)
