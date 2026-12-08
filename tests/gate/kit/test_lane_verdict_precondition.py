"""The pytest items of tests/gate/kit/lane_verdict_precondition.py's scenarios (what they prove:
its docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_precondition import recover_seen, replay_gh1459, round_count

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_precondition.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-recover-seen", source=SOURCE)
def test_finding_recover_seen(case: Case) -> None:
    case(recover_seen)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-round-count", source=SOURCE)
def test_finding_round_count(case: Case) -> None:
    case(round_count)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-round-count", source=SOURCE)
def test_finding_round_count_gh1459(case: Case) -> None:
    case(replay_gh1459)
