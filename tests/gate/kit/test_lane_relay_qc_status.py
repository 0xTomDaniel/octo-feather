"""The pytest items of tests/gate/kit/lane_relay_qc_status.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py); the one
proving a criterion tagged with it, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_relay_qc_status import fix, qc_status

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_relay_qc_status.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-merge-guard-qc-status", source=SOURCE)
def test_owner_qc_status(case: Case) -> None:
    case(qc_status)


def test_owner_fix_refused(case: Case) -> None:
    case(fix)
