"""The pytest items of tests/gate/kit/prototype_promote.py's scenarios (what each proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from prototype_promote import (
    promote_backup_raw,
    promote_backup_sweep,
    promote_conflict,
    promote_conflict_realcase,
    promote_help,
    promote_hidden_edit,
    promote_killed_checkout,
    promote_killed_transitions,
    promote_realcase,
    promote_refused,
    promote_restore_refused,
    promote_restore_sweep,
    promote_stopped,
    promote_throwaway,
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
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_killed_checkout(case: Case) -> None:
    case(promote_killed_checkout)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_killed_transitions(case: Case) -> None:
    case(promote_killed_transitions)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
@pytest.mark.parametrize("phase", ["promotion", "resume-all", "resume-deleted"])
def test_promote_backup_sweep(case: Case, phase: str) -> None:
    case(promote_backup_sweep, phase)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_backup_raw(case: Case) -> None:
    case(promote_backup_raw)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_restore_refused(case: Case) -> None:
    case(promote_restore_refused)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_restore_sweep(case: Case) -> None:
    case(promote_restore_sweep)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_hidden_edit(case: Case) -> None:
    case(promote_hidden_edit)


@pytest.mark.e2e
@pytest.mark.criterion(
    "prototyping#acceptance-promotion-stopped", source="tests/gate/kit/prototype_promote.py"
)
def test_promote_stopped(case: Case) -> None:
    case(promote_stopped)


def test_promote_help(case: Case) -> None:
    case(promote_help)
