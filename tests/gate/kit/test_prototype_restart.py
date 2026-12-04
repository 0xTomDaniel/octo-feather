"""The pytest items of tests/gate/kit/prototype_restart.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from prototype_restart import fixture_write

Case = Callable[..., None]


@pytest.mark.criterion(
    "prototyping#acceptance-fixture-write", source="tests/gate/kit/prototype_restart.py"
)
def test_prototype_restart_fixture_write(case: Case) -> None:
    case(fixture_write)
