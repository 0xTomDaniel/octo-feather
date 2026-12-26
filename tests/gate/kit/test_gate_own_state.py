"""The pytest items of tests/gate/kit/gate_own_state.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from gate_own_state import own_logs

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-gate-tests-own-logs")
@pytest.mark.parametrize("how", ["full", "nested", "again"])
def test_own_logs(case: Case, how: str) -> None:
    case(own_logs, how)
