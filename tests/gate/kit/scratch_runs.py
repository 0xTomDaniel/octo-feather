"""The factory's other runs under scratch roots (#694, #1515, owner ruling 2026-12-06):
scripts/octo-feather-qa and scripts/octo-feather-qc run as commands, each in a factory dir of the
scenario's own (OCTO_FEATHER_SCRATCH), outside any other run's root, its caller's TMPDIR a dir
watched here.

qa: a run red on its input (no such suite: exit 64) and a run stopped by SIGTERM while it reads its
eval cases (check-evals reading a suite file that is a FIFO) each leave the factory dir empty and
nothing in the caller's TMPDIR. A run SIGKILLed there with its process group leaves its root:
`list` shows it, kind qa, stale; an hour old, `sweep` removes it, naming its size.
qc: `octo-feather-qc STATUS 5 acceptance-a --no-sandbox` on a scratch target whose demo writes a
file to its TMPDIR: the demo green and red (exit 3) each leave the factory dir empty and nothing in
the caller's TMPDIR, the demo's TMPDIR a root in the factory dir; the demo held (it sleeps) and qc
stopped by SIGTERM: the same; SIGKILLed with its group: its root is listed stale, kind qc, and,
an hour old, `sweep` removes it, naming its size.
"""

from __future__ import annotations

import contextlib
import os
import signal
import subprocess
import time
from pathlib import Path

from testkit import Scratch, kit, main, tool_homes
from testkit.qc import STATUS, target

SCRATCH = kit("octo-feather-scratch")
DEMO = """#!/bin/sh
echo "$TMPDIR" > "$PROBE"
echo demo > "$TMPDIR/demo-wrote"
[ -z "$HOLD" ] || sleep 120
exit "${RC:-0}"
"""
QC_TOML = (
    'format = 1\n[entry]\ncommand = "true"\n[services]\n[fixture]\n[values]\n'
    '[demo."demo#acceptance-a"]\ncommand = "./demo.sh"\ncovers = ["demo.sh"]\ntests = ["demo.sh"]\n'
)


def world(s: Scratch) -> tuple[Path, Path]:
    """The scenario's factory dir (testkit's Scratch) and the caller's TMPDIR, both empty; no
    agent identity (no slot asked)."""
    f, t = s.root / "factory", s.root / "caller-tmp"
    t.mkdir()
    s.env["TMPDIR"] = str(t)
    for k in ("OCTO_FEATHER_SCRATCH_ROOT", "OCTO_FEATHER_SCRATCH_KIND"):
        s.env.pop(k, None)
    for k in ("HERDR_PANE_ID", "OCTO_FEATHER_ROLE"):
        s.env.pop(k, None)
    return f, t


def entries(d: Path) -> list[str]:
    return sorted(p.name for p in d.iterdir()) if d.exists() else []


def clean(f: Path, t: Path, how: str, out: str) -> None:
    assert entries(f) == [], f"{how}: left in the factory dir {entries(f)}\n{out}"
    assert entries(t) == [], f"{how}: left in the caller's TMPDIR {entries(t)}\n{out}"


def started(
    s: Scratch, cmd: list[str], ready: Path, cwd: Path | None = None
) -> subprocess.Popen[str]:
    """CMD in a process group of its own, once READY exists."""
    with (s.root / "out").open("w") as out:
        p = subprocess.Popen(
            cmd, env=s.env, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, text=True,
            start_new_session=True,
        )  # fmt: skip
    for _ in range(600):
        if ready.exists():
            return p
        if p.poll() is not None:
            break
        time.sleep(0.05)
    with contextlib.suppress(ProcessLookupError):
        os.killpg(p.pid, signal.SIGKILL)
    why = f"{cmd} never got ready ({ready}): {(s.root / 'out').read_text()}"
    raise AssertionError(why)


def stopped(p: subprocess.Popen[str], sig: signal.Signals) -> None:
    """P's group sent SIG, P waited for, then what is left of its group killed."""
    os.killpg(p.pid, sig)
    p.wait(timeout=60)
    with contextlib.suppress(ProcessLookupError):
        os.killpg(p.pid, signal.SIGKILL)


def _in(cmdline: Path, pgid: int) -> bytes:
    """The command line at /proc/PID/cmdline CMDLINE when that process is in process group PGID,
    else b"" (another group's, or gone since it was listed)."""
    try:
        stat = (cmdline.parent / "stat").read_text().rsplit(")", 1)[1].split()
        return cmdline.read_bytes() if int(stat[2]) == pgid else b""
    except (OSError, ValueError, IndexError):
        return b""


