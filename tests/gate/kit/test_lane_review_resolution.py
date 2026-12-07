"""The pytest items of tests/gate/kit/lane_review_resolution.py's scenarios (what they prove:
its docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_review_resolution import after, resolution

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_review_resolution.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-review-resolution", source=SOURCE)
@pytest.mark.criterion("issue-lifecycle#acceptance-finding-shadow", source=SOURCE)
def test_lane_review_resolution(case: Case) -> None:
    case(resolution)


@pytest.mark.criterion("issue-lifecycle#acceptance-review-resolution", source=SOURCE)
def test_lane_review_resolution_after(case: Case) -> None:
    case(after)
