"""The kit's gate as pytest items (#224): each check recipe the justfile lists in GATE_RECIPES, then each
tests/*.sh, run as a command by subprocess (docs/adr/0002); nothing here imports a kit script.

Run through `just check` or `just test [pytest args]`, which put the kit's commands on PATH and export
GATE_RECIPES. Items see TMPDIR as its real path (macOS: mktemp paths under the /var symlink would not
match the pwd -P paths tests compare them with). Items are pane-neutral (#493 AC6): none inherits the
variables a Herdr pane gives its shell (every HERDR_* one, as HERDR_SESSION names a named session) or the
route pi-role and herdr-spawn export to a pane, so a gate run in a pane of any session runs every item as
one outside Herdr does. A gate an item runs (a copy's `just check`) keeps its scratch roots in a factory dir under this
run's TMPDIR (OCTO_FEATHER_SCRATCH: scripts/octo-feather-scratch --help), so its sweep never reaches the box's other
runs. Items share one dir per gate run, GATE_RUN_DIR, where tests/lib/prepared.py prepares the
template installs several items repeat, once per run (pytest-xdist's documented "session fixture once" pattern: the
xdist workers' shared tmp dir, the parent of each worker's basetemp; pytest keeps its last 3 basetemps); an item run
through the qc capture gets none (its sandbox's /tmp is private) and prepares its own.
Each item's processes carry its name, GATE_ITEM (a recipe, or a tests/*.sh path), unless a gate this item runs
inside already set it: the coverage map of `just fast-map` files each process under the outermost item.
A tests/*.sh tagged with a criterion it proves carries one header line (its leading `#` lines) per criterion, `# criterion: <spec>#<anchor>`
(quality #qc-capture), collected here as pytest's own `criterion` marker; a claimed one runs through the qc capture
(tests/gate/conftest.py). A tests/*.sh end-to-end by its header (`# gate: e2e`, octo-feather-gate --help) is collected
with pytest's `e2e` marker (what it changes: conftest.py). An item exiting 77 (automake's skip status) is skipped, its output saying why.
"""
import os, pathlib, re, subprocess
from collections.abc import Callable

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
if "GATE_RECIPES" not in os.environ:
    raise pytest.UsageError("GATE_RECIPES is unset: run the gate through `just check` or `just test` (the justfile lists the recipes)")
RECIPES = os.environ["GATE_RECIPES"].split()
PANE = ("OCTO_FEATHER_PARENT", "OCTO_FEATHER_SESSION_ID", "OCTO_FEATHER_ROLE", "OCTO_FEATHER_SPEND_SPACE",
        "OCTO_FEATHER_OPERATING_MODEL",
        "OCTO_FEATHER_QC_CLAIMS", "OCTO_FEATHER_QC_CAPTURE_DIR")   # this run's capture (conftest.py): a nested gate captures nothing
SCRIPTS = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob("tests/*.sh"))
TAG = re.compile(r"# criterion: (\S+)")
SKIP = 77
E2E = "# gate: e2e"


def tagged(script: str) -> object:
    """SCRIPT as a pytest param, marked with each criterion its header (the leading `#` lines) tags it with, and e2e when
    the header says so (neither: unmarked)."""
    lines = (ROOT / script).read_text(errors="replace").splitlines()
    head = lines[: next((n for n, ln in enumerate(lines) if not ln.startswith("#")), len(lines))]
    ids = [m.group(1) for ln in head if (m := TAG.fullmatch(ln))]
    marks = [pytest.mark.criterion(*ids, source=script)] if ids else []
    return pytest.param(script, marks=[*marks, pytest.mark.e2e] if E2E in head else marks)


@pytest.fixture(scope="session")
def run_dir(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory) -> str:
    base = tmp_path_factory.getbasetemp()
    return str(base.parent if hasattr(request.config, "workerinput") else base)   # an xdist worker: the run's shared dir


def run(cmd: list[str], run_dir: str, item: str, qc_command: Callable[[list[str]], list[str]] | None = None) -> None:
    env = {k: v for k, v in os.environ.items() if not k.startswith("HERDR_") and k not in PANE}
    env["GATE_RUN_DIR"] = run_dir
    env.setdefault("GATE_ITEM", item)
    env["TMPDIR"] = os.path.realpath(os.environ.get("TMPDIR") or "/tmp")
    env["OCTO_FEATHER_SCRATCH"] = str(pathlib.Path(env["TMPDIR"], "scratch"))   # a gate an item runs: roots in this run's, swept there
    argv = qc_command(cmd) if qc_command else cmd
    if argv != cmd:   # a captured case runs alone in its qc sandbox, whose /tmp is private: it shares no run dir
        del env["GATE_RUN_DIR"]
    rc = subprocess.run(argv, cwd=ROOT, env=env).returncode
    if rc == SKIP:
        pytest.skip(f"{' '.join(cmd)} exited {SKIP}, skipped (why: its output, Captured stdout/stderr)")
    if rc != 0:
        pytest.fail(f"{' '.join(cmd)} exited {rc} (its output: Captured stdout/stderr below)", pytrace=False)


@pytest.mark.parametrize("recipe", RECIPES)
def test_recipe(recipe, run_dir: str):
    run(["just", recipe], run_dir, f"{recipe}")


@pytest.mark.parametrize("script", [tagged(s) for s in SCRIPTS])
def test_script(script: str, run_dir: str, qc_command: Callable[[list[str]], list[str]]) -> None:
    run([str(ROOT / script)], run_dir, f"{script}", qc_command)
