"""The scenarios of tests/gate/kit/test_template_languages.py (its items), this file their
command (testkit.main): the Python template's repo, made by `just new-repo python DEST
--no-spec-chat` offline, its packages from the uv cache (testkit/template.py).

Its own check-languages (#362, owner rulings #225, #261): each rule, broken once, fails it naming
the file and the fix: a tracked unknown file, a Go file (unmapped), a file a tool's own list
misses (an unattributed bash script, an extensionless Python script), an `env -S` shebang scc
cannot read, and ShellCheck's recipe out of the gate; one run, as each run asks ruff and
basedpyright for their file lists, the cost floor. Its two tiers (templates spec
#acceptance-fresh-fast, #acceptance-test-kinds, #acceptance-shared-fixture) and its starter
acceptance test (templates spec #acceptance-starter-acceptance-test), each with the gate's
static steps cut to ShellCheck's (Repo.gate_recipes); every real static step runs once, in
full_gate, the e2e item: the real tools (scc, ruff, basedpyright, shellcheck, import-linter)
passing a fresh repo. Its gate refusing a planted type error at `git commit` (templates spec
#acceptance-type-error) and a planted layer break at `just check` (#acceptance-layer-break):
type_error, layer_break. Its verify skill run end to end on the starter feature (templates spec
#acceptance-starter-verify): starter_verify. A recipe using no pinned tool making no mise call
(templates spec #acceptance-fresh-green, octo-feather #1920): no_mise_call.
"""

from __future__ import annotations

import os
import re
import shutil
from typing import TYPE_CHECKING

from testkit import Scratch, main
from testkit.template import Repo, plant_rules

if TYPE_CHECKING:
    from collections.abc import Callable

OTHER_T = "PASSED tests/integration/test_other.py::test_double"
INTEG = "PASSED tests/integration/test_cli.py::"
E2E = "tests/e2e/test_cli_e2e.py::test_installed_command_end_to_end"
TEST = "tests/e2e/test_cli_e2e.py"
FIXTURE = "shared fixture greetings.json: prepared once"
# Two workers: the shared fixture across xdist workers (a nested gate is otherwise -n 0, #208).
# pytest's own --color=no, so a CI forcing colour never splits the lines read here.
TWO = {"GATE_WORKERS": "2"}


def kinds(out: str) -> None:
    """OUT, a full tier run, shows each test kind and the shared fixture prepared once."""
    assert all(x in out for x in (INTEG, OTHER_T, E2E)), f"no test shown by kind: {out}"
    assert out.count(FIXTURE) == 1, f"the shared fixture not prepared exactly once: {out}"


def full_gate(s: Scratch) -> None:
    """The fresh repo's real full tier (just check): every static step, check-languages with
    them, passes with the real tools; one process (a nested gate's -n 0: the two workers' shared
    fixture is claims_gate's)."""
    r = Repo(s, "python")
    out = r.run(
        "just", "check-tests", "--testmon-noselect", "--color=no", env={"GATE_NESTED": "1"}
    ).out
    kinds(out)
    recipes = r.run("just", "--evaluate", "GATE_RECIPES").out.split()
    missing = [x for x in recipes if f"PASSED tests/test_gate.py::test_recipe[{x}]" not in out]
    assert not missing, f"static steps not passed: {missing}: {out}"


def rules(s: Scratch) -> None:
    r = Repo(s, "python")
    want = plant_rules(r)
    got = r.run("just", "check-languages", want=None)
    assert got.rc != 0, f"planted files passed: {got.out}"
    lines = got.out.splitlines()
    assert not [w for w in want if f"check-languages: {w}" not in lines], got.out


def claims_gate(s: Scratch) -> None:
    """The full tier told the starter claim (Repo.claims_gate), its run showing each kind and
    leaving one trend line, the command's (its steps the results lines'); then `just qc` judges
    the criterion from its record (Repo.qc_judges)."""
    r = Repo(s, "python")
    r.gate_recipes("check-scripts")
    uncoloured = {"PYTEST_ADDOPTS": "--color=no"}
    h = r.git("rev-parse", "HEAD")
    ran, rec = r.claims_gate(TEST, "octo-feather-gate", "full", env=TWO | uncoloured)
    kinds(ran.out)
    runs = r.trend()  # one writer per run: the command's line, pytest's own none
    assert [(x["tier"], x["exit"], x["head"], x.get("runner")) for x in runs] == [
        ("full", 0, h, "octo-feather-gate full")
    ], runs
    assert any(str(x.get("node", "")).startswith(TEST) for x in runs[0]["steps"]), runs
    r.qc_judges(rec, TEST)


def refusals(s: Scratch) -> None:
    r = Repo(s, "python")
    r.refuses_claims("just", "check-tests", "tests/e2e")


