"""The pytest items of tests/gate/kit/prototype_promote.py's scenarios (what each proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from prototype_promote import promote_realcase, promote_refused, promote_throwaway

Case = Callable[..., None]


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_realcase(case: Case) -> None:
    case(promote_realcase)


def test_promote_refused(case: Case) -> None:
    case(promote_refused)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-disposable-no-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_throwaway(case: Case) -> None:
    case(promote_throwaway)
