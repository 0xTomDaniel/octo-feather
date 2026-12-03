#!/usr/bin/env python3
"""A lane's commits over its base, read once by every reader of them: merge-ask's git facts
(scripts/merge_ask.py) and the criteria a lane's own commits make stale (octo-feather-qc
--stale, quality spec #qc-reprove), which the gate's capture claims read too
(tests/gate/conftest.py)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable


@dataclass(frozen=True)
class LaneCommit:
    """One commit HEAD has and the base lacks: its SHA, its PARENTS, and the FILES a one-parent
    commit changes (git diff-tree), empty for a merge."""

    sha: str
    parents: tuple[str, ...]
    files: frozenset[str] = frozenset()


def commits(head: str, base: str, git: Callable[..., str]) -> list[LaneCommit]:
    """Each commit HEAD has and BASE lacks (`git rev-list --reverse --parents HEAD ^BASE`), oldest
    first, each one-parent commit with the files it changes. GIT runs git with its arguments and
    returns its stdout, raising on a failed read."""
    out: list[LaneCommit] = []
    walk = git("rev-list", "--reverse", "--parents", head, f"^{base}").split("\n")
    for c, *parents in filter(None, (ln.split() for ln in walk)):
        files: frozenset[str] = frozenset()
        if len(parents) == 1:
            diff = git("diff-tree", "--no-commit-id", "--name-only", "-r", "-z", c)
            files = frozenset(filter(None, diff.split("\0")))
        out.append(LaneCommit(c, tuple(parents), files))
    return out


def own_paths(lane: Iterable[LaneCommit]) -> dict[str, list[str]]:
    """The lane's own changes: each path a one-parent commit of LANE changes, with those commits.
    A merge changes none of its own, so a merge of main, the main commits it brings (not in LANE:
    the base has them) and its resolution are aside (quality spec #qc-reprove)."""
    paths: dict[str, list[str]] = {}
    for c in lane:
        for f in sorted(c.files):
            paths.setdefault(f, []).append(c.sha)
    return paths
