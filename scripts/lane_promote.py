#!/usr/bin/env python3
"""lane_promote: `octo-feather-lane promote SLUG` (its HELP below), and the prototype history it and
octo-feather-spec-pr read: a candidate (lane 1's layout, scripts/octo-feather-prototype --help, The
candidate on disk) and the spec PR's removing commit (prototyping #to-main-strip, #to-main-promote;
#1461). Read-only git but the one commit promote makes, its backup ref (a commit built in a
scratch index) and its pending ref and pid file while the lane's worktree moves to it (#1462)."""

from __future__ import annotations

import functools
import hashlib
import os
import shutil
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
# The lane's index and worktree as they were before a move, per lane branch (--help, backup).
BACKUP = "refs/octo-feather/promote-backup/"
# What a restore replaced or removed, taken before it writes, per lane branch (--help, restore).
RESTORE_BACKUP = "refs/octo-feather/promote-restore-backup/"
SNAPSHOT = "Prototype-Pending"  # the backup commit's trailer: the pending commit it was taken for
Entry = tuple[str, str]  # (mode, object id) of one path, as git's index and trees hold it
DIRTY = "the working tree has uncommitted changes; fix: commit or stash them, then rerun"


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


def ready(main: str) -> tuple[str, bool]:
    """The lane branch's name once it can take the promotion (a branch, origin fetched), and
    whether its tree is unclean (tracked changes, or git's index lock left); refused otherwise."""
    branch = run(["git", "symbolic-ref", "-q", "--short", "HEAD"]).stdout.strip()
    why, fix = "", ""
    if not branch:
        why, fix = "HEAD is detached or not in a git work tree", "check out the lane branch"
    elif run(["git", "fetch", "-q", "origin"]).returncode:
        why, fix = f"git fetch origin failed ({main} not read)", "fix the origin remote"
    if why:
        msg = f"{why}; fix: {fix}, then rerun"
        raise Refuse(msg)
    # --no-optional-locks: status never rewrites the index, so a refusal leaves it byte-for-byte
    dirty = git("--no-optional-locks", "status", "--porcelain", "--untracked-files=no")
    lock = Path(git("rev-parse", "--git-path", "index.lock"))
    return branch, bool(dirty) or kind(lock) != "absent"


def moved(target: str, branch: str, *cmd: str) -> str:
    """The worktree, index and BRANCH moved to TARGET by git CMD, the one write a lane sees; the
    restore line of the backup taken first (backed_up()). Before the move, TARGET is the pending
    ref and the pid file names the git that moves them (written by that process before git
    starts), so a run killed inside it is finished by the next (resumed)."""
    restore = backed_up(branch, target)
    pid = Path(git("rev-parse", "--git-path", "octo-feather/promote.pid"))
    pid.parent.mkdir(parents=True, exist_ok=True)
    git("update-ref", PENDING + branch, target)

    def mark() -> None:
        pid.write_text(f"{os.getpid()}\n")

    argv = ["git", *cmd]
    p = subprocess.run(argv, capture_output=True, text=True, check=False, preexec_fn=mark)
    if p.returncode:
        why = (p.stderr or p.stdout).strip()
        msg = f"git {' '.join(cmd)} failed: {why}; fix: {GIT_FIX}; {restore}"
        raise Refuse(msg)
    git("update-ref", "-d", PENDING + branch)
    pid.unlink(missing_ok=True)
    return restore


RESTORE = "octo-feather-lane promote --restore"


def restore_line(ref: str) -> str:
    return f"backup {ref}, restore: {RESTORE}"


def git_bytes(*args: str, stdin: bytes | None = None, env: dict[str, str] | None = None) -> bytes:
    """git ARGS' stdout as bytes (a blob's raw content); refused when git fails."""
    argv = ["git", *args]
    p = subprocess.run(argv, input=stdin, env=env, capture_output=True, check=False)
    if p.returncode:
        why = p.stderr.decode(errors="replace").strip()
        msg = f"git {' '.join(args)} failed: {why}; fix: {GIT_FIX}"
        raise Refuse(msg)
    return p.stdout


def blob(data: bytes, *, write: bool) -> str:
    """The id of the blob holding DATA as is (no filter), stored when WRITE."""
    if write:
        return (
            git_bytes("hash-object", "-w", "--no-filters", "--stdin", stdin=data).decode().strip()
        )
    return hashlib.new(object_format(), b"blob %d\0" % len(data) + data).hexdigest()


@functools.cache
def object_format() -> str:
    """The repository's hash (sha1 or sha256), read once."""
    return run(["git", "rev-parse", "--show-object-format"]).stdout.strip() or "sha1"


