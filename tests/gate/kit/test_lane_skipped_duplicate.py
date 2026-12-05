"""The pytest items of tests/gate/kit/lane_skipped_duplicate.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py). They
serve a rule (docs/adr/0008, #1493), no criterion, so carry no tag."""

from collections.abc import Callable

from lane_skipped_duplicate import ci_start, merge_ask

Case = Callable[..., None]


def test_merge_ask_skipped_duplicate(case: Case) -> None:
    case(merge_ask)


def test_ci_start_skipped_duplicate(case: Case) -> None:
    case(ci_start)
