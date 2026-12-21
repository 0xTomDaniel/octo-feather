"""One JSON trend line per pytest run, written from the run's junit xml (#201, #224).

Copyable unchanged into any repo whose pytest writes junit xml (--junitxml): it names no
repo path. After the run, it appends one line to check-runs.jsonl in the state dir: the
output of `octo-feather-state` when that command is on PATH, else
${XDG_STATE_HOME:-~/.local/state}/octo-feather. Fields: start (UTC), repo (git top level
of the working dir), head, total_s (the run's elapsed wall seconds: the junit testsuite time,
which pytest's junitxml measures on the controller from session start; never a sum of item
times), exit, tier (`full` only when the invocation narrowed nothing: no paths or node ids, so pytest
ran its configured testpaths, and no -k, -m, --lf, --sw, --deselect, --ignore or --ignore-glob, and
the gate's static steps ran: when the root's justfile declares GATE_RECIPES (each a test item), the
run's GATE_RECIPES is that value, so a bare pytest, which skips them, is no full run; and the run was not stopped
early: -x, --maxfail, or a red static check ending it (session.shouldfail or shouldstop set); else `subset`),
steps (name, node: its pytest node id, seconds, result: ok, FAIL, ERROR or skipped, cpu_s: below), one per junit
testcase (under xdist their seconds overlap, so their sum exceeds total_s), load1_start and load1_end (the box's
1-minute load average when the session starts and when it ends, null where the OS has none: a slow run told apart from
a heavy one). A missing junit file or an unwritable state dir is a
warning on stderr, never a failure: the trend line never changes the run's exit status. One writer per run: with
GATE_RESULTS set (below) the run is under the kit's `octo-feather-gate full`, which writes that run's line from its
results lines, so this file writes none; outside it (just fast, a bare pytest) this line as above.

Also copyable unchanged: longest items first (#618; gate-time discipline: quality spec #test-kinds). The run reads
this repo's trend lines (repo the same git top level) once, on the controller, before any item runs: each item's
wall seconds on the last line that has its node id (a step's node; on a line before node ids, its name, the junit
testcase name, pytest's item name). With no line of its own (a fresh worktree), the lines of the same repository's
other worktrees (`git worktree list`) stand in, read the same way (#1202). Items with a
record are reordered among their own places, longest first (ties keep collection order); an item with none keeps
its place; no history at all leaves collection order. xdist workers get the controller's read (pytest_configure_node),
so every worker collects the same order. Under xdist's --dist load (the default with -n) the run deals the order out
one item per worker per round, two rounds, then one item to each worker as it finishes one (xdist runs an item once
it holds the next, so each worker holds two): the longest items start first, on different workers. Why not prior
art: xdist 3.8.0 hands items out in collection order; its load mode sends each worker a run of consecutive items
first (two, or a quarter of its share), so a sort alone would queue the longest items on one worker; worksteal
first splits the whole order into one consecutive block per worker and steals only from a queue's tail, so neither
alone ends the tail. pytest-slow-first 1.0.3 (2024) and pytest-slowest-first 0.2.0 sort from their own duration
file and leave the dealing to xdist; pytest-timing 0.4.0 (--timing-schedule) plans from its own JSON and puts
unknown items at the mean. Each is a second duration store beside the trend file, none matches on repo, and none
keeps an unknown item's place: so a sort here and a scheduler on xdist's own pytest_xdist_make_scheduler hook.

Also copyable unchanged: each item's CPU seconds (what the run must show: quality spec #acceptance-test-cpu-shown), cpu_s:
user and system CPU of the process running the item (an xdist worker, or pytest itself) and of every process it started
and waited for (RUSAGE_CHILDREN: a grandchild counts once each process between waited for it; a process left running,
or whose parent exited without waiting, does not), from its setup to its teardown, carried to the controller and the
junit xml as the item's cpu_s property. Shared set-up is billed to its own line, never to the item that builds it first
(#687): while an item runs, GATE_SHARED_CPU names a file; a process that builds state the run's items share appends
one JSON line there, {"line": NAME, "cpu_s": its CPU building it}; the item's cpu_s leaves that out, and the item's
cpu_shared property ({NAME: seconds}, JSON; the trend step's cpu_shared) carries it. After the run the controller
shows each item's CPU and wall seconds, each shared line, and names each item over test_cpu_seconds in the root's
gate-budget.toml (its form: octo-feather-lane --help, report) but one carrying pytest's `e2e` marker (quality spec
#acceptance-test-cpu-budget); an entry of its [test_cpu_seconds_for] table (one exact pytest node id = seconds, never a
file) is the budget of the item it names instead, each such item run named with it (`cpu budget: <s> for <node>
(gate-budget.toml test_cpu_seconds_for)`); an entry that is not one (a key without `<file>::<test>`, a value not a
number > 0) is named and fails the run, every other item judged as ever. An item over its budget the change adds or
changes (since the merge base with the default branch), as `octo-feather-gate changed` (when on PATH) names one, is measured again once, alone: after the run, in a
pytest of its own (-n 0 under xdist) from the same root and environment, GATE_CPU_AGAIN set there so it judges
nothing and writes no trend line (one line per run). Over again (or no CPU measured), it fails the run, named with both CPU times and the budget; under, the run
passes and names it over once, with both. One unchanged is reported only, as is a shared line; no item over the
budget, no second run. Stdlib getrusage, not a plugin: pytest-monitor (last release
2023) measures the pytest process only, into its own sqlite, without xdist; pytest-timing (0.4.0, 2026) records each
test's CPU with its live subprocesses under xdist, but its only budget (`pytest-timing compare`) caps a common test's
increase over a baseline run, never an added test, with no absolute or per-node budget and no run alone again.

Also copyable unchanged: every item runs with an empty scratch XDG_CONFIG_HOME, never the caller's (CONFIG_HOME).

Also copyable unchanged: the runner's two hooks of the qc capture (quality spec #qc-capture), the names the repo's
qc.toml [capture] declares; the kit's `octo-feather-gate full` sets both around the full gate and does the rest (the
claims, the plan, the store: `octo-feather-gate --help`, full). A test carries pytest's `criterion` marker,
`@pytest.mark.criterion("<spec>#<anchor>", ..., source=PATH)`, and runs its command through the fixture qc_command.
GATE_CASE_PREFIX, set and not empty: qc_command puts its words, then the case id (the item's node id) before the
command, for every item (the prefix runs a case it was not asked for unchanged). GATE_RESULTS=FILE: the controller
appends one JSON line per case it ran as its teardown is reported: case, outcome (its setup, call and teardown reports
to one: _outcome), why, seconds, output, and as extra fields test (the marker's source, on a tagged case), node,
cpu_s and cpu_shared. OCTO_FEATHER_QC_CLAIMS set with neither variable (a bare run told the claims, which would record
nothing) is refused before any test runs, naming `octo-feather-gate full`.
OCTO_FEATHER_QC_TAGS=FILE (octo-feather-qc, with --collect-only): the collecting process writes every tagged
case and its criteria there as JSON, so qc knows exactly which criteria a test carries; such a run adds no trend line.
OCTO_FEATHER_GATE_ITEMS=FILE (octo-feather-gate select, with --collect-only): the collecting process writes every
collected item there as JSON, {node id: {"e2e": whether it carries pytest's e2e marker}}, so one collection names the
items and their tier.
"""
import datetime, functools, json, math, os, re, shutil, subprocess, sys, tempfile
try:
    import resource
