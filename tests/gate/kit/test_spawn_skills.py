"""The pytest items of tests/gate/kit/spawn_skills.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from spawn_skills import no_skill_leak, target_agents_md

Case = Callable[..., None]


@pytest.mark.e2e
@pytest.mark.criterion("roles#acceptance-no-skill-leak", source="tests/gate/kit/spawn_skills.py")
def test_no_skill_leak(case: Case) -> None:
    case(no_skill_leak)


@pytest.mark.e2e
@pytest.mark.criterion(
    "templates#acceptance-target-agents-md", source="tests/gate/kit/spawn_skills.py"
)
def test_target_agents_md(case: Case) -> None:
    case(target_agents_md)
