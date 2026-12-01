"""The pytest items of tests/gate/kit/spec_pr.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py). The two realcase
demo replays wait a real 10 s step for the CI run, as each demo did: end-to-end (quality
#test-kinds)."""

from collections.abc import Callable

import pytest
from spec_pr import dry_run, kept_row, merge_rules, no_ci, revision, several, spec_pr

Case = Callable[..., None]


def test_spec_pr_dry_run(case: Case) -> None:
    case(dry_run)


def test_spec_pr_merge_rules(case: Case) -> None:
    case(merge_rules)


def test_spec_pr_kept_row(case: Case) -> None:
    case(kept_row)


def test_spec_pr_several(case: Case) -> None:
    case(several)


@pytest.mark.e2e
@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr", source="tests/gate/kit/spec_pr.py")
def test_spec_pr_realcase(case: Case) -> None:
    case(spec_pr)


@pytest.mark.e2e
def test_spec_pr_revision(case: Case) -> None:
    case(revision)


def test_spec_pr_no_ci(case: Case) -> None:
    case(no_ci)
