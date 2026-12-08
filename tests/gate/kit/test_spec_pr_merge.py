"""The pytest items of tests/gate/kit/spec_pr_merge.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_pr_merge import end_states, relay_merge, tier_one_digest

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-relay-merge", source="tests/gate/kit/spec_pr_merge.py"
)
@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-post-merge", source="tests/gate/kit/spec_pr_merge.py"
)
def test_spec_pr_relay_merge(case: Case) -> None:
    case(relay_merge)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-digest", source="tests/gate/kit/spec_pr_merge.py"
)
@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-post-merge", source="tests/gate/kit/spec_pr_merge.py"
)
def test_spec_pr_merge_digest(case: Case) -> None:
    case(tier_one_digest)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-record-closed", source="tests/gate/kit/spec_pr_merge.py"
)
@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-record-superseded", source="tests/gate/kit/spec_pr_merge.py"
)
@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-record-head-moved", source="tests/gate/kit/spec_pr_merge.py"
)
def test_spec_pr_record_end_states(case: Case) -> None:
    case(end_states)
