"""The pytest items of tests/gate/kit/gate_installed_scratch.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py), in a box
of its own on a /tmp of its own (testkit.own_box private_tmp)."""

import sys
from collections.abc import Callable

import pytest
from gate_installed_scratch import (
    asked,
    drive,
    fast,
    in_private_tmp,
    integrate,
    item,
    nokit,
    nokit_red,
    parity,
    qa,
    qc,
    sandbox,
    shapes,
    unlocked,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/gate_installed_scratch.py"
CRITERION = "quality#acceptance-gate-installed-scratch"
# Each in a box of its own on a /tmp of its own (testkit.own_box): unshare, Linux only.
own_tmp = pytest.mark.skipif(sys.platform != "linux", reason="Linux only: unshare and /proc")


@own_tmp
@pytest.mark.criterion(CRITERION, source=SOURCE)
def test_fast_installed_scratch(case: Case) -> None:
    case(in_private_tmp, fast.__name__)


@own_tmp
@pytest.mark.criterion(CRITERION, source=SOURCE)
def test_integrate_installed_scratch(case: Case) -> None:
    case(in_private_tmp, integrate.__name__)


@own_tmp
def test_drive_installed_scratch(case: Case) -> None:
    case(in_private_tmp, drive.__name__)


@own_tmp
@pytest.mark.parametrize("what", ["sweep", "close", "park", "run"])
def test_asked_refused(case: Case, what: str) -> None:
    case(in_private_tmp, asked.__name__, what)


@own_tmp
@pytest.mark.parametrize("run", [parity.__name__, qa.__name__, qc.__name__, sandbox.__name__])
def test_own_path_runs(case: Case, run: str) -> None:
    case(in_private_tmp, run)


@own_tmp
def test_item_refused(case: Case) -> None:
    case(in_private_tmp, item.__name__)


@own_tmp
@pytest.mark.parametrize(
    "who", ["install clone lane lone", "detached rebase edited module"], ids=["main", "drafts"]
)
def test_path_shapes(case: Case, who: str) -> None:
    case(in_private_tmp, shapes.__name__, *who.split())


def test_copy_leaves_index(case: Case) -> None:
    case(unlocked)


@own_tmp
def test_no_kit_installed(case: Case) -> None:
    case(in_private_tmp, nokit.__name__)


@own_tmp
def test_no_kit_installed_red(case: Case) -> None:
    case(in_private_tmp, nokit_red.__name__)
