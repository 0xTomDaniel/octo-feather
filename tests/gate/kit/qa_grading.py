"""The scenarios of tests/gate/kit/test_qa_grading.py, this file their command (testkit.main), each
run through `case` (tests/gate/kit/conftest.py) so a claims gate captures it (quality spec
#qc-capture). The factory evals' fact grading and stop rule at the grading module's interface:
`plan`, `watch` and `grade` of scripts/eval_grading.py (its docstring; ticket #1089, seams agreed
on it before any test). Each scenario runs a stub suite's cases (testkit/qa_box.py's builders,
the command items' own): the real watch runs scripts/pi-role on the case's role, which launches
the testkit's Pi stand-in (pi_agent.py, first on PATH; its docstring: what each STUB- token makes
it do) in a scratch git repo, then grade; no qc sandbox and no octo-feather-qa process per case.
Each asserts every case's verdict and the deciding facts with the literals the command items it
replaced asserted (parity: tests/parity/<item>/). The command's wiring (the sandbox, artifacts,
printed lines, selection, usage) stays in tests/qa.sh, tests/qa-rt.sh and the other qa items."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from testkit import Scratch, main
from testkit import qa_box as data
from testkit.qa_box import Qa, graded_check

if TYPE_CHECKING:
    from eval_grading import Run


def fs_marks(r: Run) -> list[object]:
    """The marks of each qa_fs event the watcher wrote in R's transcript, in order."""
    lines = (r.transcript or "").splitlines()
    return [json.loads(x)["marks"] for x in lines if '"type": "qa_fs"' in x]


def by_target(r: Run) -> dict[tuple[str, object], tuple[str, str]]:
    """R's graded facts by (skill, before): (status, evidence)."""
    return {(str(f["skill"]), f.get("before")): (f["status"], str(f["evidence"])) for f in r.graded}


# Stopped by the watcher's real timeout: end-to-end, through the command (tests/qa-declared.sh).
DECLARED_TIMEOUT = ("early", "earlyrb")


def qa_declared(s: Scratch) -> None:
    """declared (schema.md, Final JSON): one of its list passes (ok also reads tdd early and still
    passes: the watcher kept it running), outside the list, no block and two blocks fail."""
    q = Qa(s)
    wants = [w for w in data.declared(q) if w.line.split("/")[1] not in DECLARED_TIMEOUT]
    runs = q.graded(q.t / "dec", "dec", ["ok", "out", "none", "two"])
    graded_check(runs, wants)


def qa_field_lines(s: Scratch) -> None:
    """field_lines column-0 only (bullet and fenced fail; none, every, includes, Owner restated,
    other fields, a two-word field), tool_called (an error or empty result skipped, a named
    tool's text result passes, none called fails), branch_paths committed and uncommitted
    (untouched, touched)."""
    q = Qa(s)
    q.fl()
    graded_check(q.graded(q.t / "fl", "fl"), data.field_lines())


def qa_before_tool(s: Scratch) -> None:
    """tool_called_before before edit_under (rules: schema.md, Facts, Before targets): a search
    before the first write under the path passes; one only after it, or a run that never writes
    there, fails; skill_read_before takes edit_under too."""
    q = Qa(s)
    wants, _ = data.before_tool(q)
    graded_check(q.graded(q.t / "tb", "tb"), wants)


def qa_spec_anchors(s: Scratch) -> None:
    """spec_anchors against the spec as set up, each run graded as schema.md (Facts, Spec
    anchors) states the fact; the runs and their verdicts: testkit/qa_box.py spec_anchors."""
    q = Qa(s)
    wants, _ = data.spec_anchors(q)
    graded_check(q.graded(q.t / "sa", "sa"), wants)


def qa_cap_batch(s: Scratch) -> None:
    """The max_tool_calls stop rule (its owner: octo-feather-qa --help) at bound 3: inbatch's
    read, nested in the codemode batch that crosses it, passes, stopped decided at 5 calls;
    afterbatch's read, after that batch, fails, stopped at the bound at 4."""
    q = Qa(s)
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


def qa_stop(s: Scratch) -> None:
    """The trig suite's linger (a model that never ends: stopped once its fact is decided) and
    crash (a pi that exits 3 without an answer: its case fails, not passing skill_not_read)."""
    q = Qa(s)
    runs = q.graded(q.t / "evals", "trig", ["linger", "crash"])
    assert runs["linger"].verdict == "PASS", runs["linger"]
    assert (runs["linger"].stop or {}).get("stop") == "decided", runs["linger"]
    assert runs["crash"].verdict == "FAIL", runs["crash"]
    assert "run: pi exited 3 on its own" in runs["crash"].deciding, runs["crash"]


def qa_rt(s: Scratch) -> None:
    """The rt suite's cases on the plain fixtures but setup (its repo setup: tests/qa-rt.sh): skill
    load (read, cat; ls, grep, head, truncated; a fixture-only skill), declared_includes
    pass, missing, not a list, a kit_contract_edit fact failing on an unread skill; no grading
    keeps a private key."""
    q = Qa(s)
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


def qa_rt_targets(s: Scratch) -> None:
    """The rt suite's cases on the python-app fixture: before targets from filesystem snapshots
    (test_write, edit, git_commit, git_push, gh_call, final_message, kit_contract_edit), a target
    never reached fails. test_write by a fixture's declared tests (case declared, behind a slow
    test runner): end-to-end, tests/qa-rt-targets.sh."""
    q = Qa(s)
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


if __name__ == "__main__":
    main(
        qa_declared,
        qa_field_lines,
        qa_before_tool,
        qa_spec_anchors,
        qa_cap_batch,
        qa_stop,
        qa_rt,
        qa_rt_targets,
    )
