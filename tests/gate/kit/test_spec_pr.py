"""The pytest items of tests/gate/kit/spec_pr.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py). The e2e items wait
on wall clock: the command's 10 s steps until a run shows on GitHub."""

from collections.abc import Callable

import pytest
from spec_pr import dry_run, no_ci, rerun, spec_pr, status_push

Case = Callable[..., None]


def test_spec_pr_dry_run(case: Case) -> None:
    case(dry_run)


@pytest.mark.e2e
@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr", source="tests/gate/kit/spec_pr.py")
def test_spec_pr_realcase(case: Case) -> None:
    case(spec_pr)


@pytest.mark.e2e
def test_spec_pr_rerun(case: Case) -> None:
    case(rerun)


@pytest.mark.e2e
def test_spec_pr_status_push(case: Case) -> None:
    case(status_push)


def test_spec_pr_no_ci(case: Case) -> None:
    case(no_ci)
