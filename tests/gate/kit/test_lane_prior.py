"""The pytest items of tests/gate/kit/lane_prior.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from lane_prior import digest_prior_count, report_prior_count

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-digest-prior-count", source="tests/gate/kit/lane_prior.py"
)
def test_lane_digest_prior_count(case: Case) -> None:
    case(digest_prior_count)


@pytest.mark.criterion("comms#acceptance-report-prior-count", source="tests/gate/kit/lane_prior.py")
def test_lane_report_prior_count(case: Case) -> None:
    case(report_prior_count)
