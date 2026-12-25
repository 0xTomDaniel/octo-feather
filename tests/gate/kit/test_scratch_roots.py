"""The pytest items of tests/gate/kit/scratch_roots.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from scratch_roots import checkout, exits, kept, killed, lanes, orphan, outlived, short

Case = Callable[..., None]


def test_exits(case: Case) -> None:
    case(exits)


def test_killed(case: Case) -> None:
    case(killed)


@pytest.mark.parametrize("how", ["cwd", "tmpdir"])
def test_orphan(case: Case, how: str) -> None:
    case(orphan, how)


@pytest.mark.parametrize("how", ["cwd", "tmpdir"])
def test_outlived(case: Case, how: str) -> None:
    case(outlived, how)


def test_kept(case: Case) -> None:
    case(kept)


def test_checkout(case: Case) -> None:
    case(checkout)


def test_short(case: Case) -> None:
    case(short)


@pytest.mark.criterion("comms#acceptance-scratch-by-lane", source="tests/gate/kit/scratch_roots.py")
def test_lanes(case: Case) -> None:
    case(lanes)
