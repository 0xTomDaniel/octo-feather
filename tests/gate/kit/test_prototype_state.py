"""The pytest items of tests/gate/kit/prototype_state.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from prototype_state import disposable, unfreeze

Case = Callable[..., None]


@pytest.mark.criterion(
    "prototyping#acceptance-unfreeze", source="tests/gate/kit/prototype_state.py"
)
def test_prototype_state_unfreeze(case: Case) -> None:
    case(unfreeze)


def test_prototype_state_disposable(case: Case) -> None:
    case(disposable)
