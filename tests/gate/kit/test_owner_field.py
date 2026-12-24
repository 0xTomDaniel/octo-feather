"""The pytest items of tests/gate/kit/owner_field.py's scenarios (what each proves: its docstring),
run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from owner_field import (
    accepted_history,
    changed_commit_refused,
    empty_commit_passes,
    prototype_history,
    qc_status_commit,
    refuse_then_amend,
    reword_older,
    writer_refused,
)

Case = Callable[..., None]


def test_refuse_then_amend(case: Case) -> None:
    case(refuse_then_amend)


def test_reword_older(case: Case) -> None:
    case(reword_older)


def test_qc_status_commit(case: Case) -> None:
    case(qc_status_commit)


def test_empty_commit_passes(case: Case) -> None:
    case(empty_commit_passes)


def test_changed_commit_refused(case: Case) -> None:
    case(changed_commit_refused)


def test_accepted_history(case: Case) -> None:
    case(accepted_history)


def test_writer_refused(case: Case) -> None:
    case(writer_refused)


@pytest.mark.criterion(
    "prototyping#acceptance-spec-pr-artifacts", source="tests/gate/kit/owner_field.py"
)
def test_prototype_history(case: Case) -> None:
    case(prototype_history)
