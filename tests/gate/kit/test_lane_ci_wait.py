"""The pytest items of tests/gate/kit/lane_ci_wait.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from lane_ci_wait import fallback, green, malformed, red

Case = Callable[..., None]


def test_lane_ci_wait_green(case: Case) -> None:
    case(green)


def test_lane_ci_wait_red(case: Case) -> None:
    case(red)


def test_lane_ci_wait_malformed(case: Case) -> None:
    case(malformed)


def test_lane_ci_wait_fallback(case: Case) -> None:
    case(fallback)
