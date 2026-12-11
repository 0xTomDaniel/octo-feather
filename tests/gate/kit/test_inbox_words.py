"""The pytest items of tests/gate/kit/inbox_words.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with the
criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_words import more_info, more_info_explained, words_question, words_read

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_words.py"


@pytest.mark.criterion("inbox#acceptance-more-info", source=SOURCE)
def test_more_info(case: Case) -> None:
    case(more_info)


@pytest.mark.criterion("inbox#acceptance-more-info-explained", source=SOURCE)
def test_more_info_explained(case: Case) -> None:
    case(more_info_explained)


@pytest.mark.criterion("inbox#acceptance-words-read", source=SOURCE)
def test_words_read(case: Case) -> None:
    case(words_read)


@pytest.mark.criterion("inbox#acceptance-words-question", source=SOURCE)
def test_words_question(case: Case) -> None:
    case(words_question)
