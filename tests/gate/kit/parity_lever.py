"""tests/parity/lever.py, run as a command on a scratch kit of a few files (tickets #1361, #1368,
seam `rule: tests/parity/lever.py` agreed on it before any test), as scenarios (testkit.main).

The scratch kit is a git repo holding the lever (copied: it finds its kit beside itself), a
justfile whose `test` recipe runs the one test it is given (a pytest one under the gate's
tests/gate/heavy_slot.py, a gate-budget.toml of one fast-run turn, on GATE_WORKERS xdist workers,
as check-tests runs it), a tests/conftest.py standing in for the gate's item list
(OCTO_FEATHER_GATE_ITEMS, tests/gate/conftest.py: each collected item and its e2e marker), and five
cases. Its first commit
(old_at) holds an old test, its executable stand-in and a symlink to it; the next drops them.
`needs`: the restored old side sees the stand-in executable and the link a link, as git holds
them at old_at, and parity holds. `net`: the old and new tests connect to a listener on the
caller's loopback; both fail, and the listener counts no connection. `pyt`: a pytest old item and
new file, run with --background while the box's one fast-run turn is held and MemAvailable reads
under the floor (a file bound over /proc/meminfo by bwrap, the reading the box's kernel gives).
`e2e` and `e2e-proved`: an old item marked e2e (#1369); the first names no e2e_family (it starts
only while no run holds the heavy slot, #1399), the second one, each run with --background.
`open`: a pytest old item importing scripts/mod.py, its `ran` an open fact on it, one defect
patching it, under a .gitignore naming __pycache__/ as the kit's does (#1637).
`nostart`: the seen failure of #1402: an old test whose qc sandbox did not start (a stand-in of
the sandbox saying what it says when srt does not start the inner, exit 66), the old test failing
only for it.
`xargs`: the seen failure of #1875: an old test copying the kit with the recorded kit-copy line
(`git ls-files -z | xargs -0 tar -cf -`, under pipefail) on a kit whose file list is over xargs'
buffer (one commit of many empty files with long names); the lever's one listed repair makes it
the line the live tests got in #1828, printing it.
"""

from __future__ import annotations

import fcntl
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from testkit import ROOT, Scratch, main

JUSTFILE = r"""set positional-arguments

# The one test named (a gate item id tests/gate/test_gate.py::test_script[F] stands for F), run:
# a pytest one by pytest.
test *args:
    #!/usr/bin/env bash
    for a in "$@"; do [[ $a == -* ]] || id="$a"; done
    [[ $id =~ \[(.*)\]$ ]] && id="${BASH_REMATCH[1]}"
    [[ $id == *.py* ]] || exec "./$id"
    exec python3 -m pytest -p tests.gate.heavy_slot -p no:cacheprovider -n "${GATE_WORKERS:-8}" "$@"
"""
OLD = """#!/usr/bin/env bash
set -eu
d="$(dirname "$0")/fixtures/lever"
[[ -L $d/link && $(readlink "$d/link") == stub ]] || { echo "old: link is no link"; exit 1; }
[[ -x $d/stub ]] || { echo "old: stub is not executable"; exit 1; }
"$d/link"
"""
STUB = "#!/bin/sh\necho stub ran\n"
NEW = "#!/bin/sh\necho new ran\n"
TEST = "def test_ok() -> None:\n    pass\n"
BUDGET = "fast_workers = 3\nfast_runs = 1\n"
E2E = "import pytest\n\n\n@pytest.mark.e2e\ndef test_ok() -> None:\n    pass\n"
CONFTEST = """import json, os


def pytest_configure(config):
    config.addinivalue_line("markers", "e2e: an end-to-end test")


def pytest_collection_modifyitems(config, items):
    if listed := os.environ.get("OCTO_FEATHER_GATE_ITEMS"):
        e2e = {i.nodeid: {"e2e": i.get_closest_marker("e2e") is not None} for i in items}
        open(listed, "w").write(json.dumps(e2e))
"""
PROVED = 'e2e_family = "scratch"\n'
SLOW = "#!/bin/sh\nsleep 120\n"
MOD = "def ok() -> bool:\n    return True\n"
TEST_MOD = """import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import mod


def test_ok() -> None:
    assert mod.ok()
"""
MOD_DEFECT = """mod.ok says no
--- a/scripts/mod.py
+++ b/scripts/mod.py
@@ -1,2 +1,2 @@
 def ok() -> bool:
-    return True
+    return False
"""
OPENED = '[ran]\n"scripts/mod.py" = "open scripts/mod.py"\n'
NOSTART = """#!/usr/bin/env bash
sandbox() {  # the qc sandbox's stand-in, as it ends when srt does not start the inner (#1402)
    echo "qc sandbox: FAIL srt sandbox did not start the inner (srt exit 1)" >&2
    echo "qc sandbox: proof failed; judge not started (exit 66)" >&2
    return 66
}
sandbox -- true || { echo "old: the judge did not run (exit $?)"; exit 1; }
"""
COPY = """#!/usr/bin/env bash
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd)"
t="$(mktemp -d)"
trap 'rm -rf "$t"' EXIT
(cd "$kit" && git ls-files -z | xargs -0 tar -cf - 2>/dev/null) | tar -xf - -C "$t"
[[ -f $t/zz/last ]] || { echo "copy: zz/last missing"; exit 1; }
echo "copy: whole"
"""
PROBE = """#!/usr/bin/env bash
: 3<>"/dev/tcp/127.0.0.1/$PROBE_PORT" || exit 1
echo "probe: reached 127.0.0.1:$PROBE_PORT"
"""


