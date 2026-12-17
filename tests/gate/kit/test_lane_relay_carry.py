"""The pytest items of tests/gate/kit/lane_relay_carry.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged
with the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_relay_carry import (
    lane_merge,
    repin,
    resolution_carry,
    resolution_refused,
    resolution_refused_ci,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_relay_carry.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-resolution-carry", source=SOURCE)
def test_owner_resolution_carry(case: Case) -> None:
    case(resolution_carry)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-resolution-refused", source=SOURCE)
def test_owner_resolution_refused(case: Case) -> None:
    case(resolution_refused)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-resolution-refused", source=SOURCE)
def test_owner_resolution_refused_ci(case: Case) -> None:
    case(resolution_refused_ci)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-repin", source=SOURCE)
def test_owner_repin(case: Case) -> None:
    case(repin)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-lane-merge", source=SOURCE)
def test_owner_lane_merge(case: Case) -> None:
    case(lane_merge)
