"""The pytest items of tests/gate/kit/scratch_roots.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from scratch_roots import exits, kept, killed, orphan

Case = Callable[..., None]


def test_exits(case: Case) -> None:
    case(exits)


def test_killed(case: Case) -> None:
    case(killed)


def test_orphan(case: Case) -> None:
    case(orphan)


def test_kept(case: Case) -> None:
    case(kept)