def _write(p: Path, body: str, mode: int = 0o644) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body)
    p.chmod(mode)


def _kit(s: Scratch, at: Path | None = None) -> Path:
    """AT/kit (S/kit by default), the scratch kit: old_at holds tests/old.sh,
    tests/fixtures/lever/stub (mode 755) and tests/fixtures/lever/link (a symlink to stub); HEAD
    drops them and adds the cases."""
    k = (at or s.root) / "kit"
    s.git(s.root, "init", "-q", str(k))
    lever = k / "tests" / "parity" / "lever.py"
    lever.parent.mkdir(parents=True)
    shutil.copy2(ROOT / "tests" / "parity" / "lever.py", lever)
    _write(k / "justfile", JUSTFILE)
    _write(k / "tests" / "old.sh", OLD, 0o755)
    _write(k / "tests" / "fixtures" / "lever" / "stub", STUB, 0o755)
    (k / "tests" / "fixtures" / "lever" / "link").symlink_to("stub")
    _write(k / "tests" / "probe.sh", PROBE, 0o755)
    _write(k / "tests" / "slow.sh", SLOW, 0o755)
    _write(k / "tests" / "nostart.sh", NOSTART, 0o755)
    _write(k / "tests" / "copy.sh", COPY, 0o755)
    _write(k / "tests" / "test_old.py", TEST)
    _write(k / "tests" / "test_new.py", TEST)
    _write(k / "tests" / "test_e2e.py", E2E)
    _write(k / "tests" / "conftest.py", CONFTEST)
    _write(k / "scripts" / "mod.py", MOD)
    _write(k / "tests" / "test_mod.py", TEST_MOD)
    _write(k / ".gitignore", "__pycache__/\n")
    _write(k / "gate-budget.toml", BUDGET)
    _write(k / "tests" / "gate" / "heavy_slot.py", (ROOT / "tests/gate/heavy_slot.py").read_text())
    for f in ("octo-feather-slot", "slot_queue.py"):  # the slot an e2e run asks (heavy_slot.py)
        (k / "scripts").mkdir(exist_ok=True)
        shutil.copy2(ROOT / "scripts" / f, k / "scripts" / f)
    s.git(k, "add", "-A")
    s.git(k, "commit", "-qm", "old")
    old_at = s.git(k, "rev-parse", "HEAD")
    s.git(k, "rm", "-rq", "tests/old.sh", "tests/fixtures")
    _write(k / "tests" / "new.sh", NEW, 0o755)
    for name, old, needs, new, extra in (
        ("needs", "tests/old.sh", '["tests/fixtures/lever"]', "tests/new.sh", ""),
        ("net", "tests/probe.sh", "[]", "tests/probe.sh", ""),
        ("pyt", "tests/test_old.py::test_ok", "[]", "tests/test_new.py", ""),
        ("e2e", "tests/test_e2e.py::test_ok", "[]", "tests/test_new.py", ""),
        ("e2e-proved", "tests/test_e2e.py::test_ok", "[]", "tests/test_new.py", PROVED),
        ("slow", "tests/slow.sh", "[]", "tests/slow.sh", ""),
        ("open", "tests/test_mod.py::test_ok", "[]", "tests/test_mod.py", OPENED),
        ("nostart", "tests/nostart.sh", "[]", "tests/new.sh", ""),
        ("xargs", "tests/copy.sh", "[]", "tests/new.sh", ""),
    ):
        toml = f'old = "{old}"\nold_at = "{old_at}"\nneeds = {needs}\nnew = "{new}"\n{extra}'
        _write(k / "tests" / "parity" / name / "case.toml", toml)
    _write(k / "tests" / "parity" / "open" / "no.patch", MOD_DEFECT)
    s.git(k, "add", "-A")
    s.git(k, "commit", "-qm", "cases")
    return k


