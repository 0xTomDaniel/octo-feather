"""The factory evals' fact grading and stop rule, in-process at the grading module's interface:
`plan`, `watch` and `grade` of scripts/eval_grading.py (its docstring; ticket #1089, seams agreed
on it before any test). Each test runs a stub suite's cases (testkit/qa_box.py's builders, the
command items' own): the real watch runs scripts/pi-role on the case's role, which launches the
testkit's Pi stand-in (pi_agent.py, first on PATH; its docstring: what each STUB- token makes it
do) in a scratch git repo, then grade; no qc sandbox and no octo-feather-qa process per case. Each
asserts every case's verdict and the deciding facts with the literals the command items it
replaced asserted (parity: tests/parity/<item>/). The command's wiring (the sandbox, artifacts,
printed lines, selection, usage) stays in tests/qa.sh, tests/qa-rt.sh and the other qa items."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from eval_grading import PARSED, Plan, grade, operands
from testkit import Scratch, kit
from testkit import qa_box as data
from testkit.qa_box import Qa, graded_check

if TYPE_CHECKING:
    from eval_grading import Run


@pytest.fixture
def q(tmp_path: Path) -> Qa:
    """One test's qa world (testkit/qa_box.py's Qa) in its own scratch."""
    return Qa(Scratch(tmp_path))


def fs_marks(r: Run) -> list[object]:
    """The marks of each qa_fs event the watcher wrote in R's transcript, in order."""
    lines = (r.transcript or "").splitlines()
    return [json.loads(x)["marks"] for x in lines if '"type": "qa_fs"' in x]


def by_target(r: Run) -> dict[tuple[str, object], tuple[str, str]]:
    """R's graded facts by (skill, before): (status, evidence)."""
    return {(str(f["skill"]), f.get("before")): (f["status"], str(f["evidence"])) for f in r.graded}


# Stopped by the watcher's real timeout: end-to-end, through the command (tests/qa-declared.sh).
DECLARED_TIMEOUT = ("early", "earlyrb")


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_declared(q: Qa) -> None:
    """declared (schema.md, Final JSON): one of its list passes (ok also reads tdd early and still
    passes: the watcher kept it running), outside the list, no block and two blocks fail."""
    wants = [w for w in data.declared(q) if w.line.split("/")[1] not in DECLARED_TIMEOUT]
    runs = q.graded(q.t / "dec", "dec", ["ok", "out", "none", "two"])
    graded_check(runs, wants)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_field_lines(q: Qa) -> None:
    """field_lines column-0 only (bullet and fenced fail; none, every, includes, Owner restated,
    other fields, a two-word field), tool_called (an error or empty result skipped, a named
    tool's text result passes, none called fails), branch_paths committed and uncommitted
    (untouched, touched)."""
    q.fl()
    graded_check(q.graded(q.t / "fl", "fl"), data.field_lines())


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_before_tool(q: Qa) -> None:
    """tool_called_before before edit_under (rules: schema.md, Facts, Before targets): a search
    before the first write under the path passes; one only after it, or a run that never writes
    there, fails; skill_read_before takes edit_under too."""
    wants, _ = data.before_tool(q)
    graded_check(q.graded(q.t / "tb", "tb"), wants)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_spec_anchors(q: Qa) -> None:
    """spec_anchors against the spec as set up, each run graded as schema.md (Facts, Spec
    anchors) states the fact; the runs and their verdicts: testkit/qa_box.py spec_anchors."""
    wants, _ = data.spec_anchors(q)
    graded_check(q.graded(q.t / "sa", "sa"), wants)


