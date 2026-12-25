"""The pytest items of tests/gate/kit/park_scratch.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from park_scratch import (
    in_own_box,
    kept_whole,
    parked_bounded,
    swept_blind,
    swept_damaged,
    swept_on_run,
    swept_open_unread,
    trim_unlogged,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/park_scratch.py"
linux = pytest.mark.skipif(sys.platform != "linux", reason="the Herdr stand-in reads /proc")
# Each in a box of its own (testkit.own_box): unshare, Linux only.
own_box = pytest.mark.skipif(sys.platform != "linux", reason="Linux only: unshare and /proc")


@own_box
@pytest.mark.criterion("comms#acceptance-park-scratch", source=SOURCE)
def test_park_scratch_bounded(case: Case) -> None:
    case(in_own_box, parked_bounded.__name__)


@linux
def test_park_scratch_kept_whole(case: Case) -> None:
    case(kept_whole)


@linux
def test_park_scratch_trim_unlogged(case: Case) -> None:
    case(trim_unlogged)


@linux
def test_park_scratch_swept_on_run(case: Case) -> None:
    case(swept_on_run)


@linux
@pytest.mark.parametrize("what", ["torn", "bare", "gone"])
def test_park_scratch_swept_open_unread(case: Case, what: str) -> None:
    case(swept_open_unread, what)


@linux
@pytest.mark.parametrize("which", ["open", "director", "archived"])
def test_park_scratch_swept_damaged(case: Case, which: str) -> None:
    case(swept_damaged, which)


@own_box
def test_park_scratch_swept_blind(case: Case) -> None:
    case(in_own_box, swept_blind.__name__)
