"""The pytest item of tests/gate/kit/spec_status_model.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spec_status_model import model_falls

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-status-model-falls", source="tests/gate/kit/spec_status_model.py"
)
def test_status_model_falls(case: Case) -> None:
    case(model_falls)
