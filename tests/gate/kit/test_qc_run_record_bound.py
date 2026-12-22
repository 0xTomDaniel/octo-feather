"""The pytest item of tests/gate/kit/qc_run_record_bound.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from qc_run_record_bound import bounded

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.e2e  # real srt, namespaces and git
def test_bounded(case: Case) -> None:
    case(bounded)
