"""The pytest items of tests/gate/kit/capture_any_runner.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from capture_any_runner import any_runner, browser, leftover, results_unread

Case = Callable[..., None]
pytestmark = pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")


@pytest.mark.criterion("quality#acceptance-capture-any-runner")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_any_runner(case: Case) -> None:
    case(any_runner)


@pytest.mark.criterion("quality#acceptance-capture-results-unread")
def test_results_unread(case: Case) -> None:
    case(results_unread)


@pytest.mark.criterion("quality#acceptance-capture-leftover-error")
@pytest.mark.e2e  # the real qc sandbox runs
def test_leftover(case: Case) -> None:
    case(leftover)


@pytest.mark.criterion("quality#acceptance-capture-browser-any-runner")
@pytest.mark.e2e  # the real qc sandbox runs, a headless browser in it
def test_browser(case: Case) -> None:
    case(browser)
