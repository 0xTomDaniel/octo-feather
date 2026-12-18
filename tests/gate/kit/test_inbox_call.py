"""The pytest items of tests/gate/kit/inbox_call.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with the
criterion it proves, its source that file (quality #qc-capture). The refusal of
issue-lifecycle#acceptance-call-ask-changed stays untagged: its observable is Telegram's (inbox
lane 4), a named gap."""

from collections.abc import Callable

import pytest
from inbox_call import (
    call_adds_asked,
    call_ask_changed,
    call_ask_changed_show,
    call_ask_changed_words,
    call_ask_denied,
    call_ask_log_changed,
    call_ask_log_changed_answer,
    call_ask_replaced,
    call_ask_told,
    call_ask_two_specs,
    call_denied,
    call_many,
    call_ruled_linear,
    call_ruled_no_ask,
    call_weakens,
    call_words_read,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_call.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-call-weakens", source=SOURCE)
def test_call_weakens(case: Case) -> None:
    case(call_weakens)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-adds-asked", source=SOURCE)
def test_call_adds_asked(case: Case) -> None:
    case(call_adds_asked)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-ruled-no-ask", source=SOURCE)
def test_call_ruled_no_ask(case: Case) -> None:
    case(call_ruled_no_ask)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-many", source=SOURCE)
def test_call_many(case: Case) -> None:
    case(call_many)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-ask-replaced", source=SOURCE)
def test_call_ask_replaced(case: Case) -> None:
    case(call_ask_replaced)


def test_call_ask_changed(case: Case) -> None:
    case(call_ask_changed)


def test_call_ask_changed_show(case: Case) -> None:
    case(call_ask_changed_show)


def test_call_ask_changed_words(case: Case) -> None:
    case(call_ask_changed_words)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-ask-denied", source=SOURCE)
def test_call_ask_denied(case: Case) -> None:
    case(call_ask_denied)


@pytest.mark.criterion("issue-lifecycle#acceptance-call-denied", source=SOURCE)
def test_call_denied(case: Case) -> None:
    case(call_denied)


def test_call_ruled_linear(case: Case) -> None:
    case(call_ruled_linear)


def test_call_ask_log_changed(case: Case) -> None:
    case(call_ask_log_changed)


def test_call_ask_log_changed_answer(case: Case) -> None:
    case(call_ask_log_changed_answer)


def test_call_ask_two_specs(case: Case) -> None:
    case(call_ask_two_specs)


def test_call_ask_told(case: Case) -> None:
    case(call_ask_told)


def test_call_words_read(case: Case) -> None:
    case(call_words_read)
