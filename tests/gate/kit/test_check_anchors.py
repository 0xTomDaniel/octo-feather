"""The pytest item of tests/gate/kit/check_anchors.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from check_anchors import dropped_named

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-anchor-refused",
    source="tests/gate/kit/check_anchors.py",
)
def test_check_anchors_names_each_dropped_anchor(case: Case) -> None:
    case(dropped_named)
