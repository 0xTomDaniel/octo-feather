"""A run that wraps another holds no memory for it (#1710; the rule: scripts/octo-feather-scratch
--help, Memory admission, a run on its own): `octo-feather-integrate` of a scratch target, end to
end, each integrate started in a plain scope of the box's real systemd user manager (inside no
run, as scratch_admission.py starts its runs), from a kit copy whose gate-budget.toml seeds small
needs and a 2 s memory wait (scratch_admission.py small), with the scenario's own factory dir,
state dir and peaks file: the integrate's own run's recorded memory peak (kind integrate-wrap) 40
MiB (need 50.0 MB), a full gate's 300 MiB (need 375.0 MB). The target's full gate (`just check`,
its gate-budget.toml declaring gate_asks_slot, so octo-feather-gate full asks no slot around it)
is a stand-in that writes its cgroup and waits for the scenario's word: the moment a gate asks the
heavy slot, after its admission; a post-merge hook holds the merge likewise. Nothing here is
refused for memory: what the box's other runs hold is the box's, never this test's to supply.

demo: `octo-feather-scratch memory` read while the integrate merges names the integrate's run
reserving its own need (50.0 MB) and no gate run; read while its gate waits, the gate in a run
scope of its own (kind gate, not the integrate's scope) reserving the gate's need (375.0 MB), and
the integrate still reserving only its own need, never the gate's; the integrate then exits 0.
refused: the gate's recorded disk peak no box holds (a memory peak no box holds would be every live
gate run's need in this reckoning, the box's own too): the gate's own run refuses before it starts,
its stand-in never run; the integrate says `refused: the gate's run not started, nothing ran`,
never `red:`, resets the lane and exits 75.
nested: an integrate inside another run's scope (as a kit test runs one, inside the gate's run):
its gate, though a run on its own, is a run inside a run as any other, named with no memory
admission of its own, in that outer run's scope; the integrate exits 0.
"""

from __future__ import annotations

import json
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path

from agent_scope import show, stop
from lane_stale import Factory
from run_scope import memory_line
from scratch_admission import HUGE, scoped, small
from scratch_need import world as need_world
from testkit import Scratch, main

MIB = 1 << 20
GATE = """#!/bin/sh
cut -d: -f3 /proc/self/cgroup > "$INTEGRATE_MEMORY_DIR/gate-cg.tmp"
mv "$INTEGRATE_MEMORY_DIR/gate-cg.tmp" "$INTEGRATE_MEMORY_DIR/gate-cg"
n=0
while [ ! -e "$INTEGRATE_MEMORY_DIR/go-gate" ] && [ $n -lt 1200 ]; do sleep 0.05; n=$((n+1)); done
"""
HOOK = """#!/bin/sh
cut -d: -f3 /proc/self/cgroup > "$INTEGRATE_MEMORY_DIR/merge-cg.tmp"
mv "$INTEGRATE_MEMORY_DIR/merge-cg.tmp" "$INTEGRATE_MEMORY_DIR/merge-cg"
n=0
while [ ! -e "$INTEGRATE_MEMORY_DIR/go-merge" ] && [ $n -lt 1200 ]; do sleep 0.05; n=$((n+1)); done
"""
IDENTITY = {
    f"GIT_{w}_{k}": v
    for w in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))
}


def world(s: Scratch, *, disk: int = MIB) -> tuple[Factory, Path, Path]:
    """S's world: a kit copy with small seeded needs, the box's real user manager, recorded peaks
    of an integrate (40 MiB) and a full gate (300 MiB, its disk peak DISK), and a target: main
    with the stand-in gate, lane worktree gh7 and worker branch w1 (one more file). Returns the
    factory, the repo and the lane worktree."""
    f = Factory(s)
    small(f, 2, 15)
    need_world(s)
    for name in ("busctl", "systemctl"):  # the box's real manager: real run scopes
        (s.bin / name).unlink(missing_ok=True)
    memory_line(s, "integrate-wrap", 40 * MIB)
    memory_line(s, "gate", 300 * MIB)
    if disk != MIB:  # the gate's line again, its disk peak DISK
        peaks = s.root / "state" / "octo-feather" / "scratch-peaks.jsonl"
        last = json.loads(peaks.read_text().splitlines()[-1])
        with peaks.open("a") as out:
            out.write(json.dumps(last | {"peak": disk}) + "\n")
    d = s.root / "marks"
    d.mkdir()
    s.env |= {"INTEGRATE_MEMORY_DIR": str(d), **IDENTITY}
    r, lane = s.root / "repo", s.root / "lane"
    r.mkdir()
    (r / "justfile").write_text("check:\n    sh gate.sh\n")
    (r / "gate.sh").write_text(GATE)
    (r / "gate-budget.toml").write_text("gate_asks_slot = true\n")
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "base")
    hook = r / ".git" / "hooks" / "post-merge"
    hook.write_text(HOOK)
    hook.chmod(0o755)
    s.git(r, "worktree", "add", "-q", "-b", "gh7", str(lane))
    s.git(r, "worktree", "add", "-q", "-b", "w1", str(s.root / "w1"))
    (s.root / "w1" / "b").write_text("b\n")
    s.git(s.root / "w1", "add", "-A")
    s.git(s.root / "w1", "commit", "-qm", "w1")
    return f, r, lane


def waited(where: Path, p: subprocess.Popen[str]) -> str:
    """The cgroup a stand-in wrote to WHERE, once written; fails naming P's output if P ends
    first."""
    for _ in range(1200):
        if where.is_file():
            return where.read_text().strip()
        if p.poll() is not None:
            out, err = p.communicate()
            msg = f"the integrate ended (exit {p.returncode}) before {where.name}:\n{out}\n{err}"
            raise AssertionError(msg)
        time.sleep(0.05)
    msg = f"{where} never written"
    raise AssertionError(msg)


