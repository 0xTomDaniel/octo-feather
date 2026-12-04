#!/usr/bin/env python3
"""Parity lever survey (#1362, owner ruling 2026-11-28 on #1343): every parity case run once
through `tests/parity/lever.py`, one table of the results.

  evidence/gh1343/survey.py [CASE...]

Runs each case (all of tests/parity/*/case.toml, or the CASEs named), one at a time
(director's terms, #1343 issuecomment-7240021242), from the repo root, as
`chrt --idle 0 nice -n 19 ionice -c3 tests/parity/lever.py --background CASE` with
GATE_WORKERS=0 (the lever's switch, #1368, #1369: single-process, no fast-run turn, its own
memory floor, SCHED_IDLE; exit 3 for an e2e case of no proved family), in a systemd user scope
with memory accounting, whose memory.peak (the whole lever tree) is read every few seconds. Each
case's lever output goes to runs/CASE.out and its result to runs/CASE.json (exit, seconds, peak
memory, log dir, the clean old run's first failing line, the lever's memory lines) beside this
file; a case with a runs/CASE.json is skipped on rerun (resumable: delete it to run the case
again; a rerun after a FAIL keeps the first as runs/CASE.first.json and .out, shown beside the
verdict). Before each case it waits, polling, while any of the box's fast-run turns is held, the
wait recorded (fast_wait). The file STOP names, when present, stops the survey before its next
case. A run with no progress for 20 minutes (no new output, no log written, the newest not
waiting: the lever's memory wait, or a gate's fast-tier queue) is interrupted (then killed) and
recorded as a fault (exit null). Then survey.md is written from every record: the verdict from
the lever's own output and exit only, and the cause column from causes.toml (`CASE = "text"`,
filled by hand from each non-pass's log).

  evidence/gh1343/survey.py --batch [CASE...]

Batch mode (#1376; director's ruling #1343 issuecomment-7241141982, option b): each case the
survey recorded exit 3 (an e2e case of no proved family; or the CASEs named), but BATCH_SKIP, runs
once, one at a time back to back, while the lane holds the heavy slot (no full gate beside it), as
`nice -n 19 ionice -c3 tests/parity/lever.py CASE` with GATE_WORKERS=2: no --background, no
SCHED_IDLE, no fast-run wait. The same scope, hang rule and record, to runs/CASE.batch.out and
runs/CASE.batch.json (started and ended added, so gaps between cases show); a case with a
runs/CASE.batch.json is skipped on rerun. The table then shows the batch result in that case's
row, the exit-3 record kept. A case whose dir is gone but has a record is shown as retired, its
cause from causes.toml; so is each of DELETED (gone before it had a survey run, #1434), with no
run.
"""

import contextlib
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import tomllib

# The kit's scripts dir: check_rules holds the retired-words pattern mask() brackets.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from check_rules import RETIRED

HERE = Path(__file__).resolve().parent
# Where systemd puts a user scope's cgroup: memory.peak there is the whole lever tree's.
CGROUP = Path(
    f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice"
)
ROOT = HERE.parents[1]
RUNS = HERE / "runs"
HANG_S = 20 * 60
E2E_UNPROVED = 3  # the lever's exit for an e2e case of no proved family (#1369, its --help)
UNPROVED = "unproved e2e: batch under heavy grant"
# Exit-3 cases settled from #1369's runs alone (evidence/gh1343/e2e-families.md), not rerun.
BATCH_SKIP = frozenset(["qc-creds", "qc-escapes", "lane-judge-real-exact-or-proxy"])
BATCH = ".batch"
POLL_S = 5
FAST_POLL_S = 10
# Touched by hand: the survey ends before its next case (a case in flight finishes).
STOP = Path(tempfile.gettempdir()) / "gh1343" / "survey-1362.stop"
# Retired in PR #1344 (lane gh1274) before the survey ran them (#1434): 8b82a09d, fcd3cab2.
DELETED = frozenset(
    [
        "lane-judge",
        "lane-judge-real-call-evidence",
        "lane-judge-real-ticket-slice",
        "lane-judge-rerun",
        "lane-judge-threshold-below",
        "lane-judge-threshold-meets",
        "lane-tickets",
    ]
)
# A defect line the lever prints: `defect: NAME  old: R (exit N)  new: R (exit N)  (what)`.
DEFECT = re.compile(
    r"^defect: (\S+)\s+old: (\S+) \(exit (-?\d+)\)\s+new: (\S+) \(exit (-?\d+)\)", re.MULTILINE
)
HEAVY = re.compile(r"^lever: (heavy slot: .*)$", re.MULTILINE)
LOGS = re.compile(r"(?:logs: |log )(/tmp/parity-[^/\s,)]+)")
# The clean old run's first failing line: in pytest's FAILURES section (up to its xml or summary
# line), the first `E   ` line (an item's assertion), else the first raised exception's line (a
# helper's traceback), else the first unindented line the failed test itself printed (a gate
# script's captured output), framework lines skipped.
FRAMEWORK = re.compile(
    r"^(?:\[gw\d+\]|_{3,}|-{3,}|={3,}|Traceback|  File |\s*$)|exited -?\d+ \(its output"
)


