"""The pytest item of tests/gate/kit/lane_merge_overlay.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py). It proves its
criterion, so carries its tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_overlay import overlay_merge_ask

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_merge_overlay.py"


@pytest.mark.criterion("roles#acceptance-overlay-merge-ask", source=SOURCE)
def test_merge_ask_overlay(case: Case) -> None:
    case(overlay_merge_ask)