def kind(f: Path) -> str:
    """What is at F, by os.lstat and never through a symlink (the module's one kind test):
    absent, link (a symlink, to a directory too), dir, file or other (a fifo, a socket, a
    device)."""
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
    """Every entry under directory D that is not itself a real directory, at any depth (the
    module's one walk): files, symlinks (a symlink to a directory is an entry, never entered),
    and other entries. os.walk, followlinks False."""
    out: list[Path] = []
    for root, subdirs, names in os.walk(d, followlinks=False):
        here = Path(root)
        out += [here / x for x in names]
        out += [here / x for x in subdirs if kind(here / x) != "dir"]
    return out


def present(top: Path, path: str) -> Path | None:
    """PATH's worktree entry when every parent is a real directory and it exists (a dangling
    symlink counts), else None: no entry git or a move sees there."""
    f = top
    for part in Path(path).parts[:-1]:
        f /= part
        if kind(f) != "dir":
            return None
    f /= Path(path).name
    return None if kind(f) == "absent" else f


ODD: Entry = ("?", "")  # a worktree entry no blob can hold exactly (a fifo, a socket, a device)


def raw_entries(top: Path, paths: list[str], *, write: bool) -> dict[str, Entry | None]:
    """PATHS' worktree entries by their raw bytes, no filter: a file's mode with its exact
    permission bits (100 then the octal bits: 100644, 100600, 104755) and the blob of its bytes
    as they are, a symlink's target, DIR, ODD, or None when absent (present()). With WRITE the
    blobs are stored."""
    out: dict[str, Entry | None] = {}
    stored: dict[str, Path] = {}  # files whose blobs one git call stores (write)
    for x in paths:
        f = present(top, x)
        k = kind(f) if f else "absent"
        if f is None:
            out[x] = None
        elif k == "link":
            out[x] = ("120000", blob(os.fsencode(f.readlink()), write=write))
        elif k == "dir":
            out[x] = DIR
        elif k == "file" and write and "\n" not in x:
            stored[x] = f
            out[x] = (exact(os.lstat(f).st_mode), "")
        elif k == "file":
            out[x] = (exact(os.lstat(f).st_mode), blob(f.read_bytes(), write=write))
        else:
            out[x] = ODD
    if stored:
        argv = ["hash-object", "-w", "--no-filters", "--stdin-paths"]
        said = git_bytes("-C", str(top), *argv, stdin="\n".join(stored).encode()).decode()
        oids = said.split()
        if len(oids) != len(stored):
            msg = f"git hash-object stored {len(oids)} of {len(stored)} files; fix: {GIT_FIX}"
            raise Refuse(msg)
        for x, oid in zip(stored, oids, strict=True):
            out[x] = (out[x] or ("", ""))[0], oid
    return out


def exact(st_mode: int) -> str:
    """A file's mode as raw_entries() writes it: 100 and its exact permission bits in octal."""
    return f"{0o100000 | (st_mode & 0o7777):o}"


def umask() -> int:
    mask = os.umask(0)
    os.umask(mask)
    return mask


def checked_out(entry: Entry | None, path: str) -> Entry | None:
    """The raw entry checking ENTRY out at PATH writes: its blob through PATH's smudge filter,
    with the permission bits git gives a new file (0666 or 0777 less the umask); ODD for a
    submodule."""
    if entry is None or entry[0] == "120000":
        return entry
    if entry[0] == "160000":
        return ODD
    data = git_bytes("cat-file", "--filters", f"--path={path}", entry[1])
    bits = (0o777 if entry[0] == "100755" else 0o666) & ~umask()
    return (exact(bits), blob(data, write=False))


def saved_raw(b: str) -> dict[str, Entry]:
    """Backup B's entries as raw_entries() reads a worktree: its tree, each file's mode its
    exact permission bits from file_modes()."""
    modes = file_modes(b)
    return {
        x: (exact(modes[x]), e[1]) if x in modes and e[0] != "120000" else e
        for x, e in tree_entries(b).items()
    }


def unmerged() -> list[str]:
    said = git("--no-optional-locks", "ls-files", "-u", "-z").split("\0")
    return sorted({x.split("\t", 1)[1] for x in said if x})


def refuse_unmerged() -> None:
    if paths := unmerged():
        msg = (
            f"the index has unmerged entries: {', '.join(paths)}; nothing written; fix: resolve "
            "them (git add), or abort what made them, then rerun"
        )
        raise Refuse(msg)


