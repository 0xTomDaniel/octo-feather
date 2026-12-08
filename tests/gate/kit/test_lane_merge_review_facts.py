"""The pytest item of tests/gate/kit/lane_merge_review_facts.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py). It proves its
criterion, so carries its tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_review_facts import facts

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_merge_review_facts.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-ask-review-facts", source=SOURCE)
def test_merge_ask_review_facts(case: Case) -> None:
    case(facts)