def mask(text: str) -> str:
    """TEXT with each retired word (scripts/check_rules.py RETIRED, GLOSSARY.md) bracketed at its
    first o or h, as check_rules writes its own patterns: a lever line quoting an old test or a
    defect name stays readable, and check-refs passes on the committed copy."""
    return RETIRED.sub(lambda m: re.sub(r"([oOhH])", r"[\1]", m[0], count=1), text)


def cases(named: list[str]) -> list[str]:
    every = sorted(p.parent.name for p in (ROOT / "tests/parity").glob("*/case.toml"))
    if named:
        bad = sorted(set(named) - set(every))
        if bad:
            sys.exit(f"survey: no parity case {' '.join(bad)}")
        return named
    return every


def first_failing(log: Path) -> str | None:
    if not log.is_file():
        return None
    lines = log.read_text(errors="replace").splitlines()
    start = next((i for i, x in enumerate(lines) if re.match(r"^=+ FAILURES =+$", x)), None)
    if start is None:
        return None
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if re.match(r"^-+ generated xml|^=+ (?:short test summary|CPU seconds)", lines[i])
        ),
        len(lines),
    )
    region = lines[start + 1 : end]
    found = next((x for x in region if re.match(r"^E\s+\S", x)), None)
    found = found or next(
        (x for x in region if re.match(r"^[A-Za-z_.]*(?:Error|Exception): ", x)), None
    )
    found = found or next((x for x in region if not FRAMEWORK.search(x) and x[:1] != " "), None)
    return found.strip()[:300] if found else None


def log_dir(out: str, case: str, started: float) -> str | None:
    """The lever's log dir: as its output names it, else (a refusal before any run prints none)
    the /tmp/parity-CASE-* dir it made since STARTED."""
    if m := LOGS.search(out):
        return m[1]
    made = [
        p
        for p in Path(tempfile.gettempdir()).glob(f"parity-{case}-*")
        if re.fullmatch(rf"parity-{re.escape(case)}-[a-z0-9_]{{8}}", p.name)
        and p.stat().st_mtime >= started
    ]
    return str(max(made, key=lambda p: p.stat().st_mtime)) if made else None


def idle(case: str, started: float, suffix: str = "") -> bool:
    """No output from the lever, nor in its log dir, for HANG_S, and its newest log not waiting
    its turn in the gate's fast-tier queue (a wait on the box's other gate runs, not a hang)."""
    files = [RUNS / f"{case}{suffix}.out"]
    if d := log_dir("", case, started):
        files += list(Path(d).iterdir())
    newest = max(files, key=lambda f: f.stat().st_mtime)
    if time.time() - newest.stat().st_mtime < HANG_S:
        return False
    tail = newest.read_text(errors="replace").strip().splitlines()[-1:]
    return not (tail and re.search(r"waiting my turn|lever: memory: .*wait", tail[0]))