def hidden() -> list[str]:
    """The index paths git is told not to look at: assume-unchanged (git ls-files -v, a lowercase
    tag) or skip-worktree (tag S). git diff passes over them, and a move may overwrite them, so
    scope() covers them by their raw bytes like any changed path."""
    said = git("--no-optional-locks", "ls-files", "-v", "-z").split("\0")
    return sorted(x[2:] for x in said if x and (x[0].islower() or x[0] == "S"))


def scope(top: Path, target: str) -> list[str]:
    """The paths a move of the index and worktree to TARGET can change: those whose index entry
    TARGET does not hold, those the worktree changed (git diff), every path git is told not to
    look at (hidden(): git diff cannot see their edits), and every reachable entry (reachable():
    --help, promote) not tracked unchanged; nothing outside the reach (prototyping
    #to-main-promote-recovery)."""
    index, new = index_entries() or {}, tree_entries(target)
    differ = {x for x in index.keys() | new.keys() if index.get(x) != new.get(x)}
    said = git("--no-optional-locks", "diff", "--name-only", "-z", "--no-renames")
    dirty = {x for x in said.split("\0") if x} | set(hidden())
    reach = reachable(top, set(index) | set(new))
    kept = {x for x in reach if x in index and x not in differ and x not in dirty}
    return sorted(differ | dirty | (reach - kept))


def file_modes(b: str) -> dict[str, int]:
    """Each covered file's exact permission bits as backup B took them (its third parent's file
    `modes`, `<octal> <path>` NUL-separated): a git tree holds only 644 or 755."""
    said = git_bytes("cat-file", "blob", f"{b}^3:modes").decode().split("\0")
    return {x.split(" ", 1)[1]: int(x.split(" ", 1)[0], 8) for x in said if x}


def covered(b: str) -> set[str]:
    """The paths backup B covers (its third parent's file `scope`, NUL-separated)."""
    return {x for x in git_bytes("cat-file", "blob", f"{b}^3:scope").decode().split("\0") if x}


def backed_up(branch: str, target: str) -> str:
    """The backup of the lane's index and worktree before a move to TARGET, as its restore line:
    the ref BACKUP<branch>, a commit whose tree holds each path of scope() as its raw bytes (no
    filter: raw_entries()), whose second parent's tree is the index and whose third parent's
    file `scope` lists the paths covered; trailer `Prototype-Pending: TARGET`. Built in a scratch
    index: the lane's index and worktree are not written. One already taken for TARGET is kept
    when it still holds the lane's state (a rerun after a kill); else refused naming what is not
    in it. Refused, before any move, naming the paths, when an entry is no file, symlink or
    directory, or the backup does not hold what the move would change (uncovered())."""
    ref = BACKUP + branch
    old = run(["git", "rev-parse", "--verify", "-q", ref]).stdout.strip()
    if old and trailer(old, SNAPSHOT) == [target]:
        if not (bad := uncovered(old, target)):
            return restore_line(ref)
        msg = (
            f"changes made since the backup {ref} was taken are not in it: {', '.join(bad)}; "
            f"nothing written; fix: commit, stash or move them, then rerun; {restore_line(ref)}"
        )
        raise Refuse(msg)
    top = Path(git("rev-parse", "--show-toplevel"))
    what = f"Promote backup of {branch} before its move to {target[:12]}"
    b = snapshot(ref, top, scope(top, target), target, what)
    if bad := uncovered(b, target):
        msg = (
            f"the backup {ref} does not hold what the move would change: {', '.join(bad)}; "
            "nothing moved; fix: move those aside, then rerun"
        )
        raise Refuse(msg)
    return restore_line(ref)


