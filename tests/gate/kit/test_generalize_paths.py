"""The pytest items of tests/gate/kit/generalize_paths.py's scenarios (what they prove: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from generalize_paths import answer_refused, source_rewritten

Case = Callable[..., None]


def test_source_rewritten(case: Case) -> None:
    case(source_rewritten)


def test_answer_refused(case: Case) -> None:
    case(answer_refused)