def fast_held() -> list[str]:
    """Each of the box's fast-run turns held now (gate-budget.toml fast_runs; fast-I.lock in the
    slots dir, the files tests/gate/heavy_slot.py's turn queue locks), tried as its holder's
    flock(2), LOCK_NB, released at once (scripts/post_merge.py's _turn_free reads them so)."""
    n = tomllib.loads((ROOT / "gate-budget.toml").read_text()).get("fast_runs", 0)
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")
    held: list[str] = []
    for i in range(n if isinstance(n, int) else 0):
        f = state / "octo-feather" / "slots" / f"fast-{i}.lock"
        if not f.is_file():
            continue
        with f.open("a") as fh:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                run_f = f.with_name(f"fast-{i}.run.json")
                who = run_f.read_text().strip() if run_f.is_file() else ""
                held.append(f"{f.name} {who}")
    return held


def wait_fast() -> dict[str, object] | None:
    """Waited, polling, while any fast-run turn is held (director, #1343: a lane's just fast
    runs with no lever beside it); the wait (start, seconds, holders first seen), None if none."""
    held = fast_held()
    if not held:
        return None
    start = time.time()
    sys.stdout.write(f"survey: waiting, fast-run turns held: {'; '.join(held)}\n")
    sys.stdout.flush()
    while fast_held():
        time.sleep(FAST_POLL_S)
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start))
    return {"since": since, "seconds": round(time.time() - start), "held": held}


def run(case: str, *, batch: bool = False) -> None:
    fast_wait = None if batch else wait_fast()
    sfx = BATCH if batch else ""
    started = time.time()
    unit = f"survey-1362-{case}-{int(started)}"
    scope = [
        "systemd-run",
        "--user",
        "--scope",
        "-q",
        f"--unit={unit}",
        "-p",
        "MemoryAccounting=yes",
    ]
    # SCHED_IDLE (director, #1343): a lane's just fast at nice 19 always preempts the lever.
    lever = ["chrt", "--idle", "0", "nice", "-n", "19", "ionice", "-c3"]
    lever += ["tests/parity/lever.py", "--background", case]
    if batch:  # the heavy grant held: no full gate beside it (#1376)
        lever = ["nice", "-n", "19", "ionice", "-c3", "tests/parity/lever.py", case]
    cmd = [*scope, "--", *lever]
    peak_f = CGROUP / f"{unit}.scope" / "memory.peak"
    peak = 0
    # Unbuffered: a killed lever's output so far is kept.
    env = os.environ | {"GATE_WORKERS": "2" if batch else "0", "PYTHONUNBUFFERED": "1"}
    with (RUNS / f"{case}{sfx}.out").open("w") as f:
        p = subprocess.Popen(
            cmd, cwd=ROOT, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True
        )
        rc: int | None = None
        while (rc := p.poll()) is None and not idle(case, started, sfx):
            with contextlib.suppress(OSError, ValueError):
                peak = max(peak, int(peak_f.read_text()))
            time.sleep(POLL_S)
        if rc is None:
            # SIGINT first: the lever's context managers remove its kit copy and mise state dir.
            os.killpg(p.pid, signal.SIGINT)
            try:
                p.wait(timeout=60)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
    out = mask((RUNS / f"{case}{sfx}.out").read_text(errors="replace"))
    (RUNS / f"{case}{sfx}.out").write_text(out)
    logs = log_dir(out, case, started)
    rec = {
        "case": case,
        "exit": rc,
        "seconds": round(time.time() - started),
        "started": stamp(started),
        "ended": stamp(time.time()),
        "peak_mib": round(peak / 2**20),
        "fast_wait": fast_wait,
        "memory": re.findall(r"^lever: memory: .*$", out, re.MULTILINE),
        "logs": logs,
        "first_failing": first_failing(Path(logs) / "none.old.log") if logs else None,
    }
    tmp = RUNS / f"{case}{sfx}.json.tmp"
    tmp.write_text(mask(json.dumps(rec, indent=1, ensure_ascii=False)) + "\n")
    tmp.replace(RUNS / f"{case}{sfx}.json")
    sys.stdout.write(f"{case}: exit {rc} ({rec['seconds']}s, peak {rec['peak_mib']} MiB)\n")
    sys.stdout.flush()


