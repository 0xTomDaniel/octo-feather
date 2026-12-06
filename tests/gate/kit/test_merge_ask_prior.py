"""The pytest item of tests/gate/kit/merge_ask_prior.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py). Its tag's
source is that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from merge_ask_prior import prior_gap

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-prior-gap", source="tests/gate/kit/merge_ask_prior.py")
def test_merge_ask_prior_gap(case: Case) -> None:
    case(prior_gap)
