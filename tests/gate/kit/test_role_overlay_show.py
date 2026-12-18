"""The pytest item of tests/gate/kit/role_overlay_show.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from role_overlay_show import show

Case = Callable[..., None]


@pytest.mark.e2e
@pytest.mark.criterion(
    "roles#acceptance-overlay-show", source="tests/gate/kit/role_overlay_show.py"
)
def test_overlay_show(case: Case) -> None:
    case(show)
