"""The pytest items of tests/gate/kit/merge_ask_status_rows.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
item proving a criterion carries its tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from merge_ask_status_rows import hand, prove

Case = Callable[..., None]
SOURCE = "tests/gate/kit/merge_ask_status_rows.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-status-rows-prove", source=SOURCE)
def test_merge_ask_status_rows_prove(case: Case) -> None:
    case(prove)


@pytest.mark.criterion("issue-lifecycle#acceptance-status-rows-hand", source=SOURCE)
def test_merge_ask_status_rows_hand(case: Case) -> None:
    case(hand)
