"""The pytest items of tests/gate/kit/lane_ruling_post.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged
with the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_ruling_post import ruling_post_refused, ruling_posted, ruling_spec_pr_refused

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_ruling_post.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-ruling-posted", source=SOURCE)
def test_ruling_posted(case: Case) -> None:
    case(ruling_posted)


@pytest.mark.criterion("issue-lifecycle#acceptance-ruling-post-refused", source=SOURCE)
def test_ruling_post_refused(case: Case) -> None:
    case(ruling_post_refused)


@pytest.mark.criterion("issue-lifecycle#acceptance-ruling-post-refused", source=SOURCE)
def test_ruling_spec_pr_refused(case: Case) -> None:
    case(ruling_spec_pr_refused)