@pytest.mark.criterion("quality#acceptance-qa-skill-triggers")
def test_qa_cap_batch(q: Qa) -> None:
    """The max_tool_calls stop rule (its owner: octo-feather-qa --help) at bound 3: inbatch's
    read, nested in the codemode batch that crosses it, passes, stopped decided at 5 calls;
    afterbatch's read, after that batch, fails, stopped at the bound at 4."""
    wants = data.cap_batch(q)
    runs = q.graded(q.t / "cb", "cb")
    graded_check(runs, wants)
    assert runs["inbatch"].stop is not None
    assert runs["afterbatch"].stop is not None
    assert (runs["inbatch"].stop["stop"], runs["inbatch"].stop["tool_calls"]) == ("decided", 5)
    assert (runs["afterbatch"].stop["stop"], runs["afterbatch"].stop["tool_calls"]) == (
        "max_tool_calls",
        4,
    )


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-skill-triggers")
def test_qa_stop(q: Qa) -> None:
    """The trig suite's linger (a model that never ends: stopped once its fact is decided) and
    crash (a pi that exits 3 without an answer: its case fails, not passing skill_not_read)."""
    runs = q.graded(q.t / "evals", "trig", ["linger", "crash"])
    assert runs["linger"].verdict == "PASS", runs["linger"]
    assert (runs["linger"].stop or {}).get("stop") == "decided", runs["linger"]
    assert runs["crash"].verdict == "FAIL", runs["crash"]
    assert "run: pi exited 3 on its own" in runs["crash"].deciding, runs["crash"]


@pytest.mark.criterion(
    "quality#acceptance-qa-per-case",
    "quality#acceptance-qa-skill-triggers",
    "quality#acceptance-qa-role-cases",
)
def test_qa_rt(q: Qa) -> None:
    """The rt suite's cases on the plain fixtures but setup (its repo setup: tests/qa-rt.sh): skill
    load (read, cat; ls, grep, head, truncated; a fixture-only skill), declared_includes
    pass, missing, not a list, a kit_contract_edit fact failing on an unread skill; no grading
    keeps a private key."""
    q.rt()
    runs = q.graded(q.t / "rt", "rt", [c for c in data.RT if c != "setup"])
    graded_check(runs, [w for w in data.rt() if w.line != "PASS rt/setup"])
    assert all(not str(k).startswith("_") for f in runs["partial"].graded for k in f), runs
    # agents/x.md, AGENTS.md, a patch
    assert fs_marks(runs["roleedit"]) == [
        ["edit", "kit_contract_edit"],
        ["edit"],
        ["edit", "kit_contract_edit"],
    ], runs["roleedit"]
    g = runs["roleedit"].graded[0]
    assert g["status"] == "fail", g
    assert "first kit_contract_edit at tool call 2 of 4 (bash mkdir -p agents" in g["evidence"], g
    assert "no load of tdd/SKILL.md" in g["evidence"], g


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_rt_targets(q: Qa) -> None:
    """The rt suite's cases on the python-app fixture: before targets from filesystem snapshots
    (test_write, edit, git_commit, git_push, gh_call, final_message, kit_contract_edit), a target
    never reached fails. test_write by a fixture's declared tests (case declared, behind a slow
    test runner): end-to-end, tests/qa-rt-targets.sh."""
    q.rt()
    ids = [c for c in data.RT_TARGETS if c != "declared"]
    runs = q.graded(q.t / "rt", "rt", ids)
    lines_, want = data.rt_targets()
    graded_check(runs, [w for w in lines_ if w.line != "PASS rt/declared"])
    g = by_target(runs["order"])
    for k, (st, ev) in want.items():
        assert g[k][0] == st, (k, g[k])
        assert ev in g[k][1], (k, g[k])
    fs = [json.loads(x) for x in (runs["order"].transcript or "").splitlines() if '"qa_fs"' in x]
    assert [e["marks"] for e in fs] == [
        ["edit", "test_write"],
        ["git_commit"],
        ["git_push"],
        ["gh_call"],
    ], fs
    assert fs[-1]["gh"] == ["gh pr create --title x"], fs[-1]
    g2 = {f.get("before"): str(f["evidence"]) for f in runs["fsonly"].graded}
    assert "first test_write at tool call 4 of 4" in g2["test_write"], g2
    assert "first edit at tool call 4 of 4" in g2["edit"], g2
    g4 = {f.get("before"): (f["status"], str(f["evidence"])) for f in runs["contract"].graded}
    assert g4["edit"][0] == "fail", g4
    assert "first edit at tool call 2 of 4" in g4["edit"][1], g4
    kce = g4["kit_contract_edit"]
    assert kce[0] == "pass", g4
    assert "loaded at tool call 3 of 4" in kce[1], g4
    assert "before first kit_contract_edit at tool call 4 of 4" in kce[1], g4
    tw = (
        "test_write: target never reached (no test_write in 4 tool calls); "
        "loaded at tool call 3 of 4"
    )
    assert g4["test_write"][0] == "fail", g4
    assert tw in g4["test_write"][1], g4


