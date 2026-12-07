"""The pytest item of tests/gate/kit/kit_env_offline.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from kit_env_offline import offline

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-kit-env-offline",
    source="tests/gate/kit/kit_env_offline.py",
)
def test_kit_env_offline(case: Case) -> None:
    case(offline)
