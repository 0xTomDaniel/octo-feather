"""The pytest item of tests/gate/kit/lane_skipped_duplicate.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py). It serves a
rule (docs/adr/0008, #1493), no criterion, so carries no tag."""

from collections.abc import Callable

from lane_skipped_duplicate import merge_ask

Case = Callable[..., None]


def test_merge_ask_skipped_duplicate(case: Case) -> None:
    case(merge_ask)
