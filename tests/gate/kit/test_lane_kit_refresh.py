"""The pytest items of tests/gate/kit/lane_kit_refresh.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from lane_kit_refresh import kept, refreshed

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-kit-refreshed",
    "issue-lifecycle#acceptance-lane-start-current-kit",
    source="tests/gate/kit/lane_kit_refresh.py",
)
def test_lane_kit_refresh_refreshed(case: Case) -> None:
    case(refreshed)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-kit-refreshed",
    source="tests/gate/kit/lane_kit_refresh.py",
)
def test_lane_kit_refresh_kept(case: Case) -> None:
    case(kept)
