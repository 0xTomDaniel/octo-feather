"""The pytest items of tests/gate/kit/agent_scratch.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from agent_scratch import close_in_use, closed, expired, killed, parked

Case = Callable[..., None]
linux = pytest.mark.skipif(sys.platform == "darwin", reason="the Herdr stand-in reads /proc")


@linux
def test_agent_scratch_closed(case: Case) -> None:
    case(closed)


@linux
def test_agent_scratch_parked(case: Case) -> None:
    case(parked)


@linux
def test_agent_scratch_expired(case: Case) -> None:
    case(expired)


@linux
def test_agent_scratch_close_in_use(case: Case) -> None:
    case(close_in_use)


@linux
def test_agent_scratch_killed(case: Case) -> None:
    case(killed)
