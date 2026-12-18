"""The pytest items of tests/gate/kit/qc_sandbox.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from qc_sandbox import (
    blocking_stdio,
    by_hand,
    live_survivor,
    merge_remake,
    midrun,
    nested,
    network,
    node_stderr,
    pi_entry_gone,
    reaped,
    refused_host,
    same_session,
    slow_which,
    srt_missing,
    vanished,
)

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_by_hand(case: Case) -> None:
    case(by_hand)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_slow_which(case: Case) -> None:
    case(slow_which)


def test_srt_missing(case: Case) -> None:
    case(srt_missing)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_network(case: Case) -> None:
    case(network)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_nested(case: Case) -> None:
    case(nested)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_refused_host(case: Case) -> None:
    case(refused_host)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_blocking_stdio(case: Case) -> None:
    case(blocking_stdio)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_reaped(case: Case) -> None:
    case(reaped)


@pytest.mark.e2e  # real live descendant outside the judge PID namespace
def test_live_survivor(case: Case) -> None:
    case(live_survivor)


@pytest.mark.e2e  # real srt and namespaces, two runs of one session at once
def test_same_session(case: Case) -> None:
    case(same_session)


@pytest.mark.e2e  # real srt, namespaces and GNU find
def test_vanished(case: Case) -> None:
    case(vanished)


@pytest.mark.e2e  # real srt and namespaces, a real git merge remake beside the run
def test_merge_remake(case: Case) -> None:
    case(merge_remake)


@pytest.mark.e2e  # real srt, namespaces and Node
def test_node_stderr(case: Case) -> None:
    case(node_stderr)


@pytest.mark.e2e  # real srt and namespaces, a Pi entry removed before bwrap binds it
def test_pi_entry_gone(case: Case) -> None:
    case(pi_entry_gone)


@pytest.mark.e2e  # real srt and namespaces (quality spec #test-kinds)
def test_midrun(case: Case) -> None:
    case(midrun)
