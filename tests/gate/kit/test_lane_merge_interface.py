"""The pytest items of tests/gate/kit/lane_merge_interface.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
items proving a criterion carry its tag, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_merge_interface import tier_interface, tier_interface_ruled

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_merge_interface.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-interface-call", source=SOURCE)
def test_merge_tier_interface(case: Case) -> None:
    case(tier_interface)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-interface-call", source=SOURCE)
def test_merge_tier_interface_ruled(case: Case) -> None:
    case(tier_interface_ruled)
