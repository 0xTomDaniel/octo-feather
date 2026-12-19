"""The pytest items of tests/gate/kit/check_anchors.py's scenarios (what each proves: its
docstrings), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from check_anchors import dropped_named, held_ok

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-anchor-refused",
    source="tests/gate/kit/check_anchors.py",
)
def test_check_anchors_names_each_dropped_anchor(case: Case) -> None:
    case(dropped_named)


def test_check_anchors_ok_when_every_anchor_is_held(case: Case) -> None:
    case(held_ok)
