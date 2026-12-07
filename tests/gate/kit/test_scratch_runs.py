"""The pytest items of tests/gate/kit/scratch_runs.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from scratch_runs import qa, qc

Case = Callable[..., None]


def test_qa(case: Case) -> None:
    case(qa)


def test_qc(case: Case) -> None:
    case(qc)
