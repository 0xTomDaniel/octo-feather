"""The pytest item of tests/gate/kit/inbox_ruling.py's scenario (what it proves: its docstring),
run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with the criterion
it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_ruling import words_chat

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_ruling.py"


@pytest.mark.criterion("inbox#acceptance-words-chat", source=SOURCE)
def test_words_chat(case: Case) -> None:
    case(words_chat)
