"""The pytest items of tests/gate/kit/prototype_disposable.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from prototype_disposable import prototyper_spawned, spike_outside, throwaway_ends

Case = Callable[..., None]


@pytest.mark.criterion(
    "prototyping#acceptance-disposable-outside", source="tests/gate/kit/prototype_disposable.py"
)
def test_prototype_disposable_spike_outside(case: Case) -> None:
    case(spike_outside)


def test_prototype_disposable_throwaway_ends(case: Case) -> None:
    case(throwaway_ends)


def test_prototype_disposable_prototyper_spawned(case: Case) -> None:
    case(prototyper_spawned)
