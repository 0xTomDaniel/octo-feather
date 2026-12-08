"""The pytest items of tests/gate/kit/spec_pr_start.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_pr_start import refused, started, torn_down

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-supervisor", source="tests/gate/kit/spec_pr_start.py"
)
def test_spec_pr_start_started(case: Case) -> None:
    case(started)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-supervisor", source="tests/gate/kit/spec_pr_start.py"
)
def test_spec_pr_start_refused(case: Case) -> None:
    case(refused)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-supervisor", source="tests/gate/kit/spec_pr_start.py"
)
def test_spec_pr_start_torn_down(case: Case) -> None:
    case(torn_down)
