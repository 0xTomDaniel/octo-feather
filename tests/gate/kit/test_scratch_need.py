"""The pytest items of tests/gate/kit/scratch_need.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). sized
stands the kernel in inside a user and mount namespace (unshare -Urm; CI: user namespaces on,
.github/workflows), Linux only, as scratch_admission.py's reckoned."""

import sys
from collections.abc import Callable

import pytest
from scratch_need import check_tests, finished, follows, kinds, memory, refused, sized

Case = Callable[..., None]


def test_follows(case: Case) -> None:
    case(follows)


def test_refused(case: Case) -> None:
    case(refused)


def test_check_tests(case: Case) -> None:
    case(check_tests)


def test_memory(case: Case) -> None:
    case(memory)


def test_kinds(case: Case) -> None:
    case(kinds)


def test_finished(case: Case) -> None:
    case(finished)


@pytest.mark.e2e
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_sized(case: Case) -> None:
    case(sized)