except ImportError:   # not POSIX: no CPU measure
    resource = None
try:
    import tomllib
except ImportError:   # before Python 3.11: no per-test CPU budget read
    tomllib = None
from collections.abc import Callable, Generator
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol, cast
import xml.etree.ElementTree as ET

import pytest

if TYPE_CHECKING:
    from xdist.remote import Producer  # pyright: ignore[reportMissingTypeStubs]

TREND = "check-runs.jsonl"
CLAIMS = "OCTO_FEATHER_QC_CLAIMS"
PREFIX, RESULTS = "GATE_CASE_PREFIX", "GATE_RESULTS"   # the two hooks (this file's docstring; qc.toml [capture])
SOURCE = "source"   # a tagged case's test file, its criterion marker's source (a results line's test)
TAGS = "OCTO_FEATHER_QC_TAGS"
ITEMS = "OCTO_FEATHER_GATE_ITEMS"
CPU = "cpu_s"
NODE = "node"   # a step's pytest node id, unique where its junit name is not
BUDGET, BUDGET_KEY, BUDGET_FOR = "gate-budget.toml", "test_cpu_seconds", "test_cpu_seconds_for"
AGAIN = "GATE_CPU_AGAIN"   # set in the run that measures a changed over-budget item again alone
SHARED, SHARED_PROP = "GATE_SHARED_CPU", "cpu_shared"   # shared set-up's own CPU lines (this file's docstring)
LAST = "octo_feather_last_seconds"   # the controller's read, in each xdist worker's workerinput
_LAST = pytest.StashKey[dict[str, float]]()
_LOAD_START = pytest.StashKey["float | None"]()


