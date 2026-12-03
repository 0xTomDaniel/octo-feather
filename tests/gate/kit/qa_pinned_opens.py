"""A pinned eval run judged by main's rule whatever its open record holds, the record reported as
information only (spec quality#acceptance-qc-eval-verdict; the rules: scripts/octo-feather-qa
--help, Verdict and Evidence; owner ruling on #1229, 2026-12-02; the open record: eval-cases
schema, Open record), through the command, `octo-feather-qa --verdict` and `--analyze RUN_DIR
--evidence`, on one stored real run of supervisor-ticket-skills/missed-skill-sent-back
(tests/fixtures/qa-open-record, the files a verdict reads copied whole), RUN (3 runs, PASS 3/3,
each record whole), recorded with `--capture-filter home` (octo-feather-qa --help), so its paths
under a home dir read `~/...`. It is judged in a scratch clone of this kit at the run's own kit
commit K, then at heads committed on it: the verdict line and exit stay main's, the information
line after it names what a rule on the opened files would call stale and each record missing or
missed. Every other state derives from RUN inside the scenario, visibly, as a change to its runs'
sandbox.json in the scratch copy: a run stored before the open record (`opens` removed), a
cross-check miss, a record not whole, and windows (its records partitioned by hand into call
windows and an outside one, the union kept); `--verdict --json` keeps `stale` main's and names
each would-be stale path's reason and windows under `info`, each call's command from the
transcript."""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING, Any

from testkit import ROOT, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

FIX = ROOT / "tests" / "fixtures" / "qa-open-record"
CASE = "supervisor-ticket-skills/missed-skill-sent-back"
RUN = "20261203T012118Z-57469b"
RUNS = ("run-1", "run-2", "run-3")
# A file RUN's runs ran (octo-feather-handoff, in their first command) outside the supervisor's
# launch set; the skill each run's read tool read.
OPENED, READ = "scripts/octo-feather-handoff", ".agents/skills/herdr-comms/SKILL.md"


