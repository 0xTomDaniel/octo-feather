"""The pytest items of tests/gate/kit/qc_sandbox_git_once.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from qc_sandbox_git_once import orders, stash_orders, unreachable

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.e2e  # real srt, namespaces and git
def test_orders(case: Case) -> None:
    case(orders)


@pytest.mark.e2e  # real srt, namespaces and git
def test_stash_orders(case: Case) -> None:
    case(stash_orders)


@pytest.mark.e2e  # real srt, namespaces and git
def test_unreachable(case: Case) -> None:
    case(unreachable)