def _git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True)
    except OSError:
        return None
    return (r.stdout.strip() or None) if r.returncode == 0 else None


def _state_dir():
    if shutil.which("octo-feather-state"):
        r = subprocess.run(["octo-feather-state"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
    return os.path.join(base, "octo-feather")


def _result(case):
    for tag, result in (("failure", "FAIL"), ("error", "ERROR"), ("skipped", "skipped")):
        if case.find(tag) is not None:
            return result
    return "ok"


@functools.cache
def _static_short(root: Path) -> bool:
    """True when this run lacks some of the gate's static steps: ROOT's justfile declares GATE_RECIPES (from just's own
    --dump) and this run's environment does not hold exactly that literal value; a justfile just cannot read, or a
    value that is no string literal, is unknown, so short."""
    try:
        p = subprocess.run(["just", "--dump", "--dump-format", "json"], cwd=root, capture_output=True, text=True)
    except OSError:
        return any((root / n).is_file() for n in ("justfile", "Justfile", ".justfile"))
    if p.returncode:
        return "No justfile found" not in p.stderr
    declared = json.loads(p.stdout).get("assignments", {}).get("GATE_RECIPES")
    return declared is not None and declared.get("value") != os.environ.get("GATE_RECIPES")


def _tier(config: pytest.Config) -> str:
    o = config.option
    narrowed = (config.args_source == pytest.Config.ArgsSource.ARGS, o.keyword, o.markexpr, getattr(o, "lf", False),
                getattr(o, "stepwise", False), o.deselect, o.ignore, o.ignore_glob)
    return "subset" if any(narrowed) or _static_short(config.rootpath) else "full"


def _entry(xml_path, status, tier: str):
    suite = ET.parse(xml_path).getroot()
    suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
    start = datetime.datetime.fromisoformat(suite.get("timestamp")).astimezone(datetime.timezone.utc)
    return {"start": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "repo": _git("rev-parse", "--show-toplevel") or os.getcwd(),
            "head": _git("rev-parse", "HEAD"), "total_s": round(float(suite.get("time")), 3), "exit": int(status),
            "tier": tier, "steps": [{"name": c.get("name"), **_node(c), "seconds": round(float(c.get("time") or 0), 3), "result": _result(c), **_cpu_s(c), **_cpu_shared(c)}
                      for c in suite.iter("testcase")]}


def _load1() -> float | None:
    try:
        return round(os.getloadavg()[0], 2)
    except (OSError, AttributeError):   # no load average on this OS
        return None


_REPO = re.compile(r'"repo":("(?:[^"\\]|\\.)*")')   # a trend line's repo, as _entry writes it


def _last_seconds() -> dict[str, float]:
    """Each item's wall seconds on the last trend line of this repo that names it; with no line of this repo, on the
    last line naming it of another worktree of the same repository ({} without either)."""
    repo = _git("rev-parse", "--show-toplevel") or os.getcwd()
    listed = (_git("worktree", "list", "--porcelain", "-z") or "").split("\0")
    others = {w.removeprefix("worktree ") for w in listed if w.startswith("worktree ")} - {repo}
    last: dict[str, float] = {}
    theirs: dict[str, float] = {}
    try:
        with open(os.path.join(_state_dir(), TREND)) as f:
            for line in f:
                m = _REPO.search(line)   # lines of other repos skip the parse
                try:   # a line not of the runner's form: skipped from its first bad field
                    named = json.loads(m.group(1)) if m else None
                    into = last if named == repo else theirs if named in others else None
                    if into is None:
                        continue
                    d: Any = json.loads(line)
                    if d["repo"] == named:
                        for s in d["steps"]:
                            into[str(s.get(NODE) or s["name"])] = float(s["seconds"])
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        return {}
    return last or theirs


def _longest_first(items: list[pytest.Item], last: dict[str, float]) -> None:
    def seconds(i: pytest.Item) -> float | None:   # by node id, else by name (a line before node ids)
        return last.get(i.nodeid, last.get(i.name))

    places = [n for n, i in enumerate(items) if seconds(i) is not None]
    for n, i in zip(places, sorted((items[n] for n in places), key=lambda i: -(seconds(i) or 0)), strict=True):
        items[n] = i


class _Node(Protocol):   # what pytest_configure_node reads of xdist's WorkerController
    workerinput: dict[str, object]
    config: pytest.Config


@pytest.hookimpl(optionalhook=True)   # xdist's: each worker sorts from the controller's read
def pytest_configure_node(node: _Node) -> None:
    node.workerinput[LAST] = node.config.stash.get(_LAST, None) or {}


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_make_scheduler(config: pytest.Config, log: "Producer | None") -> object:
    """--dist load, dealt out one item per worker per round (this file's docstring); any other mode: xdist's own."""
    if config.getoption("dist") != "load":
        return None
    from xdist.scheduler import LoadScheduling  # noqa: PLC0415  # pyright: ignore[reportMissingTypeStubs]  # xdist only here: the file runs without it

    class Dealt(LoadScheduling):
        def __init__(self, config: pytest.Config, log: "Producer | None") -> None:
            super().__init__(config, log)
            self.maxschedchunk = self.maxschedchunk or 1   # after the deal, one item at a time

        def schedule(self) -> None:
            if self.collection is not None or not self._check_nodes_have_same_collection():
                return super().schedule()
            self.collection = next(iter(self.node2collection.values()))
            self.pending[:] = range(len(self.collection))
            for _ in range(2):
                for node in self.nodes:
                    self._send_tests(node, 1)
            if not self.pending:
                for node in self.nodes:
                    node.shutdown()
            return None

    return Dealt(config, log)


def pytest_sessionstart(session: pytest.Session) -> None:
    session.config.stash[_LOAD_START] = _load1()


def _node(case: ET.Element) -> dict[str, str]:
    p = case.find(f"properties/property[@name='{NODE}']")
    return {} if p is None else {NODE: str(p.get("value"))}


def _cpu_s(case: ET.Element) -> dict[str, float]:
    p = case.find(f"properties/property[@name='{CPU}']")
    return {} if p is None else {CPU: float(p.get("value") or 0)}


def _cpu_shared(case: ET.Element) -> dict[str, object]:
    p = case.find(f"properties/property[@name='{SHARED_PROP}']")
    return {} if p is None else {SHARED_PROP: json.loads(p.get("value") or "{}")}


_COLLECT_ONLY: list[bool] = []   # non-empty in a --collect-only run: no tests ran, so no trend line


# The caller's git commit identity, which a role's pane carries (pi-role) and CI's runner never does: dropped for every
# item (xdist workers and the commands items run inherit this), so a test that commits sets its own and a local run
# fails as CI would (lanes #546, #1266, #1519 each went green here and red in CI).
CALLER_IDENTITY = ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL")
# The caller's user config folder, where a box keeps its own settings, as octo-feather's role overlays and box.toml
# (roles spec, role-overlay). Every item runs with an empty scratch one instead, made by the controller before any worker
# starts (workers and the commands items run inherit it) and removed after the run, so no box's settings change a
# gate result.
CONFIG_HOME = "XDG_CONFIG_HOME"


def pytest_configure(config: pytest.Config) -> None:
    for k in CALLER_IDENTITY:
        os.environ.pop(k, None)
    if not hasattr(config, "workerinput"):
        scratch = tempfile.mkdtemp(prefix="gate-config-")
        os.environ[CONFIG_HOME] = scratch
        config.add_cleanup(functools.partial(shutil.rmtree, scratch, ignore_errors=True))
    if config.getoption("collectonly"):
        _COLLECT_ONLY.append(True)
    config.addinivalue_line("markers", "criterion(*ids, source=None): the acceptance criteria (<spec>#<anchor>) this "
                            "test proves; source: the test's file when the item runs another one (quality #qc-capture)")
    config.addinivalue_line("markers", "e2e: an end-to-end test (its CPU: this file's docstring)")
    if not hasattr(config, "workerinput") and not _COLLECT_ONLY:
        config.pluginmanager.register(_CpuShown(config.rootpath), "cpu-shown")
    if not hasattr(config, "workerinput"):
        config.stash[_LAST] = _last_seconds()
    if hasattr(config, "workerinput") or _COLLECT_ONLY:
        return
    if CLAIMS in os.environ and not (os.environ.get(PREFIX) or os.environ.get(RESULTS)):
        msg = (f"{CLAIMS} needs the full gate run through the kit's octo-feather-gate full, which arranges the claims' "
               "capture (octo-feather-gate --help, full); told the claims, this run would record none; run "
               "octo-feather-gate full, or unset them; nothing ran")
        raise pytest.UsageError(msg)
    if out := os.environ.get(RESULTS):
        config.pluginmanager.register(_Results(Path(out)), "gate-results")


def _tags(item: pytest.Item) -> list[str]:
    return [str(c) for m in item.iter_markers("criterion") for c in m.args]


def _source(item: pytest.Item) -> str:
    for m in item.iter_markers("criterion"):
        if m.kwargs.get("source"):
            return str(m.kwargs["source"])
    return item.location[0]


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    given: dict[str, Any] = getattr(config, "workerinput", {})   # an xdist worker's: the controller's read
    _longest_first(items, given.get(LAST) or config.stash.get(_LAST, None) or {})
    if tags := os.environ.get(TAGS):
        Path(tags).write_text(json.dumps({i.nodeid: _tags(i) for i in items if _tags(i)}))
    if listed := os.environ.get(ITEMS):
        Path(listed).write_text(json.dumps({i.nodeid: {"e2e": i.get_closest_marker("e2e") is not None} for i in items}))


@pytest.fixture
def qc_command(request: pytest.FixtureRequest) -> Callable[[list[str]], list[str]]:
    """A function giving the command this item runs: GATE_CASE_PREFIX's words, the item's node id, then the command,
    when that prefix is set and not empty; else the command itself."""
    item = cast("pytest.Item", request.node)  # pyright: ignore[reportUnknownMemberType]  # pytest leaves node unannotated
    prefix = os.environ.get(PREFIX, "").split()   # its words, as sh splits an unquoted variable
    return (lambda cmd: [*prefix, item.nodeid, *cmd]) if prefix else (lambda cmd: cmd)


def _outcome(phases: dict[str, dict[str, str]]) -> tuple[str, str]:
    """One case's outcome from its pytest reports (setup, call, teardown): passed, failed, skipped or error, and why."""
    out = {w: p["outcome"] for w, p in phases.items()}
    why = {w: p["why"].strip() for w, p in phases.items()}
    if skipped := next((w for w in ("setup", "call") if out.get(w) == "skipped"), ""):
        return "skipped", (why[skipped].splitlines() or ["skipped"])[-1]
    for bad, because in (
        (out.get("setup") == "failed", f"setup failed: {why.get('setup', '')[-300:]}"),
        ("call" not in out, "its test body never reported"),
        (out.get("teardown") == "failed", f"teardown failed: {why.get('teardown', '')[-300:]}"),
    ):
        if bad:
            return "error", because
    return out["call"], "" if out["call"] == "passed" else why["call"][-300:]


class _Results:
    """The controller's side of the results hook: each case's reports as pytest (or xdist, from its workers) hands them
    over, one line appended to FILE once its teardown is reported (this file's docstring)."""

    def __init__(self, out: Path) -> None:
        self.out = out
        self.reports: dict[str, dict[str, Any]] = {}

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        r = self.reports.setdefault(report.nodeid, {"phases": {}, "output": "", "seconds": 0.0})
        why = report.longreprtext if report.outcome != "passed" else ""
        r["phases"][report.when] = {"outcome": report.outcome, "why": why[-2000:]}
        r["seconds"] = round(r["seconds"] + report.duration, 3)
        if report.when == "call" or report.outcome != "passed":
            r["output"] = "".join(f"--- {name} ---\n{body}" for name, body in report.sections)
        if report.when != "teardown":
            return
        outcome, why = _outcome(self.reports.pop(report.nodeid)["phases"])
        props = dict(report.user_properties)
        extra = {k: props[k] for k in (NODE, CPU) if k in props}
        if SHARED_PROP in props:
            extra[SHARED_PROP] = json.loads(str(props[SHARED_PROP]))
        line = {"case": report.nodeid, "outcome": outcome, "why": why, "seconds": r["seconds"], "output": r["output"],
                **({"test": props[SOURCE]} if SOURCE in props else {}), **extra}
        with self.out.open("a") as f:
            f.write(json.dumps(line) + "\n")



def _cpu() -> float:
    if resource is None:
        return 0.0
    s, c = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return s.ru_utime + s.ru_stime + c.ru_utime + c.ru_stime


_CPU_START = pytest.StashKey[float]()
_SHARED_FILE = pytest.StashKey[str]()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item: pytest.Item) -> Generator[None, object, object]:
    item.stash[_CPU_START] = _cpu()   # in the process running the item: an xdist worker runs one item at a time
    fd, path = tempfile.mkstemp(prefix="shared-cpu-")
    os.close(fd)
    item.stash[_SHARED_FILE], was = path, os.environ.get(SHARED)
    os.environ[SHARED] = path
    try:
        return (yield)
    finally:
        Path(path).unlink()
        if was is None:
            del os.environ[SHARED]
        else:
            os.environ[SHARED] = was


def _shared(path: str) -> dict[str, float]:
    """The shared lines an item's processes billed (this file's docstring); a line not of that form is skipped."""
    out: dict[str, float] = {}
    try:
        rows = Path(path).read_text().splitlines()
    except OSError:
        return out
    for line, cpu in filter(None, map(_shared_row, rows)):
        out[line] = out.get(line, 0.0) + cpu
    return out


def _shared_row(row: str) -> tuple[str, float] | None:
    try:
        d: Any = json.loads(row)
        return str(d["line"]), float(d["cpu_s"])
    except (ValueError, KeyError, TypeError):
        return None


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Generator[None, object, object]:
    if call.when == "teardown":   # before its report copies them
        item.user_properties.append((NODE, item.nodeid))
        if _tags(item):
            item.user_properties.append((SOURCE, _source(item)))
        if resource is not None and _CPU_START in item.stash:
            shared = _shared(item.stash[_SHARED_FILE]) if _SHARED_FILE in item.stash else {}
            own = _cpu() - item.stash[_CPU_START] - sum(shared.values())
            item.user_properties.append((CPU, round(max(own, 0.0), 3)))
            if shared:
                item.user_properties.append((SHARED_PROP, json.dumps({k: round(v, 3) for k, v in shared.items()})))
    return (yield)


def _secs(x: float) -> str:
    return f"{round(x, 3):g}s"


class _CpuShown:
    """The controller's side of the CPU measure (this file's docstring)."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.items: dict[str, dict[str, Any]] = {}
        self.shared: list[tuple[str, float, str]] = []   # (line, CPU seconds, the item that built it)
        self.again_cpu: dict[str, float | None] = {}   # each changed item over the budget: its CPU run again alone
        self.failing: list[str] = []   # changed items over the budget twice: the run fails
        self.changed_why = ""
        (b, why), (named, bad) = self.budget(), self.budget_for()
        self.invalid = [] if os.environ.get(AGAIN) else bad   # a run measuring one item again judges nothing
        self.budgets: tuple[float | None, dict[str, float], str] = (b, named, why)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        r = self.items.setdefault(report.nodeid, {"wall": 0.0, "cpu": None, "e2e": bool(report.keywords.get("e2e"))})
        r["wall"] += report.duration
        for k, v in report.user_properties:
            if k == CPU and report.when == "teardown" and isinstance(v, (int, float)):
                r["cpu"] = float(v)
            if k == SHARED_PROP and report.when == "teardown" and isinstance(v, str):
                self.shared += [(line, float(s), report.nodeid) for line, s in json.loads(v).items()]

    def over(self) -> list[tuple[str, dict[str, Any]]]:
        return [] if self.budgets[0] is None else [(n, r) for n, r in self.items.items()
                                                   if r["cpu"] is not None and not r["e2e"] and r["cpu"] > self.limit(n)[0]]

    def limit(self, node: str) -> tuple[float, bool]:
        """NODE's budget, test_cpu_seconds read, and whether a [test_cpu_seconds_for] entry (its node id) set it."""
        b, named, _ = self.budgets
        return (named[node], True) if node in named else (b or 0.0, False)

    def changed(self) -> set[str] | None:
        """The changed test items as `octo-feather-gate changed` names them (pytest arguments), or None and why."""
        if not shutil.which("octo-feather-gate"):
            self.changed_why = "octo-feather-gate is not on PATH"
            return None
        p = subprocess.run(["octo-feather-gate", "changed"], cwd=self.root, capture_output=True, text=True)
        self.changed_why = " ".join(p.stderr.split())
        if p.returncode:
            self.changed_why = f"octo-feather-gate changed exited {p.returncode}: {self.changed_why}"
            return None
        return set(p.stdout.split())

    def again(self, config: pytest.Config, node: str) -> float | None:
        """NODE run again alone, serially, in a pytest of its own from the same root and environment: its CPU
        seconds from that run's junit xml, or None when it gave none."""
        with tempfile.TemporaryDirectory() as t:
            xml = Path(t) / "junit.xml"
            cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}", node]
            if config.pluginmanager.hasplugin("xdist"):
                cmd[3:3] = ["-n", "0"]
            env = {k: v for k, v in os.environ.items() if not k.startswith("OCTO_FEATHER_QC_") and k not in (PREFIX, RESULTS)}
            env[AGAIN] = "1"
            subprocess.run(cmd, cwd=self.root, env=env, capture_output=True, check=False)
            try:
                cases = list(ET.parse(xml).getroot().iter("testcase"))
            except (OSError, ET.ParseError):
                return None
        return next((_cpu_s(c).get(CPU) for c in cases if _node(c).get(NODE) == node), None)

    def pytest_sessionfinish(self, session: pytest.Session) -> None:
        over = self.over()
        if self.invalid and session.exitstatus == 0:
            session.exitstatus = pytest.ExitCode.TESTS_FAILED
        if not over or os.environ.get(AGAIN):   # a run measuring one item again judges nothing
            return
        args = self.changed() or set[str]()
        for n, _ in over:
            if n in args or n.split("::")[0] in args:
                self.again_cpu[n] = cpu = self.again(session.config, n)
                if cpu is None or cpu > self.limit(n)[0]:
                    self.failing.append(n)
        if self.failing and session.exitstatus == 0:
            session.exitstatus = pytest.ExitCode.TESTS_FAILED

    def budget(self) -> tuple[float | None, str]:
        """test_cpu_seconds from the root's gate-budget.toml, or None and why."""
        if tomllib is None:
            return None, f"{BUDGET}: unread, no tomllib before Python 3.11"
        try:
            v = tomllib.loads((self.root / BUDGET).read_text()).get(BUDGET_KEY)
        except FileNotFoundError:
            return None, f"{BUDGET}: none"
        except (OSError, ValueError) as e:
            return None, f"{BUDGET}: {e}"
        if v is None:
            return None, f"{BUDGET}: no {BUDGET_KEY}"
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            return None, f"{BUDGET}: {BUDGET_KEY} {v!r} is not a finite number > 0"
        return float(v), ""

    def budget_for(self) -> tuple[dict[str, float], list[str]]:
        """[test_cpu_seconds_for] from the root's gate-budget.toml: each valid entry's budget, and a line naming each
        invalid one (a file budget() cannot read: none). Stdlib checks, not a Pydantic model: this file is the kit's,
        whose own Python stays stdlib-only (AGENTS.md Rules), and templates/python's runner is its byte copy
        (scripts/check-templates, COPIES), one runner for both."""
        try:
            t: object = tomllib.loads((self.root / BUDGET).read_text()).get(BUDGET_FOR, {}) if tomllib else {}
        except (OSError, ValueError):
            return {}, []
        if not isinstance(t, dict):
            return {}, [f"{BUDGET}: {BUDGET_FOR} {t!r} is not a table"]
        named: dict[str, float] = {}
        bad: list[str] = []
        for k, x in cast("dict[str, object]", t).items():
            file, sep, test = k.partition("::")
            if not (file and sep and test):
                bad.append(f"{BUDGET}: {BUDGET_FOR} {k!r} is not one pytest node id (<file>::<test>), never a file")
            elif isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0:
                bad.append(f"{BUDGET}: {BUDGET_FOR} {k!r} = {x!r} is not a finite number > 0")
            else:
                named[k] = float(x)
        return named, bad

    def applied(self, names: list[str]) -> list[str]:
        """A line for each of NAMES a [test_cpu_seconds_for] entry gives its budget."""
        return [f"cpu budget: {_secs(self.limit(n)[0])} for {n} ({BUDGET} {BUDGET_FOR})" for n in names
                if self.limit(n)[1]]

    def pytest_terminal_summary(self, terminalreporter: pytest.TerminalReporter) -> None:
        terminalreporter.write("".join(f"cpu budget: {line}: the run fails\n" for line in self.invalid))
        shown = sorted(((n, r) for n, r in self.items.items() if r["cpu"] is not None), key=lambda x: -x[1]["cpu"])
        if not shown:
            return
        tr = terminalreporter
        tr.write_sep("=", "CPU seconds per item (its processes and their waited-for children)")
        for n, r in shown:
            tr.write_line(f"{_secs(r['cpu']):>9} cpu {_secs(r['wall']):>9} wall  {n}" + ("  (e2e)" if r["e2e"] else ""))
        for line, s, n in sorted(self.shared, key=lambda x: -x[1]):
            tr.write_line(f"{_secs(s):>9} cpu {'':>9}       shared set-up {line} (built in {n}; its own line, report-only)")
        b, _, why = self.budgets
        if b is None:
            tr.write_line(f"cpu budget: none ({why})")
            return
        for line in self.applied([n for n, _ in shown]):
            tr.write_line(line)
        over = [(n, r) for n, r in shown if not r["e2e"] and r["cpu"] > self.limit(n)[0]]
        for n, r in over:
            lim = self.limit(n)[0]
            cpu = self.again_cpu.get(n)
            alone = "no CPU measured" if cpu is None else f"{_secs(cpu)} CPU"
            if n in self.failing:
                tr.write_line(f"OVER CPU BUDGET: {n} {_secs(r['cpu'])} CPU, alone again {alone}, budget {_secs(lim)} "
                              "(changed, over twice: the gate fails)")
            elif n in self.again_cpu:
                tr.write_line(f"OVER CPU BUDGET: {n} {_secs(r['cpu'])} CPU, alone again {alone}, budget {_secs(lim)} "
                              "(changed, over once: passes)")
            else:
                tr.write_line(f"OVER CPU BUDGET: {n} {_secs(r['cpu'])} CPU, budget {_secs(lim)} (report-only)")
        if self.changed_why:
            tr.write_line(f"cpu budget: changed test items judged by octo-feather-gate: {self.changed_why}")
        once = len(self.again_cpu) - len(self.failing)
        tail = ([f"{len(self.failing)} changed over twice"] if self.failing else []) + (
            [f"{once} changed over once"] if once else [])
        verdict = "FAIL" if self.failing else "report-only" if not once else "passes"
        tr.write_line(f"cpu budget: {_secs(b)} per non-e2e test ({BUDGET} {BUDGET_KEY}): {len(over)} over, "
                      + "".join(f"{t}, " for t in tail) + verdict)


@pytest.hookimpl(trylast=True)   # after the junitxml plugin has written its file
def pytest_sessionfinish(session: pytest.Session):   # its exit: session.exitstatus, a budget's failure in it
    config = session.config
    if hasattr(config, "workerinput") or _COLLECT_ONLY or os.environ.get(RESULTS) or os.environ.get(AGAIN):
        return   # a worker, no run, the wrapper's run (it writes the line) or a measure again: no line
    xml_path = config.option.xmlpath
    try:
        if not xml_path:
            raise OSError("no --junitxml for this run")
        stopped = session.shouldfail or session.shouldstop   # it ran part of its items: no full run
        entry = _entry(xml_path, session.exitstatus, "subset" if stopped else _tier(session.config))
        entry |= {"load1_start": config.stash.get(_LOAD_START, None), "load1_end": _load1()}
        line = json.dumps(entry, separators=(",", ":"))
        d = _state_dir()
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, TREND), "a") as f:
            f.write(line + "\n")
    except (OSError, ET.ParseError, ValueError, TypeError, AttributeError) as e:
        print(f"trend: warning: line not written to {TREND} ({e}); the verdict stands", file=sys.stderr)
