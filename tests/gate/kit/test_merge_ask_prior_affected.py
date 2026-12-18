"""The pytest items of tests/gate/kit/merge_ask_prior_affected.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
item proving a criterion carries its tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from merge_ask_prior_affected import (
    prior_built_on_main,
    prior_line_missing,
    prior_line_not_needed,
    prior_no_result,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/merge_ask_prior_affected.py"


@pytest.mark.criterion("quality#acceptance-prior-affected-line", source=SOURCE)
def test_merge_ask_prior_line_missing(case: Case) -> None:
    case(prior_line_missing)


def test_merge_ask_prior_line_not_needed(case: Case) -> None:
    case(prior_line_not_needed)


@pytest.mark.criterion("quality#acceptance-prior-affected", source=SOURCE)
def test_merge_ask_prior_no_result(case: Case) -> None:
    case(prior_no_result)


@pytest.mark.criterion("quality#acceptance-prior-affected-built", source=SOURCE)
def test_merge_ask_prior_built_on_main(case: Case) -> None:
    case(prior_built_on_main)
