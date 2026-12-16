"""The pytest items of tests/gate/kit/qc_prior.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from qc_prior import cheap, unproved, withdrawn

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.criterion("quality#acceptance-prior-cheap")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_prior_cheap(case: Case) -> None:
    case(cheap)


@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_prior_unproved(case: Case) -> None:
    case(unproved)


@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_prior_withdrawn(case: Case) -> None:
    case(withdrawn)
