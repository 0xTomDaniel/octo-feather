"""The pytest items of tests/gate/kit/gate_tmp.py's scenarios (what they prove: its docstring), each
run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from gate_tmp import alone, beside

Case = Callable[..., None]
LINUX = pytest.mark.skipif(sys.platform == "darwin", reason="namespaces: unshare (Linux)")


@pytest.mark.e2e  # real user, mount and PID namespaces (quality #test-kinds)
@LINUX
def test_alone(case: Case) -> None:
    case(alone)


@pytest.mark.e2e  # real user, mount and PID namespaces (quality #test-kinds)
@LINUX
def test_beside(case: Case) -> None:
    case(beside)