def snapshot(ref: str, top: Path, paths: list[str], pending: str, what: str) -> str:
    """REF set to a new backup commit (the old kept in REF's reflog), returned: its tree each of
    PATHS' raw worktree entries (raw_entries(), stored; a file's tree mode 100755 or 100644 by its
    owner exec bit), its second parent's tree the index, its third parent's files `scope`
    (PATHS) and `modes` (each file's exact permission bits); trailer `Prototype-Pending:
    PENDING`. Built in a scratch index: the lane's index and worktree are not written. Refused,
    nothing written, naming them, for an entry no blob holds exactly."""
    raw = raw_entries(top, paths, write=True)
    if odd := [x for x, e in raw.items() if e == ODD]:
        msg = (
            f"exact recovery cannot be established for {', '.join(odd)} (no file, symlink or "
            "directory); nothing written; fix: move them aside, then rerun"
        )
        raise Refuse(msg)
    files = {x: e for x, e in raw.items() if e and e != DIR}
    scratch = Path(git("rev-parse", "--git-path", "octo-feather/backup.index")).resolve()
    scratch.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ | {"GIT_INDEX_FILE": str(scratch)}
    scratch.unlink(missing_ok=True)
    tree_mode = {
        x: e[0] if e[0] == "120000" else "100755" if int(e[0], 8) & 0o100 else "100644"
        for x, e in files.items()
    }
    lines = "".join(f"{tree_mode[x]} {e[1]}\t{x}\0" for x, e in files.items())
    git_bytes("update-index", "--add", "-z", "--index-info", stdin=lines.encode(), env=env)
    tree = git_bytes("write-tree", env=env).decode().strip()
    index = Path(git("rev-parse", "--git-path", "index"))
    scratch.unlink(missing_ok=True)
    if kind(index) == "file":
        shutil.copyfile(index, scratch)
    index_tree = git_bytes("write-tree", env=env).decode().strip()
    scratch.unlink(missing_ok=True)
    listed = blob("\0".join(paths).encode(), write=True)
    modes = "".join(
        f"{int(e[0], 8) & 0o7777:o} {x}\0" for x, e in files.items() if e[0] != "120000"
    )
    lines = f"100644 blob {blob(modes.encode(), write=True)}\tmodes\n100644 blob {listed}\tscope\n"
    scope_tree = git_bytes("mktree", stdin=lines.encode()).decode().strip()
    head = git("rev-parse", "HEAD")
    i = git("commit-tree", index_tree, "-p", head, "-m", f"{what}: the index")
    c = git("commit-tree", scope_tree, "-m", f"{what}: the paths covered and their modes")
    msg = (
        f"{what}\n\nThe tree: each covered path's raw worktree bytes (no filter); the second "
        "parent's tree the index; the third parent's files scope (the paths covered) and modes "
        f"(exact permission bits). Restore: {RESTORE} {ref}\n\n{SNAPSHOT}: {pending}"
    )
    b = git("commit-tree", tree, "-p", head, "-p", i, "-p", c, "-m", msg)
    git("update-ref", "--create-reflog", "-m", what, ref, b)
    return b


def reachable(top: Path, paths: set[str]) -> set[str]:
    """The worktree entries reachable from PATHS (the definition: --help, promote)."""
    out: set[str] = set()
    for x in paths:
        parts, f = Path(x).parts, top
        for i, part in enumerate(parts):
            f /= part
            k = kind(f)
            if k == "absent":
                break
            if k != "dir":
                out.add("/".join(parts[: i + 1]))
                break
            if i == len(parts) - 1:
                out |= {str(e.relative_to(top)) for e in below(f)}
    return out


def uncovered(b: str, target: str) -> list[str]:
    """The paths the move to TARGET can change whose current state neither backup B nor TARGET
    holds, by raw bytes and mode: each index entry neither TARGET's nor B's index's; each entry of
    scope() neither absent, nor B's raw entry (when B covers it), nor what checking TARGET out
    there writes (checked_out()), exact permission bits compared; and each entry no blob can
    hold."""
    new, saved, saved_index = tree_entries(target), saved_raw(b), tree_entries(f"{b}^2")
    index = index_entries()
    if index is None:
        return unmerged()
    bad = {x for x, e in index.items() if e not in (new.get(x), saved_index.get(x))}
    top, held = Path(git("rev-parse", "--show-toplevel")), covered(b)
    for x, e in raw_entries(top, scope(top, target), write=False).items():
        if e is None or e == DIR or (x in held and e == saved.get(x)):
            continue
        if e == ODD or e != checked_out(new.get(x), x):
            bad.add(x)
    return sorted(bad)