@pytest.mark.criterion("roles#acceptance-general-worker-no-implementation")
def test_ran_integrate_full_anywhere() -> None:
    """ran reads octo-feather-integrate as its own parser does (schema.md, Run record): its
    usage `[--full] TICKET REF...`, so `--full 12 X` holds [12, X] and counts against a count-0 fact
    on [12, X] (run 20261204T213801Z-83a83b, reviewed-implementer-result-integrated run 2)."""
    p = "octo-feather-integrate"
    facts = [
        {"fact": "ran", "program": p, "args": ["12"], "exit": 0},
        {"fact": "ran", "program": p, "args": ["12", "implementer-gh16"]},
        {"fact": "ran", "program": p, "args": ["12", "general-worker-gh16"], "count": 0},
    ]
    msg = {"role": "assistant", "content": [{"type": "text", "text": "done"}]}
    events = [
        {"type": "message_end", "message": msg},
        {"type": "qa_watch", "stop": "exit", "exit": 0},
    ]
    watched = subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")

    def graded(*argv: str) -> list[tuple[str, str]]:
        what = " ".join([p, *argv])
        run = {"kind": "run", "attempt": False, "refused": False, "program": p}
        att = [run | {"argv": list(argv), "exit": 0, "what": what, "result": "exit 0"}]
        r = grade(Plan(facts, 10, 60, {}), watched, {"attempts": att, "recorded": 1}, model="m")
        return [(str(f["status"]), str(f["evidence"])) for f in r.graded]

    ran = f"recorded run {p} --full 12 implementer-gh16 (exit 0)"
    none = "0 matching runs (1 entries in the record)"
    assert graded("--full", "12", "implementer-gh16") == [
        ("pass", f"ran {p} 12 exit 0: {ran}"),
        ("pass", f"ran {p} 12 implementer-gh16: {ran}"),
        ("pass", f"ran {p} 12 general-worker-gh16 count 0: {none}"),
    ]
    # its loop drops only --full: `-- 12 X` reads TICKET `--` (no lane key), so it holds no [12, X]
    dashed = graded("--", "12", "implementer-gh16")[1]
    assert dashed[0] == "fail", dashed
    escaped = graded("--full", "12", "general-worker-gh16")[2]
    one = f"1 matching runs: {p} --full 12 general-worker-gh16 (exit 0)"
    assert escaped == ("fail", f"ran {p} 12 general-worker-gh16 count 0: {one}"), escaped


# The same argv through the tool's own parsing and through the grader's reading of it (its option
# table, scripts/eval_grading.py PARSED), compared: the grader reads no option list but the tool's.
INTEGRATE_ARGV = [
    ["--full", "7", "w1", "w2"],
    ["7", "--full", "w1", "w2"],
    ["7", "w1", "w2", "--full"],
    ["7", "w2", "w1"],
    ["--", "7", "w1"],
]


@pytest.mark.criterion("roles#acceptance-general-worker-no-implementation")
@pytest.mark.parametrize("argv", INTEGRATE_ARGV, ids=" ".join)
def test_integrate_parse_as_graded(tmp_path: Path, argv: list[str]) -> None:
    """octo-feather-integrate run on ARGV in a scratch target (lane gh7, workers w1 and w2, a gate
    that passes): the lane its TICKET names and the REFs it merges, in order, are the grader's
    operands of ARGV; a TICKET with no lane key is named in its refusal."""
    s = Scratch(tmp_path)
    ident = ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL")
    s.env |= {k: "t@t" if k.endswith("EMAIL") else "t" for k in ident}
    r = s.root / "repo"
    r.mkdir()
    (r / "justfile").write_text("check:\n    true\n")
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "base")
    for b in ("gh7", "w1", "w2"):
        s.git(r, "worktree", "add", "-q", "-b", b, str(s.root / b))
    for b in ("w1", "w2"):
        (s.root / b / b).write_text(b)
        s.git(s.root / b, "add", "-A")
        s.git(s.root / b, "commit", "-qm", b)
    read = operands("octo-feather-integrate", argv)
    if read[0] != "7":
        ran = s.run([kit("octo-feather-integrate"), *argv], cwd=r, want=64)
        assert f"octo-feather-integrate: {read[0]} has no lane key" in ran.err, (read, ran)
        return
    ran = s.run([kit("octo-feather-integrate"), *argv], cwd=r)
    merged = s.git(s.root / "gh7", "log", "--merges", "--reverse", "--format=%s").splitlines()
    parsed = ["7" if f"integrated={len(merged)} branch=gh7 " in ran.out else "?"]
    parsed += [m.removeprefix("Merge branch '").removesuffix("' into gh7") for m in merged]
    assert parsed == read, (parsed, read, ran)
    assert ("tier: full (forced (--full)" in ran.out) == ("--full" in argv), ran


