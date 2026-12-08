#!/usr/bin/env python3
"""lane_promote: `octo-feather-lane promote SLUG` (its HELP below), and the prototype history it and
octo-feather-spec-pr read: a candidate (lane 1's layout, scripts/octo-feather-prototype --help, The
candidate on disk) and the spec PR's removing commit (prototyping #to-main-strip, #to-main-promote;
#1461). Read-only git but the one commit promote makes, and its pending ref and pid file while
the lane's worktree moves to it (#1462)."""

from __future__ import annotations

import os
import stat
import subprocess
import sys
from pathlib import Path

from lane_cli import Refuse

# The trailers: a candidate's (octo-feather-prototype's), the spec PR's removing commit's
# (octo-feather-spec-pr's), the promotion commit's (this command's).
CANDIDATE = "Prototype-Candidate"
REMOVED = "Prototype-Removed"
PROMOTED = "Prototype-Promoted"
GIT_FIX = "see git's message"
# The promotion commit recorded before the worktree moves to it, per lane branch (--help).
PENDING = "refs/octo-feather/promote/"
Entry = tuple[str, str]  # (mode, object id) of one path, as git's trees hold it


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
    """The lane branch's name once it can take the promotion (a branch, origin fetched); refused
    otherwise."""
    branch = run(["git", "symbolic-ref", "-q", "--short", "HEAD"]).stdout.strip()
    why, fix = "", ""
    if not branch:
        why, fix = "HEAD is detached or not in a git work tree", "check out the lane branch"
    elif run(["git", "fetch", "-q", "origin"]).returncode:
        why, fix = f"git fetch origin failed ({main} not read)", "fix the origin remote"
    if why:
        msg = f"{why}; fix: {fix}, then rerun"
        raise Refuse(msg)
    return branch


def moved(target: str, branch: str, *cmd: str) -> None:
    """The worktree, index and BRANCH moved to TARGET by git CMD, the one write a lane sees. Before
    the move, TARGET is the pending ref and the pid file names the git that moves them (written by
    that process before git starts), so a run killed inside it is finished by the next
    (resumed())."""
    pid = Path(git("rev-parse", "--git-path", "octo-feather/promote.pid"))
    pid.parent.mkdir(parents=True, exist_ok=True)
    git("update-ref", PENDING + branch, target)

    def mark() -> None:
        pid.write_text(f"{os.getpid()}\n")

    argv = ["git", *cmd]
    p = subprocess.run(argv, capture_output=True, text=True, check=False, preexec_fn=mark)
    if p.returncode:
        why = (p.stderr or p.stdout).strip()
        msg = f"git {' '.join(cmd)} failed: {why}; fix: {GIT_FIX}, then rerun"
        raise Refuse(msg)
    git("update-ref", "-d", PENDING + branch)
    pid.unlink(missing_ok=True)


def kind(f: Path) -> str:
    """What is at F, by os.lstat and never through a symlink: absent, link (a symlink, to a
    directory too), dir, file or other (a fifo, a socket, a device)."""
    try:
        mode = os.lstat(f).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return "absent"
    if stat.S_ISLNK(mode):
        return "link"
    if stat.S_ISDIR(mode):
        return "dir"
    return "file" if stat.S_ISREG(mode) else "other"


def below(d: Path) -> list[Path]:
    """Every entry under directory D that is not itself a real directory, at any depth: files,
    symlinks (a symlink to a directory is an entry, never entered), and other entries. os.walk,
    followlinks False."""
    out: list[Path] = []
    for root, subdirs, names in os.walk(d, followlinks=False):
        here = Path(root)
        out += [here / x for x in names]
        out += [here / x for x in subdirs if kind(here / x) != "dir"]
    return out


def tree_entries(rev: str) -> dict[str, Entry]:
    said = git("ls-tree", "-r", "-z", "--full-tree", rev).split("\0")
    pairs = [x.split("\t", 1) for x in said if x]
    return {path: (meta.split()[0], meta.split()[2]) for meta, path in pairs}


def differing(old: str, new: str) -> set[str]:
    """The paths whose entry differs between trees OLD and NEW: with every directory above them
    and everything below them, the paths a move between the two touches (--help, promote)."""
    a, b = tree_entries(old), tree_entries(new)
    return {x for x in a.keys() | b.keys() if a.get(x) != b.get(x)}


def touches(differ: set[str], path: str) -> bool:
    """Whether tracked PATH is at or below one of DIFFER (a tracked file at a directory above one
    is itself one of DIFFER)."""
    return any(str(x) in differ for x in (Path(path), *Path(path).parents))