def lever_kit(s: Scratch, at: Path) -> Path:
    """The scratch kit (_kit) made at AT/kit: for a scenario of another file, its S/kit taken."""
    return _kit(s, at)


def _roots(s: Scratch, f: Path) -> list[tuple[str, str]]:
    """Each root in factory dir F as (kind, state), as `octo-feather-scratch list` shows it (its
    --help: a root's name carries no kind)."""
    listed = s.run(
        [str(ROOT / "scripts" / "octo-feather-scratch"), "list"],
        env={"OCTO_FEATHER_SCRATCH": str(f)},
    )
    # its header first; on each row PATH last, STATE before it; a blank line, then its totals
    rows = [ln.split() for ln in listed.out.split("\n\n")[0].splitlines()[1:]]
    return sorted((r[0], r[-2]) for r in rows)


def _log(out: str, name: str) -> str:
    """The run log NAME in the log dir the lever printed last, kept in a parity root of the
    scenario's factory dir (--help, Scratch)."""
    m = re.search(r"logs: (\S+)$", out, re.MULTILINE)
    assert m, out
    kept = re.search(r"/factory/[^/]+/parity-", m[1])
    assert kept, f"want a kept parity root: {m[1]}"
    return (Path(m[1]) / name).read_text()


def needs_as_git_holds(s: Scratch) -> None:
    """The old side runs with the stand-in executable and the link a link, as at old_at: parity
    holds, and the old run's log shows the stand-in ran through the link. Its logs are kept in a
    parity root of their own, named; of four runs the newest three's stay, the first's removed,
    named (lever.py --help, Scratch)."""
    k = _kit(s)
    ran = s.run(["python3", str(k / "tests" / "parity" / "lever.py"), "needs"], cwd=k)
    assert "defect: none  old: pass (exit 0)  new: pass (exit 0)" in ran.out, ran
    assert "parity holds" in ran.out, ran
    assert "stub ran" in _log(ran.out, "none.old.log"), ran
    # its root gone, its logs kept (--help, Scratch); three runs more: the newest three kept stay,
    # the first one's removed, named
    f = s.root / "factory"
    assert _roots(s, f) == [("parity", "kept")], list(f.iterdir())
    first = Path(re.findall(r"logs: (\S+)$", ran.out, re.MULTILINE)[-1]).parent
    lever = ["python3", str(k / "tests" / "parity" / "lever.py"), "needs"]
    said = [s.run(lever, cwd=k).err for _ in range(3)]
    assert f"removed {first} (" in said[-1], said
    assert not first.exists(), f"{first} kept past the bound"
    assert len(list(f.iterdir())) == 3, list(f.iterdir())


def network_unreached(s: Scratch) -> None:
    """The old and new tests connect to a listener on the caller's loopback: both fail, and the
    listener holds no connection from either."""
    k = _kit(s)
    with socket.create_server(("127.0.0.1", 0)) as srv:
        port = str(srv.getsockname()[1])
        lever = ["python3", str(k / "tests" / "parity" / "lever.py"), "net"]
        ran = s.run(lever, cwd=k, env={"PROBE_PORT": port}, want=1)
        srv.settimeout(0)
        reached = 0
        while True:
            try:
                srv.accept()[0].close()
            except OSError:  # none pending
                break
            reached += 1
    assert "defect: none  old: FAIL (exit 1)  new: FAIL (exit 1)" in ran.out, ran
    assert reached == 0, f"{reached} connection(s) reached the caller's loopback: {ran}"
    for side in ("old", "new"):
        log = _log(ran.out, f"none.{side}.log")
        assert "Connection refused" in log, log  # it tried, and found no listener
        assert "probe: reached" not in log, log


