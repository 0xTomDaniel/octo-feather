"""The pytest item of tests/gate/kit/gate_tmp.py's scenario (what it proves: its docstring), run
as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from gate_tmp import note

Case = Callable[..., None]


@pytest.mark.e2e  # real user and mount namespaces (quality #test-kinds)
@pytest.mark.skipif(sys.platform == "darwin", reason="namespaces: unshare (Linux)")
def test_note(case: Case) -> None:
    case(note)
