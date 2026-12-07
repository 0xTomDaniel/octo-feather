"""The pytest items of tests/gate/kit/integrate_covers.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from integrate_covers import covered, rejected, replay, uncovered

Case = Callable[..., None]


def test_uncovered(case: Case) -> None:
    case(uncovered)


def test_covered(case: Case) -> None:
    case(covered)


def test_replay(case: Case) -> None:
    case(replay)


def test_rejected(case: Case) -> None:
    case(rejected)
