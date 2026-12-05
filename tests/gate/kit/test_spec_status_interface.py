"""The pytest items of tests/gate/kit/spec_status_interface.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). The
items proving a criterion carry its tag, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from spec_status_interface import malformed, well_formed

Case = Callable[..., None]
SOURCE = "tests/gate/kit/spec_status_interface.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-interface-call", source=SOURCE)
def test_spec_status_interface_well_formed(case: Case) -> None:
    case(well_formed)


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-interface-call", source=SOURCE)
def test_spec_status_interface_malformed(case: Case) -> None:
    case(malformed)
