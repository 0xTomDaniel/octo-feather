"""The pytest items of tests/gate/kit/spec_status_merge.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_status_merge import merged, no_driver, refused, rules

Case = Callable[..., None]


@pytest.mark.criterion("issue-lifecycle#acceptance-status-rows-merge")
def test_merged(case: Case) -> None:
    case(merged)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-rows-refuse")
def test_refused(case: Case) -> None:
    case(refused)


def test_rules(case: Case) -> None:
    case(rules)


def test_no_driver(case: Case) -> None:
    case(no_driver)