def world(s: Scratch) -> tuple[Path, Path]:
    """(the stored run copied to a scratch qa dir, this kit cloned at RUN's kit commit)."""
    qa = s.root / "qa"
    shutil.copytree(FIX, qa)
    s.env["OCTO_FEATHER_QA_DIR"] = str(qa)
    sha = json.loads((qa / RUN / CASE / "result.json").read_text())["kit_sha"]
    r = s.root / "kit"
    s.run(["git", "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(r)])
    s.git(r, "checkout", "-q", "--detach", sha)
    return qa, r


def verdict(s: Scratch, r: Path, run: str, want: int) -> str:
    """--verdict RUN/CASE at R's head, exiting WANT: its stdout and stderr."""
    ran = s.run([kit("octo-feather-qa"), "--verdict", f"{run}/{CASE}"], cwd=r, want=want)
    return f"{ran.out}\n{ran.err}"


def commit(s: Scratch, r: Path, base: str, path: str, text: str) -> None:
    """R reset to BASE, then PATH written and committed."""
    s.git(r, "reset", "-q", "--hard", base)
    (r / path).write_text(text)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", f"change {path}")


def info(out: str) -> str:
    """The open record's information line in OUT (--help, Verdict)."""
    (line,) = [ln for ln in out.splitlines() if ln.startswith("open record (information, #1383) ")]
    return line


def unrecorded(qa: Path) -> None:
    """RUN in QA as a run stored before the open record: each run's sandbox.json without `opens`."""
    for dn in RUNS:
        sb = qa / RUN / CASE / dn / "sandbox.json"
        rec = json.loads(sb.read_text())
        del rec["opens"]  # the derived run: no open record
        sb.write_text(json.dumps(rec))


def no_record(s: Scratch) -> None:
    """RUN stored before the open record: PASS and fresh by main's rule, at its own kit and at a
    head changing a file it opened outside the launch set; the information names no record."""
    qa, r = world(s)
    unrecorded(qa)
    k = s.git(r, "rev-parse", "HEAD")
    commit(s, r, k, OPENED, (r / OPENED).read_text() + "# changed\n")
    out = verdict(s, r, RUN, 0)
    h = s.git(r, "rev-parse", "HEAD")[:12]
    assert (
        f"PASS {CASE}: stored PASS, run {RUN}, kit {k[:12]}, runs 3/3 passed; fresh at HEAD {h}"
        in out
    ), out
    assert info(out).endswith(f"would stale: none; {', '.join(RUNS)}: no open record"), out


def opened(s: Scratch) -> None:
    """RUN PASS and fresh at a head changing a file it opened outside the launch set, and at one
    adding an entry to a dir it listed, the information naming each; a run's record not whole
    changes nothing but the information, naming its why."""
    qa, r = world(s)
    k = s.git(r, "rev-parse", "HEAD")
    out = verdict(s, r, RUN, 0)
    assert f"PASS {CASE}: stored PASS, run {RUN}" in out, out
    assert info(out).endswith(": would stale: none; cross-check: ok"), out
    commit(s, r, k, OPENED, (r / OPENED).read_text() + "# changed\n")
    out = verdict(s, r, RUN, 0)
    h = s.git(r, "rev-parse", "HEAD")[:12]
    assert f"run {RUN}, kit {k[:12]}, runs 3/3 passed; fresh at HEAD {h}" in out, out
    assert f"would stale at HEAD {h}: {OPENED} changed (opened by the run) (by run-1" in info(out)
    commit(s, r, k, "scripts/new-command", "new\n")
    out = verdict(s, r, RUN, 0)
    assert "; fresh at HEAD" in out, out
    assert "scripts/new-command added (listed by the run)" in info(out), out
    s.git(r, "reset", "-q", "--hard", k)
    sb = qa / RUN / CASE / "run-2" / "sandbox.json"
    rec = json.loads(sb.read_text())
    why = "inotify queue overflowed (IN_Q_OVERFLOW): opens lost"
    rec["opens"] = {"whole": False, "why": why}  # the derived record: not whole
    sb.write_text(json.dumps(rec))
    out = verdict(s, r, RUN, 0)
    assert "; fresh at HEAD" in out, out
    assert info(out).endswith(f"run-2: open record not whole ({why})"), out


def mismatch(s: Scratch) -> None:
    """RUN's run-1 record without the skill its transcript shows the read tool reading: the
    verdict and the pin as before, the information naming the cross-check miss, --evidence its
    note under the pin."""
    qa, r = world(s)
    rd = qa / RUN / CASE / "run-1"
    lines = (rd / "transcript.jsonl").read_text().splitlines()
    starts = [json.loads(ln) for ln in lines if '"tool_execution_start"' in ln]
    reads = [e["args"]["path"] for e in starts if e["toolName"] == "read"]
    assert any(p.endswith(f"/{READ}") for p in reads), reads
    pin = f"Pin: `octo-feather-qa --verdict {RUN}/{CASE}`"
    shown = s.run([kit("octo-feather-qa"), "--analyze", str(qa / RUN), "--evidence"], cwd=r).out
    assert pin in shown.splitlines(), shown
    assert "Open record (information" not in shown, shown
    rec = json.loads((rd / "sandbox.json").read_text())
    rec["opens"]["files"].remove(READ)  # the derived mismatch: one read path dropped
    (rd / "sandbox.json").write_text(json.dumps(rec))
    out = verdict(s, r, RUN, 0)
    assert f"PASS {CASE}: stored PASS, run {RUN}" in out, out
    miss = f"run-1: cross-check miss, not in the open record: {READ} (read)"
    assert info(out).endswith(f"would stale: none; {miss}"), out
    shown = s.run([kit("octo-feather-qa"), "--analyze", str(qa / RUN), "--evidence"], cwd=r).out
    k = shown.splitlines().index(pin)
    assert shown.splitlines()[k + 1] == f"Open record (information, #1383): {miss}", shown


def ran_mismatch(s: Scratch) -> None:
    """RUN's run-2 with one more Run record, of octo-feather-integrate (a tracked kit executable,
    no stand-in of the case), which its open record does not hold: the verdict as before, the
    information naming the program and the kit file it resolves to."""
    qa, r = world(s)
    sb = qa / RUN / CASE / "run-2" / "sandbox.json"
    rec = json.loads(sb.read_text())
    assert "scripts/octo-feather-integrate" not in rec["opens"]["files"], rec["opens"]
    # the derived mismatch: one ran attempt added, the record's count kept whole with it
    ran: dict[str, object] = {
        "kind": "run",
        "program": "octo-feather-integrate",
        "argv": [],
        "exit": 0,
    }
    rec["attempts"].append(ran)
    rec["recorded"] += 1
    sb.write_text(json.dumps(rec))
    out = verdict(s, r, RUN, 0)
    assert f"PASS {CASE}: stored PASS, run {RUN}" in out, out
    want = (
        "run-2: cross-check miss, not in the open record: "
        "octo-feather-integrate (ran: scripts/octo-feather-integrate)"
    )
    assert info(out).endswith(want), out


def windowed(qa: Path, run: str, calls: dict[str, dict[str, list[str]]]) -> None:
    """RUN's record in QA, sandbox.json opens, partitioned: each path in CALLS' windows only
    there, every other one outside (schema, Open record, Windows); files and dirs unchanged."""
    sb = qa / RUN / CASE / run / "sandbox.json"
    rec = json.loads(sb.read_text())
    o = rec["opens"]
    taken = {k: {p for c in calls.values() for p in c.get(k, [])} for k in ("files", "dirs")}
    outside = {k: [p for p in o[k] if p not in taken[k]] for k in ("files", "dirs")}
    full = {i: {"files": c.get("files", []), "dirs": c.get("dirs", [])} for i, c in calls.items()}
    o["windows"] = {"calls": full, "outside": outside}
    sb.write_text(json.dumps(rec))


def json_verdict(s: Scratch, r: Path, run: str, want: int) -> dict[str, Any]:
    """--verdict --json RUN/CASE at R's head, exiting WANT: its one pin's record."""
    ran = s.run([kit("octo-feather-qa"), "--verdict", "--json", f"{run}/{CASE}"], cwd=r, want=want)
    (got,) = json.loads(ran.out)
    return got


def windows(s: Scratch) -> None:
    """RUN with windows: scripts/ listed only outside every call, so a head adding an entry to
    it would stale nothing; scripts/octo-feather-handoff in run-1's first call: changed, the
    verdict fresh, --json `stale` empty and `info` naming that call and its command; scripts/ then
    listed by run-2's second call: an added entry named the same way, with the dir."""
    qa, r = world(s)
    k = s.git(r, "rev-parse", "HEAD")
    first, second = "toolu_01Xw5nE81ukUkCqN8oQRjjZD", "toolu_01KNS79DiKYVto1M4DKLqffJ"
    windowed(qa, "run-1", {first: {"files": [OPENED]}})
    windowed(qa, "run-2", {})
    windowed(qa, "run-3", {})
    commit(s, r, k, "scripts/new-command", "new\n")
    assert info(verdict(s, r, RUN, 0)).endswith(": would stale: none; cross-check: ok")
    commit(s, r, k, OPENED, (r / OPENED).read_text() + "# changed\n")
    got = json_verdict(s, r, RUN, 0)
    assert (got["verdict"], got["insufficient"], got["stale"]) == ("PASS", [], []), got
    assert got["info"]["open_record"] == [], got
    (st,) = [x for x in got["info"]["would_stale"] if x["path"] == OPENED]
    assert st["reason"] == "changed (opened by the run)", st
    by_call = {w["call"]: w for w in st["windows"]}
    assert set(by_call) == {first, "outside"}, st  # run-2 and run-3 opened it outside
    assert by_call[first]["run"] == "run-1", st
    assert "octo-feather-handoff" in by_call[first]["command"], st
    assert by_call["outside"]["command"] is None, st
    windowed(qa, "run-2", {second: {"dirs": ["scripts/"]}})
    commit(s, r, k, "scripts/new-command", "new\n")
    out = verdict(s, r, RUN, 0)
    assert "; fresh at HEAD" in out, out
    assert f"scripts/new-command added (listed by the run) (by run-2 call {second}: " in info(out)
    got = json_verdict(s, r, RUN, 0)
    assert got["stale"] == [], got
    (st,) = got["info"]["would_stale"]
    assert (st["path"], st["dir"]) == ("scripts/new-command", "scripts/"), st
    assert st["reason"] == "added (listed by the run)", st
    (w,) = st["windows"]
    assert (w["run"], w["call"]) == ("run-2", second), st
    cmd = "cd /tmp/qa-57469b-1r2-c18nbm6c/repo; git log --oneline gh644"
    assert w["command"].startswith(cmd), w


def json_no_record(s: Scratch) -> None:
    """--verdict --json on RUN stored before the open record: PASS as on main, nothing
    insufficient or stale, its information naming the runs with no open record."""
    qa, r = world(s)
    unrecorded(qa)
    got = json_verdict(s, r, RUN, 0)
    want = (f"{RUN}/{CASE}", "PASS", "PASS")
    assert (got["pin"], got["verdict"], got["stored"]) == want, got
    assert (got["insufficient"], got["stale"]) == ([], []), got
    runs = ", ".join(RUNS)
    assert got["info"] == {"would_stale": [], "open_record": [f"{runs}: no open record"]}, got


if __name__ == "__main__":
    main(no_record, opened, mismatch, ran_mismatch, windows, json_no_record)
