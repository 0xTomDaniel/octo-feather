"""The pytest item of tests/gate/kit/qa_long_path.py's scenario (what it proves: its docstring), run
as that file's command through `case` (tests/gate/kit/conftest.py). End to end: the kit copy's
octo-feather-qa runs the case in the qc sandbox (needs unprivileged user namespaces, as
tests/qa-rt.sh)."""

import sys
from collections.abc import Callable

import pytest
from qa_long_path import loads_long_kit

Case = Callable[..., None]


@pytest.mark.e2e
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_loads_long_kit(case: Case) -> None:
    case(loads_long_kit)
