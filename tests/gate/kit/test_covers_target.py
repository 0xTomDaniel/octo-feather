"""The pytest items of tests/gate/kit/covers_target.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from covers_target import typescript

Case = Callable[..., None]


def test_typescript(case: Case) -> None:
    case(typescript)