def stamp(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def verdict(rc: int | None, out: str) -> tuple[str, str]:
    """(kind, verdict text) from the lever's exit RC and output OUT."""
    if rc is None:
        return "fault", f"fault: killed, no progress for {HANG_S // 60} min (hung)"
    by_exit = {0: ("pass", "pass"), E2E_UNPROVED: ("unproved", UNPROVED)}
    if rc in by_exit:
        return by_exit[rc]
    if m := re.search(r"^lever: refused: (.*)$", out, re.MULTILINE):
        reason = re.sub(r" \(exit (\d+), log [^)]*\)", r" (exit \1)", m[1])
        return "refused", f"refused: {reason}"
    if m := re.search(r"^lever: (\S+) does not apply to this kit", out, re.MULTILINE):
        return "patch", f"patch not applying: {Path(m[1]).name}"
    if rc == 1 and "parity FAILS" in out:
        bad: list[str] = []
        for d in DEFECT.finditer(out):
            name, old_rc, new_rc = d[1], int(d[3]), int(d[5])
            want_pass = name == "none"
            for side, got in (("old", old_rc), ("new", new_rc)):
                if (got == 0) != want_pass:
                    what = "fails clean" if want_pass else f"misses {name}"
                    bad.append(f"{side} {what} (exit {got})")
        return "fails", "FAILS: " + "; ".join(bad)
    last = out.strip().splitlines()[-1] if out.strip() else "(no output)"
    return "fault", f"fault: exit {rc}: {last}"


def cell(s: str | None) -> str:
    return "" if s is None else s.replace("|", "\\|").replace("\n", " ")


def table(every: list[str]) -> None:
    causes_f = HERE / "causes.toml"
    causes = tomllib.loads(causes_f.read_text()) if causes_f.is_file() else {}
    rows: list[str] = []
    counts: dict[str, int] = {}
    for case in every:
        rec_f = RUNS / f"{case}.json"
        if case in DELETED and not (ROOT / "tests/parity" / case).is_dir():
            counts["retired"] = counts.get("retired", 0) + 1
            cause = cell(str(causes.get(case, "(no cause recorded)")))
            rows.append(f"| {case} | | retired: case deleted, no survey run (cause) | | | | {cause} |")
            continue
        if not rec_f.is_file():
            counts["not run"] = counts.get("not run", 0) + 1
            rows.append(f"| {case} | | not run yet | | | | |")
            continue
        rec = json.loads(rec_f.read_text())
        kind, text = verdict(rec["exit"], (RUNS / f"{case}.out").read_text(errors="replace"))
        batch_f = RUNS / f"{case}{BATCH}.json"
        if kind == "unproved" and batch_f.is_file():
            rec = json.loads(batch_f.read_text())
            out = (RUNS / f"{case}{BATCH}.out").read_text(errors="replace")
            kind, text = verdict(rec["exit"], out)
            text += f" (batch under heavy grant, no --background, {rec['started']})"
        # An e2e case of no proved family waits for the heavy slot free (#1399), no exit 3.
        if kind == "pass" and (m := HEAVY.search((RUNS / f"{case}.out").read_text())):
            text += f" (e2e, no proved family: {m[1]})"
        if not (ROOT / "tests/parity" / case).is_dir():
            kind, text = "retired", f"retired: case deleted (cause); its lever run: {text}"
        counts[kind] = counts.get(kind, 0) + 1
        log = Path(rec["logs"] or "/nonexistent") / "none.old.log"
        line = first_failing(log) if log.is_file() else rec["first_failing"]
        failing = "" if kind == "pass" else (line or "(clean old run: none)")
        cause = "" if kind == "pass" else str(causes.get(case, ""))
        if kind == "unproved" and not cause:
            cause = "e2e item, case.toml names no proved e2e_family (the lever's own refusal)"
        first = RUNS / f"{case}.first.json"
        if first.is_file():
            r1 = json.loads(first.read_text())
            _, t1 = verdict(r1["exit"], (RUNS / f"{case}.first.out").read_text(errors="replace"))
            text += f" (rerun; first run: {t1}, log {r1['logs']})"
        if kind == "retired" and not cause:
            cause = "(no cause recorded)"
        exit_s = "killed" if rec["exit"] is None else str(rec["exit"])
        failing = f"`{cell(failing)}`" if failing else ""
        rows.append(
            f"| {case} | {exit_s} | {cell(text)} | {failing} | {cell(rec['logs'])} | "
            f"{rec.get('seconds', '')} s, {rec.get('peak_mib', '?')} MiB | "
            f"{cell(cause)} |"
        )
    order = ["pass", "fails", "refused", "patch", "unproved", "fault", "retired", "not run"]
    names = {
        "pass": "pass",
        "fails": "FAILS",
        "refused": "refused",
        "patch": "patch not applying",
        "fault": "fault",
        "unproved": UNPROVED,
        "retired": "retired",
        "not run": "not run yet",
    }
    summary = ", ".join(f"{names[k]} {counts[k]}" for k in order if counts.get(k))
    head = [
        "# Parity lever survey (#1362)",
        "",
        (
            "Written by `evidence/gh1343/survey.py` (its docstring: how each case ran); each "
            "case's lever output in `runs/CASE.out`, its record in `runs/CASE.json`. "
            "The cases PR #1344 (0c34706f) retargeted ran after it (#1434); those it retired "
            f"before a survey run, gone from main, have no run: {' '.join(sorted(DELETED))}."
        ),
        "",
        (
            "Exit-3 cases (e2e, no proved family) ran once more under the lane's heavy grant, "
            "no --background (#1376, `survey.py --batch`, runs/CASE.batch.*): their rows show "
            "that run; a retired case (its dir deleted) keeps its row, the retiring change in "
            "its cause."
        ),
        "",
        f"Cases: {len(every)}. {summary}.",
        "",
        (
            "Verdict from the lever's own output and exit; first failing line: the clean old "
            "run's (`none.old.log`): its first FAILURES `E` line, else its first exception line, "
            "else the test's own first line; cause: by hand from the logs (causes.toml), "
            "a guess marked as one."
        ),
        "",
        (
            "| case | exit | verdict | clean old run's first failing line | log dir | time, peak "
            "| cause |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    (HERE / "survey.md").write_text(mask("\n".join([*head, *rows]) + "\n"))
    sys.stdout.write(f"survey.md: {len(every)} cases: {summary}\n")


def unproved(case: str) -> bool:
    rec_f = RUNS / f"{case}.json"
    return rec_f.is_file() and json.loads(rec_f.read_text())["exit"] == E2E_UNPROVED


def main() -> int:
    named = sys.argv[1:]
    if named[:1] in (["-h"], ["--help"]):
        sys.stdout.write(__doc__ or "")
        return 0
    batch = named[:1] == ["--batch"]
    named = named[1:] if batch else named
    every = cases(named)
    RUNS.mkdir(exist_ok=True)
    if batch:
        todo = [c for c in every if not (RUNS / f"{c}{BATCH}.json").is_file()]
        if not named:
            todo = [c for c in todo if c not in BATCH_SKIP and unproved(c)]
    else:
        todo = [c for c in every if not (RUNS / f"{c}.json").is_file()]
    for case in todo:
        if STOP.exists():
            sys.stdout.write(f"survey: stopped before {case}: {STOP} present\n")
            break
        run(case, batch=batch)
    # A retired case (its dir deleted) keeps its row while its record stays.
    gone = {f.name.removesuffix(".json") for f in RUNS.glob("*.json")}
    gone = {c for c in gone if "." not in c and not (ROOT / "tests/parity" / c).is_dir()}
    table(sorted(set(cases([])) | gone | DELETED))
    return 0


if __name__ == "__main__":
    sys.exit(main())
