"""The pytest items of tests/gate/kit/parity_lever.py's scenarios (what each proves: its
docstrings), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from parity_lever import (
    background_run,
    e2e_family,
    needs_as_git_holds,
    network_unreached,
    opened_past_collection,
    sandbox_not_started,
    stopped,
    xargs_copy_repaired,
)

Case = Callable[..., None]


def test_needs_as_git_holds(case: Case) -> None:
    case(needs_as_git_holds)


@pytest.mark.criterion("quality#acceptance-parity-network-free")
def test_network_unreached(case: Case) -> None:
    case(network_unreached)


@pytest.mark.criterion("quality#acceptance-parity-pass-told")
def test_sandbox_not_started(case: Case) -> None:
    case(sandbox_not_started)


def test_xargs_copy_repaired(case: Case) -> None:
    case(xargs_copy_repaired)


def test_background_run(case: Case) -> None:
    case(background_run)


def test_e2e_family(case: Case) -> None:
    case(e2e_family)


@pytest.mark.criterion("quality#acceptance-parity-pass-told")
def test_opened_past_collection(case: Case) -> None:
    case(opened_past_collection)


@pytest.mark.parametrize("signal", ["TERM", "INT"])
def test_stopped(case: Case, signal: str) -> None:
    case(stopped, signal)
