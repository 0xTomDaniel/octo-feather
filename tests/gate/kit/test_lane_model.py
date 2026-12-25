"""The pytest item of tests/gate/kit/lane_model.py's scenario (what it proves: its docstring), run
as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from lane_model import digest_model_count

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-digest-stale-model-count", source="tests/gate/kit/lane_model.py"
)
def test_lane_digest_model_count(case: Case) -> None:
    case(digest_model_count)
