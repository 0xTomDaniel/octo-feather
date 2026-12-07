"""The pytest items of tests/gate/kit/qc_prototype_compare.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). Each
proves its criterion, so carries the tag, its source that file (quality #qc-capture); each drives a
real browser in the real qc sandbox, so is end-to-end (quality #test-kinds)."""

import sys
from collections.abc import Callable

import pytest
from qc_prototype_compare import built_unanswered, built_unreadable, over, prior_over, within

Case = Callable[..., None]
SOURCE = "tests/gate/kit/qc_prototype_compare.py"
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-qc-compare", source=SOURCE)
def test_qc_compare_over(case: Case) -> None:
    case(over)


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-qc-compare", source=SOURCE)
def test_qc_compare_prior_over(case: Case) -> None:
    case(prior_over)


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-qc-compare", source=SOURCE)
def test_qc_compare_built_unanswered(case: Case) -> None:
    case(built_unanswered)


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-qc-compare", source=SOURCE)
def test_qc_compare_built_unreadable(case: Case) -> None:
    case(built_unreadable)


@pytest.mark.e2e
@pytest.mark.criterion("prototyping#acceptance-qc-compare-within", source=SOURCE)
def test_qc_compare_within(case: Case) -> None:
    case(within)
