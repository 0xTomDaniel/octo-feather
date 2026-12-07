"""The pytest item of tests/gate/kit/lane_merge_prior.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with
the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_prior import prior_set_owner

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-prior-set-owner", source="tests/gate/kit/lane_merge_prior.py"
)
def test_merge_ask_prior_set_owner(case: Case) -> None:
    case(prior_set_owner)
