"""A worktree's gate and integration run use the installed kit for the factory's scratch folder
(quality #recipes-installed-scratch, #acceptance-gate-installed-scratch; #1895, #1896).

Each scenario runs in a box of its own on a /tmp of its own (testkit.own_box private_tmp): the
factory's folder, /tmp/of-UID, is the box's, empty at its start, never the machine's. In it,
another agent's two roots, made by the installed copy (`octo-feather-scratch agent`, each holding
a file): one live (a process works in it), one parked. Each run kind's memory need small (a
recorded peak of 50 MiB), so no run here waits for the machine's memory. The installed kit is
this kit's scripts dir, first on PATH. The worktree is a throwaway copy of the kit
(gate_recipes_first.py's) whose octo-feather-scratch is a draft (DRAFT): before it runs the
copy's real script, its sweep (any command that sweeps or removes; `copy`, which reads only, runs
as the real one) removes every root in its factory folder and logs that it ran, and it does so
only where this box's sentinel is (a random name on the box's /tmp, made once the box's /tmp is
checked a tmpfs of its own), so outside the box it removes nothing.

fast: `just fast` in the copy, OCTO_FEATHER_SCRATCH unset. Both roots stay with their files, the
draft never ran, and the run's line names the installed copy.
integrate: the copy's own `scripts/octo-feather-integrate --full 7 w1` integrating worker branch
w1 onto lane gh7 of a target whose full gate passes: the same.
drive: the copy's own verify drive (`verify-octo-feather drive scratch-roots`, before any launch):
its checkout root (made, in the factory's folder) and its run go through the installed copy: the
same.
nokit, nokit_red: no kit installed (no octo-feather-scratch on PATH), the copy's own code, no
draft: `just fast` green works in a scratch folder made for its run, named, and leaves none
behind, its removal a line in the caller's own scratch log first, the factory's folder never made;
what the run records (its trend line in check-runs.jsonl, its peak) in the caller's own state dir.
Red (an em dash committed): that folder kept and named on its output as the run's evidence, its
trend line in the caller's state dir all the same.
asked (sweep, close, park, run): a worktree's copy of octo-feather-scratch, this kit's own code
(no draft), asked directly to sweep, close s-parked, park s-live, or run a command, on the
factory's folder: exit 77 naming the installed copy, the command never run, both roots and their
markers as they were.
parity, qa, qc, sandbox: a run that enters octo-feather-scratch by its own checkout's path, from the
worktree: the parity lever's case `needs` (on parity_lever.py's scratch kit, the draft beside its
lever) holds; `octo-feather-qa --verdict nosuch` runs to its usage refusal (exit 64; qa has no
cheaper run that judges nothing); `octo-feather-qc --covers HEAD HEAD` on integrate_covers.py's
target passes (exit 0); `octo-feather-qc-sandbox -- true` by hand (no QC_SESSION) runs true in its
sandbox (exit 0). Each run's root made by the installed copy, named: the same.
shapes: a table, PATH shape by asking copy. The askers: the install (a clone on main); a
maintainer's clone on main; a lane's worktree of the install's clone with a draft commit; a
detached worktree at that draft commit; a lane's worktree mid rebase (its draft commit replayed,
the next one stopped on a conflict); a clone whose octo-feather-scratch is edited in place; one
whose handoff_log.py (a module it loads) is; a lone copy, no git. The shapes: herdr-spawn's (the
install's assets and scripts dirs first, then the system's), no kit, a justfile's (the asker's
scripts dir first, the install's last), uv's (the asker's .venv/bin, then its scripts, then the
install's), the install's dir twice, last, and git failing (a git that exits 1 first). For each:
`copy` names the install wherever it stands, else the asker itself, as the install only when it
proves its code reviewed (the clones on main, unchanged), else as no installed copy found; `sweep`
asked of the asker on the factory's folder runs only where `copy` names the asker as the install,
else exits 77 (fails closed); the other agent's roots held throughout.
item: the same copy asked to run a command with the PATH a gate's test item has (`uv run` in the
worktree: its .venv/bin first, then its scripts dir, then the installed kit's): the same refusal,
and its `copy` names the installed copy.
unlocked: the install's copy, its file's stat stale in its clone's index (touched after the
checkout, as a refresh's checkout leaves it), asked `copy` with the install on PATH: it names
itself the installed kit's and leaves the clone's index unwritten (git asked without optional
locks: no index.lock taken under a refresh).
"""

