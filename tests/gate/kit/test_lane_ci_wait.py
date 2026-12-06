"""The pytest items of tests/gate/kit/lane_ci_wait.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from lane_ci_wait import fallback, green, limit_malformed, malformed, rate_limited, red

Case = Callable[..., None]


def test_lane_ci_wait_green(case: Case) -> None:
    case(green)


def test_lane_ci_wait_red(case: Case) -> None:
    case(red)


def test_lane_ci_wait_malformed(case: Case) -> None:
    case(malformed)


def test_lane_ci_wait_fallback(case: Case) -> None:
    case(fallback)


def test_lane_ci_wait_rate_limited(case: Case) -> None:
    case(rate_limited)


def test_lane_ci_wait_limit_malformed(case: Case) -> None:
    case(limit_malformed)
