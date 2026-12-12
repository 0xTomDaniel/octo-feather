"""The pytest items of tests/gate/kit/integrate_memory.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). End to
end against the box's real systemd user manager; where none answers (a container, macOS) these
skip, named."""

from collections.abc import Callable

import pytest
from integrate_memory import demo, nested, refused
from test_scratch_admission import scoped_box

Case = Callable[..., None]


@pytest.mark.e2e
@scoped_box
def test_demo(case: Case) -> None:
    case(demo)


@pytest.mark.e2e
@scoped_box
def test_refused(case: Case) -> None:
    case(refused)


@pytest.mark.e2e
@scoped_box
def test_nested(case: Case) -> None:
    case(nested)
