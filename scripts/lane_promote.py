#!/usr/bin/env python3
"""lane_promote: `octo-feather-lane promote SLUG` (its HELP below), and the prototype history it and
octo-feather-spec-pr read: a candidate (lane 1's layout, scripts/octo-feather-prototype --help, The
candidate on disk) and the spec PR's removing commit (prototyping #to-main-strip, #to-main-promote;
#1461). Read-only git but the one commit promote makes."""

from __future__ import annotations

import subprocess
import sys

from lane_cli import Refuse

# The trailers: a candidate's (octo-feather-prototype's), the spec PR's removing commit's
# (octo-feather-spec-pr's), the promotion commit's (this command's).
CANDIDATE = "Prototype-Candidate"
REMOVED = "Prototype-Removed"
PROMOTED = "Prototype-Promoted"
GIT_FIX = "see git's message"


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def git(*args: str) -> str:
    p = run(["git", *args])
    if p.returncode:
        msg = f"git {' '.join(args)} failed: {(p.stderr or p.stdout).strip()}; fix: {GIT_FIX}"
        raise Refuse(msg)
    return p.stdout.strip()


def trailer(rev: str, key: str) -> list[str]:
    """The values of trailer KEY in REV's message."""
    said = git("log", "-1", f"--format=%(trailers:key={key},valueonly,separator=%x1f)", rev)
    return [v.strip() for v in said.split("\x1f") if v.strip()]


def parents(rev: str) -> list[str]:
    return git("rev-list", "--parents", "-n1", rev).split()[1:]


def candidate_slug(rev: str) -> str | None:
    """The slug REV is a prototype candidate of: a merge of two parents carrying one
    `Prototype-Candidate: SLUG` trailer; else None."""
    slugs = trailer(rev, CANDIDATE)
    two = len(parents(rev)) == len(("spec-only", "prototype"))
    return slugs[0] if two and len(slugs) == 1 else None


def removed(rev: str) -> str | None:
    """The candidate REV removes exactly, else None: REV carries `Prototype-Removed: C`, its one
    parent is C, C is a candidate, and REV's tree is C's first parent's (`git revert -m 1 C` on
    C)."""
    named, up = trailer(rev, REMOVED), parents(rev)
    if len(named) != 1 or len(up) != 1:
        return None
    c = run(["git", "rev-parse", "--verify", "-q", f"{named[0]}^{{commit}}"]).stdout.strip()
    if not c or up[0] != c or candidate_slug(c) is None:
        return None
    same = git("rev-parse", f"{rev}^{{tree}}") == git("rev-parse", f"{c}^1^{{tree}}")
    return c if same else None


def removing_commit(c: str, slug: str) -> str:
    """The message of the spec PR's commit removing candidate C of SLUG."""
    return (
        f"Remove prototype {slug} from the spec PR\n\n"
        f"Candidate {c[:12]} reverted against its first parent (git revert -m 1): main's tree "
        "holds none of the prototype's code, which got no review and no QC (prototyping "
        "#to-main-why); the owning lane's first ticket promotes it: octo-feather-lane promote "
        f"{slug}.\n\nOwners: none\n{REMOVED}: {c}"
    )


def default_branch() -> str:
    p = run(["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"])
    return p.stdout.strip() if p.returncode == 0 else "origin/main"


def marked(main: str, key: str) -> list[tuple[str, str]]:
    """MAIN's history, newest first: (commit, its KEY trailer's values) for each carrying KEY."""
    said = git("log", f"--format=%H %(trailers:key={key},valueonly,separator=%x2C)", main)
    pairs = [line.partition(" ") for line in said.splitlines()]
    return [(sha, v.strip()) for sha, _, v in pairs if v.strip()]


def found(main: str, slug: str) -> tuple[str, str]:
    """The newest removing commit of a candidate of SLUG in MAIN's history, and its candidate."""
    for sha, _ in marked(main, REMOVED):
        if (c := removed(sha)) and candidate_slug(c) == slug:
            return sha, c
    msg = (
        f"no commit in {main}'s history removes a prototype candidate of {slug} (trailer "
        f"{REMOVED}): a spike and a throwaway prototype have no promotion, only an evolutionary "
        f"prototype accepted in its spec PR (prototyping #kinds-disposable); fix: a spec shaped "
        f"with one builds from the spec alone; spec/{slug} accepted at a candidate: its spec PR "
        "(octo-feather-spec-pr) merges with a merge commit first, then rerun"
    )
    raise Refuse(msg)


def ready(main: str) -> str:
    """The lane branch's name once it can take the promotion (a branch, a clean tree, origin
    fetched); refused otherwise."""
    branch = run(["git", "symbolic-ref", "-q", "--short", "HEAD"]).stdout.strip()
    why, fix = "", ""
    if not branch:
        why, fix = "HEAD is detached or not in a git work tree", "check out the lane branch"
    elif git("--no-optional-locks", "status", "--porcelain", "--untracked-files=no"):
        # --no-optional-locks: status never rewrites the index, so a refusal leaves it byte-for-byte
        why, fix = "the working tree has uncommitted changes", "commit or stash them"
    elif run(["git", "fetch", "-q", "origin"]).returncode:
        why, fix = f"git fetch origin failed ({main} not read)", "fix the origin remote"
    if why:
        msg = f"{why}; fix: {fix}, then rerun"
        raise Refuse(msg)
    return branch


