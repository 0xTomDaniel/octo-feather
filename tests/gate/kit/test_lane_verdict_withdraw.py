"""The pytest items of tests/gate/kit/lane_verdict_withdraw.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_withdraw import (
    earlier_withdrawn,
    posted_before,
    proxy_withdrawn,
    withdraw_refused,
    withdrawn,
    withdrawn_tier,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_withdraw.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-withdrawn", source=SOURCE)
def test_verdict_withdrawn(case: Case) -> None:
    case(withdrawn)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-withdrawn", source=SOURCE)
def test_verdict_withdrawn_posted_before(case: Case) -> None:
    case(posted_before)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-withdraw-refused", source=SOURCE)
def test_verdict_withdraw_refused(case: Case) -> None:
    case(withdraw_refused)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-withdrawn-tier", source=SOURCE)
def test_verdict_withdrawn_tier(case: Case) -> None:
    case(withdrawn_tier)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-proxy-standing", source=SOURCE)
def test_verdict_proxy_withdrawn(case: Case) -> None:
    case(proxy_withdrawn)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-withdrawn", source=SOURCE)
def test_verdict_withdrawn_earlier_form(case: Case) -> None:
    case(earlier_withdrawn)
