"""The pytest items of tests/gate/kit/spec_pr.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_pr import dry_run, no_ci, spec_pr

Case = Callable[..., None]


def test_spec_pr_dry_run(case: Case) -> None:
    case(dry_run)


# end-to-end: it waits on the wall clock, one 10 s ci step (quality #test-kinds; spec_pr.py)
@pytest.mark.e2e
@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr", source="tests/gate/kit/spec_pr.py")
def test_spec_pr_realcase(case: Case) -> None:
    case(spec_pr)


def test_spec_pr_no_ci(case: Case) -> None:
    case(no_ci)
