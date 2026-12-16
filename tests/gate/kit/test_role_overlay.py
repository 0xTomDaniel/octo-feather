"""The pytest items of tests/gate/kit/role_overlay.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from role_overlay import applies, logged, template

Case = Callable[..., None]
SOURCE = "tests/gate/kit/role_overlay.py"


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-applies", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the Herdr stand-in reads /proc")
def test_overlay_applies(case: Case) -> None:
    case(applies)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-logged", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the Herdr stand-in reads /proc")
def test_overlay_logged(case: Case) -> None:
    case(logged)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-template", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the Herdr stand-in reads /proc")
def test_overlay_template(case: Case) -> None:
    case(template)
