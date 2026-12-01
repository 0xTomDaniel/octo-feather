"""A pinned eval run judged on the kit files its runs opened (spec quality
#acceptance-qc-eval-verdict; the rules: scripts/octo-feather-qa --help, Verdict and Evidence; the
open record: eval-cases schema, Open record), through the command, `octo-feather-qa --verdict`
and `--analyze RUN_DIR --evidence`, on two stored real runs of
supervisor-ticket-skills/missed-skill-sent-back (tests/fixtures/qa-open-record, the files a
verdict reads copied whole): RUN_A stored before the open record, RUN_B made with it (3 runs, PASS
3/3, each record whole). Each is judged in a scratch clone of this kit at the run's own kit
commit K, then at heads committed on it. A mismatch and a record not whole derive from RUN_B
inside the scenario, visibly: one field of a run's sandbox.json changed. Windows (stored runs
with them come only from runs made after #1382) derive from RUN_B the same way: its records
partitioned by hand into call windows and an outside one, the union kept; a dir listed only
outside every call stales nothing, one a call listed stales naming the dir and the call, and
`--verdict --json` names each stale path's reason and windows, each call's command from the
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
RUN_A, RUN_B = "20261122T162704Z-4a14c2", "20261128T125901Z-4e043b"
# A file RUN_B's runs ran (octo-feather-handoff, in their first command) outside the supervisor's
# launch set; the skill each run's read tool read.
OPENED, READ = "scripts/octo-feather-handoff", ".agents/skills/herdr-comms/SKILL.md"


def world(s: Scratch, run: str) -> tuple[Path, Path]:
    """(the stored runs copied to a scratch qa dir, this kit cloned at RUN's kit commit)."""
    qa = s.root / "qa"
    shutil.copytree(FIX, qa)
    s.env["OCTO_FEATHER_QA_DIR"] = str(qa)
    sha = json.loads((qa / run / CASE / "result.json").read_text())["kit_sha"]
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


def no_record(s: Scratch) -> None:
    """RUN_A, stored before the open record: insufficient, naming the rerun, at its own kit."""
    _, r = world(s, RUN_A)
    out = verdict(s, r, RUN_A, 77)
    runs = "current/run-1, current/run-2, current/run-3"
    assert f"INSUFFICIENT {CASE}: stored PASS, run {RUN_A}" in out, out
    assert f"{runs}: no open record (stored before #1229): rerun" in out, out
    assert "fresh at HEAD" not in out, out
    assert "stale at HEAD" not in out, out


def opened(s: Scratch) -> None:
    """RUN_B fresh at K and at a head changing a file it never opened; insufficient at a head
    changing a file it opened outside the launch set, and at one adding an entry to a dir it
    listed, each named; a run's record not whole names its why."""
    qa, r = world(s, RUN_B)
    k = s.git(r, "rev-parse", "HEAD")
    assert f"PASS {CASE}: stored PASS, run {RUN_B}" in verdict(s, r, RUN_B, 0)
    commit(s, r, k, "docs/future.md", "changed\n")
    assert "; fresh at HEAD" in verdict(s, r, RUN_B, 0)
    commit(s, r, k, OPENED, (r / OPENED).read_text() + "# changed\n")
    out = verdict(s, r, RUN_B, 77)
    h = s.git(r, "rev-parse", "HEAD")[:12]
    assert f"stale at HEAD {h}: {OPENED} changed (opened by the run)" in out, out
    commit(s, r, k, "scripts/new-command", "new\n")
    assert "scripts/new-command added (listed by the run)" in verdict(s, r, RUN_B, 77)
    s.git(r, "reset", "-q", "--hard", k)
    sb = qa / RUN_B / CASE / "run-2" / "sandbox.json"
    rec = json.loads(sb.read_text())
    why = "inotify queue overflowed (IN_Q_OVERFLOW): opens lost"
    rec["opens"] = {"whole": False, "why": why}  # the derived record: not whole
    sb.write_text(json.dumps(rec))
    out = verdict(s, r, RUN_B, 77)
    assert f"run-2: open record not whole ({why}): rerun" in out, out


def mismatch(s: Scratch) -> None:
    """RUN_B's run-1 record without the skill its transcript shows the read tool reading: the
    cross-check refuses the pin, --verdict insufficient naming it, --evidence no pin line."""
    qa, r = world(s, RUN_B)
    rd = qa / RUN_B / CASE / "run-1"
    lines = (rd / "transcript.jsonl").read_text().splitlines()
    starts = [json.loads(ln) for ln in lines if '"tool_execution_start"' in ln]
    reads = [e["args"]["path"] for e in starts if e["toolName"] == "read"]
    assert any(p.endswith(f"/{READ}") for p in reads), reads
    shown = s.run([kit("octo-feather-qa"), "--analyze", str(qa / RUN_B), "--evidence"], cwd=r).out
    assert f"Pin: `octo-feather-qa --verdict {RUN_B}/{CASE}`" in shown.splitlines(), shown
    rec = json.loads((rd / "sandbox.json").read_text())
    rec["opens"]["files"].remove(READ)  # the derived mismatch: one read path dropped
    (rd / "sandbox.json").write_text(json.dumps(rec))
    out = verdict(s, r, RUN_B, 77)
    want = f"run-1: open record refused by the cross-check, not in it: {READ} (read): rerun"
    assert want in out, out
    shown = s.run([kit("octo-feather-qa"), "--analyze", str(qa / RUN_B), "--evidence"], cwd=r).out
    assert f"No pin: {want}" in shown.splitlines(), shown
    assert "Pin: `" not in shown, shown


def ran_mismatch(s: Scratch) -> None:
    """RUN_B's run-2 with one more Run record, of octo-feather-integrate (a tracked kit executable,
    no stand-in of the case), which its open record does not hold: the cross-check refuses the pin,
    --verdict insufficient naming the program and the kit file it resolves to."""
    qa, r = world(s, RUN_B)
    sb = qa / RUN_B / CASE / "run-2" / "sandbox.json"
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
    out = verdict(s, r, RUN_B, 77)
    want = (
        "run-2: open record refused by the cross-check, not in it: "
        "octo-feather-integrate (ran: scripts/octo-feather-integrate): rerun"
    )
    assert want in out, out


def windowed(qa: Path, run: str, calls: dict[str, dict[str, list[str]]]) -> None:
    """RUN's record in QA, sandbox.json opens, partitioned: each path in CALLS' windows only
    there, every other one outside (schema, Open record, Windows); files and dirs unchanged."""
    sb = qa / RUN_B / CASE / run / "sandbox.json"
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
    """RUN_B with windows: scripts/ listed only outside every call, so a head adding an entry to
    it stays fresh; scripts/octo-feather-handoff in run-1's first call: changed, stale naming that
    call and its command; scripts/ then listed by run-2's second call: an added entry stale,
    naming the dir, the call and its command."""
    qa, r = world(s, RUN_B)
    k = s.git(r, "rev-parse", "HEAD")
    first, second = "toolu_01DKX5UYzYKnV9sRzioQ9NvG", "toolu_01A45xPccrsCNmuqjzd8E91c"
    windowed(qa, "run-1", {first: {"files": [OPENED]}})
    windowed(qa, "run-2", {})
    windowed(qa, "run-3", {})
    commit(s, r, k, "scripts/new-command", "new\n")
    assert "; fresh at HEAD" in verdict(s, r, RUN_B, 0)
    commit(s, r, k, OPENED, (r / OPENED).read_text() + "# changed\n")
    got = json_verdict(s, r, RUN_B, 77)
    assert (got["verdict"], got["insufficient"]) == ("INSUFFICIENT", []), got
    (st,) = [x for x in got["stale"] if x["path"] == OPENED]
    assert st["reason"] == "changed (opened by the run)", st
    by_call = {w["call"]: w for w in st["windows"]}
    assert set(by_call) == {first, "outside"}, st  # run-2 and run-3 opened it outside
    assert by_call[first]["run"] == "run-1", st
    assert "octo-feather-handoff" in by_call[first]["command"], st
    assert by_call["outside"]["command"] is None, st
    windowed(qa, "run-2", {second: {"dirs": ["scripts/"]}})
    commit(s, r, k, "scripts/new-command", "new\n")
    assert "scripts/new-command added (listed by the run)" in verdict(s, r, RUN_B, 77)
    got = json_verdict(s, r, RUN_B, 77)
    (st,) = got["stale"]
    assert (st["path"], st["dir"]) == ("scripts/new-command", "scripts/"), st
    assert st["reason"] == "added (listed by the run)", st
    (w,) = st["windows"]
    assert (w["run"], w["call"]) == ("run-2", second), st
    cmd = "cd /tmp/qa-4e043b-1r2-524aplpi/repo; git log --oneline gh644"
    assert w["command"].startswith(cmd), w


def json_no_record(s: Scratch) -> None:
    """--verdict --json on RUN_A: its record, insufficient with the no-open-record reason."""
    _, r = world(s, RUN_A)
    got = json_verdict(s, r, RUN_A, 77)
    want = (f"{RUN_A}/{CASE}", "INSUFFICIENT", "PASS")
    assert (got["pin"], got["verdict"], got["stored"]) == want, got
    (why,) = got["insufficient"]
    assert why.endswith("no open record (stored before #1229): rerun"), got
    assert got["stale"] == [], got


if __name__ == "__main__":
    main(no_record, opened, mismatch, ran_mismatch, windows, json_no_record)
