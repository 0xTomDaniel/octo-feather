"""The pytest items of tests/gate/kit/lane_reflect.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from lane_reflect import alone, archive_findings, malformed, refusals

Case = Callable[..., None]


def test_lane_reflect_alone(case: Case) -> None:
    case(alone)


@pytest.mark.criterion("comms#acceptance-reflect-lane", source="tests/gate/kit/lane_reflect.py")
def test_lane_reflect_archive_findings(case: Case) -> None:
    case(archive_findings)


@pytest.mark.criterion(
    "comms#acceptance-reflect-before-archive", source="tests/gate/kit/lane_reflect.py"
)
def test_lane_reflect_refusals(case: Case) -> None:
    case(refusals)


def test_lane_reflect_malformed(case: Case) -> None:
    case(malformed)
