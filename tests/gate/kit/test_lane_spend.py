"""The pytest items of tests/gate/kit/lane_spend.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from lane_spend import agents, append_only, reconcile, totals

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_spend.py"


def test_lane_spend_totals(case: Case) -> None:
    case(totals)


@pytest.mark.criterion("spend#acceptance-spend-agents", source=SOURCE)
def test_lane_spend_agents(case: Case) -> None:
    case(agents)


def test_lane_spend_append_only(case: Case) -> None:
    case(append_only)


@pytest.mark.criterion("spend#acceptance-spend-reconcile", source=SOURCE)
def test_lane_spend_reconcile(case: Case) -> None:
    case(reconcile)
