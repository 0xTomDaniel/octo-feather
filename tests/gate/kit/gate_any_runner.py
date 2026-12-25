"""The heavy slot and the gate-time line around any target's full gate (quality spec
#recipes-full-any-runner), through commands: a scratch target the kit ships no plugin for
(tests/fixtures/sh-runner: plain sh, no kit code), its full gate run by `octo-feather-integrate
--full` (`octo-feather-gate full` around `just check`) as an implementer of the lane, on a box with
one heavy slot (the kit's gate-budget.toml) whose state dir is scratch.

slot: lanes gh7 and gh8, neither holding a grant. gh7's integration starts first; its gate runs
its tests (one waits for a go file) while `octo-feather-slot status` names gh7 the holder, its run
a whole full gate. gh8's integration then runs none of its tests: it is refused (exit 75) saying
gh8 is queued for the heavy slot and its place (1); its lane is reset. Told go, gh7's gate ends
green, integrated. gh8's integration runs with a tee that starts 2 s late (a loaded box): the
refusal is still exit 75 with the slot's line, never red (#1554: integrate read its log before
tee wrote it).

slot_failed: lane gh8, the box's heavy grants file not one (its own JSON, truncated): the slot
command fails (exit 64) before any test runs; gh8's integration names that failure, the slot's
exit and its line (exit 70), never a refusal nor red, and resets the lane.

gate_time: lane gh7 integrates worker w7 through its full gate, which writes one check-runs.jsonl
line: its head the lane head, its lane gh7, exit 0. The lane's PR is a real one, PR 943 of
0xTomDaniel/octo-feather, GitHub's answers replayed from tape (testkit gh.py, tape.json: the real
recordings lane_report.py replays), so that line's head is bent to a real commit of that PR, as
lane_report.py bends its heads; `octo-feather-lane report` then shows that gate's wall time, exit
and head for lane gh7, its two tests the steps."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from typing import TYPE_CHECKING

import lane_report
from slot import settles
from testkit import FIXTURES, Scratch, kit, main
from testkit.qc import target

if TYPE_CHECKING:
    from pathlib import Path

IDENT = {
    f"GIT_{w}_{k}": v
    for w in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))
}
PANE = (
    "OCTO_FEATHER_ROLE",
    "HERDR_PANE_ID",
    "OCTO_FEATHER_PARENT",
    "HERDR_WORKSPACE_ID",
    "HERDR_SESSION",
    "OCTO_FEATHER_SPEND_SPACE",
    "OCTO_FEATHER_QC_CLAIMS",
)
WAIT_S = 120
# A real PR and one of its commits, as GitHub answered (testkit/recordings/lane-report.json,
# lane_report.py's docstring): the lane's PR, and the head its gate-time line is bent to.
PR, PR_HEAD = 943, "6f48fa199bd18b911216980958cd23504419913a"


def agent(n: int) -> dict[str, str]:
    """An implementer of lane ghN, in Herdr space wN."""
    return {
        "OCTO_FEATHER_ROLE": "implementer",
        "HERDR_PANE_ID": f"w{n}:p3",
        "OCTO_FEATHER_PARENT": f"w{n}:p1",
        "HERDR_WORKSPACE_ID": f"w{n}",
        **IDENT,
    }


def world(
    s: Scratch,
    *lanes: int,
    extra: dict[str, str] | None = None,
    repo: str = "o/r",
    pr: int | None = None,
) -> Path:
    """S's box (scratch state, a lane record per LANES, ghN supervised from wN:p1) and target:
    the fixture (with EXTRA files) on main, each lane ghN's worktree laneN and worker branch wN
    adding one file; the records' repository REPO, their PR PR (else N). Returns the repo."""
    d = s.root / "state" / "octo-feather" / "lanes"
    d.mkdir(parents=True)
    for n in lanes:
        (d / f"gh{n}.toml").write_text(
            f'supervisor = "w{n}:p1"\nrepository = "{repo}"\nissue = "gh{n}"\ngoal = "g"\n'
            f'pr = {pr or n}\nstarted_at = "2026-12-07T00:00:00Z"\n'
            'last_handoff_at = "2026-12-07T00:00:00Z"\nwaiting_on = ""\n'
        )
    s.env = {k: v for k, v in s.env.items() if k not in PANE}
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    src = FIXTURES / "sh-runner"
    files = {p.relative_to(src).as_posix(): p.read_text() for p in src.rglob("*") if p.is_file()}
    r = target(s, files | (extra or {}), exe=("scripts/run-tests", "scripts/test-tags"))
    for n in lanes:
        s.git(r, "worktree", "add", "-q", "-b", f"gh{n}", str(s.root / f"lane{n}"))
        w = s.root / f"w{n}"
        s.git(r, "worktree", "add", "-q", "-b", f"w{n}", str(w), "main")
        (w / f"w{n}.txt").write_text(f"w{n}\n")
        s.git(w, "add", "-A")
        s.git(w, "commit", "-qm", f"w{n}")
    return r


