"""The pytest items of tests/gate/kit/lane_merge_calls.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
items proving a criterion carry its tag, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_calls import (
    call_added,
    call_approval_comment_alone,
    call_approval_other_spec,
    call_approval_unread,
    call_approved_changed,
    call_approved_text,
    call_approved_tier,
    call_ask_into_merge,
    call_ask_other_call,
    call_ask_other_repo,
    call_ask_text_other,
    call_ask_unread,
    call_listed,
    merge_ask_deny,
    merge_ask_merge,
    merge_ask_told,
    merge_ask_words_deny,
    ruling_other_form,
    tier_adds,
    tier_clarify,
    tier_denied,
    tier_highest,
    tier_ruled,
    tier_ruling_unconfirmed,
    tier_weakens,
    twin_calls,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_merge_calls.py"


def test_verdict_ruling_other_form(case: Case) -> None:
    case(ruling_other_form)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-clarify", source=SOURCE)
def test_merge_tier_clarify(case: Case) -> None:
    case(tier_clarify)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-listed", source=SOURCE)
def test_call_listed(case: Case) -> None:
    case(call_listed)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-added", source=SOURCE)
def test_call_added(case: Case) -> None:
    case(call_added)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-adds", source=SOURCE)
def test_merge_tier_adds(case: Case) -> None:
    case(tier_adds)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-weakens", source=SOURCE)
def test_merge_tier_weakens(case: Case) -> None:
    case(tier_weakens)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-ruled", source=SOURCE)
def test_merge_tier_ruled(case: Case) -> None:
    case(tier_ruled)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-ruling-unconfirmed", source=SOURCE)
def test_merge_tier_ruling_unconfirmed(case: Case) -> None:
    case(tier_ruling_unconfirmed)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-highest", source=SOURCE)
def test_merge_tier_highest(case: Case) -> None:
    case(tier_highest)


def test_merge_tier_denied(case: Case) -> None:
    case(tier_denied)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-approved-tier", source=SOURCE)
def test_call_approved_tier(case: Case) -> None:
    case(call_approved_tier)


def test_call_approved_changed(case: Case) -> None:
    case(call_approved_changed)


def test_call_approval_other_spec(case: Case) -> None:
    case(call_approval_other_spec)


def test_call_approval_unread(case: Case) -> None:
    case(call_approval_unread)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-ask-into-merge", source=SOURCE)
def test_call_ask_into_merge(case: Case) -> None:
    case(call_ask_into_merge)


def test_merge_ask_deny(case: Case) -> None:
    case(merge_ask_deny)


def test_merge_ask_merge(case: Case) -> None:
    case(merge_ask_merge)


def test_call_approval_comment_alone(case: Case) -> None:
    case(call_approval_comment_alone)


def test_call_ask_other_call(case: Case) -> None:
    case(call_ask_other_call)


def test_call_ask_text_other(case: Case) -> None:
    case(call_ask_text_other)


def test_call_ask_unread(case: Case) -> None:
    case(call_ask_unread)


def test_merge_ask_told(case: Case) -> None:
    case(merge_ask_told)


def test_merge_ask_words_deny(case: Case) -> None:
    case(merge_ask_words_deny)


def test_call_ask_other_repo(case: Case) -> None:
    case(call_ask_other_repo)


def test_call_approved_text(case: Case) -> None:
    case(call_approved_text)


def test_twin_calls(case: Case) -> None:
    case(twin_calls)
