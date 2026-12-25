"""The pytest items of tests/gate/kit/scratch_admission.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). End to
end: each start runs in a plain scope of the box's real systemd user manager (CI: linger,
.github/workflows), so it is inside no run; where none answers (a container, macOS) these skip,
named. reckoned, raced, ordered, backfilled, released, starved, beside, handed, noticed and
noticed_scratch stand the kernel in inside a user and mount namespace (unshare -Urm; CI: user
namespaces on, .github/workflows), Linux only."""

import subprocess
import sys
from collections.abc import Callable

import pytest
from scratch_admission import (
    backfilled,
    beside,
    covered,
    demo,
    elsewhere,
    hand_made,
    handed,
    nested,
    noticed,
    noticed_scratch,
    ordered,
    raced,
    reckoned,
    refused,
    released,
    spawn_refused,
    starved,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/scratch_admission.py"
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
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_reckoned(case: Case) -> None:
    case(reckoned)


@pytest.mark.e2e
@scoped_box
def test_refused(case: Case) -> None:
    case(refused)


@pytest.mark.e2e
@scoped_box
def test_nested(case: Case) -> None:
    case(nested)


@pytest.mark.e2e
@scoped_box
def test_hand_made(case: Case) -> None:
    case(hand_made)


@pytest.mark.e2e
@scoped_box
def test_spawn_refused(case: Case) -> None:
    case(spawn_refused)


@pytest.mark.e2e
@scoped_box
def test_covered(case: Case) -> None:
    case(covered)


@pytest.mark.e2e
@scoped_box
def test_elsewhere(case: Case) -> None:
    case(elsewhere)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_raced(case: Case) -> None:
    case(raced)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_ordered(case: Case) -> None:
    case(ordered)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_backfilled(case: Case) -> None:
    case(backfilled)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_released(case: Case) -> None:
    case(released)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_starved(case: Case) -> None:
    case(starved)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_beside(case: Case) -> None:
    case(beside)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_handed(case: Case) -> None:
    case(handed)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_noticed(case: Case) -> None:
    case(noticed)


@pytest.mark.e2e
@scoped_box
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo, /dev/shm")
@pytest.mark.criterion("comms#acceptance-report-scratch", source=SOURCE)
def test_noticed_scratch(case: Case) -> None:
    case(noticed_scratch)
