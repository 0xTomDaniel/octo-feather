"""The pytest item of tests/gate/kit/lane_post_merge_worktree.py's scenario (what it proves: its
docstring), run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

from lane_post_merge_worktree import lane_worktree

Case = Callable[..., None]


def test_lane_post_merge_lane_worktree(case: Case) -> None:
    case(lane_worktree)
