"""The pytest item of tests/gate/kit/qa_cases_checked.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from qa_cases_checked import refused

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-qa-cases-checked")
def test_refused(case: Case) -> None:
    case(refused)
