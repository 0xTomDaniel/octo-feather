"""A prototype candidate built with plain git, by the layout `octo-feather-prototype --help` owns
(The candidate on disk; #1439, #1447), for the items of the spec PR's strip and the lane's
promotion (#1461). One merge commit C on spec/SLUG's first-parent line: C^1 the spec-only state,
C^2 the frozen prototype commit, trailers `Prototype-Candidate: SLUG` and `Prototype-Base: <base>`;
a second freeze first commits W withdrawing the standing candidate (`Prototype-Withdrawn: <it>`).
`strip` makes the spec PR's removing commit on it as `octo-feather-spec-pr --help`, strip, does
(#1462: promote's items need main to hold one, with no gh and no Accept registry).
The messages are the commands', word for word.

Why not the command itself (`octo-feather-prototype freeze`, as tests/gate/kit/prototype_freeze.py
drives it): its freeze needs a started session and the pinned Spec Chat serving the fixture target,
whose prototyper branch is cut at start, before a scenario could add the commit check-owner-field
counts from (so a freeze-built history would pass that check vacuously); octo-feather-spec-pr's
items need an origin and an Accept row in Spec Chat's registry, which that live Spec Chat owns; and
the realcase demo's history was built offline, with no Spec Chat. `freeze` takes GIT, a git runner
in the shaper's checkout (args to stdout), so the realcase demo's history
(testkit/recordings/prototype-realcase.bundle) was built by this same code."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable


def _tree(git: Callable[..., str], base: str, ours: str, theirs: str) -> str:
    return git("merge-tree", "--write-tree", "--merge-base", base, ours, theirs).split()[0]


def _standing(git: Callable[..., str], slug: str, tip: str) -> str | None:
    """The newest candidate of SLUG on TIP's first-parent line no later commit there withdraws."""
    fmt = (
        "--format=%H%x1f%(trailers:key=Prototype-Candidate,valueonly,separator=%x2C)"
        "%x1f%(trailers:key=Prototype-Withdrawn,valueonly,separator=%x2C)%x1e"
    )
    withdrawn: set[str] = set()
    for record in git("log", "--first-parent", fmt, tip).split("\x1e"):
        parts = record.strip("\n").split("\x1f")
        if len(parts) != len(("sha", "candidate", "withdrawn")):
            continue
        sha, candidate, gone = parts
        withdrawn.update(x for x in gone.split(",") if x)
        if candidate == slug and sha not in withdrawn:
            return sha
    return None


def freeze(git: Callable[..., str], slug: str, base: str, prototype: str) -> str:
    """The candidate of prototype/SLUG at commit PROTOTYPE (session base BASE) on the checked-out
    spec/SLUG, after a withdrawing commit when a candidate stands; the branch moved to it."""
    tip = first = git("rev-parse", "HEAD")
    earlier = _standing(git, slug, tip)
    if earlier:
        tree = _tree(git, earlier, tip, earlier + "^1")
        first = git(
            "commit-tree",
            tree,
            "-p",
            tip,
            "-m",
            f"Withdraw prototype candidate {earlier[:12]} from spec/{slug}\n\n"
            "Removes that candidate's prototype change, so the next candidate's first "
            f"parent is the spec-only state.\n\nPrototype-Withdrawn: {earlier}",
        )
    tree = _tree(git, base, first, prototype)
    c = git(
        "commit-tree",
        tree,
        "-p",
        first,
        "-p",
        prototype,
        "-m",
        f"Prototype candidate of spec/{slug}\n\nThe spec-only state {first[:12]} joined "
        f"with prototype/{slug} at {prototype[:12]}: the prototype's whole change since the "
        f"session's base {base[:12]}.\n\nPrototype-Candidate: {slug}\n"
        f"Prototype-Base: {base}",
    )
    git("merge", "-q", "--ff-only", c)
    return c


def strip(git: Callable[..., str], slug: str) -> str:
    """The spec PR's removing commit of the candidate C of SLUG at the checked-out branch's HEAD:
    C's first parent's tree on C, trailers `Owners: none` and `Prototype-Removed: <C>`; the
    branch moved to it."""
    c = git("rev-parse", "HEAD")
    r = git(
        "commit-tree",
        f"{c}^1^{{tree}}",
        "-p",
        c,
        "-m",
        f"Remove prototype {slug} from the spec PR\n\n"
        f"Candidate {c[:12]} reverted against its first parent (git revert -m 1): main's tree "
        "holds none of the prototype's code, which got no review and no QC (prototyping "
        "#to-main-why); the owning lane's first ticket promotes it: octo-feather-lane promote "
        f"{slug}.\n\nOwners: none\nPrototype-Removed: {c}",
    )
    git("merge", "-q", "--ff-only", r)
    return r