def type_error(s: Scratch) -> None:
    """The hook on, as `just setup` sets it (core.hooksPath), an implementer's `git commit` of a
    function returning a str where its signature says int is refused by the fast tier the hook
    runs, basedpyright naming the file and line, the commit not landed (HEAD unchanged, the change
    still staged). The gate's static steps cut to the type step (Repo.gate_recipes)."""
    r = Repo(s, "python")
    r.gate_recipes("check-types")
    r.git("config", "core.hooksPath", ".githooks")
    head = r.git("rev-parse", "HEAD")
    r.write("src/app/other.py", "def double(n: int) -> int:\n    return str(n * 2)\n")
    r.git("add", "-A")
    role = {"OCTO_FEATHER_ROLE": "implementer", "GATE_WORKERS": "0"}
    got = r.run("git", "commit", "-qm", "a type error", want=None, env=role)
    assert got.rc != 0, f"the commit of a type error went through: {got.out}"
    assert "just check-types exited 1" in got.out, f"not refused by the gate's type step: {got.out}"
    line = r"^\s*\S*/src/app/other\.py:2:\d+ - error: Type \"str\" is not assignable to return type"
    assert re.search(line, got.out, re.MULTILINE), f"no error naming the file and line: {got.out}"
    assert r.git("rev-parse", "HEAD") == head, "the refused commit landed"
    assert r.git("diff", "--cached", "--name-only") == "src/app/other.py", "the change was lost"


def layer_break(s: Scratch) -> None:
    """`just check` with app.core importing app.cli (the layers contract's forbidden direction; in
    a function, as a top-level one is circular at runtime) fails, import-linter naming the
    contract broken and the import. The gate's static steps cut to the import step
    (Repo.gate_recipes)."""
    r = Repo(s, "python")
    r.gate_recipes("check-imports")
    core = (r.dir / "src/app/core.py").read_text()
    run_cli = "\n\ndef run_cli() -> int:\n    from app.cli import main\n\n    return main()\n"
    r.write("src/app/core.py", core + run_cli)
    e = {"GATE_WORKERS": "0", "PYTEST_ADDOPTS": "--color=no"}
    got = r.run("just", "check", want=None, env=e)
    assert got.rc != 0, f"a layer break passed just check: {got.out}"
    assert "just check-imports exited 1" in got.out, f"not failed by the import step: {got.out}"
    assert "core never imports the CLI BROKEN" in got.out, f"the rule not named: {got.out}"
    assert re.search(r"^- app\.core -> app\.cli \(l\.\d+\)$", got.out, re.MULTILINE), got.out


def starter_verify(s: Scratch) -> None:
    """The new repo's verify-app launched (its setup, `uv sync --locked`, offline from the uv
    cache), its doctor passed, the hello drive's --json case passed, cleaned up, the evidence kept
    (Repo.starter_verify)."""
    Repo(s, "python").starter_verify(env={"UV_OFFLINE": "1"})


def lazy_path(r: Repo, *files: str) -> None:
    """In R, `just shell-files`, a recipe using no pinned tool, lists FILES and makes no mise call
    (each call logged by a stand-in mise first on PATH, which runs the real one); then
    `just check-scripts`, a recipe running a pinned tool (shellcheck), from a caller PATH with no
    shellcheck on it, passes, the lookup's mise calls logged: the stand-in sees them."""
    s = r.s
    real = shutil.which("mise", path=s.env["PATH"])
    assert real, "no mise: this case needs it"
    log, d = s.root / "mise-calls", s.root / "mise-logged"
    d.mkdir()
    (d / "mise").write_text(f'#!/bin/sh\necho "mise $*" >>"{log}"\nexec "{real}" "$@"\n')
    (d / "mise").chmod(0o755)
    s.without("shellcheck")
    s.env["PATH"] = f"{d}{os.pathsep}{s.env['PATH']}"
    got = r.run("just", "shell-files")
    assert got.out.splitlines() == list(files), f"just shell-files listed: {got.out}"
    assert not log.exists(), f"just shell-files called mise:\n{log.read_text()}"
    r.run("just", "check-scripts")
    assert log.exists(), "just check-scripts called no mise: the stand-in sees nothing"


def no_mise_call(s: Scratch) -> None:
    lazy_path(Repo(s, "python"), ".githooks/pre-commit")


def one_file(r: Repo) -> None:
    r.write("src/app/other.py", (r.dir / "src/app/other.py").read_text().replace("n * 2", "n + n"))


def justfile(r: Repo) -> None:
    r.write("justfile", (r.dir / "justfile").read_text() + "# changed\n")


def selector(r: Repo) -> None:
    r.write("scripts/fast-select", (r.dir / "scripts/fast-select").read_text() + "# changed\n")


# Each change since main, and the changed file just fast names as why it runs every integration
# test (None: only the second module's test).
CHANGES: dict[str, tuple[Callable[[Repo], None], str | None]] = {
    "one_file": (one_file, None),
    "justfile": (justfile, "justfile"),
    "selector": (selector, "scripts/fast-select"),
}


def fast(s: Scratch, which: str) -> None:
    """After one full tier (its coverage recorded), just fast after a one-file change runs only
    that module's test; after a justfile change (on its shared-machinery.txt), or one to only its
    selector script (listed too), every integration test, naming it; never an e2e test. One
    process (-n 0): the selection is pytest-testmon's, the workers' shared fixture claims_gate's."""
    r = Repo(s, "python", ran=True)
    change, why = CHANGES[which]
    change(r)
    out = r.run("just", "fast", "--color=no", env={"GATE_WORKERS": "0"}).out
    if why is None:
        assert INTEG not in out, f"a one-file change ran more than its test: {out}"
    else:
        named = f"fast: every integration test: {why} changed since main, on shared-machinery.txt"
        assert named in out, out
        assert INTEG in out, out
    assert OTHER_T in out, out
    assert E2E not in out, out


if __name__ == "__main__":
    main(
        full_gate,
        rules,
        claims_gate,
        refusals,
        fast,
        type_error,
        layer_break,
        starter_verify,
        no_mise_call,
    )
