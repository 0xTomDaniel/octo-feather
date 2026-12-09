"""The pytest items of tests/gate/kit/merge_ask_reprove.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
item proving a criterion carries its tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from merge_ask_reprove import deleted_test, proved_again, stale_no_result

Case = Callable[..., None]
SOURCE = "tests/gate/kit/merge_ask_reprove.py"


@pytest.mark.criterion("quality#acceptance-reprove-missing", source=SOURCE)
def test_merge_ask_reprove_missing(case: Case) -> None:
    case(stale_no_result)


def test_merge_ask_proved_again(case: Case) -> None:
    case(proved_again)


@pytest.mark.criterion("quality#acceptance-reprove-test-gone", source=SOURCE)
def test_merge_ask_reprove_test_gone(case: Case) -> None:
    case(deleted_test)
