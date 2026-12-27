"""The pytest items of tests/gate/kit/template_languages_typescript.py's scenarios (what they
prove: its docstring), each run as that file's command through `case`
(tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from template_languages_typescript import (
    CHANGES,
    bare_vitest,
    claims_gate,
    fast,
    full_gate,
    layer_break,
    refusals,
    rules,
    starter_verify,
    state_dir,
    type_error,
    unwired_tools,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/template_languages_typescript.py"


@pytest.mark.criterion(
    "templates#acceptance-fresh-green", "templates#acceptance-cli-json", source=SOURCE
)
@pytest.mark.e2e  # the real static tools passing a fresh repo: its purpose is those tools working
def test_full_gate(case: Case) -> None:
    case(full_gate)


def test_rules(case: Case) -> None:
    case(rules)


@pytest.mark.skipif(sys.platform == "darwin", reason="the qc sandbox needs Linux")
@pytest.mark.e2e  # the real qc sandbox runs (quality spec #test-kinds)
def test_claims_gate(case: Case) -> None:
    case(claims_gate)


def test_refusals(case: Case) -> None:
    case(refusals)


@pytest.mark.parametrize("which", sorted(CHANGES))
def test_fast(case: Case, which: str) -> None:
    case(fast, which)


@pytest.mark.parametrize("which", ["afile", "ro"])
def test_state_dir(case: Case, which: str) -> None:
    case(state_dir, which)


def test_bare_vitest(case: Case) -> None:
    case(bare_vitest)


@pytest.mark.criterion("templates#acceptance-type-error", source=SOURCE)
def test_type_error(case: Case) -> None:
    case(type_error)


@pytest.mark.criterion("templates#acceptance-layer-break", source=SOURCE)
def test_layer_break(case: Case) -> None:
    case(layer_break)


@pytest.mark.criterion("templates#acceptance-starter-verify", source=SOURCE)
def test_starter_verify(case: Case) -> None:
    case(starter_verify)


@pytest.mark.criterion("templates#acceptance-fresh-green", source=SOURCE)
def test_unwired_tools(case: Case) -> None:
    case(unwired_tools)