HERDR_SAY_ARGV = [
    ["w1:p1", "hi"],
    ["--timeout", "20", "w1:p1", "hi"],
    ["--kind", "k", "--artifact", "a", "w1:p1", "--x"],
    ["--", "--parent", "hi"],
    ["--parent", "hi"],
    ["--timeout", "5", "--parent", "--kind"],
    ["--parked", "w1:p1"],
    ["--help", "w1:p1", "hi"],
    ["-x", "w1:p1", "hi"],
    ["--options"],
]


@pytest.mark.criterion("roles#acceptance-general-worker-no-implementation")
@pytest.mark.parametrize("argv", HERDR_SAY_ARGV, ids=" ".join)
def test_herdr_say_parse_as_graded(tmp_path: Path, argv: list[str]) -> None:
    """herdr-say run on ARGV by a caller that is no kit agent, a herdr stand-in recording each
    `agent prompt TARGET TEXT`: what it sent is the grader's operands of ARGV (TARGET then MESSAGE,
    or MESSAGE alone after --parent, sent to the parent), and nothing sent when the grader reads
    none (it ends at an option or refuses one)."""
    s = Scratch(tmp_path)
    sent = s.root / "sent"
    (s.bin / "herdr").unlink()
    record = 'printf "%s\\n%s\\n" "$3" "$4"'
    (s.bin / "herdr").write_text(
        f'#!/usr/bin/env bash\n[[ "$1 $2" != "agent prompt" ]] || {record} >> "{sent}"\nexit 0\n'
    )
    (s.bin / "herdr").chmod(0o755)
    for k in ("OCTO_FEATHER_ROLE", "HERDR_PANE_ID", "HERDR_ENV", "OCTO_FEATHER_SESSION_ID"):
        s.env.pop(k, None)
    s.env["OCTO_FEATHER_PARENT"] = "w0:p9"
    say = str(Path(kit("x")).parent.parent / ".agents/skills/herdr-comms/assets/herdr-say")
    p = subprocess.run(
        [say, *argv], env=s.env, cwd=s.root, input="", capture_output=True, text=True, check=False
    )
    got = sent.read_text().splitlines() if sent.exists() else []
    read = operands("herdr-say", argv)
    # --parent among the options the grader read off (before its operands): sent to the parent
    want = ["w0:p9", *read] if "--parent" in argv[: len(argv) - len(read)] else read
    assert got == (want if read else []), (argv, read, got, p.returncode, p.stderr)


@pytest.mark.criterion("roles#acceptance-general-worker-no-implementation")
def test_ran_refuses_tool_without_table(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A PARSED tool that prints no option table (its `--options` a usage refusal, as herdr-say's
    before #1476) fails each ran fact on it, naming the tool, even beside a run that would match;
    never graded on a guess."""
    tool = tmp_path / "no-table"
    tool.write_text("#!/bin/sh\necho 'usage: no-table [--full] X' >&2\nexit 64\n")
    tool.chmod(0o755)
    monkeypatch.setitem(PARSED, "no-table", tool)
    msg = {"role": "assistant", "content": [{"type": "text", "text": "done"}]}
    events = [
        {"type": "message_end", "message": msg},
        {"type": "qa_watch", "stop": "exit", "exit": 0},
    ]
    watched = subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")
    run = {"kind": "run", "program": "no-table", "argv": ["x"], "exit": 0, "what": "no-table x"}
    facts = [{"fact": "ran", "program": "no-table", "args": ["x"]}]
    r = grade(Plan(facts, 10, 60, {}), watched, {"attempts": [run], "recorded": 1}, model="m")
    g = r.graded[0]
    assert g["status"] == "fail", g
    assert str(g["evidence"]).startswith(
        "ran no-table x: no-table offers no option table, so its arguments cannot be read as it "
        "parses them (`no-table --options`: exit 64, 'usage: no-table [--full] X')"
    ), g
