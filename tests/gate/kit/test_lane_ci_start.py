"""The pytest items of tests/gate/kit/lane_ci_start.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
first three prove part of its criterion, so carry the tag, its source that file (quality
#qc-capture); carried and broken prove #1413's rule (issue-lifecycle #lanes-checkpoints), no
criterion.
started and not_started wait on the wall clock (ci-start's polls), so are end-to-end (quality
#test-kinds)."""

from collections.abc import Callable

import pytest
from lane_ci_start import broken, carried, not_started, refusals, started

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_ci_start.py"
CRITERION = "issue-lifecycle#acceptance-ci-alongside"


@pytest.mark.criterion(CRITERION, source=SOURCE)
def test_lane_ci_start_refusals(case: Case) -> None:
    case(refusals)


@pytest.mark.e2e
@pytest.mark.criterion(CRITERION, source=SOURCE)
def test_lane_ci_start_started(case: Case) -> None:
    case(started)


@pytest.mark.e2e
@pytest.mark.criterion(CRITERION, source=SOURCE)
def test_lane_ci_start_not_started(case: Case) -> None:
    case(not_started)


def test_lane_ci_start_carried(case: Case) -> None:
    case(carried)


def test_lane_ci_start_broken(case: Case) -> None:
    case(broken)
