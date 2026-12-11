"""The pytest items of tests/gate/kit/lane_verdict_severe.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_severe import digest_told, finding_severe, follow_up, follow_up_resolution

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_severe.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-severe", source=SOURCE)
def test_finding_severe(case: Case) -> None:
    case(finding_severe)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-follow-up", source=SOURCE)
def test_finding_follow_up(case: Case) -> None:
    case(follow_up)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-follow-up", source=SOURCE)
def test_finding_follow_up_resolution(case: Case) -> None:
    case(follow_up_resolution)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-follow-up", source=SOURCE)
def test_finding_follow_up_digest(case: Case) -> None:
    case(digest_told)