def restore(branch: str, ref: str) -> list[str]:
    """`promote --restore [REF]`: backup REF (default BACKUP<branch>) written back, raw bytes, no
    filter. Each path it covers is made its backed-up entry (a file's bytes and exact permission
    bits, a symlink) or absent, then the index is set to the backed-up one (git read-tree, the
    worktree untouched). Before any write: an unmerged index refuses; each index entry must be
    held by HEAD, the pending commit, or the index of REF or of either kept backup ref of BRANCH
    (BACKUP, RESTORE_BACKUP), and each entry it would replace or remove be one of those backups'
    own or what checking out the index's, HEAD's or the pending commit's entry there writes
    (exact permission bits); else refused naming them, nothing written. Then what it would
    replace or remove, and the index, are backed up into RESTORE_BACKUP<branch> (snapshot()) and
    checked to be held exactly, else refused. The report lines."""
    refuse_unmerged()
    b = run(["git", "rev-parse", "--verify", "-q", f"{ref}^{{commit}}"]).stdout.strip()
    if not b:
        msg = f"no backup {ref}; nothing written"
        raise Refuse(msg)
    top, saved, held = Path(git("rev-parse", "--show-toplevel")), saved_raw(b), covered(b)
    index, saved_index = index_entries() or {}, tree_entries(f"{b}^2")
    pending = trailer(b, SNAPSHOT)[0]
    sources = [index, tree_entries("HEAD"), tree_entries(pending)]
    kept_refs = [
        k
        for r in (BACKUP + branch, RESTORE_BACKUP + branch)
        if (k := run(["git", "rev-parse", "--verify", "-q", f"{r}^{{commit}}"]).stdout.strip())
    ]
    indexes = [*sources[1:], saved_index, *(tree_entries(f"{k}^2") for k in kept_refs)]
    raws = [saved, *(saved_raw(k) for k in kept_refs)]
    staged = [x for x, e in index.items() if e not in {s.get(x) for s in indexes}]
    if staged:
        msg = (
            f"restoring {ref} would replace index entries neither it, HEAD nor the pending commit "
            f"holds: {', '.join(staged)}; nothing written; fix: commit or unstage them, then rerun"
        )
        raise Refuse(msg)

    def spare(x: str) -> bool:  # what is at X may go: a kept backup's, or a source's checkout
        e = raw_entries(top, [x], write=False)[x]
        if e is None or any(e == r.get(x) for r in raws):
            return True
        return any(e == checked_out(s.get(x), x) for s in sources)

    gone = in_the_way(top, saved, held)
    refused = [x for x in gone if kind(top / x) != "dir" and not spare(x)]
    if refused:
        msg = (
            f"restoring {ref} would remove what neither it nor the index holds: "
            f"{', '.join(refused)}; nothing written; fix: move them aside, then rerun"
        )
        raise Refuse(msg)
    undo = RESTORE_BACKUP + branch
    touched = sorted(held | set(gone))
    b2 = snapshot(undo, top, touched, pending, f"Promote restore backup of {branch} before {ref}")
    now, kept = raw_entries(top, touched, write=False), saved_raw(b2)
    loose = [x for x, e in now.items() if e not in (None, DIR) and e != kept.get(x)]
    if loose or tree_entries(f"{b2}^2") != index:
        msg = (
            f"the restore backup {undo} does not hold what the restore would change: "
            f"{', '.join(loose) or 'the index'}; nothing written; fix: move those aside, then rerun"
        )
        raise Refuse(msg)
    sys.stdout.write(f"promote: restore backup {undo}, undo: {RESTORE} {undo}\n")
    sys.stdout.flush()
    for x in gone:
        f = top / x
        k = kind(f)
        if k == "dir":
            shutil.rmtree(f)
        elif k != "absent":
            f.unlink()
    written = write_back(top, saved, held, file_modes(b))
    git("read-tree", f"{b}^2")
    return [
        f"promote: restored {ref}: {written} written, {len(gone)} removed, the index as backed up"
    ]


def in_the_way(top: Path, saved: dict[str, Entry], held: set[str]) -> list[str]:
    """What restoring backup entries SAVED over the paths HELD removes: a non-directory where a
    backed-up path needs a directory, a directory (with all below it) where it needs a file or
    symlink, and any other entry than the backed-up one at a covered path."""
    gone: list[str] = []
    for x in sorted(held):
        want, f = saved.get(x), top / x
        for q in [str(p) for p in reversed(Path(x).parents) if str(p) != "."] if want else []:
            if kind(top / q) not in ("dir", "absent"):
                gone.append(q)
                break
        if not present(top, x):
            continue
        if kind(f) == "dir":
            if want:
                gone += [str(e.relative_to(top)) for e in below(f)]
                gone.append(x)
        elif raw_entries(top, [x], write=False)[x] != want:
            gone.append(x)
    return list(dict.fromkeys(gone))


def write_back(top: Path, saved: dict[str, Entry], held: set[str], modes: dict[str, int]) -> int:
    """Each path of HELD that SAVED holds and the worktree lacks, written from its raw blob (a
    file's bytes, a symlink's target), each file with its permission bits from MODES; how many
    written."""
    written = 0
    for x in sorted(held):
        want, f = saved.get(x), top / x
        if want is None or present(top, x):
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        data = git_bytes("cat-file", "blob", want[1])
        if want[0] == "120000":
            f.symlink_to(os.fsdecode(data))
        else:
            f.write_bytes(data)
            f.chmod(modes.get(x, int(want[0], 8) & 0o7777))
        written += 1
    return written


