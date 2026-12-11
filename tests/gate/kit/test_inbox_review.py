"""The pytest item of tests/gate/kit/inbox_review.py's scenario (what it proves: its docstring),
run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with the criterion
it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_review import review_link

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_review.py"


@pytest.mark.criterion("inbox#acceptance-review-link", source=SOURCE)
def test_review_link(case: Case) -> None:
    case(review_link)
