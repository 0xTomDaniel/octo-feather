"""The pytest item of tests/gate/kit/worker_in_lane.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from worker_in_lane import worker_in_lane

Case = Callable[..., None]


@pytest.mark.criterion("roles#acceptance-worker-in-lane", source="tests/gate/kit/worker_in_lane.py")
def test_worker_in_lane(case: Case) -> None:
    case(worker_in_lane)
