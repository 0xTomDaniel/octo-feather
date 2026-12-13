"""The pytest item of tests/gate/kit/tab_headless_same.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from tab_headless_same import same

Case = Callable[..., None]


@pytest.mark.e2e
@pytest.mark.criterion(
    "roles#acceptance-tab-headless-same", source="tests/gate/kit/tab_headless_same.py"
)
@pytest.mark.skipif(sys.platform == "darwin", reason="the Herdr stand-in reads /proc")
def test_tab_headless_same(case: Case) -> None:
    case(same)