def unit_of(cg: str) -> str:
    return cg.rsplit("/", 1)[-1]


def demo(s: Scratch) -> None:
    f, repo, lane = world(s)
    cmd = str(f.kit / "scripts" / "octo-feather-scratch")
    integrate = str(f.kit / "scripts" / "octo-feather-integrate")
    d, unit = s.root / "marks", f"octo-feather-test-{secrets.token_hex(4)}.scope"
    p = subprocess.Popen(
        scoped(unit, integrate, "--full", "7", "w1"),
        cwd=repo,
        env=s.env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    merge_cg = gate_cg = ""
    try:
        merge_cg = waited(d / "merge-cg", p)
        integrate_unit = unit_of(merge_cg)
        assert re.fullmatch(
            r"octo-feather-run-integrate-wrap-[0-9a-f]{8}\.scope", integrate_unit
        ), merge_cg
        own = (
            r"^ +[0-9.]+ [KM]?B  run integrate-wrap: need 50\.0 MB, memory\.current [0-9.]+ [KM]?B;"
            rf" run: reserves for its life; {re.escape(integrate_unit)}$"
        )
        merging = s.run([cmd, "memory"]).out
        show(f"$ octo-feather-scratch memory (while the integrate merges)\n{merging}")
        assert re.search(own, merging, re.MULTILINE), f"want the integrate's own need:\n{merging}"
        assert "run gate:" not in merging, merging
        (d / "go-merge").touch()

        gate_cg = waited(d / "gate-cg", p)
        gate_unit = unit_of(gate_cg)
        assert re.fullmatch(r"octo-feather-run-gate-[0-9a-f]{8}\.scope", gate_unit), (
            f"the gate not in a run scope of its own: {gate_cg}"
        )
        gating = s.run([cmd, "memory"]).out
        show(f"$ octo-feather-scratch memory (while its gate waits for the heavy slot)\n{gating}")
        assert re.search(
            r"^ +[0-9.]+ [KM]?B  run gate: need 375\.0 MB, memory\.current [0-9.]+ [KM]?B; run:"
            rf" reserves for its life; {re.escape(gate_unit)}$",
            gating,
            re.MULTILINE,
        ), f"want the gate reserving its own need:\n{gating}"
        assert re.search(own, gating, re.MULTILINE), f"want the integrate's own need:\n{gating}"
        (d / "go-gate").touch()
        out, err = p.communicate(timeout=120)
        assert p.returncode == 0, f"exit {p.returncode}\n{out}\n{err}"
        done = r"^integrated=1 branch=gh7 head=[0-9a-f]{12} tier=full$"
        assert re.search(done, out, re.MULTILINE), out
        assert s.git(lane, "log", "-1", "--format=%s").startswith("Merge branch 'w1'"), out
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
        stop(f"/{unit}", merge_cg, gate_cg)
        f.close()


def refused(s: Scratch) -> None:
    f, repo, lane = world(s, disk=HUGE)
    integrate = str(f.kit / "scripts" / "octo-feather-integrate")
    d, unit = s.root / "marks", f"octo-feather-test-{secrets.token_hex(4)}.scope"
    (d / "go-merge").touch()
    start = s.git(lane, "rev-parse", "HEAD")
    try:
        ran = s.run(scoped(unit, integrate, "--full", "7", "w1"), cwd=repo, want=75)
    finally:
        stop(f"/{unit}")
        f.close()
    said = f"{ran.out}\n{ran.err}"
    show(f"$ octo-feather-integrate --full 7 w1 (a gate disk need no box holds): exit 75\n{said}")
    assert not (d / "gate-cg").exists(), f"refused, yet the gate ran:\n{said}"
    assert re.search(
        r"^refused: the gate's run not started, nothing ran: just check, the full tier \(.*\),"
        r" integrating w1: octo-feather-scratch: run gate: refused, the free space is below a gate"
        r" run's need; nothing run$",
        ran.err,
        re.MULTILINE,
    ), said
    assert "red:" not in said, said
    assert s.git(lane, "rev-parse", "HEAD") == start, f"{lane} not reset"


def nested(s: Scratch) -> None:
    f, repo, _ = world(s)
    cmd = str(f.kit / "scripts" / "octo-feather-scratch")
    integrate = str(f.kit / "scripts" / "octo-feather-integrate")
    d, unit = s.root / "marks", f"octo-feather-test-{secrets.token_hex(4)}.scope"
    (d / "go-merge").touch()
    (d / "go-gate").touch()
    try:
        ran = s.run(
            scoped(unit, cmd, "run", "outer", "--", integrate, "--full", "7", "w1"), cwd=repo
        )
    finally:
        stop(f"/{unit}")
        f.close()
    show(f"$ octo-feather-scratch run outer -- octo-feather-integrate --full 7 w1\n{ran.err}")
    gate_unit = unit_of((d / "gate-cg").read_text().strip())
    assert re.fullmatch(r"octo-feather-run-outer-[0-9a-f]{8}\.scope", gate_unit), gate_unit
    assert re.search(
        r"^octo-feather-scratch: run gate: inside the run of root \S+: no memory admission of its"
        r" own \(the outer run's\)$",
        ran.err,
        re.MULTILINE,
    ), ran.err
    assert "waits for memory" not in ran.err, ran.err


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(demo, refused, nested)
