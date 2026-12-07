"""The pytest items of tests/gate/kit/run_scope.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py). End to end: each
needs the box's real systemd user manager (CI: linger, .github/workflows); where none answers (a
container, macOS) a run is unscoped by the command's own bound, so these skip, named."""

import subprocess
import sys
from collections.abc import Callable

import pytest
from run_scope import bounds, close_ends_runs, demo, oom_alone, scoped

Case = Callable[..., None]
PROBE = [
    "busctl",
    "--user",
    "get-property",
    "org.freedesktop.systemd1",
    "/org/freedesktop/systemd1",
]


def _manager() -> bool:
    """This user's systemd manager answers on its bus (as octo-feather-scratch asks it)."""
    if sys.platform == "darwin":
        return False
    try:
        cmd = [*PROBE, "org.freedesktop.systemd1.Manager", "Version"]
        return subprocess.run(cmd, capture_output=True, check=False).returncode == 0
    except OSError:
        return False


scoped_box = pytest.mark.skipif(not _manager(), reason="no reachable systemd user manager")


@pytest.mark.e2e
@scoped_box
def test_demo(case: Case) -> None:
    case(demo)


@pytest.mark.e2e
@scoped_box
def test_scoped(case: Case) -> None:
    case(scoped)


@pytest.mark.e2e
@scoped_box
def test_oom_alone(case: Case) -> None:
    case(oom_alone)


@pytest.mark.e2e
@scoped_box
def test_close_ends_runs(case: Case) -> None:
    case(close_ends_runs)


@pytest.mark.e2e
@scoped_box
def test_bounds(case: Case) -> None:
    case(bounds)
