"""The pytest items of tests/gate/kit/inbox_owner_shell.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from inbox_owner_shell import answer_lines, choice_line, usage_slips

Case = Callable[..., None]


def test_answer_lines(case: Case) -> None:
    case(answer_lines)


def test_choice_line(case: Case) -> None:
    case(choice_line)


def test_usage_slips(case: Case) -> None:
    case(usage_slips)
