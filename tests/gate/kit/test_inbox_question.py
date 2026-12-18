"""The pytest items of tests/gate/kit/inbox_question.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged
with the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_question import (
    agent_refused,
    comment_refused,
    director_question,
    inbox_empty,
    inbox_empty_no_state,
    question_answered,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_question.py"


@pytest.mark.criterion("inbox#acceptance-inbox-empty", source=SOURCE)
def test_inbox_empty(case: Case) -> None:
    case(inbox_empty)


@pytest.mark.criterion("inbox#acceptance-inbox-empty", source=SOURCE)
def test_inbox_empty_no_state(case: Case) -> None:
    case(inbox_empty_no_state)


@pytest.mark.criterion("inbox#acceptance-director-question", source=SOURCE)
def test_director_question(case: Case) -> None:
    case(director_question)


@pytest.mark.criterion("inbox#acceptance-question-answered", source=SOURCE)
def test_question_answered(case: Case) -> None:
    case(question_answered)


@pytest.mark.criterion("inbox#acceptance-question-answered", source=SOURCE)
def test_comment_refused(case: Case) -> None:
    case(comment_refused)


@pytest.mark.criterion("inbox#acceptance-agent-refused", source=SOURCE)
def test_agent_refused(case: Case) -> None:
    case(agent_refused)
