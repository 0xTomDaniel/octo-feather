"""The pytest items of tests/gate/kit/spec_pr.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py). The realcase demo
replays wait on wall clock, the command's 10 s steps until a run shows on GitHub, as each demo
did: end-to-end (quality #test-kinds)."""

from collections.abc import Callable

import pytest
from spec_pr import (
    dry_run,
    kept_row,
    merge_rules,
    no_ci,
    other_commit,
    owner_range,
    pages_accepted,
    prior_counts,
    prior_revision,
    prototype,
    prototype_rules,
    revised_pair,
    revision,
    several,
    spec_pr,
    status_push,
)

Case = Callable[..., None]


def test_spec_pr_dry_run(case: Case) -> None:
    case(dry_run)


def test_spec_pr_owner_range(case: Case) -> None:
    case(owner_range)


def test_spec_pr_merge_rules(case: Case) -> None:
    case(merge_rules)


def test_spec_pr_kept_row(case: Case) -> None:
    case(kept_row)


def test_spec_pr_several(case: Case) -> None:
    case(several)


def test_spec_pr_revised_pair(case: Case) -> None:
    case(revised_pair)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-status-prior-init", source="tests/gate/kit/spec_pr.py"
)
@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-prior-counts", source="tests/gate/kit/spec_pr.py"
)
def test_spec_pr_prior_counts(case: Case) -> None:
    case(prior_counts)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-status-prior-revision", source="tests/gate/kit/spec_pr.py"
)
def test_spec_pr_prior_revision(case: Case) -> None:
    case(prior_revision)


@pytest.mark.e2e
@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr", source="tests/gate/kit/spec_pr.py")
def test_spec_pr_realcase(case: Case) -> None:
    case(spec_pr)


@pytest.mark.e2e
def test_spec_pr_revision(case: Case) -> None:
    case(revision)


@pytest.mark.e2e
def test_spec_pr_status_push(case: Case) -> None:
    case(status_push)


def test_spec_pr_no_ci(case: Case) -> None:
    case(no_ci)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-spec-pr-artifacts", source="tests/gate/kit/spec_pr.py"
)
def test_spec_pr_prototype(case: Case) -> None:
    case(prototype)


@pytest.mark.criterion(
    "prototyping#acceptance-spec-pr-artifacts", source="tests/gate/kit/spec_pr.py"
)
def test_spec_pr_prototype_rules(case: Case) -> None:
    case(prototype_rules)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-page-accepted", source="tests/gate/kit/spec_pr.py"
)
def test_spec_pr_pages_accepted(case: Case) -> None:
    case(pages_accepted)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-other-commit", source="tests/gate/kit/spec_pr.py"
)
def test_spec_pr_other_commit(case: Case) -> None:
    case(other_commit)
