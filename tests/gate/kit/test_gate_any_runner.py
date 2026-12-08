"""The pytest items of tests/gate/kit/gate_any_runner.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from gate_any_runner import gate_time, slot, slot_failed

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-gate-slot-any-runner")
def test_slot(case: Case) -> None:
    case(slot)


@pytest.mark.criterion("quality#acceptance-gate-slot-any-runner")
def test_slot_failed(case: Case) -> None:
    case(slot_failed)


@pytest.mark.criterion("quality#acceptance-gate-time-any-runner")
def test_gate_time(case: Case) -> None:
    case(gate_time)