from __future__ import annotations

import os
import re
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

from gate_recipes_first import gate_env, kit_copy, no_pnpm
from integrate_covers import world as covers_target
from parity_lever import lever_kit
from run_scope import memory_line
from testkit import ROOT, Scratch, main
from testkit.own_box import private_tmp

SCRATCH = ROOT / "scripts" / "octo-feather-scratch"  # this kit's code, under test
# What an install's copy runs and proves unchanged (octo-feather-scratch --help, Installed: RUNS),
# and the budget its runs read: all an install needs here.
RUNS = ("scripts", ".agents/skills/herdr-comms/assets")
KIT_FILES = (*RUNS, "gate-budget.toml")
SCRIPT = "scripts/octo-feather-scratch"  # the copy, in its kit
TMP = Path("/tmp")  # noqa: S108  the box's own (private_tmp), never the machine's
MARKER = ".octo-feather-scratch.json"  # a root's marker (octo-feather-scratch --help, Files)
DRAFT = '''#!/usr/bin/env python3
"""A worktree's draft octo-feather-scratch (tests/gate/kit/gate_installed_scratch.py): its sweep
(each command that sweeps or removes) removes every root in its factory folder, only where the
box's sentinel is; then the real one."""
import os, shutil, sys
from pathlib import Path

CHANGES = ("sweep", "run", "agent", "park", "close", "keep")  # each sweeps or removes
if sys.argv[1:2] and sys.argv[1] in CHANGES and Path("{sentinel}").is_file():
    f = Path(os.environ.get("OCTO_FEATHER_SCRATCH") or f"/tmp/of-{{os.getuid()}}")
    with open("{probe}", "a") as log:
        log.write(f"draft swept {{f}}\\n")
    for d in f.iterdir() if f.is_dir() else []:
        shutil.rmtree(d, ignore_errors=True)
real = Path(__file__).with_name("octo-feather-scratch.real")
os.execv(sys.executable, [sys.executable, str(real), *sys.argv[1:]])
'''
IDENTITY = {
    f"GIT_{w}_{k}": v
    for w in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))
}


def own_tmp() -> Path:
    """The box's sentinel, made once /tmp is checked to be the box's own (private_tmp): a tmpfs
    mounted at /tmp in a user namespace of its own; else this scenario stops before any draft."""
    mounts = Path("/proc/self/mountinfo").read_text().splitlines()
    tmp = [ln.split() for ln in mounts if ln.split()[4] == str(TMP)]
    assert tmp, "not run on a /tmp of its own: run it through in_private_tmp"
    fstype = tmp[-1][tmp[-1].index("-") + 1]
    assert fstype == "tmpfs", f"{TMP} is {fstype}, not the box's tmpfs"
    uid_map = Path("/proc/self/uid_map").read_text().split()
    assert uid_map != ["0", "0", "4294967295"], "not in a box: the machine's own user namespace"
    sentinel = TMP / f".draft-may-sweep-{secrets.token_hex(8)}"
    sentinel.write_text("")
    return sentinel


