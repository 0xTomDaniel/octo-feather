"""The pytest items of tests/gate/kit/inbox_stale.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with the
criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_stale import (
    answer_stale,
    ask_replaced,
    more_info_stale,
    ruling_stale,
    show_stale,
    stale_not_listed,
    words_stale,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_stale.py"


@pytest.mark.criterion("inbox#acceptance-answer-stale", source=SOURCE)
def test_answer_stale(case: Case) -> None:
    case(answer_stale)


@pytest.mark.criterion("inbox#acceptance-stale-not-listed", source=SOURCE)
def test_stale_not_listed(case: Case) -> None:
    case(stale_not_listed)


@pytest.mark.criterion("inbox#acceptance-ask-replaced", source=SOURCE)
def test_ask_replaced(case: Case) -> None:
    case(ask_replaced)


def test_words_stale(case: Case) -> None:
    case(words_stale)


def test_more_info_stale(case: Case) -> None:
    case(more_info_stale)


def test_show_stale(case: Case) -> None:
    case(show_stale)


def test_ruling_stale(case: Case) -> None:
    case(ruling_stale)