def slow_tee(s: Scratch) -> dict[str, str]:
    """S's PATH with a tee first on it that starts 2 s late, then runs the real one."""
    d = s.root / "slow-tee"
    d.mkdir()
    real = shutil.which("tee", path=s.env["PATH"])
    (d / "tee").write_text(f'#!/bin/sh\nsleep 2\nexec "{real}" "$@"\n')
    (d / "tee").chmod(0o755)
    return {"PATH": f"{d}{os.pathsep}{s.env['PATH']}"}


def integrate(n: int) -> list[str]:
    return ["timeout", "-k", "5", "300", kit("octo-feather-integrate"), "--full", str(n), f"w{n}"]


def slot(s: Scratch) -> None:
    started, go = s.root / "started", s.root / "go"
    hold = (
        f'echo RAN-hold; : > "{started}"; i=0\n'
        f'while [ ! -e "{go}" ] && [ "$i" -lt {WAIT_S * 10} ]; do sleep 0.1; i=$((i + 1)); done\n'
    )
    r = world(s, 7, 8, extra={"tests/hold.sh": hold})
    first = subprocess.Popen(
        integrate(7),
        cwd=r,
        env={**s.env, **agent(7)},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        t = time.monotonic()
        while not started.exists():
            assert first.poll() is None, f"gh7's gate ended before its tests ran: {first.stdout}"
            assert time.monotonic() - t < WAIT_S, "gh7's gate ran no test"
            time.sleep(0.1)
        st = s.run([kit("octo-feather-slot"), "status"]).out
        assert re.search(r"^  holder: gh7 \(granted .* by self w7:p3", st, re.MULTILINE), st
        assert re.search(
            r"^  run holding it now: pid \d+ of lane gh7 since \S+, a whole full gate$",
            st,
            re.MULTILINE,
        ), st
        lane8 = s.git(s.root / "lane8", "rev-parse", "HEAD")
        second = s.run(integrate(8), cwd=r, env=agent(8) | slow_tee(s), want=75)
        out = second.out + "\n" + second.err
        assert "RAN-" not in out, f"gh8's gate ran a test: {out}"
        refused = [ln for ln in out.splitlines() if ln.startswith("refused: no heavy slot")]
        assert refused, out
        assert (
            "octo-feather-slot: refused, nothing ran: this heavy run is a whole full gate "
            "(octo-feather-gate full), and lane gh8 holds no heavy grant; current holder: gh7 "
        ) in refused[0], out
        assert "; lane gh8 queued for the heavy slot, position 1, by self w8:p3" in refused[0], out
        assert s.git(s.root / "lane8", "rev-parse", "HEAD") == lane8, "lane gh8 not reset"
    finally:
        go.touch()
        said, _ = first.communicate(timeout=WAIT_S)
    assert first.returncode == 0, said
    assert "heavy slot: held: the heavy slot for lane gh7" in said, said
    assert "RAN-hold" in said, said
    assert "integrated=1 branch=gh7" in said, said


def slot_failed(s: Scratch) -> None:
    r = world(s, 8)
    slots = s.root / "state" / "octo-feather" / "slots"
    slots.mkdir(parents=True)
    (slots / "heavy.json").write_text('{"grants": [')
    lane8 = s.git(s.root / "lane8", "rev-parse", "HEAD")
    ran = s.run(integrate(8), cwd=r, env=agent(8), want=70)
    out = ran.out + "\n" + ran.err
    assert "RAN-" not in out, out
    assert not re.search(r"^(red|refused): ", out, re.MULTILINE), out
    [line] = [ln for ln in out.splitlines() if ln.startswith("slot failed: ")]
    assert "octo-feather-slot hold exited 64" in line, out
    assert f"{slots / 'heavy.json'}: not a grants file (JSONDecodeError" in line, out
    assert s.git(s.root / "lane8", "rev-parse", "HEAD") == lane8, "lane gh8 not reset"


def gate_time(s: Scratch) -> None:
    """The lane's gate-time line, read by the report over real GitHub answers (the docstring)."""
    r = world(s, 7, repo=lane_report.KIT, pr=PR)
    s.run(integrate(7), cwd=r, env=agent(7))
    head = s.git(s.root / "lane7", "rev-parse", "HEAD")
    trend = s.root / "state" / "octo-feather" / "check-runs.jsonl"
    [line] = [json.loads(x) for x in trend.read_text().splitlines()]
    assert (line["head"], line["lane"], line["exit"]) == (head, "gh7", 0), line
    trend.write_text(json.dumps(line | {"head": PR_HEAD}) + "\n")  # bent to the PR's real commit
    s.gh.store("tape.json", lane_report.recordings())
    sock = s.home / ".config" / "herdr" / "herdr.sock"  # a running Herdr (testkit/herdr.py)
    sock.parent.mkdir(parents=True, exist_ok=True)
    sock.write_text("default\n")
    out = s.run([kit("octo-feather-lane"), "report"], env=lane_report.brake_env(s)).out
    block = out[out.find("lane gh7") :]
    want = (
        rf"^  gate time: lane {line['total_s']}s exit 0, 2 steps, head {PR_HEAD[:12]}, "
        rf"started {line['start']} "
    )
    assert re.search(want, block, re.MULTILINE), out


if __name__ == "__main__":
    main(*map(settles, (slot, slot_failed, gate_time)))
