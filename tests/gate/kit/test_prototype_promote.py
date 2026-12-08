"""The pytest items of tests/gate/kit/prototype_promote.py's scenarios (what each proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from prototype_promote import (
    promote_conflict,
    promote_conflict_realcase,
    promote_help,
    promote_killed,
    promote_realcase,
    promote_refused,
    promote_stopped,
    promote_throwaway,
    promote_unclean,
    promote_whole,
)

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
    "prototyping#acceptance-promotion-conflict", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_conflict(case: Case) -> None:
    case(promote_conflict)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion-conflict", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_conflict_realcase(case: Case) -> None:
    case(promote_conflict_realcase)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_whole(case: Case) -> None:
    case(promote_whole)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-disposable-no-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_throwaway(case: Case) -> None:
    case(promote_throwaway)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion-stopped", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_killed(case: Case) -> None:
    case(promote_killed)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion-stopped", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_unclean(case: Case) -> None:
    case(promote_unclean)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion-stopped", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_stopped(case: Case) -> None:
    case(promote_stopped)


def test_promote_help(case: Case) -> None:
    case(promote_help)
