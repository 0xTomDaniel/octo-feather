"""The pytest item of tests/gate/kit/lane_relay_qc_status.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py), tagged with
the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_relay_qc_status import qc_status

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_relay_qc_status.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-qc-status", source=SOURCE)
def test_relay_qc_status(case: Case) -> None:
    case(qc_status)
