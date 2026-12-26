"""The pytest items of tests/gate/kit/lane_verdict_form.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criterion, so carry its tag, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_form import current_form, earlier_form

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_form.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-earlier-form", source=SOURCE)
def test_verdict_earlier_form(case: Case) -> None:
    case(earlier_form)


@pytest.mark.criterion("issue-lifecycle#acceptance-verdict-earlier-form", source=SOURCE)
def test_verdict_earlier_form_current_refused(case: Case) -> None:
    case(current_form)