def tree_entries(rev: str) -> dict[str, Entry]:
    said = git("ls-tree", "-r", "-z", "--full-tree", rev).split("\0")
    pairs = [x.split("\t", 1) for x in said if x]
    return {path: (meta.split()[0], meta.split()[2]) for meta, path in pairs}


def index_entries() -> dict[str, Entry] | None:
    """The index's entries, None when one is unmerged (a stage other than 0)."""
    said = git("--no-optional-locks", "ls-files", "-s", "-z").split("\0")
    out: dict[str, Entry] = {}
    for meta, path in (x.split("\t", 1) for x in said if x):
        mode, oid, stage = meta.split()
        if stage != "0":
            return None
        out[path] = (mode, oid)
    return out


DIR: Entry = ("040000", "")  # a directory in the worktree, as git's trees mode one


def dirs(entries: dict[str, Entry]) -> set[str]:
    """Every directory the paths of ENTRIES lie in (below the top)."""
    return {str(parent) for x in entries for parent in Path(x).parents if str(parent) != "."}


def interrupted(base: str, p: str) -> list[str]:
    """The paths whose index or worktree state is not one git can leave when killed at any point
    moving them from BASE's tree to P's (git merge --ff-only, git reset --hard: the index file
    is written whole, after the worktree); empty when the whole state is one. The index: all
    BASE's tree or all P's, entry for entry (mode and object), none unmerged. Outside the paths
    whose entry the trees differ in: the worktree as the index holds it (git diff: content,
    mode, type). Each such path: what checking out its BASE entry or its P entry writes there
    (raw bytes and mode: checked_out()), absent, or a directory where either tree has one. Each
    directory one tree has and the other has not: absent, or holding only paths and directories
    of either tree (themselves checked as above). A submodule among the differing paths is named
    too."""
    old, new, index = tree_entries(base), tree_entries(p), index_entries()
    if index is None:
        said = git("--no-optional-locks", "ls-files", "-u", "-z").split("\0")
        return sorted({x.split("\t", 1)[1] for x in said if x})
    if index not in (old, new):  # named against the tree it is nearer
        off = [{x for x in index.keys() | t.keys() if index.get(x) != t.get(x)} for t in (old, new)]
        return sorted(min(off, key=len))
    paths = {x for x in old.keys() | new.keys() if old.get(x) != new.get(x)}
    changed = git("--no-optional-locks", "diff", "--name-only", "-z", "--no-renames")
    bad = {x for x in changed.split("\0") if x} - paths
    top = Path(git("rev-parse", "--show-toplevel"))
    said = run(["git", "config", "--type=bool", "core.fileMode"]).stdout.strip()
    filemode = said != "false"
    old_dirs, new_dirs = dirs(old), dirs(new)

    def norm(e: Entry | None) -> Entry | None:  # core.fileMode false: git's mode is a guess
        return ("*", e[1]) if e and not filemode and e[0].startswith("100") else e

    for path in paths:
        sides = [old.get(path), new.get(path)]
        if any(e and e[0] == "160000" for e in sides):
            bad.add(path)  # a submodule's checkout is no file this reads
            continue
        here = raw_entries(top, [path], write=False)[path]
        if here is None or (here == DIR and path in old_dirs | new_dirs):
            continue
        if norm(here) not in {norm(checked_out(e, path)) for e in sides if e}:
            bad.add(path)
    known = (old.keys() | new.keys(), old_dirs | new_dirs)
    for d in old_dirs ^ new_dirs:
        if raw_entries(top, [d], write=False)[d] == DIR:
            bad |= unknown(top, d, *known)
    return sorted(bad)


