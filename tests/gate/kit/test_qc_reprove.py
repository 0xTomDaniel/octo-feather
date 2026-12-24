"""The pytest items of tests/gate/kit/qc_reprove.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from qc_reprove import carried, claimed, failed_again, kept, main_merge, reproved, shared

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.criterion("quality#acceptance-reprove-stale")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_reproved(case: Case) -> None:
    case(reproved)


@pytest.mark.criterion("quality#acceptance-reprove-stale")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_failed_again(case: Case) -> None:
    case(failed_again)


@pytest.mark.criterion("quality#acceptance-reprove-row")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_kept(case: Case) -> None:
    case(kept)


@pytest.mark.criterion("quality#acceptance-reprove-row")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_carried(case: Case) -> None:
    case(carried)


@pytest.mark.criterion("quality#acceptance-built-links")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_claimed(case: Case) -> None:
    case(claimed)


@pytest.mark.criterion("quality#acceptance-reprove-main")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_main_merge(case: Case) -> None:
    case(main_merge)


@pytest.mark.criterion("quality#acceptance-reprove-once")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_shared(case: Case) -> None:
    case(shared)
