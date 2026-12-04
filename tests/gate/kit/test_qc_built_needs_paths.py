"""The pytest item of tests/gate/kit/qc_built_needs_paths.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from qc_built_needs_paths import bare

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.criterion("quality#acceptance-built-needs-paths")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_bare(case: Case) -> None:
    case(bare)
