"""The pytest items of tests/gate/kit/inbox_merge_ask.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged
with the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_merge_ask import (
    answer_choice,
    answer_comment,
    answer_twice,
    answer_unreached,
    ask_shown,
    director_told,
    inbox_lists,
    spec_pr_raised,
    tier_three_waits,
)

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_merge_ask.py"


@pytest.mark.criterion("issue-lifecycle#acceptance-tier-three-waits", source=SOURCE)
def test_tier_three_waits(case: Case) -> None:
    case(tier_three_waits)


@pytest.mark.criterion("issue-lifecycle#acceptance-spec-pr-relay-merge", source=SOURCE)
def test_spec_pr_raised(case: Case) -> None:
    case(spec_pr_raised)


@pytest.mark.criterion("inbox#acceptance-inbox-lists", source=SOURCE)
def test_inbox_lists(case: Case) -> None:
    case(inbox_lists)


@pytest.mark.criterion("inbox#acceptance-ask-shown", source=SOURCE)
def test_ask_shown(case: Case) -> None:
    case(ask_shown)


@pytest.mark.criterion("inbox#acceptance-answer-choice", source=SOURCE)
def test_answer_choice(case: Case) -> None:
    case(answer_choice)


@pytest.mark.criterion("inbox#acceptance-answer-comment", source=SOURCE)
def test_answer_comment(case: Case) -> None:
    case(answer_comment)


@pytest.mark.criterion("inbox#acceptance-answer-unreached", source=SOURCE)
def test_answer_unreached(case: Case) -> None:
    case(answer_unreached)


@pytest.mark.criterion("inbox#acceptance-answer-twice", source=SOURCE)
def test_answer_twice(case: Case) -> None:
    case(answer_twice)


@pytest.mark.criterion("inbox#acceptance-director-told", source=SOURCE)
def test_director_told(case: Case) -> None:
    case(director_told)
