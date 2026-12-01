"""The pytest item of tests/gate/kit/user_mise_cleanup.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from user_mise_cleanup import held

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(
    sys.platform == "darwin", reason="the user-mise fixture needs Linux"
)


@pytest.mark.e2e
def test_held(case: Case) -> None:
    case(held)