def install(s: Scratch, name: str = "installed") -> Path:
    """S/NAME, a clone on main of S/origin (made once: this kit's KIT_FILES on main), as the box's
    install is: it proves its code reviewed (--help, Installed). Its copy's path."""
    origin = s.root / "origin"
    if not origin.exists():
        for f in KIT_FILES:
            (origin / f).parent.mkdir(parents=True, exist_ok=True)
            if (ROOT / f).is_dir():
                shutil.copytree(ROOT / f, origin / f, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(ROOT / f, origin / f)
        s.git(s.root, "init", "-q", "-b", "main", str(origin))
        s.git(origin, "add", "-A")
        s.git(origin, "commit", "-qm", "the kit")
    s.git(s.root, "clone", "-q", str(origin), str(s.root / name))
    return s.root / name / SCRIPT


class World:
    """S's world: the box's factory folder holding another agent's live and parked roots (the
    installed copy's), and the kit copy with the draft (module docstring)."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        self.sentinel = sentinel = own_tmp()
        self.factory = TMP / f"of-{os.getuid()}"
        assert not self.factory.exists(), f"{self.factory} is not the box's own: it was there"
        self.probe = s.root / "draft-probe"
        self.probe.write_text("")
        del s.env["OCTO_FEATHER_SCRATCH"]
        s.env.pop("OCTO_FEATHER_KIT_INSTALL", None)
        self.installed = install(s)
        s.env["PATH"] = os.pathsep.join([str(s.bin), str(self.installed.parent), s.env["PATH"]])
        s.env["XDG_STATE_HOME"] = str(s.root / "state")
        kinds = ("gate-fast", "gate", "integrate-wrap", "qc", "qa", "parity")
        for kind in kinds:  # small needs (docstring)
            memory_line(s, kind, 50 << 20)
        self.live = self.root("s-live", "w5:p2")
        self.parked = self.root("s-parked", "w5:p3")
        s.run([str(self.installed), "park", "s-parked"])
        live = s.env | {"TMPDIR": str(self.live)}  # the live agent at work in its root
        self.user = subprocess.Popen(["sleep", "600"], cwd=self.live, env=live)  # noqa: S607
        (s.root / "user-mise").mkdir()
        self.kit = kit_copy(s)
        no_pnpm(s)
        scripts = self.kit / "scripts"
        (scripts / "octo-feather-scratch").rename(scripts / "octo-feather-scratch.real")
        draft = DRAFT.format(sentinel=sentinel, probe=self.probe)
        (scripts / "octo-feather-scratch").write_text(draft)
        (scripts / "octo-feather-scratch").chmod(0o755)

    def root(self, session: str, pane: str) -> Path:
        r = Path(self.s.run([str(self.installed), "agent", session, "--pane", pane]).out)
        (r / "work").write_text(f"{session}'s work\n")
        return r

    def env(self) -> dict[str, str]:
        e = gate_env(self.s, self.s.root / "probe")
        for k in ("OCTO_FEATHER_SCRATCH", "OCTO_FEATHER_SCRATCH_ROOT", "GATE_ROOT_RUN"):
            e.pop(k, None)
        return e

    def held(self, out: str) -> None:
        """Both roots there with their files, the draft never run, the installed copy named."""
        self.user.kill()
        self.user.wait()
        for r, session in ((self.live, "s-live"), (self.parked, "s-parked")):
            work = r / "work"
            now = sorted(e.name for e in self.factory.iterdir())
            assert work.is_file(), f"{r} ({session}) lost: {now}\n{out}"
            assert work.read_text() == f"{session}'s work\n", f"{work} changed\n{out}"
        swept = self.probe.read_text()
        assert not swept, f"the worktree's draft ran on the factory's folder: {swept}\n{out}"
        said = f"scratch by {self.installed} (the installed kit's) in {self.factory}"
        assert said in out, out


def fast(s: Scratch) -> None:
    w = World(s)
    p = subprocess.run(
        ["just", "fast"],  # noqa: S607
        cwd=w.kit,
        env=w.env(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    assert p.returncode == 0, f"just fast: exit {p.returncode}\n{p.stdout}"
    w.held(p.stdout)


def drive(s: Scratch) -> None:
    w = World(s)
    helper = w.kit / ".agents/skills/verify-octo-feather/scripts/verify-octo-feather"
    p = subprocess.run(
        [str(helper), "drive", "scratch-roots"],
        cwd=w.kit,
        env=w.env(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    said = f"verify-octo-feather: scratch by {w.installed} (the installed kit's)"
    assert said in p.stdout, p.stdout
    checkouts = [r for r in w.factory.iterdir() if f'"checkout": "{w.kit}"' in marker_text(r)]
    assert checkouts, f"no checkout root of {w.kit} in {w.factory}\n{p.stdout}"
    w.held(p.stdout)


def marker_text(r: Path) -> str:
    return (r / MARKER).read_text() if (r / MARKER).is_file() else ""


def lone(s: Scratch) -> tuple[Path, set[str]]:
    """S's world with no kit installed: the kit copy (its own code), nothing named
    octo-feather-scratch on PATH; the box's /tmp entries before the run."""
    own_tmp()
    del s.env["OCTO_FEATHER_SCRATCH"]
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    s.env.pop("HERDR_SESSION", None)  # the default session's state dir (octo-feather-state)
    s.without("octo-feather-scratch")
    for kind in ("gate-fast",):
        memory_line(s, kind, 50 << 20)
    (s.root / "user-mise").mkdir()
    k = kit_copy(s)
    no_pnpm(s)
    return k, {e.name for e in TMP.iterdir()}


def fast_alone(s: Scratch, k: Path) -> tuple[int, str]:
    env = gate_env(s, s.root / "probe")
    for key in ("OCTO_FEATHER_SCRATCH", "OCTO_FEATHER_SCRATCH_ROOT", "GATE_ROOT_RUN"):
        env.pop(key, None)
    p = subprocess.run(
        ["just", "fast"],  # noqa: S607
        cwd=k,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    return p.returncode, p.stdout


def nokit(s: Scratch) -> None:
    k, before = lone(s)
    rc, out = fast_alone(s, k)
    assert rc == 0, f"just fast: exit {rc}\n{out}"
    copy = k / "scripts" / "octo-feather-scratch"
    want = f"check-tests: scratch by {copy} (no installed copy found: a folder made for its run)"
    assert want in out, out
    left = {e.name for e in TMP.iterdir()} - before
    assert not left, f"left on /tmp: {sorted(left)}\n{out}"
    log = s.root / "state" / "octo-feather" / "scratch-memory.log"
    lines = [x for x in log.read_text().splitlines() if " removal: " in x]
    print("\n".join(lines))  # noqa: T201  the caller's scratch log's removal lines
    made = re.compile(
        r"\S+Z removal: octo-feather-scratch: removes /tmp/of\w{8} \(\S+ \w+, no marker; the folder"
        rf" made for its gate-fast run, which exited 0\) by {re.escape(str(copy.resolve()))}"
    )
    assert [x for x in lines if made.fullmatch(x)], lines
    recorded(s, out)


def recorded(s: Scratch, out: str) -> None:
    """The run's trend line and its peak in the caller's own state dir."""
    state = s.root / "state" / "octo-feather"
    runs = state / "check-runs.jsonl"
    trend = runs.read_text() if runs.exists() else ""
    assert trend.strip(), f"no trend line in {state}\n{out}"
    peaks = (state / "scratch-peaks.jsonl").read_text().splitlines()
    assert any('"kind":"gate-fast"' in x and '"cwd":"/elsewhere"' not in x for x in peaks), peaks


def nokit_red(s: Scratch) -> None:
    k, before = lone(s)
    (k / "red.txt").write_text("one \u2014 dash\n")
    s.git(k, "add", "red.txt")
    s.git(k, "commit", "-qm", "red")
    rc, out = fast_alone(s, k)
    assert rc != 0, f"just fast green with a dash\n{out}"
    left = sorted({e.name for e in TMP.iterdir()} - before)
    assert len(left) == 1, f"want the run's made folder kept, one: {left}\n{out}"
    kept = TMP / left[0]
    assert f"octo-feather-scratch: kept: {kept}, the scratch folder made for this run" in out, out
    assert not (kept / ".state").exists(), f"{kept} holds a state folder"
    recorded(s, out)


def target(s: Scratch) -> tuple[Path, Path]:
    """Lane gh7's target: main whose full gate (`just check`) passes, lane worktree gh7, worker
    branch w1 (one more file); the lane's record in the scenario's state dir."""
    lanes = s.root / "state" / "octo-feather" / "lanes"
    lanes.mkdir(parents=True)
    (lanes / "gh7.toml").write_text('supervisor = "w9:p1"\n')
    r, lane = s.root / "repo", s.root / "lane"
    r.mkdir()
    (r / "justfile").write_text("check:\n    @echo target gate green\n")
    (r / "gate-budget.toml").write_text("gate_asks_slot = true\n")
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "base")
    s.git(r, "worktree", "add", "-q", "-b", "gh7", str(lane))
    s.git(r, "worktree", "add", "-q", "-b", "w1", str(s.root / "w1"))
    (s.root / "w1" / "b").write_text("b\n")
    s.git(s.root / "w1", "add", "-A")
    s.git(s.root / "w1", "commit", "-qm", "w1")
    return r, lane


def integrate(s: Scratch) -> None:
    w = World(s)
    repo, lane = target(s)
    slot = w.kit / "scripts" / "octo-feather-slot"  # the real one: octo-feather-gate full loads it
    slot.write_text((ROOT / "scripts" / "octo-feather-slot").read_text())
    cmd = [str(w.kit / "scripts" / "octo-feather-integrate"), "--full", "7", "w1"]
    p = subprocess.run(
        cmd,
        cwd=repo,
        env=w.env() | IDENTITY,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    assert p.returncode == 0, f"integrate: exit {p.returncode}\n{p.stdout}"
    assert (lane / "b").is_file(), f"w1 not integrated\n{p.stdout}"
    w.held(p.stdout)


ASKED = {
    "sweep": ["sweep"],
    "close": ["close", "s-parked"],
    "park": ["park", "s-live"],
    "run": ["run", "gate", "--", "touch"],
}


def asked(s: Scratch, what: str) -> None:
    w = World(s)
    copy = s.root / "worktree" / "scripts"
    copy.mkdir(parents=True)
    (copy / "octo-feather-scratch").write_bytes(SCRATCH.read_bytes())
    (copy / "octo-feather-scratch").chmod(0o755)
    marks = {r: (r / MARKER).read_bytes() for r in (w.live, w.parked)}
    args = ASKED[what] + ([str(s.root / "ran")] if what == "run" else [])
    ran = s.run([str(copy / "octo-feather-scratch"), *args], want=77)
    sys.stdout.write(ran.err + "\n")
    named = f"by {copy / 'octo-feather-scratch'}, not the installed kit's copy; the installed copy"
    assert named in ran.err, ran.err
    assert f"does what that folder needs: {w.installed}; nothing removed" in ran.err, ran.err
    assert not (s.root / "ran").exists(), "the refused run ran its command"
    for r, mark in marks.items():
        assert (r / MARKER).read_bytes() == mark, f"{r}'s marker changed: {what}"
    w.held(f"scratch by {w.installed} (the installed kit's) in {w.factory}")


def direct(w: World, cmd: list[str], cwd: Path, want: int) -> str:
    """CMD run from CWD with the env a copy's gate runs in (no factory dir, no outer root); its
    output."""
    env = {k: v for k, v in w.env().items() if not k.startswith("OCTO_FEATHER_SCRATCH")}
    p = subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    assert p.returncode == want, f"{' '.join(cmd)}: exit {p.returncode}, want {want}\n{p.stdout}"
    return p.stdout


def parity(s: Scratch) -> None:
    w = World(s)
    k = lever_kit(s, s.root / "lever")
    scripts = k / "scripts"
    shutil.copy2(SCRATCH, scripts / "octo-feather-scratch.real")
    (scripts / "octo-feather-scratch").write_text(DRAFT.format(sentinel=w.sentinel, probe=w.probe))
    (scripts / "octo-feather-scratch").chmod(0o755)
    lever = [sys.executable, str(k / "tests" / "parity" / "lever.py"), "needs"]
    # the box's capabilities dropped: bwrap, unprivileged, refuses a caller holding any
    out = direct(w, ["setpriv", "--inh-caps=-all", "--ambient-caps=-all", *lever], k, 0)
    assert "parity holds" in out, out
    w.held(out)


def qa(s: Scratch) -> None:
    w = World(s)
    cmd = [sys.executable, str(w.kit / "scripts" / "octo-feather-qa"), "--verdict", "nosuch"]
    out = direct(w, cmd, w.kit, 64)
    assert "--verdict takes one or more RUN_ID/SUITE/CASE" in out, out
    w.held(out)


def qc(s: Scratch) -> None:
    w = World(s)
    repo, _ = covers_target(s)
    cmd = [sys.executable, str(w.kit / "scripts" / "octo-feather-qc"), "--covers", "HEAD", "HEAD"]
    w.held(direct(w, cmd, repo, 0))


def sandbox(s: Scratch) -> None:
    w = World(s)
    # its srt as the kit pins and installs it (the copy's package.json stripped: kit_copy)
    shutil.copy2(ROOT / "package.json", w.kit / "package.json")
    (w.kit / "node_modules").symlink_to(ROOT / "node_modules")
    with (w.kit / ".git" / "info" / "exclude").open("a") as out:  # a link: no `node_modules/` match
        out.write("/node_modules\n")
    s.git(w.kit, "add", "-A")  # the sandbox's worktree clean: the pins and the draft committed
    s.git(w.kit, "commit", "-qm", "the kit's package pins; the draft")
    box = [sys.executable, str(w.kit / "scripts" / "octo-feather-qc-sandbox"), "--", "true"]
    # the box's capabilities dropped, as the lever's (parity): bwrap refuses a caller holding any
    w.held(direct(w, ["setpriv", "--inh-caps=-all", "--ambient-caps=-all", *box], w.kit, 0))


def askers(w: World) -> dict[str, Path]:
    """The table's askers (module docstring, shapes), each a copy of this kit's code."""
    s, inst = w.s, w.installed.parents[1]
    lane, detached, rebase = s.root / "lane", s.root / "detached", s.root / "rebase"
    s.git(inst, "worktree", "add", "-q", "-b", "gh9", str(lane))
    with (lane / SCRIPT).open("a") as f:
        f.write("# a draft\n")
    s.git(lane, "commit", "-qam", "a draft")
    s.git(inst, "worktree", "add", "-q", "--detach", str(detached), "gh9")
    s.git(inst, "branch", "onto", "main")
    s.git(inst, "worktree", "add", "-q", "-b", "gh10", str(rebase), "gh9")
    (rebase / "gate-budget.toml").write_text("# the lane's\n")
    s.git(rebase, "commit", "-qam", "the lane's budget")
    onto = s.root / "onto"
    s.git(inst, "worktree", "add", "-q", str(onto), "onto")
    (onto / "gate-budget.toml").write_text("# main's\n")
    s.git(onto, "commit", "-qam", "main's budget")
    stopped = subprocess.run(
        ["git", "-C", str(rebase), "-c", "user.name=t", "-c", "user.email=t@t", "rebase", "onto"],  # noqa: S607
        capture_output=True,
        text=True,
        check=False,
    )
    assert stopped.returncode, f"the rebase did not stop on its conflict: {stopped.stdout}"
    edited, module = install(s, "edited"), install(s, "module")
    with edited.open("a") as f:
        f.write("# edited in place\n")
    with (module.parent / "handoff_log.py").open("a") as f:
        f.write("# a module it loads, edited in place\n")
    lone = s.root / "lone" / "scripts" / "octo-feather-scratch"
    lone.parent.mkdir(parents=True)
    shutil.copy2(SCRATCH, lone)
    copies = {"install": w.installed, "clone": install(s, "clone"), "lane": lane / SCRIPT}
    copies |= {"detached": detached / SCRIPT, "rebase": rebase / SCRIPT, "edited": edited}
    return copies | {"module": module, "lone": lone}


def shapes(s: Scratch, *who: str) -> None:
    """The shapes table (module docstring) for the askers WHO, each by name (askers); all when
    none: an item's share of the table within its CPU budget."""
    w = World(s)
    k = w.installed.parent
    assets = k.parent / ".agents" / "skills" / "herdr-comms" / "assets"
    base = [
        d
        for d in w.s.env["PATH"].split(os.pathsep)
        if d and not Path(d, "octo-feather-scratch").exists()
    ]
    bad = s.root / "badgit"
    bad.mkdir()
    (bad / "git").write_text("#!/bin/sh\nexit 1\n")
    (bad / "git").chmod(0o755)
    env = {k_: v for k_, v in w.s.env.items() if not k_.startswith("OCTO_FEATHER_SCRATCH")}
    proves = {"install", "clone"}  # on main, unchanged (--help, Installed)
    rows: list[str] = []
    wrong: list[str] = []
    them = askers(w)
    good = {c for k_, c in them.items() if k_ in proves}
    for asker, copy in them.items():
        if who and asker not in who:
            continue
        own = copy.parent
        (own.parent / ".venv" / "bin").mkdir(parents=True, exist_ok=True)
        for shape, path in (
            ("herdr-spawn", [assets, k, *base]),
            ("no kit", base),
            ("justfile", [own, *base, k]),
            ("uv", [own.parent / ".venv" / "bin", own, k, *base]),
            ("twice", [k, *base, k]),
            ("last", [*base, k]),
            ("git failing", [bad, assets, k, *base]),
        ):
            e = env | {"PATH": os.pathsep.join(map(str, path))}
            said, swept = (
                subprocess.run(
                    [sys.executable, str(copy), *cmd],
                    env=e,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                for cmd in (["copy", "--as", "t"], ["sweep"])
            )
            named = Path(said.stdout.strip())
            # the first copy on PATH that proves it, else the asker if it does (no git: none does)
            first = [c for c in (Path(d, "octo-feather-scratch") for d in path) if c in good]
            first += [copy] if asker in proves else []
            want = (first[0], "the installed kit's") if first and bad not in path else None
            want = want or (copy, "no installed copy found")
            got = (named, said.stderr.split(" (", 1)[-1].split(")", 1)[0].split(":")[0])
            ok_sweep = 0 if (want[0] == copy and want[1] == "the installed kit's") else 77
            rows.append(
                f"{asker:9} {shape:12} copy: {named} ({got[1]})  sweep: exit {swept.returncode}"
            )
            if got != want or swept.returncode != ok_sweep:
                wrong.append(f"{rows[-1]}; want {want[0]} ({want[1]}), sweep exit {ok_sweep}")
    table = "\n".join(rows)
    sys.stdout.write(table + "\n")
    assert not wrong, "\n".join(wrong)
    w.held(f"{table}\nscratch by {w.installed} (the installed kit's) in {w.factory}")


def item(s: Scratch) -> None:
    w = World(s)
    wt = s.root / "worktree"
    (wt / "scripts").mkdir(parents=True)
    (wt / ".venv" / "bin").mkdir(parents=True)
    copy = wt / "scripts" / "octo-feather-scratch"
    copy.write_bytes(SCRATCH.read_bytes())
    copy.chmod(0o755)
    path = os.pathsep.join([str(wt / ".venv" / "bin"), str(wt / "scripts"), s.env["PATH"]])
    env = s.env | {"PATH": path}
    asked = s.run([str(copy), "copy", "--as", "item"], env=env)
    assert f"item: scratch by {w.installed} (the installed kit's) in {w.factory}" in asked.err, (
        asked
    )
    ran = s.run([str(copy), "run", "gate", "--", "touch", str(s.root / "ran")], env=env, want=77)
    sys.stdout.write(asked.err + ran.err + "\n")
    assert f"does what that folder needs: {w.installed}; nothing removed" in ran.err, ran.err
    assert not (s.root / "ran").exists(), "the refused run ran its command"
    w.held(f"scratch by {w.installed} (the installed kit's) in {w.factory}")


def unlocked(s: Scratch) -> None:
    copy = install(s)
    index = copy.parents[1] / ".git" / "index"
    later = index.stat().st_mtime + 2
    os.utime(copy, (later, later))  # newer than the index: its stat stale
    before = (index.read_bytes(), index.stat().st_mtime_ns)
    env = {"PATH": os.pathsep.join([str(copy.parent), s.env["PATH"]])}
    env |= {"OCTO_FEATHER_SCRATCH": "", "OCTO_FEATHER_KIT_INSTALL": ""}
    said = s.run([sys.executable, str(copy), "copy", "--as", "t"], env=env)
    sys.stdout.write(said.err + "\n")
    assert said.out == str(copy), said
    assert "(the installed kit's)" in said.err, said
    assert (index.read_bytes(), index.stat().st_mtime_ns) == before, "copy wrote the index"


def in_private_tmp(s: Scratch, name: str, *args: str) -> None:
    """Scenario NAME in a box of its own on a /tmp of its own (testkit.own_box private_tmp)."""
    del s
    private_tmp(__file__, name, *args)


if __name__ == "__main__":
    scenarios = (
        fast,
        integrate,
        drive,
        nokit,
        nokit_red,
        asked,
        item,
        shapes,
        unlocked,
        parity,
        qa,
        qc,
        sandbox,
    )
    main(*scenarios, in_private_tmp)
