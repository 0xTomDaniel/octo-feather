"""The pytest items of tests/gate/kit/shaper_handoff.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from shaper_handoff import landed, refused, send_fails

Case = Callable[..., None]
linux = pytest.mark.skipif(sys.platform == "darwin", reason="the Herdr stand-in reads /proc")
SOURCE = "tests/gate/kit/shaper_handoff.py"


@linux
@pytest.mark.criterion("roles#acceptance-shaper-handoff-refused", source=SOURCE)
def test_shaper_handoff_refused(case: Case) -> None:
    case(refused)


@linux
@pytest.mark.criterion("roles#acceptance-shaper-handoff", source=SOURCE)
def test_shaper_handoff_landed(case: Case) -> None:
    case(landed)


@linux
@pytest.mark.criterion("roles#acceptance-shaper-handoff", source=SOURCE)
def test_shaper_handoff_send_fails(case: Case) -> None:
    case(send_fails)
