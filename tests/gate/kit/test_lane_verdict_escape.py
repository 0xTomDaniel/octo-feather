"""The pytest items of tests/gate/kit/lane_verdict_escape.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
prove their criteria, so carry their tags, their source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from lane_verdict_escape import escape_clear, escape_scope, escape_seen, shadow_seen

Case = Callable[..., None]
SOURCE = "tests/gate/kit/lane_verdict_escape.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-escape-scope", source=SOURCE)
def test_escape_scope(case: Case) -> None:
    case(escape_scope)


@pytest.mark.criterion("issue-lifecycle#acceptance-escape-clear", source=SOURCE)
def test_escape_clear(case: Case) -> None:
    case(escape_clear)


@pytest.mark.criterion("issue-lifecycle#acceptance-escape-seen", source=SOURCE)
def test_escape_seen(case: Case) -> None:
    case(escape_seen)


@pytest.mark.criterion("issue-lifecycle#acceptance-finding-shadow", source=SOURCE)
def test_shadow_seen(case: Case) -> None:
    case(shadow_seen)
