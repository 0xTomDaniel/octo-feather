"""The pytest items of tests/gate/kit/lane_resolved_qc.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). Each
proves its criterion, so carries the tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_resolved_qc import ci_carried, judged_merged

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_resolved_qc.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-review-resolution", source=SOURCE)
def test_lane_resolved_qc_judged_merged(case: Case) -> None:
    case(judged_merged)


@pytest.mark.criterion("issue-lifecycle#acceptance-ci-status-only", source=SOURCE)
def test_lane_resolved_qc_ci_carried(case: Case) -> None:
    case(ci_carried)
