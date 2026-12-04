"""The pytest items of tests/gate/kit/qa_stored.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from qa_stored import qa_baseline, qa_review, qa_runs

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-qa-repeats")
def test_qa_runs(case: Case) -> None:
    case(qa_runs)


@pytest.mark.criterion("quality#acceptance-qa-cost", "quality#acceptance-qa-baseline")
def test_qa_baseline(case: Case) -> None:
    case(qa_baseline)


@pytest.mark.criterion("quality#acceptance-qa-review")
def test_qa_review(case: Case) -> None:
    case(qa_review)