def unknown(top: Path, d: str, files: set[str], known_dirs: set[str]) -> set[str]:
    """What worktree directory D holds, at any depth, that is neither one of FILES' paths nor of
    KNOWN_DIRS (a directory named whole, not its contents)."""
    out: set[str] = set()
    for root, subdirs, names in os.walk(top / d, followlinks=False):
        here = Path(root).relative_to(top)
        links = [x for x in subdirs if kind(Path(root) / x) != "dir"]  # entries, never entered
        out |= {str(here / x) for x in names + links if str(here / x) not in files}
        strange = [x for x in subdirs if x not in links and str(here / x) not in known_dirs]
        out |= {str(here / x) for x in strange}
        subdirs[:] = [x for x in subdirs if x not in links and x not in strange]
    return out


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def resumed(branch: str, r: str) -> tuple[str, str] | None:
    """The pending promotion of R on BRANCH finished, when a run was killed while its worktree
    moved (moved()): the pending ref P carries `Prototype-Promoted: R`, HEAD is P or P's parent,
    the index and worktree are a state that move leaves (interrupted()), and git's index lock is
    gone or left by a git no longer running (the pid file's). Then the worktree, index and branch
    moved to P (moved(): backup first); P and the backup's restore line returned. None when no
    such pending promotion stands; refused, naming the paths or the running git, when one stands
    but its state is not one the move leaves."""
    p = run(["git", "rev-parse", "--verify", "-q", PENDING + branch]).stdout.strip()
    if not p or trailer(p, PROMOTED) != [r]:
        return None
    base, head = git("rev-parse", f"{p}^"), git("rev-parse", "HEAD")
    if head not in (p, base):
        return None
    lock = Path(git("rev-parse", "--git-path", "index.lock"))
    pid = Path(git("rev-parse", "--git-path", "octo-feather/promote.pid"))
    said = pid.read_text().strip() if kind(pid) == "file" else ""
    if bad := interrupted(base, p):
        stale = kind(lock) != "absent" and said.isdigit() and not alive(int(said))
        first_rm = f"rm {lock} (left by the killed run's git, pid {said}, gone), " if stale else ""
        msg = (
            "a run killed partway left changes no move between the trees leaves: "
            f"{', '.join(bad)}; nothing written; fix: {first_rm}commit, stash or undo each (a "
            "file whose own write was cut: git checkout -- <file>), then rerun"
        )
        raise Refuse(msg)
    if kind(lock) != "absent":
        if not said.isdigit() or alive(int(said)):
            who = f"git pid {said}, still running," if said.isdigit() else "a git not promote's"
            msg = f"{lock} is held by {who}; nothing written; fix: let it end, then rerun"
            raise Refuse(msg)
        lock.unlink()
    return p, moved(p, branch, "reset", "-q", "--hard", p)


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


def cmd_restore(args: list[str]) -> int:
    branch = run(["git", "symbolic-ref", "-q", "--short", "HEAD"]).stdout.strip()
    if not branch:
        msg = "HEAD is detached or not in a git work tree; fix: check out the lane branch"
        raise Refuse(msg)
    if len(args) > 1 or (args and args[0].startswith("-")):
        msg = f"usage: octo-feather-lane promote --restore [REF] (got {' '.join(args)})"
        raise Refuse(msg)
    sys.stdout.write("\n".join(restore(branch, args[0] if args else BACKUP + branch)) + "\n")
    return 0