def changed() -> dict[str, str]:
    """Each tracked path git status names, its two-letter code: X not a space when staged or
    unmerged, else changed in the worktree. --no-optional-locks: status never rewrites the index,
    so a refusal leaves it byte-for-byte."""
    argv = ["status", "--porcelain", "-z", "--untracked-files=no", "--no-renames"]
    p = run(["git", "--no-optional-locks", *argv])
    if p.returncode:
        msg = f"git status failed: {p.stderr.strip()}; fix: {GIT_FIX}"
        raise Refuse(msg)
    return {x[3:]: x[:2] for x in p.stdout.split("\0") if x}


def in_the_way(top: Path, differ: set[str], tracked: set[str]) -> list[str]:
    """Each worktree entry the index does not track at a path a move touching DIFFER touches: at
    one of DIFFER, at a directory above one where no real directory is, or below one that is a
    real directory; no symlink followed. Untracked or ignored alike: git's move refuses the one
    and deletes the other."""
    out: set[str] = set()
    for x in differ:
        parts, f = Path(x).parts, top
        for i, part in enumerate(parts):
            f /= part
            k, here = kind(f), "/".join(parts[: i + 1])
            if k == "absent":
                break
            if k != "dir":
                out |= {here} - tracked
                break
            if i == len(parts) - 1:
                out |= {e.relative_to(top).as_posix() for e in below(f)} - tracked
    return sorted(out)


def refuse_unclean(new_tree: str) -> None:
    """Refused, naming each path in the way with nothing written, unless the lane checkout is clean
    for a move from HEAD to NEW_TREE (prototyping #to-main-promote-recovery): git's index lock
    held; anything staged or unmerged; a tracked file changed in the worktree, anywhere; an
    untracked or ignored entry at a path the move touches (in_the_way())."""
    lock = Path(git("rev-parse", "--git-path", "index.lock"))
    if kind(lock) != "absent":
        msg = f"{lock} is held by a git; nothing written; fix: let it end, then rerun"
        raise Refuse(msg)
    status = changed()
    staged = sorted(x for x, xy in status.items() if xy[0] != " ")
    edited = sorted(x for x, xy in status.items() if xy[0] == " ")
    top = Path(git("rev-parse", "--show-toplevel"))
    tracked = {x for x in git("ls-files", "-z").split("\0") if x}
    stray = in_the_way(top, differing("HEAD", new_tree), tracked)
    said = [
        f"{what}: {', '.join(paths)}"
        for what, paths in (
            ("staged or unmerged", staged),
            ("changed", edited),
            ("untracked or ignored at a path the promotion touches", stray),
        )
        if paths
    ]
    if said:
        msg = (
            f"the lane checkout is not clean, {'; '.join(said)}; nothing written; fix: commit, "
            "stash or move them out of the checkout, then rerun"
        )
        raise Refuse(msg)


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def resumed(branch: str, r: str) -> str | None:
    """The pending promotion P of R on BRANCH finished, when a run was stopped partway (moved()):
    P carries `Prototype-Promoted: R` and HEAD is P or P's parent. Refused, naming each path with
    nothing written, when anything is staged, unmerged or changed at a tracked path the move
    between the two does not touch, or when a lock git's move takes is held by a git still
    running (or by one not promote's); a lock left by the killed git (the pid file's, gone) is
    removed. Then the branch, index and worktree moved to P (git reset --hard), taking whatever is
    at the paths it touches; P returned. None when no such pending promotion stands."""
    p = run(["git", "rev-parse", "--verify", "-q", PENDING + branch]).stdout.strip()
    if not p or trailer(p, PROMOTED) != [r]:
        return None
    base, head = git("rev-parse", f"{p}^"), git("rev-parse", "HEAD")
    if head not in (p, base):
        return None
    differ = differing(base, p)
    if outside := sorted(x for x in changed() if not touches(differ, x)):
        msg = (
            "the rerun of a promotion stopped partway would overwrite changes at paths it does not "
            f"touch: {', '.join(outside)}; nothing written; fix: commit, stash or undo them, then "
            "rerun"
        )
        raise Refuse(msg)
    pid = Path(git("rev-parse", "--git-path", "octo-feather/promote.pid"))
    said = pid.read_text().strip() if kind(pid) == "file" else ""
    for name in ("index", "HEAD", f"refs/heads/{branch}"):  # the locks git's move takes
        lock = Path(git("rev-parse", "--git-path", f"{name}.lock"))
        if kind(lock) == "absent":
            continue
        if not said.isdigit() or alive(int(said)):
            who = f"git pid {said}, still running," if said.isdigit() else "a git not promote's"
            msg = f"{lock} is held by {who}; nothing written; fix: let it end, then rerun"
            raise Refuse(msg)
        lock.unlink()
    moved(p, branch, "reset", "-q", "--hard", p)
    return p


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
    if "-h" in args or "--help" in args:  # its --help entry alone, before anything is read
        print(HELP["promote"].rstrip())  # noqa: T201
        return 0
    if len(args) != 1 or args[0].startswith("-"):
        msg = f"usage: octo-feather-lane promote SLUG (got {' '.join(args) or 'nothing'})"
        raise Refuse(msg)
    slug, main = args[0], default_branch()
    branch = ready(main)
    r, c = found(main, slug)
    if done := resumed(branch, r):
        subject = git("log", "-1", "--format=%s", done)
        sys.stdout.write(f"promote: ok {done} {subject} (resumed: a run killed partway)\n")
        return 0
    for sha, v in marked(main, PROMOTED):
        if v == r:
            msg = f"{main} already holds {sha[:12]}, the promotion of {r[:12]}: done once"
            raise Refuse(msg)
    if done := first(branch, main, r):
        run(["git", "update-ref", "-d", PENDING + branch])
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
    refuse_unclean(said[0])
    subject = f"Promote prototype {slug} onto main {tip[:12]}"
    msg = (
        f"{subject}\n\nUndoes {r[:12]}, the spec PR's commit removing candidate {c[:12]}: the "
        "prototype's whole change (the candidate against its first parent) applied on current "
        "main, for the lane to harden or rewrite under the full gate and review (prototyping "
        f"#to-main-promote).\n\nOwners: none\n{PROMOTED}: {r}"
    )
    new = git("commit-tree", said[0], "-p", "HEAD", "-m", msg)
    moved(new, branch, "merge", "-q", "--ff-only", new)
    sys.stdout.write(f"promote: ok {new} {subject} (candidate {c[:12]}, removed by {r[:12]})\n")
    return 0


