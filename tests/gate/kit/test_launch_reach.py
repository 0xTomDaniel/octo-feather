"""The pytest items of tests/gate/kit/launch_reach.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from launch_reach import once, other_model, proof, redone, unserved, window, window_unrecorded

Case = Callable[..., None]
SOURCE = "tests/gate/kit/launch_reach.py"


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-proof", source=SOURCE)
def test_reach_proof(case: Case) -> None:
    case(proof)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-once", source=SOURCE)
def test_reach_once(case: Case) -> None:
    case(once)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-unserved", source=SOURCE)
def test_reach_unserved(case: Case) -> None:
    case(unserved)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-other-model", source=SOURCE)
def test_reach_other_model(case: Case) -> None:
    case(other_model)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-redone", source=SOURCE)
def test_reach_redone(case: Case) -> None:
    case(redone)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-window", source=SOURCE)
def test_reach_window(case: Case) -> None:
    case(window)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-reach-window", source=SOURCE)
def test_reach_window_unrecorded(case: Case) -> None:
    case(window_unrecorded)
