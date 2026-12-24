"""The pytest items of tests/gate/kit/compaction_point.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from compaction_point import defaults, none, point

Case = Callable[..., None]
SOURCE = "tests/gate/kit/compaction_point.py"


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-compaction-point", source=SOURCE)
def test_compaction_point(case: Case) -> None:
    case(point)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-compaction-defaults", source=SOURCE)
def test_compaction_defaults(case: Case) -> None:
    case(defaults)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-compaction-none", source=SOURCE)
def test_compaction_none(case: Case) -> None:
    case(none)
