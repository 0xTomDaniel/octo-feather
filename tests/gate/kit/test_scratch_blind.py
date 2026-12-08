"""The pytest item of tests/gate/kit/scratch_blind.py's scenario (what it proves: its docstring),
run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from scratch_blind import blind

Case = Callable[..., None]


@pytest.mark.skipif(sys.platform == "darwin", reason="user namespaces: unshare (Linux)")
def test_scratch_blind(case: Case) -> None:
    case(blind)
