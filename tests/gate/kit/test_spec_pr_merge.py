"""The pytest items of tests/gate/kit/spec_pr_merge.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_pr_merge import (
    check_refused,
    digest,
    merges_on_accept,
    record_closed,
    record_superseded,
    run_twice,
    unaccepted,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/spec_pr_merge.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-merges-on-accept", source=SOURCE)
@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-post-merge", source=SOURCE)
def test_spec_pr_merges_on_accept(case: Case) -> None:
    case(merges_on_accept)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-unaccepted-refused", source=SOURCE)
def test_spec_pr_unaccepted_refused(case: Case) -> None:
    case(unaccepted)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-run-twice", source=SOURCE)
def test_spec_pr_run_twice(case: Case) -> None:
    case(run_twice)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-digest", source=SOURCE)
def test_spec_pr_digest(case: Case) -> None:
    case(digest)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-check-refused", source=SOURCE)
def test_spec_pr_check_refused(case: Case) -> None:
    case(check_refused)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-record-closed", source=SOURCE)
def test_spec_pr_record_closed(case: Case) -> None:
    case(record_closed)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-record-superseded", source=SOURCE)
@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-post-merge", source=SOURCE)
def test_spec_pr_record_superseded(case: Case) -> None:
    case(record_superseded)