def first(branch: str, main: str, r: str) -> str | None:
    """The promotion of R when it is already BRANCH's first commit past MAIN; None when BRANCH is
    MAIN's tip; else refused."""
    own = git("rev-list", "--reverse", f"{main}..HEAD").split()
    if own and trailer(own[0], PROMOTED) == [r]:
        return own[0]
    tip = git("rev-parse", main)
    if own:
        msg = (
            f"{branch} has {len(own)} commit(s) not on {main}, the first {own[0][:12]}: the "
            f"promotion is the lane branch's first commit; fix: run it on a lane branch made "
            f"from {main} (git switch -c <branch> {main}), then rerun"
        )
        raise Refuse(msg)
    if git("rev-parse", "HEAD") != tip:
        msg = (
            f"{branch} is behind {main} {tip[:12]}: the promotion goes on current main; fix: "
            f"git merge --ff-only {main}, then rerun"
        )
        raise Refuse(msg)
    return None


def cmd_promote(args: list[str]) -> int:
    if len(args) != 1 or args[0].startswith("-"):
        msg = f"usage: octo-feather-lane promote SLUG (got {' '.join(args) or 'nothing'})"
        raise Refuse(msg)
    slug, main = args[0], default_branch()
    branch = ready(main)
    r, c = found(main, slug)
    for sha, v in marked(main, PROMOTED):
        if v == r:
            msg = f"{main} already holds {sha[:12]}, the promotion of {r[:12]}: done once"
            raise Refuse(msg)
    if done := first(branch, main, r):
        subject = git("log", "-1", "--format=%s", done)
        sys.stdout.write(f"promote: ok {done} {subject} (already {branch}'s first commit)\n")
        return 0
    tip = git("rev-parse", main)
    merge = ["merge-tree", "--write-tree", "-z", "--name-only", "--no-messages", "--merge-base", r]
    p = run(["git", *merge, "HEAD", f"{r}^"])
    said = [x for x in p.stdout.split("\0") if x]  # -z: a file name may hold a space
    if p.returncode == 1:
        msg = f"promoting {slug} conflicts in {', '.join(said[1:])}; {branch} unchanged"
        raise Refuse(msg)
    if p.returncode:
        msg = f"git merge-tree failed: {p.stderr.strip()}; fix: {GIT_FIX}"
        raise Refuse(msg)
    subject = f"Promote prototype {slug} onto main {tip[:12]}"
    msg = (
        f"{subject}\n\nUndoes {r[:12]}, the spec PR's commit removing candidate {c[:12]}: the "
        "prototype's whole change (the candidate against its first parent) applied on current "
        "main, for the lane to harden or rewrite under the full gate and review (prototyping "
        f"#to-main-promote).\n\nOwners: none\n{PROMOTED}: {r}"
    )
    new = git("commit-tree", said[0], "-p", "HEAD", "-m", msg)
    git("merge", "-q", "--ff-only", new)
    sys.stdout.write(f"promote: ok {new} {subject} (candidate {c[:12]}, removed by {r[:12]})\n")
    return 0


# This module's chunk of octo-feather-lane --help, in lane_cli.HELP_ORDER (lane_cli.help_doc).
HELP = {
    "promote": """\
  octo-feather-lane promote SLUG   the lane's first commit: spec/SLUG's accepted prototype on main

`promote` (prototyping #to-main-promote, #boundary-promotion; issue-lifecycle #lanes-promotion) is
the first step of the first ticket of the lane that owns an accepted evolutionary prototype;
"promote" names only this, never a release. Run in the lane's checkout, on its branch made from
origin's default branch, the tree clean. It fetches origin, then finds in that branch's history the
newest commit carrying the trailer `Prototype-Removed: C` (octo-feather-spec-pr's removing commit)
where C is a candidate of SLUG (a merge commit whose trailer is `Prototype-Candidate: SLUG`;
layout: octo-feather-prototype --help, The candidate on disk), the commit's one parent C and its
tree C's first parent's. It undoes that commit (git merge-tree: its change reversed onto HEAD) and
commits the result on HEAD with the trailers `Owners: none` and `Prototype-Promoted: <the removing
commit>`: the prototype's whole change, the candidate against its first parent, applied on current
main. It prints `promote: ok <commit> <subject> (candidate <C>, removed by <commit>)`. Every fact
comes from origin's history, so a fresh clone needs nothing else; after a second freeze the
removing commit names only the accepted candidate, whose first parent already withdrew the earlier
one, so only the newest candidate's change comes back.
Refuses (exit 1, the branch unchanged), naming the fix: no such commit, saying a spike and a
throwaway prototype have no promotion (a spec shaped with one, whose spec PR holds no removing
commit; or the spec PR not merged, or not with a merge commit; only main's history is read, never
a prototype session's checkout); main already holding a promotion of it; a branch with commits not
on main (unless its first one is this promotion: it prints that commit, exit 0) or behind main;
uncommitted changes; a conflict, naming each file. A refusal writes nothing: the branch, its index
and worktree stay byte-for-byte as they were. Conflicts are git's textual ones only; a semantic
conflict (both sides merge clean, the result wrong) is the lane's gate and review's to catch.
Renames, deletions, and a dependency manifest and lockfile both sides changed come back as git
merges them. The one write is the last step, a fast-forward to the commit made: killed before it,
the branch is unchanged; after, promoted whole; either way a rerun ends promoted.
""",
}
