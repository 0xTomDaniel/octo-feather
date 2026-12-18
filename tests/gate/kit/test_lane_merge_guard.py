"""The pytest items of tests/gate/kit/lane_merge_guard.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
items proving a criterion carry its tag, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_guard import (
    carried,
    carry,
    head,
    left,
    on_record,
    order,
    other_repo,
    owner,
    owner_answer,
    owner_approved,
    refused,
    relay_director_only,
    relayed,
    ruling_other_repo,
    self_merge,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_merge_guard.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-owner", source=SOURCE)
def test_merge_guard_owner(case: Case) -> None:
    case(owner)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-owner-answer", source=SOURCE)
def test_merge_guard_owner_answer(case: Case) -> None:
    case(owner_answer)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-order", source=SOURCE)
def test_merge_guard_order(case: Case) -> None:
    case(order)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-relay-director-only", source=SOURCE)
def test_merge_relay_director_only(case: Case) -> None:
    case(relay_director_only)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-self-merge", source=SOURCE)
def test_merge_tier_self_merge(case: Case) -> None:
    case(self_merge)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-relayed", source=SOURCE)
def test_merge_tier_relayed(case: Case) -> None:
    case(relayed)


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-head", source=SOURCE)
def test_merge_guard_head(case: Case) -> None:
    case(head)


def test_merge_owner_answer_other_repo(case: Case) -> None:
    case(other_repo)


def test_merge_ruling_other_repo(case: Case) -> None:
    case(ruling_other_repo)


def test_merge_relay_carried(case: Case) -> None:
    case(carry)


def test_relay_carried(case: Case) -> None:
    case(carried)


def test_relay_approved_on_record(case: Case) -> None:
    case(on_record)


def test_relay_refused(case: Case) -> None:
    case(refused)


def test_relay_owner_approved(case: Case) -> None:
    case(owner_approved)


def test_relay_left_kinds(case: Case) -> None:
    case(left)
