"""The deterministic analysis (spec quality#acceptance-qa-analyst; rules: octo-feather-qa --help,
Analysis): the tagged items and the usage exits run tests/gate/kit/qa_analyst.py's scenarios (what
they prove: its docstring) as that file's command through `case` (tests/gate/kit/conftest.py), so
a claims gate captures them; --analyze's rerun of a stored run is the command's
(test_analyze_rerun), its stored run produced in-process as the scenarios produce theirs."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from typing import TYPE_CHECKING

import pytest
from qa_analyst import COMPARED, HEAD, analyze_usage, compared, comparison, no_baseline, variance
from testkit import Scratch
from testkit.qa_box import Q, Qa

if TYPE_CHECKING:
    from pathlib import Path

Case = Callable[..., None]


@pytest.fixture
def q(tmp_path: Path) -> Qa:
    """One test's qa world (testkit/qa_box.py's Qa) in its own scratch."""
    return Qa(Scratch(tmp_path))


@pytest.mark.criterion("quality#acceptance-qa-analyst")
def test_comparison(case: Case) -> None:
    case(comparison)


@pytest.mark.criterion("quality#acceptance-qa-analyst")
def test_variance(case: Case) -> None:
    case(variance)


@pytest.mark.criterion("quality#acceptance-qa-analyst")
def test_no_baseline(case: Case) -> None:
    case(no_baseline)


def test_analyze_rerun(q: Qa) -> None:
    """--analyze on a stored run (one --baseline run each of same and costly, each run's time
    stated): their flags, from summary.json alone, starting no pi and no sandbox (a poison pi
    first on PATH, which no rerun may start)."""
    ev = compared(q, "same", "costly", runs=1, stated=True)
    poison = q.t / "poison"
    poison.mkdir()
    (poison / "pi").write_text(f"#!/bin/sh\ntouch {q.t / 'ran'}\nexit 99\n")
    (poison / "pi").chmod(0o755)
    env = {"PATH": f"{poison}:{q.s.env['PATH']}"}
    p = subprocess.run(
        [Q, "--analyze", str(ev.run_dir)],
        env={**q.s.env, **env},
        capture_output=True,
        text=True,
        check=False,
    )
    assert p.returncode == 0, p
    rerun = p.stdout.splitlines()
    assert rerun[rerun.index(HEAD) :] == COMPARED, f"rerun: {p.stdout}"
    assert not (q.t / "ran").exists(), f"the rerun started pi: {p.stdout}"
    assert "qc sandbox" not in p.stdout + p.stderr, f"the rerun started a sandbox: {p.stderr}"


def test_analyze_usage(case: Case) -> None:
    case(analyze_usage)
