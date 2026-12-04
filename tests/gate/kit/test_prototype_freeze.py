"""The pytest items of tests/gate/kit/prototype_freeze.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). Each
proves its criterion, so carries the tag, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from prototype_freeze import open_note, settled

Case = Callable[..., None]
SOURCE = "tests/gate/kit/prototype_freeze.py"


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-freeze-open-note", source=SOURCE)
def test_freeze_open_note(case: Case) -> None:
    case(open_note)


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-freeze", source=SOURCE)
def test_freeze_settled(case: Case) -> None:
    case(settled)
