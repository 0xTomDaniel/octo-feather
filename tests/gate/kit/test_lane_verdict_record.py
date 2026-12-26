"""The pytest items of tests/gate/kit/lane_verdict_record.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_record import check_replaced, posted_before, proxy_standing

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_record.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-check-replaced", source=SOURCE)
def test_verdict_check_replaced(case: Case) -> None:
    case(check_replaced)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-check-replaced", source=SOURCE)
def test_verdict_check_replaced_posted_before(case: Case) -> None:
    case(posted_before)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-proxy-standing", source=SOURCE)
def test_verdict_proxy_standing(case: Case) -> None:
    case(proxy_standing)
