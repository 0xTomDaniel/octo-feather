"""The pytest items of tests/gate/kit/qa_grading.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from qa_grading import (
    qa_before_tool,
    qa_cap_batch,
    qa_declared,
    qa_field_lines,
    qa_rt,
    qa_rt_targets,
    qa_spec_anchors,
    qa_stop,
)

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_declared(case: Case) -> None:
    case(qa_declared)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_field_lines(case: Case) -> None:
    case(qa_field_lines)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_before_tool(case: Case) -> None:
    case(qa_before_tool)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_spec_anchors(case: Case) -> None:
    case(qa_spec_anchors)


@pytest.mark.criterion("quality#acceptance-qa-skill-triggers")
def test_qa_cap_batch(case: Case) -> None:
    case(qa_cap_batch)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-skill-triggers")
def test_qa_stop(case: Case) -> None:
    case(qa_stop)


@pytest.mark.criterion(
    "quality#acceptance-qa-per-case",
    "quality#acceptance-qa-skill-triggers",
    "quality#acceptance-qa-role-cases",
)
def test_qa_rt(case: Case) -> None:
    case(qa_rt)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_rt_targets(case: Case) -> None:
    case(qa_rt_targets)
