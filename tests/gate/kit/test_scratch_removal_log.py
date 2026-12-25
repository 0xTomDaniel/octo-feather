"""The pytest items of tests/gate/kit/scratch_removal_log.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from scratch_removal_log import in_own_box, logged, unwritable

Case = Callable[..., None]
SOURCE = "tests/gate/kit/scratch_removal_log.py"


@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: unshare and /proc")
@pytest.mark.criterion("quality#acceptance-scratch-removal-logged", source=SOURCE)
def test_removal_logged(case: Case) -> None:
    case(in_own_box, logged.__name__)


def test_removal_log_unwritable(case: Case) -> None:
    case(unwritable)
