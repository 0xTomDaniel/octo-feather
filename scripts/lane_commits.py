#!/usr/bin/env python3
"""A lane's commits over its base, read once by every reader of them: merge-ask's git facts
(scripts/merge_ask.py) and the criteria a lane's own commits make stale (stale below;
octo-feather-qc and its --stale, quality spec #qc-reprove), which the gate's capture claims read
too (tests/gate/conftest.py)."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple, cast

import tomllib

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


class Stale(NamedTuple):
    """A built criterion the lane's own commits make stale: its STATUS file (under the repo root),
    its ANCHOR, its id CID (<spec>#<anchor>), the changed PATHS its contract entry covers or its
    row names, and of those, GONE, each test its row names that the lane deleted."""

    status: Path
    anchor: str
    cid: str
    paths: list[str]
    gone: tuple[str, ...] = ()


def stale(root: Path | str, head: str, base: str) -> list[Stale]:
    """Each criterion built at BASE (the default branch) whose contract entry there (qc.toml's
    [demo."<spec>#<anchor>"] covers, a file, or a folder and all under it) covers a path one of
    the lane's own commits (commits, own_paths: HEAD over BASE) changes, or whose status row there
    names a test (its file, of a `path::name` selector) one of them changes and HEAD lacks: the
    lane deleted it, as octo-feather-spec-status reads a named test gone; and that HEAD's status
    file still holds (quality spec #qc-reprove). Read at BASE, not HEAD: a lane's qc commit that
    sets a failed one planned leaves it in the set until it passes. Git runs in ROOT; a read git
    refuses raises subprocess.CalledProcessError."""
    top = Path(root)

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args],  # noqa: S607 (git from PATH)
            cwd=top,
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    own = own_paths(commits(head, base, git))
    if not own:
        return []
    listed = git("ls-tree", "-r", "--name-only", "-z", base, "--", "qc.toml", "docs/specs")
    names = [n for n in listed.split("\0") if n]
    contract: dict[str, Any] = (
        cast("dict[str, Any]", tomllib.loads(git("show", f"{base}:qc.toml")).get("demo", {}))
        if "qc.toml" in names
        else {}
    )
    at_head = set(git("ls-tree", "-r", "--name-only", "-z", head).split("\0"))
    deleted = {f for f in own if f not in at_head}
    out: list[Stale] = []
    for name in sorted(
        n for n in names if n.startswith("docs/specs/") and n.endswith(".status.json")
    ):
        now = top / name
        if not now.is_file():
            continue
        data: dict[str, Any] = json.loads(git("show", f"{base}:{name}"))
        held: dict[str, Any] = json.loads(now.read_text(encoding="utf-8")).get("criteria", {})
        spec = str(data.get("spec", "")).removesuffix(".spec.html")
        for anchor, row in cast("dict[str, dict[str, Any]]", data.get("criteria", {})).items():
            cid = f"{spec}#{anchor}"
            entry = cast("dict[str, Any]", contract.get(cid, {}))
            covers = [str(c).rstrip("/") for c in entry.get("covers", [])]
            paths = {f for f in own if any(f == c or f.startswith(f"{c}/") for c in covers)}
            gone = {str(t).split("::", 1)[0] for t in row.get("tests", [])} & deleted
            if row.get("status") == "built" and paths | gone and anchor in held:
                out.append(Stale(now, anchor, cid, sorted(paths | gone), tuple(sorted(gone))))
    return out