# This module's chunk of octo-feather-lane --help, in lane_cli.HELP_ORDER (lane_cli.help_doc).
HELP = {
    "promote": """\
  octo-feather-lane promote SLUG   the lane's first commit: spec/SLUG's accepted prototype on main
  octo-feather-lane promote -h|--help this entry alone, nothing read or made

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
commit; or the spec PR not merged, or not with a merge commit; only main's history is read, never a
prototype session's checkout); main already holding a promotion of it; a branch with commits not on
main (unless its first one is this promotion: it prints that commit, exit 0) or behind main; a
conflict, naming each file. Conflicts are git's textual ones only; a semantic conflict (both sides
merge clean, the result wrong) is the lane's gate and review's to catch. Renames, deletions, and a
dependency manifest and lockfile both sides changed come back as git merges them.
It runs only in a clean lane checkout (prototyping #to-main-promote-recovery), so that after a stop
everything out of place is its own. The paths it touches: each path whose entry differs between the
branch's tip and the promotion, every directory above such a path, and everything below it. Before
it writes it refuses, naming each path in the way (`the lane checkout is not clean, <what>: <paths>;
nothing written`): anything staged or unmerged; a tracked file changed in the worktree, anywhere;
an untracked or ignored entry at a path it touches (git's move refuses the one and deletes the
other); git's index lock held. An untracked or ignored entry anywhere else (a .venv, node_modules)
stays as it is: neither the move nor a rerun reaches it. A refusal writes nothing to the branch,
its index or worktree: they stay byte-for-byte as they were.
The one write is the last step: the commit recorded as the pending ref
refs/octo-feather/promote/<branch> and the moving git's pid in <git dir>/octo-feather/promote.pid,
then the worktree, index and branch moved to it (git merge --ff-only), then both removed. Killed
before the move, the branch is unchanged; stopped anywhere inside it, a rerun of the same command
finishes it: with the pending ref standing and HEAD the commit or its parent, it moves the branch,
index and worktree to the commit (git reset --hard), taking whatever is at the paths it touches,
and prints `promote: ok <commit> <subject> (resumed: a run killed partway)`. It first refuses,
naming each path with nothing written, anything staged, unmerged or changed at a tracked path the
move does not touch (`the rerun of a promotion stopped partway would overwrite changes at paths it
does not touch: <paths>`), and a lock git's move takes (the index's, HEAD's, the branch's) held by
a git still running; one left by the killed git (the pid file's, no longer running) it removes.
No copy is kept and there is no restore: a file at a path the promotion touches is refused before
it starts, and a change made at such a path after a stop and before the rerun is overwritten by
the rerun.
""",
}
