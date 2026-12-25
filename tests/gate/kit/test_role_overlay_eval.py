"""The pytest items of tests/gate/kit/role_overlay_eval.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from role_overlay_eval import (
    eval_default,
    eval_default_refused,
    eval_records,
    level_checked,
    not_default_proof,
    verdict_names,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/role_overlay_eval.py"


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-eval", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
def test_overlay_eval_records(case: Case) -> None:
    case(eval_records)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-eval-default", source=SOURCE)
@pytest.mark.criterion("roles#acceptance-overlay-eval-default-box", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
def test_overlay_eval_default(case: Case) -> None:
    case(eval_default)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-eval-default", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
def test_overlay_eval_default_refused(case: Case) -> None:
    case(eval_default_refused)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-eval", source=SOURCE)
@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
def test_overlay_eval_level_checked(case: Case) -> None:
    case(level_checked)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-qc", source=SOURCE)
def test_overlay_qc_verdict(case: Case) -> None:
    case(verdict_names)


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-overlay-not-default-proof", source=SOURCE)
def test_overlay_not_default_proof(case: Case) -> None:
    case(not_default_proof)
