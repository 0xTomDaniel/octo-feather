"""The pytest items of tests/gate/kit/prototype_call.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). Each
proves prototyping#acceptance-interface-call, so carries its tag, its source that file (quality
#qc-capture); each drives a real browser and the real qc sandbox or review host, so is end-to-end
(quality #test-kinds)."""

import sys
from collections.abc import Callable

import pytest
from prototype_call import logged, refused

Case = Callable[..., None]
SOURCE = "tests/gate/kit/prototype_call.py"
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-interface-call", source=SOURCE)
def test_interface_call_logged(case: Case) -> None:
    case(logged)


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-interface-call", source=SOURCE)
def test_interface_call_refused(case: Case) -> None:
    case(refused)
