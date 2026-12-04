"""The pytest items of tests/gate/kit/qa_summary.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from qa_summary import qa_summary_kits, qa_summary_runs

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-qa-repeats", "quality#acceptance-public-surfaces")
def test_qa_summary_runs(case: Case) -> None:
    case(qa_summary_runs)


@pytest.mark.criterion(
    "quality#acceptance-qa-baseline",
    "quality#acceptance-qa-analyst",
    "quality#acceptance-public-surfaces",
)
def test_qa_summary_kits(case: Case) -> None:
    case(qa_summary_kits)
