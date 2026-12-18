"""The pytest items of tests/gate/kit/scratch_need.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from scratch_need import check_tests, follows, kinds, memory, refused, sized

Case = Callable[..., None]


def test_follows(case: Case) -> None:
    case(follows)


def test_refused(case: Case) -> None:
    case(refused)


def test_check_tests(case: Case) -> None:
    case(check_tests)


def test_memory(case: Case) -> None:
    case(memory)


def test_kinds(case: Case) -> None:
    case(kinds)


def test_sized(case: Case) -> None:
    case(sized)
