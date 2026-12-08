"""The pytest items of tests/gate/kit/lane_merge_review_facts.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criterion, so carry its tag, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_review_facts import facts, no_lane

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_merge_review_facts.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-ask-review-facts", source=SOURCE)
def test_merge_ask_review_facts(case: Case) -> None:
    case(facts)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-ask-review-facts", source=SOURCE)
def test_merge_ask_review_facts_no_lane(case: Case) -> None:
    case(no_lane)
