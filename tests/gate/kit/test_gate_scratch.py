"""The pytest items of tests/gate/kit/gate_scratch.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from gate_scratch import exits, killed

Case = Callable[..., None]


@pytest.mark.parametrize("how", ["green", "red", "term"])
def test_exits(case: Case, how: str) -> None:
    case(exits, how)


def test_killed(case: Case) -> None:
    case(killed)