def swept(s: Scratch, f: Path, kind: str, how: str) -> None:
    """The one root left in F listed stale, KIND; aged past the sweep's minimum age
    (octo-feather-scratch --help), as a run killed an hour ago, `sweep` removes it, naming its
    size."""
    time.sleep(0.2)
    for r in f.iterdir():
        hour_ago = time.time() - 3600
        os.utime(r / ".octo-feather-scratch.json", (hour_ago, hour_ago))
    listed = s.run([SCRATCH, "list"]).out
    rows = listed.split("\n\n")[0].splitlines()[1:]  # its roots' rows, before its totals
    assert len(rows) == 1, f"{how}: want one root listed: {listed}"
    assert rows[0].split()[0] == kind, f"{how}: want kind {kind}: {listed}"
    assert " stale " in rows[0], f"{how}: want it stale: {listed}"
    root = rows[0].split()[-1]
    ran = s.run([SCRATCH, "sweep"])
    assert f"removed {root} (" in ran.err, f"{how}: want its removal named: {ran.err}"
    assert f", {kind}; stale" in ran.err, f"{how}: want its size and kind: {ran.err}"
    assert entries(f) == [], f"{how}: sweep left {entries(f)}"


def qa(s: Scratch) -> None:
    f, t = world(s)
    qa_cmd = kit("octo-feather-qa")
    ran = s.run([qa_cmd, "--suite", "nope"], want=64)
    clean(f, t, "qa red", ran.err)
    evals = s.root / "evals"
    (evals / "s").mkdir(parents=True)
    os.mkfifo(evals / "s" / "suite.json")  # check-evals reads it: the run waits there
    for sig in (signal.SIGTERM, signal.SIGKILL):
        p = started(s, [qa_cmd, "--evals", str(evals)], ready=f, cwd=s.root)
        for _ in range(200):  # its root made, check-evals started (its command line in the group)
            group = [_in(c, p.pid) for c in Path("/proc").glob("[0-9]*/cmdline")]
            if entries(f) and any(b"check-evals" in c for c in group):
                break
            time.sleep(0.05)
        stopped(p, sig)
        out = (s.root / "out").read_text()
        if sig == signal.SIGTERM:
            assert p.returncode == 128 + sig, f"qa SIGTERM: exit {p.returncode}\n{out}"
            clean(f, t, "qa SIGTERM", out)
        else:
            assert entries(t) == [], f"qa SIGKILL: left in the caller's TMPDIR {entries(t)}"
            swept(s, f, "qa", "qa SIGKILL")


def qc(s: Scratch) -> None:
    f, t = world(s)
    s.env |= tool_homes()  # the contract's check runs mise there, offline
    repo = target(s, {"qc.toml": QC_TOML, "demo.sh": DEMO}, exe=("demo.sh",))
    probe = s.root / "probe"
    s.env["PROBE"] = str(probe)
    qc_cmd = [kit("octo-feather-qc"), STATUS, "5", "acceptance-a", "--no-sandbox"]
    for rc in ("0", "3"):
        probe.unlink(missing_ok=True)
        ran = s.run(qc_cmd, want=1, cwd=repo, env={"RC": rc})  # --no-sandbox exits 1
        assert f"{'PASS' if rc == '0' else 'FAIL'} acceptance-a: $ ./demo.sh" in ran.out, ran
        tmp = probe.read_text().strip()
        assert Path(tmp).parent == f, f"demo {rc}: its TMPDIR {tmp}, want a root in {f}"
        clean(f, t, f"qc demo exit {rc}", ran.err)
    for sig in (signal.SIGTERM, signal.SIGKILL):
        probe.unlink(missing_ok=True)
        s.env["HOLD"] = "1"
        p = started(s, qc_cmd, ready=probe, cwd=repo)
        del s.env["HOLD"]
        stopped(p, sig)
        out = (s.root / "out").read_text()
        if sig == signal.SIGTERM:
            assert p.returncode == 128 + sig, f"qc SIGTERM: exit {p.returncode}\n{out}"
            clean(f, t, "qc SIGTERM", out)
        else:
            assert entries(t) == [], f"qc SIGKILL: left in the caller's TMPDIR {entries(t)}"
            swept(s, f, "qc", "qc SIGKILL")


if __name__ == "__main__":
    main(qa, qc)