def cmd_promote(args: list[str]) -> int:  # noqa: C901  one branch per step, in the order --help gives
    if "-h" in args or "--help" in args:  # its --help entry alone, before anything is read
        print(HELP["promote"].rstrip())  # noqa: T201
        return 0
    if args[:1] == ["--restore"]:
        return cmd_restore(args[1:])
    if len(args) != 1 or args[0].startswith("-"):
        got = " ".join(args) or "nothing"
        msg = f"usage: octo-feather-lane promote SLUG | promote --restore [REF] (got {got})"
        raise Refuse(msg)
    refuse_unmerged()
    slug, main = args[0], default_branch()
    branch, dirty = ready(main)
    r, c = found(main, slug)
    if dirty:
        if not (finished := resumed(branch, r)):
            raise Refuse(DIRTY)
        done, restore = finished
        subject = git("log", "-1", "--format=%s", done)
        sys.stdout.write(f"promote: ok {done} {subject} (resumed: a run killed partway)\n")
        sys.stdout.write(f"promote: {restore}\n")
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
    subject = f"Promote prototype {slug} onto main {tip[:12]}"
    msg = (
        f"{subject}\n\nUndoes {r[:12]}, the spec PR's commit removing candidate {c[:12]}: the "
        "prototype's whole change (the candidate against its first parent) applied on current "
        "main, for the lane to harden or rewrite under the full gate and review (prototyping "
        f"#to-main-promote).\n\nOwners: none\n{PROMOTED}: {r}"
    )
    new = git("commit-tree", said[0], "-p", "HEAD", "-m", msg)
    restore = moved(new, branch, "merge", "-q", "--ff-only", new)
    sys.stdout.write(f"promote: ok {new} {subject} (candidate {c[:12]}, removed by {r[:12]})\n")
    sys.stdout.write(f"promote: {restore}\n")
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
main (unless its first one is this promotion: it prints that commit, exit 0) or behind main;
uncommitted changes; a conflict, naming each file. A refusal writes nothing to the branch, its index
or worktree: they stay byte-for-byte as they were (one at or after the backup leaves that ref).
Conflicts are git's textual ones only; a semantic conflict (both sides merge clean, the result
wrong) is the lane's gate and review's to catch. Renames, deletions, and a dependency manifest and
lockfile both sides changed come back as git merges them. The one write is the last step, the
worktree moved to the commit made (git merge --ff-only), which git does file by file and which
deletes ignored files in its way. Before it, promote backs the lane up. Reachable (the one
definition; the code points here): a worktree entry, not a directory, at a path the index or the
commit holds, at the first component above such a path that is no real directory, or anywhere below
such a path that is a real directory; no symlink followed (every kind test and walk reads the entry
itself, lstat: a symlink to a directory is an entry, never entered). The backup,
refs/octo-feather/promote-backup/<branch>, covers every path the move can change, all within the
reach (prototyping #to-main-promote-recovery: nothing outside it is read or changed): those whose
index entry the commit does not hold, those the worktree changed (git diff), those the index marks
assume-unchanged or skip-worktree (git diff cannot see their edits), and every reachable entry not
tracked unchanged; ignored content not reachable (a .venv or node_modules elsewhere) is not taken,
as the move cannot touch it. It is a commit whose tree holds each covered path's raw worktree bytes
and mode (git hash-object --no-filters: no clean filter, so a lossy filter loses nothing), whose
second parent's tree is the index and whose third parent's file `scope` lists the covered paths,
trailer `Prototype-Pending: <commit>`, built in a scratch index so the lane's index and worktree are
not written. Before the move promote checks, reading the worktree again, that each covered entry is
absent, the backup's raw entry, or what checking the commit out there writes (its blob through the
smudge filter), and each index entry the commit's or the backup's; else it refuses naming them,
nothing moved. An entry no blob holds exactly (a fifo, a socket, a device) refuses naming it,
nothing moved. After the move promote prints `promote: backup <ref>, restore: octo-feather-lane
promote --restore`. `octo-feather-lane promote --restore [REF]`, run on the lane branch, writes
backup REF (default the promote backup) back: each covered path as its raw bytes or symlink, a file
with its exact permission bits (the backup records them: a git tree holds only 644 or 755), or
removed where the backup had none, with no filter (a git checkout would smudge them), then the index
as backed up (git read-tree, the worktree untouched). Before any write: an unmerged index refuses
naming its paths (so does promote itself); each index entry must be held by HEAD, the pending
commit, or the index of REF or of either backup ref of the branch, and each entry it would replace
or remove be one of those backups' own or what checking out the index's, HEAD's or the pending
commit's entry there writes, exact permission bits compared; else it refuses naming them, nothing
written. Then it backs up what it will replace or remove, and the index, the same raw way into
refs/octo-feather/promote-restore-backup/<branch>, checks that backup holds each of them exactly
(bytes, kind, exact permission bits; the index entry for entry), else refuses, and prints `promote:
restore backup <ref>, undo: octo-feather-lane promote --restore <ref>` before its first write; it
ends printing `promote: restored <ref>: <n> written, <m> removed, the index as backed up`. Then the
commit is recorded as the pending ref refs/octo-feather/promote/<branch> and the moving git's pid in
<git dir>/octo-feather/promote.pid, both removed once it ends. Killed before the move, the branch is
unchanged; killed inside it, a rerun finishes it (prints `promote: ok <commit> <subject> (resumed: a
run killed partway)` and the backup line) when HEAD is the pending commit or its parent, git's index
lock is gone or left by that pid no longer running, and the index and worktree are a state git's
move from the parent's tree to the pending commit's can leave (the expected-state check: the index
entry for entry the parent's tree or the commit's; outside the paths the trees differ in, the
worktree as the index holds it; each such path the parent's entry, the commit's, absent, or a
directory where either tree has one; each directory only one tree has, absent or holding only paths
and directories of either tree): it keeps the backup taken for that commit when it still covers the
lane's state (else refuses naming what is not in it), then moves the worktree, index and branch to
the commit (git reset --hard), recorded the same way. With a pending commit standing, a state the
check does not recognise refuses naming each path (`a run killed partway left changes no move
between the trees leaves: <paths>; nothing written`): a file whose own write the kill cut cannot be
told from a user's change made after, so both refuse; undone (git checkout -- <file>), a rerun
resumes. An index lock held by a running git refuses naming it. With none standing, uncommitted
changes refuse as above.
""",
}