def sandbox_not_started(s: Scratch) -> None:
    """The seen failure (#1402): the old test fails only because the qc sandbox did not start
    (srt did not start the inner). The lever says the old side did not run and exits 3, not run,
    apart from a parity failure (exit 1): it proved nothing either way."""
    k = _kit(s)
    ran = s.run(["python3", str(k / "tests" / "parity" / "lever.py"), "nostart"], cwd=k, want=3)
    sys.stdout.write(f"$ tests/parity/lever.py nostart  # exit {ran.rc}\n{ran.out}\n{ran.err}\n")
    want = "defect: none  old: NOT RUN (the qc sandbox did not start; exit 1)  new: pass (exit 0)"
    assert want in ran.out, ran
    assert "parity FAILS" not in ran.out, ran
    assert re.search(r"^parity not run: .*; logs: \S+$", ran.out, re.MULTILINE), ran
    assert "srt sandbox did not start the inner" in _log(ran.out, "none.old.log"), ran


def xargs_copy_repaired(s: Scratch) -> None:
    """The seen failure (#1875): the kit's file list over xargs' 131,072-byte buffer, so the old
    test's recorded copy line runs tar twice and dies under pipefail on a clean tree. The lever
    repairs that one line of the restored old test by its listed repair, printing it, and parity
    holds."""
    k = _kit(s)
    bulk = k / "bulk"
    bulk.mkdir()
    for i in range(1500):  # about 230 KB of names: one commit, empty files
        (bulk / f"{i:04d}-{'x' * 140}").touch()
    _write(k / "zz" / "last", "")
    s.git(k, "add", "-A")
    s.git(k, "commit", "-qm", "bulk")
    ran = s.run(["python3", str(k / "tests" / "parity" / "lever.py"), "xargs"], cwd=k)
    sys.stdout.write(f"$ tests/parity/lever.py xargs  # exit {ran.rc}\n{ran.out}\n{ran.err}\n")
    want = (
        "lever: repair: tests/copy.sh: xargs-kit-copy: `git ls-files -z | xargs -0 tar -cf -` "
        "-> `git ls-files -z | tar --null -T - -cf -`"
    )
    assert re.search(f"^{re.escape(want)} \\(.*#1875.*\\)$", ran.out, re.MULTILINE), ran
    assert "defect: none  old: pass (exit 0)  new: pass (exit 0)" in ran.out, ran
    assert "parity holds" in ran.out, ran
    assert "copy: whole" in _log(ran.out, "none.old.log"), ran


def _meminfo(f: Path, gib: int) -> None:
    f.write_text(f"MemTotal: {16 * 2**20} kB\nMemAvailable: {gib * 2**20} kB\n")


def _lever_proc(root: int) -> int:
    """The lever's pid among ROOT's descendants: python3 running lever.py (bwrap's child)."""
    todo = [root]
    while todo:
        pid = todo.pop()
        argv = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
        if argv[0].endswith(b"python3") and argv[1].endswith(b"lever.py"):
            return pid
        for t in Path(f"/proc/{pid}/task").iterdir():
            todo += [int(c) for c in (t / "children").read_text().split()]
    msg = f"no lever.py under pid {root}"
    raise AssertionError(msg)


def background_run(s: Scratch) -> None:
    """--background with the box's one fast-run turn held and MemAvailable 1 GiB: the lever waits,
    printing the wait, at nice 19, idle IO and the idle scheduling class (SCHED_IDLE); once
    MemAvailable reads 8 GiB it runs, each run a fast-tier one of one process taking no turn and
    waiting for none, and parity holds."""
    k = _kit(s)
    slots = s.home / ".local" / "state" / "octo-feather" / "slots"
    slots.mkdir(parents=True)
    mem = s.root / "meminfo"
    _meminfo(mem, 1)
    lever = ["python3", str(k / "tests" / "parity" / "lever.py"), "--background", "pyt"]
    bind = ["bwrap", "--dev-bind", "/", "/", "--bind", str(mem), "/proc/meminfo", "--"]
    with (slots / "fast-0.lock").open("a") as turn:
        fcntl.flock(turn, fcntl.LOCK_EX | fcntl.LOCK_NB)  # the box's one turn, held
        p = subprocess.Popen([*bind, *lever], cwd=k, env=s.env, stdout=subprocess.PIPE, text=True)
        assert p.stdout is not None
        out = ""
        while "lever: memory: waiting from" not in out:
            line = p.stdout.readline()
            assert line, f"the lever ended before waiting: {out}"
            out += line
        lever_pid = _lever_proc(p.pid)
        nice = int(Path(f"/proc/{lever_pid}/stat").read_text().rsplit(")", 1)[1].split()[16])
        ionice = ["ionice", "-p", str(lever_pid)]
        io = subprocess.run(ionice, capture_output=True, text=True, check=True)
        policy = os.sched_getscheduler(lever_pid)
        time.sleep(1)
        _meminfo(mem, 8)
        rest, _ = p.communicate(timeout=120)
        out += rest
    assert p.returncode == 0, out
    assert (nice, io.stdout.strip()) == (19, "idle"), (nice, io.stdout)
    assert policy == os.SCHED_IDLE, f"the lever's scheduling policy {policy}, not SCHED_IDLE"
    assert "MemAvailable 1.0 GiB, under the floor 3 GiB" in out, out
    assert "lever: memory: wait ended " in out, out
    assert "MemAvailable 8.0 GiB, the floor 3 GiB" in out, out
    assert "defect: none  old: pass (exit 0)  new: pass (exit 0)" in out, out
    for side in ("old", "new"):
        log = _log(out, f"none.{side}.log")
        assert "heavy slot: not needed: fast tier, 1 worker (cap 3)" in log, log
        assert "fast tier: waiting my turn" not in log, log
    assert sorted(f.name for f in slots.iterdir()) == ["fast-0.lock"], "a record left or a turn"


