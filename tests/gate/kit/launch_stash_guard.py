"""roles#acceptance-stash-guard (#1308; the rule: roles#launch-stash-guard; what the guard refuses:
scripts/stash_guard.py), at its seam `pi-role`: a headless `pi-role agents/implementer.md -p`
starts a stand-in pi that runs $STUB_RUN in its shell, as a role's bash call would (no model
call); a pane's PATH is `pi-role --json`'s "path". Real git, in scratch repos; the entry set
aside before any guard is made with real git off the guard's PATH."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from testkit import ROOT, Ran, Scratch, kit, main
from testkit.pi_probe import probe_line

WIP = "git commit -am wip"
# The stand-in pi (Pi, which the kit does not own): launched as a role, it runs $STUB_RUN in its
# shell and exits with that shell's exit; any other call does nothing.
PI = (
    "#!/bin/sh\n"
    + probe_line(sys.executable)  # a launch's reach probe answered (testkit/pi_probe.py)
    + 'case " $* " in *" --octo-feather-role "*) ;; *) exit 0 ;; esac\n'
    'exec sh -c "$STUB_RUN"\n'
)


def world(s: Scratch) -> None:
    """The stand-in pi first on PATH, the commit identity set, and no stash guard on the caller's
    PATH (a gate run from an agent's shell has one), so a plain `git` here is real git."""
    pib = s.root / "pibin"
    pib.mkdir()
    (pib / "pi").write_text(PI)
    (pib / "pi").chmod(0o755)
    path = [d for d in s.env["PATH"].split(os.pathsep) if Path(d).name != "stash-guard"]
    s.env["PATH"] = os.pathsep.join([str(pib), *path])
    s.identity()


def repo(s: Scratch, name: str) -> Path:
    """A scratch repo NAME with one committed file f."""
    r = s.root / name
    s.run(["git", "init", "-q", "-b", "main", str(r)])
    (r / "f").write_text("base\n")
    s.git(r, "add", "f")
    s.git(r, "commit", "-qm", "base")
    return r


def agent(s: Scratch, cwd: Path, run: str, *, want: int) -> Ran:
    """A headless implementer launched through pi-role at CWD whose shell runs RUN."""
    return s.run(
        [kit("pi-role"), str(ROOT / "agents" / "implementer.md"), "-p", "brief"],
        want=want,
        cwd=cwd,
        env={"STUB_RUN": run},
    )


def two_worktrees(s: Scratch) -> tuple[Path, Path]:
    """A repo (first worktree) and a linked second one, the first's stash holding one entry, set
    aside with real git."""
    world(s)
    first = repo(s, "first")
    second = s.root / "second"
    s.git(first, "worktree", "add", "-q", "-b", "lane2", str(second))
    (first / "f").write_text("first's work\n")
    s.git(first, "stash", "push", "-q", "-m", "first wip")
    return first, second


def pane(s: Scratch, cwd: Path, caller: str) -> str:
    """The PATH a pane launch at CWD gives its agent: `pi-role --json`'s "path" (herdr-spawn hands
    it to the tab), for a caller whose PATH is CALLER."""
    out = s.run(
        [kit("pi-role"), "--json", str(ROOT / "agents" / "implementer.md")],
        cwd=cwd,
        env={"PATH": caller},
    ).out
    return json.loads(out)["path"]


def refused(s: Scratch) -> None:
    """The criterion's scenario for the calls below, from the second worktree, headless then a
    pane's PATH (which calls: scripts/stash_guard.py; placement: pi-role --help, Stash guard)."""
    first, second = two_worktrees(s)
    entry = s.git(first, "stash", "list")
    assert "first wip" in entry, entry
    ran = agent(s, second, "git stash drop", want=1)
    assert WIP in ran.err, ran.err
    assert "git reset --soft HEAD~1" in ran.err, ran.err
    assert s.git(first, "stash", "list") == entry
    (second / "f").write_text("second's work\n")
    for push in (
        "git stash",
        "git stash push -q -u -m x",
        "git -C ../first stash pop",
        "git stash clear",
        "git stash -m --help",
        "git stash -m -h",
        "git stash push -qm --help",
        "git stash push --mes --help",
        "git stash save --end-of-options --help",
        "git stash -mspam --help",
        "git stash push -q --help",
        "git stash import HEAD",
        "git stash export --to-ref refs/stash",
        "git stash export --print",
    ):
        ran = agent(s, second, push, want=1)
        assert WIP in ran.err, (push, ran.err)
    assert (second / "f").read_text() == "second's work\n"
    assert s.git(first, "stash", "list") == entry
    assert agent(s, second, "git stash list", want=0).out == entry
    path = pane(s, second, s.env["PATH"])
    ran = s.run(
        ["sh", "-c", "command -v pi; git stash drop"], want=1, cwd=second, env={"PATH": path}
    )
    assert ran.out == str(s.root / "pibin" / "pi"), ran.out
    assert WIP in ran.err, ran.err
    assert s.git(first, "stash", "list") == entry
    own = s.root / "owngit"
    own.mkdir()
    (own / "git").write_text('#!/bin/sh\necho "caller git $*"\n')
    (own / "git").chmod(0o755)
    path = pane(s, second, f"{own}{os.pathsep}{s.env['PATH']}")
    ran = s.run(["sh", "-c", "git status"], cwd=second, env={"PATH": path})
    assert ran.out == "caller git status", ran.out


def unchanged(s: Scratch) -> None:
    """The calls below against real git's own run, in a two-worktree repo then a one-worktree repo
    (which calls run unchanged: scripts/stash_guard.py)."""
    first, second = two_worktrees(s)
    for cmd in (
        "git rev-parse --verify nosuch",
        "git log -1 --format=%s",
        "echo hi | git hash-object --stdin",
        "git -C ../first stash show --stat",
        "git --version stash",
        "git -h stash",
        "git stash -h",
        "git stash --help",
        "git stash push --help",
        "git stash drop -h",
    ):
        real = subprocess.run(
            ["/bin/sh", "-c", cmd],
            cwd=second,
            env=s.env,
            capture_output=True,
            text=True,
            check=False,
        )  # real git's own result, whatever its version, is the oracle
        got = agent(s, second, cmd, want=real.returncode)
        said = [x for x in got.err.splitlines() if not x.startswith("pi-role: ")]  # not its lines
        err = "\n".join(said)
        assert (got.out, err) == (real.stdout.rstrip("\n"), real.stderr.rstrip("\n")), (
            cmd,
            got,
        )
    assert s.git(first, "stash", "list") != ""
    r = repo(s, "solo")
    (r / "f").write_text("work\n")
    ran = agent(s, r, "git stash -q && git stash list && git stash pop -q", want=0)
    assert ran.out.startswith("stash@{0}: WIP on main"), ran.out
    assert (r / "f").read_text() == "work\n"
    assert s.git(r, "stash", "list") == ""


def private(call: str, *, make: str = "ln -s", pre: str = "") -> str:
    """The agent's shell narrowing PATH to a dir of its own holding its git (MAKE: ln -s or cp),
    the tests' pattern (#1322), then, after PRE, running CALL there."""
    narrow = f'{pre}PATH="$d"; export PATH; {call}'
    return f'd="$(mktemp -d)"; {make} "$(command -v git)" "$d/git"; {narrow}'


def private_path(s: Scratch) -> None:
    """roles#acceptance-stash-guard-private-path: from the second worktree, an agent whose PATH
    is a dir of its own holding a link to, then a copy of, its git (the guard) and nothing else:
    git status shows the status, git stash drop is refused naming a work-in-progress commit, and
    the entry stays (what a link or a copy does: pi-role --help, Stash guard)."""
    first, second = two_worktrees(s)
    entry = s.git(first, "stash", "list")
    (second / "new").write_text("x\n")
    for make in ("ln -s", "cp"):
        ran = agent(s, second, private("git status --short", make=make), want=0)
        assert ran.out == "?? new", (make, ran.out, ran.err)
        ran = agent(s, second, private("git stash drop", make=make), want=1)
        assert WIP in ran.err, (make, ran.err)
        assert "git reset --soft HEAD~1" in ran.err, (make, ran.err)
        assert s.git(first, "stash", "list") == entry
    # With python3 there too, the linked guard runs its checker: the list reads, the drop refused.
    pre = 'ln -s "$(command -v python3)" "$d/python3"; '
    ran = agent(
        s,
        second,
        private("git stash list; git stash drop", pre=pre),
        want=1,
    )
    assert ran.out == entry, ran.out
    assert WIP in ran.err, ran.err
    assert s.git(first, "stash", "list") == entry


def untrusted(s: Scratch) -> None:
    """The trust rule for OCTO_FEATHER_GIT, as pi-role --help (Stash guard) states it, for each
    value below: exit 127, naming the value and why."""
    _, second = two_worktrees(s)
    guard = ROOT / "scripts" / "stash-guard" / "git"
    (s.root / "link").symlink_to(guard)
    shutil.copy2(guard, s.root / "copy")
    (s.root / "plain").write_text("not a program\n")
    for value, why in (
        (str(guard), "is this stash guard"),
        (str(s.root / "link"), "is this stash guard"),
        (str(s.root / "copy"), "is this stash guard"),
        ("bin/git", "is no absolute path"),
        (str(s.root / "plain"), "is no executable file"),
    ):
        call = f"OCTO_FEATHER_GIT='{value}'; export OCTO_FEATHER_GIT; git status"
        ran = agent(s, second, private(call), want=127)
        assert "no git on PATH after this guard" in ran.err, (value, ran.err)
        assert f"OCTO_FEATHER_GIT={value} {why}" in ran.err, (value, ran.err)


# A git that answers every call by the real git but cannot list worktrees ($1: fails, or lists
# none), so a stash write's worktree count fails.
BLIND = '#!/bin/sh\ncase " $* " in *" worktree "*) {how} ;; esac\nexec {git} "$@"\n'


def blind_count(s: Scratch) -> None:
    """A stash write whose worktree count fails or lists none is refused, never run (fail closed;
    which calls: scripts/stash_guard.py): from the second worktree, with python3 on the private
    PATH so the linked guard runs its checker, the git it runs a stand-in that fails `worktree`
    (exit 1) or lists none (exit 0, no output), reached as OCTO_FEATHER_GIT and as the next git
    on PATH after the guard: git stash drop is refused naming a work-in-progress commit, and the
    entry stays."""
    first, second = two_worktrees(s)
    entry = s.git(first, "stash", "list")
    real = s.run(["sh", "-c", "command -v git"]).out
    pre = 'ln -s "$(command -v python3)" "$d/python3"; '
    for name, how in (("fails", "exit 1"), ("none", "exit 0")):
        stand_in = s.root / name
        stand_in.mkdir()
        (stand_in / "git").write_text(BLIND.format(how=how, git=real))
        (stand_in / "git").chmod(0o755)
        for call in (
            f"OCTO_FEATHER_GIT={stand_in}/git; export OCTO_FEATHER_GIT; git stash drop",
            f'PATH="$d:{stand_in}"; export PATH; git stash drop',
        ):
            ran = agent(s, second, private(call, pre=pre), want=1)
            assert WIP in ran.err, (name, call, ran.err)
            assert "cannot tell whether another worktree" in ran.err, (name, call, ran.err)
            assert s.git(first, "stash", "list") == entry, (name, call)


if __name__ == "__main__":
    main(refused, unchanged, private_path, untrusted, blind_count)
