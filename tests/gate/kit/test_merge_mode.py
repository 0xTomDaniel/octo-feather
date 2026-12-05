"""The pytest items of tests/gate/kit/merge_mode.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from merge_mode import allowed, no_prototype, refused

Case = Callable[..., None]


@pytest.mark.criterion("prototyping#acceptance-merge-mode", source="tests/gate/kit/merge_mode.py")
def test_merge_mode_refused(case: Case) -> None:
    case(refused)


@pytest.mark.criterion("prototyping#acceptance-merge-mode", source="tests/gate/kit/merge_mode.py")
def test_merge_mode_allowed(case: Case) -> None:
    case(allowed)


@pytest.mark.criterion("prototyping#acceptance-merge-mode", source="tests/gate/kit/merge_mode.py")
def test_merge_mode_no_prototype(case: Case) -> None:
    case(no_prototype)
