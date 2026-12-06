"""The pytest items of tests/gate/kit/spec_status_prior.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_status_prior import first_init, never_up, prior_check, prior_text, revision, set_built

Case = Callable[..., None]


def test_first_init(case: Case) -> None:
    case(first_init)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-prior-revision")
def test_revision_makes_changed_prior_planned(case: Case) -> None:
    case(revision)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-prior-check")
def test_prior_with_pr_or_evidence_refused(case: Case) -> None:
    case(prior_check)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-prior-text")
def test_prior_text_changed_refused(case: Case) -> None:
    case(prior_text)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-prior-never-up")
def test_prior_never_up(case: Case) -> None:
    case(never_up)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-prior-set-built")
def test_first_set_over_built_refused(case: Case) -> None:
    case(set_built)