def e2e_family(s: Scratch) -> None:
    """--background on a case whose old test is e2e. With no e2e_family: while a take holds the
    heavy slot's files lock (as octo-feather-slot's take holds it while it flocks the slot) the
    lever looks at no slot lock, so the take's own flock (LOCK_NB) of the slot is never refused;
    that take's run then holding the slot, the lever waits, printing the wait from and the run it
    sees holding it, and runs no side; once that run ends the lever says the wait ended and runs
    the case, and parity holds. With one it runs, its old run an e2e one asking the heavy slot as
    any, and parity holds."""
    k = _kit(s)
    slots = s.home / ".local" / "state" / "octo-feather" / "slots"
    slots.mkdir(parents=True)
    mem = s.root / "meminfo"
    _meminfo(mem, 8)
    bind = ["bwrap", "--dev-bind", "/", "/", "--bind", str(mem), "/proc/meminfo", "--"]
    lever = [*bind, "python3", str(k / "tests" / "parity" / "lever.py"), "--background"]
    env = s.env | {"PYTHONUNBUFFERED": "1"}
    p = subprocess.Popen([*lever, "e2e"], cwd=k, env=env, stdout=subprocess.PIPE, text=True)
    assert p.stdout is not None
    out = ""
    said = "lever: e2e family not proved beside a full gate: e2e: old tests/test_e2e.py::"
    run = {"pid": os.getpid(), "lane": "gh5", "since": "2026-12-01T10:00:00Z", "items": 400}
    with (slots / "heavy.files.lock").open("a") as files:
        fcntl.flock(files, fcntl.LOCK_EX)  # a take under way: its files lock held
        while said not in out:
            line = p.stdout.readline()
            assert line, f"the lever ended before its heavy-slot check: {out}"
            out += line
        time.sleep(2)  # the lever at its check now, its look at the slot due
        gate = (slots / "heavy-0.lock").open("a")
        fcntl.flock(gate, fcntl.LOCK_EX | fcntl.LOCK_NB)  # the take's flock: never refused
        (slots / "heavy-0.run.json").write_text(json.dumps(run))
    try:
        while "lever: heavy slot: " not in out:
            line = p.stdout.readline()
            assert line, f"the lever ended before its heavy-slot check: {out}"
            out += line
        held = "held by pid {pid} of lane gh5 since 2026-12-01T10:00:00Z, 400 items".format(**run)
        assert re.search(f"\nlever: heavy slot: waiting from [^\n]*: {held}\n$", out), out
        time.sleep(1)
        assert p.poll() is None, out
    finally:
        (slots / "heavy-0.run.json").unlink()
        gate.close()  # the gate run ended
    rest, _ = p.communicate(timeout=120)
    out += rest
    assert p.returncode == 0, out
    assert f"no run holds it (last {held})" in out, out
    ended = out.index("lever: heavy slot: wait ended ")  # no side ran before it
    assert ended < out.index("defect: none  old: pass (exit 0)  new: pass (exit 0)"), out
    assert "parity holds" in out, out
    yes = s.run([*lever, "e2e-proved"], cwd=k)
    assert "lever: heavy slot:" not in yes.out, yes  # a proved family: no heavy-slot check
    assert "defect: none  old: pass (exit 0)  new: pass (exit 0)" in yes.out, yes
    assert "parity holds" in yes.out, yes
    assert "heavy slot: free:" in _log(yes.out, "none.old.log"), yes  # an e2e run, as ever


