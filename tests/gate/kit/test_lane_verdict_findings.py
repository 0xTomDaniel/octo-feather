"""The pytest items of tests/gate/kit/lane_verdict_findings.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_findings import finding_fields, finding_kind_form, finding_shadow

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_findings.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-fields", source=SOURCE)
def test_finding_fields(case: Case) -> None:
    case(finding_fields)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-kind-form", source=SOURCE)
def test_finding_kind_form(case: Case) -> None:
    case(finding_kind_form)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-shadow", source=SOURCE)
def test_finding_shadow(case: Case) -> None:
    case(finding_shadow)
