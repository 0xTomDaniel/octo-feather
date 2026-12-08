"""quality#acceptance-qc-eval-verdict, every case through `case` (tests/gate/kit/conftest.py), so
under qc's claims each runs through the qc capture: test_same_verdict, test_insufficient and
test_carry run qc on the demo in its sandbox; test_verdict_freshness and test_verdict_insufficient
run `octo-feather-qa --verdict` in the judged repo (the rules: octo-feather-qa --help, Verdict;
seam on #1365); test_verdict_overlay (quality#acceptance-eval-fixture-overlay) the same, a history
fixture's overlay changed staling the pin; Pi a stand-in: integration tests (quality #test-kinds).
The scenarios and their worlds: tests/gate/kit/qc_eval_verdict.py."""

from __future__ import annotations

import sys
from collections.abc import Callable

import pytest
from qc_eval_verdict import (
    carry,
    insufficient,
    same_verdict,
    verdict_freshness,
    verdict_insufficient,
    verdict_overlay,
)

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-qc-eval-verdict")
def test_verdict_freshness(case: Case) -> None:
    case(verdict_freshness)


@pytest.mark.criterion("quality#acceptance-qc-eval-verdict")
def test_verdict_insufficient(case: Case) -> None:
    case(verdict_insufficient)


@pytest.mark.criterion("quality#acceptance-eval-fixture-overlay")
def test_verdict_overlay(case: Case) -> None:
    case(verdict_overlay)


@pytest.mark.e2e
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
@pytest.mark.criterion("quality#acceptance-qc-eval-verdict")
def test_same_verdict(case: Case) -> None:
    case(same_verdict)


@pytest.mark.e2e
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
@pytest.mark.criterion("quality#acceptance-qc-eval-verdict")
def test_insufficient(case: Case) -> None:
    case(insufficient)


@pytest.mark.e2e
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
@pytest.mark.criterion("quality#acceptance-qc-eval-verdict")
def test_carry(case: Case) -> None:
    case(carry)