def opened_past_collection(s: Scratch) -> None:
    """--background on `open`: the lever's e2e collection imports scripts/mod.py first, and the
    clean old run still opens it, as the bytecode that import leaves (gitignored) is gone before
    any run: the open fact holds, the old and new tests fail on the defect, and parity holds. The
    lever started with a PYTHONPYCACHEPREFIX, as inside the qc sandbox's judge (a full gate run
    there): bytecode written there would outlive the copy's reset, so no lever run gets it."""
    k = _kit(s)
    mem = s.root / "meminfo"
    _meminfo(mem, 8)
    bind = ["bwrap", "--dev-bind", "/", "/", "--bind", str(mem), "/proc/meminfo", "--"]
    lever = [*bind, "python3", str(k / "tests" / "parity" / "lever.py"), "--background", "open"]
    prefix = s.root / "pyc"
    prefix.mkdir()
    ran = s.run(lever, cwd=k, env={"PYTHONPYCACHEPREFIX": str(prefix)})
    assert "old ran (clean tree): scripts/mod.py (open scripts/mod.py)" in ran.out, ran
    assert "defect: none  old: pass (exit 0)  new: pass (exit 0)" in ran.out, ran
    assert "defect: no  old: FAIL (exit 1)  new: FAIL (exit 1)" in ran.out, ran
    assert "parity holds" in ran.out, ran


def stopped(s: Scratch, name: str) -> None:
    """--background on a case whose old test sleeps, its group sent signal NAME (TERM or INT) once
    the old run started: the lever removes its run record (the slots dir), its kit copy (the git
    common dir's octo-feather/parity-kit-*) and its mise state dir (parity-mise-state-* in
    its root), then exits non-zero, saying so, its logs kept and named (--help, Scratch)."""
    k = _kit(s)
    slots = s.home / ".local" / "state" / "octo-feather" / "slots"
    lever = ["python3", str(k / "tests" / "parity" / "lever.py"), "--background", "slow"]
    env = s.env | {"PYTHONUNBUFFERED": "1"}
    p = subprocess.Popen(
        lever, cwd=k, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        start_new_session=True,
    )  # fmt: skip
    assert p.stdout is not None
    out = ""
    while "restored from " not in out:
        line = p.stdout.readline()
        assert line, f"the lever ended before its run: {out}"
        out += line
    tmp = s.root / "factory"
    kits = k / ".git" / "octo-feather"
    end = time.monotonic() + 60  # the old run under way: its sleep started
    while not any(
        b"sleep" in c.read_bytes() for c in Path("/proc").glob("[0-9]*/cmdline") if _ours(c, p.pid)
    ):
        assert time.monotonic() < end, "the old run never started"
        time.sleep(0.1)
    held = (
        list(slots.glob("lever-*.run.json")),
        list(kits.glob("parity-kit-*")),
        list(tmp.glob("*/parity-mise-state-*")),
    )
    assert all(held), f"not all three there before the signal: {held}"
    os.killpg(p.pid, getattr(signal, f"SIG{name}"))
    rest, err = p.communicate(timeout=60)
    out += rest
    assert p.returncode not in (0, None), (p.returncode, out, err)
    assert f"lever: stopped by SIG{name}" in err, err
    assert list(slots.glob("lever-*.run.json")) == [], "its run record left"
    assert list(kits.glob("parity-kit-*")) == [], "its kit copy left"
    assert list(tmp.glob("*/parity-mise-state-*")) == [], "its mise state dir left"
    assert _roots(s, tmp) == [("parity", "kept")], list(tmp.iterdir())
    named = re.search(r"logs: (\S+)$", err, re.MULTILINE)
    assert named, f"its logs not named: {err}"
    assert Path(named[1]).is_dir(), f"its logs not kept: {err}"


def _ours(cmdline: Path, sid: int) -> bool:
    """Whether the process of /proc/PID/cmdline CMDLINE is in session SID."""
    try:
        return int((cmdline.parent / "stat").read_text().rsplit(")", 1)[1].split()[3]) == sid
    except (OSError, ValueError, IndexError):
        return False


if __name__ == "__main__":
    main(
        needs_as_git_holds,
        network_unreached,
        sandbox_not_started,
        xargs_copy_repaired,
        background_run,
        e2e_family,
        opened_past_collection,
        stopped,
    )
