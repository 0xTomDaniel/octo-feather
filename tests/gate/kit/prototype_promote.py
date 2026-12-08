"""The scenarios of tests/gate/kit/test_prototype_promote.py (its items), this file their command
(testkit.main): `octo-feather-lane promote SLUG`, an accepted prototype's whole change as a lane
branch's first commit on current main (prototyping #to-main-promote, #boundary-promotion; #1461;
`octo-feather-lane --help`, promote).

Driven only as a command, in a fresh clone of a scratch bare origin. The realcase demo's git side is
testkit/recordings/prototype-realcase.bundle (spec_pr.py's prototype demo: main, realcase main
after spec PR #62's merge and #64, which moves only README.md; accepted, the candidate after a
second freeze; promoted, the commit the demo's promote made on lane branch gh1459-promote-demo);
its gh side, read by no command here, the draft PR that branch opened, #65, as gh listed it
(lane-promote-realcase.json, recorded by testkit/capture.py): the test checks the commit the
command makes here is the one GitHub shows first. The demo's identity and date are set, so the
commit is the demo's to the byte.

The throwaway demo (#1463): testkit/recordings/promote-throwaway-realcase.bundle, realcase main
after spec PR #66 (spec/gh1459-throwaway, shaped with a throwaway prototype) merged onto the
bundle above's main, as a thin bundle on it; lane-promote-throwaway.json, #66 as gh listed it.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import signal
import stat
import subprocess
import time
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import HERE, kit, main
from testkit.prototype import freeze, strip

if TYPE_CHECKING:
    from collections.abc import Callable

    from testkit import Scratch

CMD = kit("octo-feather-lane")
RECORDINGS = HERE / "recordings"
BUNDLE = RECORDINGS / "prototype-realcase.bundle"
DRAFT = RECORDINGS / "lane-promote-realcase.json"
# The #1462 conflict demo, on top of the bundle above (its prerequisite: that bundle's main).
CONFLICT_BUNDLE = RECORDINGS / "prototype-conflict-realcase.bundle"
CONFLICT_TAPE = RECORDINGS / "lane-promote-conflict-realcase.json"
# promote's refusal when a killed run's pending promotion stands and paths are in no state its
# move leaves (--help promote); the paths follow.
LEFT = "a run killed partway left changes no move between the trees leaves: "
CONFLICTS = ("README.md", "realcase/gh1459-conflict.txt")
THROWAWAY = RECORDINGS / "promote-throwaway-realcase.bundle"
THROWAWAY_PR = RECORDINGS / "lane-promote-throwaway.json"
NO_PROMOTION = "a spike and a throwaway prototype have no promotion"
SLUG = "gh1459-demo"
LANE = "gh1459-promote-demo"
# The accepted candidate's change, and the file only the withdrawn first candidate held.
PROTO_FILES = ("realcase/app/greet.py", "realcase/app/test_greet.sh")
WITHDRAWN = "realcase/app/notes.txt"


def recorded(request: str, tape_file: Path = DRAFT) -> dict[str, object]:
    tape = json.loads(tape_file.read_text())
    return json.loads(next(r["out"] for r in tape if r["request"] == request))


def lane(s: Scratch) -> Path:
    """A fresh clone of a bare origin holding the bundle's refs, on LANE made from origin/main,
    with the demo's commit identity and date (the promoted tag's)."""
    origin, w = s.root / "origin.git", s.root / "w"
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(origin))
    s.git(origin, "fetch", "-q", str(BUNDLE), "refs/*:refs/*")
    s.run(["git", "clone", "-q", str(origin), str(w)])
    s.git(w, "switch", "-q", "-c", LANE, "origin/main")
    who = "--format=%an%n%ae%n%ad%n%cn%n%ce%n%cd"
    said = s.git(origin, "log", "-1", who, "--date=raw", "promoted").split("\n")
    for role, at in (("AUTHOR", 0), ("COMMITTER", 3)):
        for i, field in enumerate(("NAME", "EMAIL", "DATE")):
            s.env[f"GIT_{role}_{field}"] = said[at + i]
    return w


def promote_realcase(s: Scratch) -> None:
    """prototyping#acceptance-promotion on the realcase demo: a fresh clone, lane branch made from
    realcase main advanced past spec PR #62's merge (README.md moved by #64), the prototype
    accepted after a second freeze. `octo-feather-lane promote gh1459-demo` exits 0, printing
    `promote: ok <commit> ...`; that commit is the branch's first and only one past main, the
    demo's to the byte, and the first commit of the lane's realcase draft PR #65 as gh lists it.
    Its tree is current main plus the accepted candidate's whole change: main's files as they
    are (README.md's move kept), greet.py and test_greet.sh as the candidate holds them, and not
    the notes.txt only the withdrawn first candidate held; the candidate's first parent is the
    withdrawing commit (`Prototype-Withdrawn: <C1>`, C1 an earlier candidate of gh1459-demo on
    its line). A rerun prints the same commit, nothing changed."""
    w = lane(s)
    main_tip = s.git(w, "rev-parse", "origin/main")
    r = s.run([CMD, "promote", SLUG], cwd=w)
    head = s.git(w, "rev-parse", "HEAD")
    assert r.out.startswith(f"promote: ok {head} Promote prototype {SLUG} onto main "), r.out
    assert s.git(w, "rev-list", f"{main_tip}..HEAD").split() == [head]
    assert head == s.git(w, "rev-parse", "promoted^{commit}"), "not the demo's commit"
    view = "pr view 65 --json isDraft,baseRefName,headRefName,commits"
    pr = recorded(view)
    commits = cast("list[dict[str, str]]", pr["commits"])
    assert (pr["isDraft"], pr["headRefName"]) == (True, LANE), pr
    assert commits[0]["oid"] == head, commits
    changed = s.git(w, "diff", "--name-status", main_tip, "HEAD").splitlines()
    assert changed == [f"A\t{f}" for f in PROTO_FILES], changed
    for f in PROTO_FILES:
        assert s.git(w, "show", f"HEAD:{f}") == s.git(w, "show", f"accepted:{f}"), f
    assert not (w / WITHDRAWN).exists()
    assert s.git(w, "diff", main_tip, "HEAD", "--", "README.md") == ""
    first = s.git(
        w, "log", "-1", "--format=%(trailers:key=Prototype-Withdrawn,valueonly)", "accepted^1"
    )
    fmt = "--format=%(trailers:key=Prototype-Candidate,valueonly)"
    assert s.git(w, "log", "-1", fmt, first) == SLUG, first
    s.git(w, "merge-base", "--is-ancestor", first, "accepted^1")
    again = s.run([CMD, "promote", SLUG], cwd=w)
    assert again.out.startswith(f"promote: ok {head} "), again.out
    assert "already" in again.out, again.out
    assert s.git(w, "rev-parse", "HEAD") == head


def promote_refused(s: Scratch) -> None:
    """The refusals (`octo-feather-lane --help`, promote), each exit 1, the branch unchanged: on a
    scratch target whose main holds no removing commit (a candidate merged as is), `no commit in
    origin/main's history removes a prototype candidate of p`, saying a spike and a throwaway
    prototype have no promotion; on the realcase demo's lane branch
    with a commit of its own past main, `... the promotion is the lane branch's first commit`."""
    origin, w = s.root / "scratch.git", s.root / "t"
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(origin))
    s.run(["git", "clone", "-q", str(origin), str(w)])
    (w / "README").write_text("r\n")
    s.git(w, "add", "-A")
    s.git(w, "commit", "-q", "-m", "base")
    base = s.git(w, "rev-parse", "HEAD")
    s.git(w, "switch", "-q", "-c", "prototype/p")
    (w / "app.py").write_text("v1\n")
    s.git(w, "add", "-A")
    s.git(w, "commit", "-q", "-m", "prototype")
    s.git(w, "switch", "-q", "main")

    def git(*args: str) -> str:
        return s.git(w, *args)

    freeze(git, "p", base, s.git(w, "rev-parse", "prototype/p"))
    s.git(w, "push", "-q", "origin", "main")
    s.git(w, "switch", "-q", "-c", "lane", "origin/main")
    r = s.run([CMD, "promote", "p"], cwd=w, want=1)
    assert "no commit in origin/main's history removes a prototype candidate of p" in r.err, r.err
    assert NO_PROMOTION in r.err, r.err
    w = lane(s)
    (w / "x.txt").write_text("x\n")
    s.git(w, "add", "-A")
    s.git(w, "commit", "-q", "-m", "x")
    head = s.git(w, "rev-parse", "HEAD")
    r = s.run([CMD, "promote", SLUG], cwd=w, want=1)
    assert "the promotion is the lane branch's first commit" in r.err, r.err
    assert s.git(w, "rev-parse", "HEAD") == head


Files = dict[str, "str | None"]


def target(
    s: Scratch,
    base: Files,
    proto: Files,
    moved: Files,
    shape: Callable[[Path], None] | None = None,
) -> Path:
    """A scratch bare origin, slug p: main holds BASE; spec/p seeds docs/specs/p.spec.html, freezes
    prototype/p changing PROTO (a None deletes; a file deleted and one added git reads as a rename)
    and strips it (testkit/prototype.py), merged into main with a merge commit (the spec PR); then
    main moves, changing MOVED. SHAPE, when given, changes the prototype's checkout further before
    its commit (what Files cannot say: a symlink, a mode, a directory removed). The shaper's
    clone is S.root/shaper."""
    origin, w = s.root / "origin.git", s.root / "shaper"
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(origin))
    s.run(["git", "clone", "-q", str(origin), str(w)])

    def git(*args: str) -> str:
        return s.git(w, *args)

    def commit(files: Files, msg: str) -> str:
        for path, text in files.items():
            if text is None:
                (w / path).unlink(missing_ok=True)
                with contextlib.suppress(OSError):  # its directory gone once empty, as git's
                    (w / path).parent.rmdir()
                continue
            (w / path).parent.mkdir(parents=True, exist_ok=True)
            (w / path).write_text(text)
        git("add", "-A")
        written = [path for path, text in files.items() if text is not None]
        if written:  # a file an ignore rule matches is committed all the same, as written
            git("add", "-f", "--", *written)
        git("commit", "-q", "-m", msg)
        return git("rev-parse", "HEAD")

    commit(base, "base")
    git("switch", "-q", "-c", "spec/p")
    seed = commit({"docs/specs/p.spec.html": "<p>p</p>\n"}, "spec(p): seed")
    git("switch", "-q", "-c", "prototype/p")
    if shape:
        shape(w)
    tip = commit(proto, "prototype: p")
    git("switch", "-q", "spec/p")
    freeze(git, "p", seed, tip)
    strip(git, "p")
    git("switch", "-q", "main")
    git("merge", "-q", "--no-ff", "-m", "Merge spec PR: spec/p", "spec/p")
    commit(moved, "main moves")
    git("push", "-q", "origin", "main")
    return origin


def clone(s: Scratch, origin: Path, name: str) -> Path:
    """A fresh clone of ORIGIN at S.root/NAME on lane branch `lane` made from origin/main, the
    commit identity and date fixed."""
    w = s.root / name
    s.run(["git", "clone", "-q", str(origin), str(w)])
    s.git(w, "switch", "-q", "-c", "lane", "origin/main")
    for role in ("AUTHOR", "COMMITTER"):
        s.env |= {f"GIT_{role}_NAME": "t", f"GIT_{role}_EMAIL": "t@t"}
        s.env[f"GIT_{role}_DATE"] = "1765000000 +0000"
    return w


def snapshot(s: Scratch, w: Path, branch: str = "lane") -> tuple[str, str, bytes, dict[str, bytes]]:
    """W's lane branch BRANCH: what HEAD names and the branch's commit, as git reads them (loose or
    packed), and as bytes the index and every entry of the worktree outside .git, by lstat: a
    file's mode and bytes, a symlink's target (to a directory too, never entered)."""
    files: dict[str, bytes] = {}
    for root, subdirs, names in os.walk(w, followlinks=False):
        here = Path(root)
        subdirs[:] = [x for x in subdirs if not (here == w and x == ".git")]
        for x in names + [d for d in subdirs if (here / d).is_symlink()]:
            f = here / x
            mode = f.lstat().st_mode
            data = os.fsencode(f.readlink()) if f.is_symlink() else f.read_bytes()
            files[str(f.relative_to(w))] = b"%o:" % mode + data
    head = s.git(w, "symbolic-ref", "HEAD")
    ref = s.git(w, "rev-parse", "--verify", f"refs/heads/{branch}")
    return head, ref, (w / ".git" / "index").read_bytes(), files


def promote_conflict(s: Scratch) -> None:
    """prototyping#acceptance-promotion-conflict: the prototype changed a.py and `lib/b util.py`
    (a space in its name) and added c.py; main, since the spec PR merged, changed the same line of
    both. In a fresh clone on lane branch `lane` from main, `octo-feather-lane promote p` exits 1
    naming both files, `promoting p conflicts in a.py, lib/b util.py; lane unchanged`, and HEAD,
    the branch's ref, the index and every worktree file are byte-for-byte what they were, a.py's
    mtime moved first so a git that refreshed the index would rewrite it. A rerun
    refuses the same, nothing changed."""
    base: Files = {"README": "r\n", "a.py": "1\n2\n3\n", "lib/b util.py": "x\ny\nz\n"}
    proto: Files = {"a.py": "1\nproto\n3\n", "lib/b util.py": "x\nproto\nz\n", "c.py": "c\n"}
    moved: Files = {"a.py": "1\nmain\n3\n", "lib/b util.py": "x\nmain\nz\n"}
    w = clone(s, target(s, base, proto, moved), "lane")
    later = (w / "a.py").stat().st_mtime + 5
    os.utime(w / "a.py", (later, later))  # its stat stale in the index, its content the same
    before = snapshot(s, w)
    for _ in ("run", "rerun"):
        r = s.run([CMD, "promote", "p"], cwd=w, want=1)
        assert "promoting p conflicts in a.py, lib/b util.py; lane unchanged" in r.err, r.err
        assert snapshot(s, w) == before, "the lane branch changed"


def promote_conflict_realcase(s: Scratch) -> None:
    """prototyping#acceptance-promotion-conflict on the realcase demo (#1462): spec PR #67 of
    spec/gh1459-conflict (its prototype changed README.md and added realcase/gh1459-conflict.txt)
    merged with a merge commit; #68 then moved main in both files, #69 removed a spool file #68
    committed by mistake (testkit/recordings/prototype-conflict-realcase.bundle, on
    prototype-realcase.bundle; gh's side lane-promote-conflict-realcase.json, recorded by
    testkit/capture.py: the bundle's tags are the merges and heads gh shows; #68's change to both
    files read from the bundle). In a fresh clone on
    lane branch gh1459-conflict-lane from main, `octo-feather-lane promote gh1459-conflict` exits
    1, `promoting gh1459-conflict conflicts in README.md, realcase/gh1459-conflict.txt;
    gh1459-conflict-lane unchanged`, as the live demo printed, and HEAD, the branch's ref, the
    index and every worktree file are byte-for-byte what they were."""
    origin, w = s.root / "origin.git", s.root / "w"
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(origin))
    s.git(origin, "fetch", "-q", str(BUNDLE), "refs/*:refs/*")
    s.git(origin, "fetch", "-q", str(CONFLICT_BUNDLE), "refs/*:refs/*")
    view = "pr view {} --json state,mergeCommit,headRefOid"
    spec_pr = recorded(view.format(67), CONFLICT_TAPE)
    moved = recorded(view.format(68), CONFLICT_TAPE)
    last = recorded(view.format(69), CONFLICT_TAPE)

    def oid(pr: dict[str, object]) -> str:
        return cast("dict[str, str]", pr["mergeCommit"])["oid"]

    assert s.git(origin, "rev-parse", "conflict-merged") == oid(spec_pr)
    assert s.git(origin, "rev-parse", "conflict-published") == spec_pr["headRefOid"]
    assert s.git(origin, "rev-parse", "conflict-advanced") == oid(moved)
    assert s.git(origin, "rev-parse", "main") == oid(last)
    files = s.git(origin, "diff", "--name-only", "conflict-merged", "conflict-advanced")
    assert set(CONFLICTS) <= set(files.splitlines()), files
    changed = s.git(origin, "diff", "--name-only", "conflict-accepted^1", "conflict-accepted")
    assert changed.splitlines() == list(CONFLICTS), changed
    s.run(["git", "clone", "-q", str(origin), str(w)])
    s.git(w, "switch", "-q", "-c", "gh1459-conflict-lane", "origin/main")
    before = snapshot(s, w, "gh1459-conflict-lane")
    r = s.run([CMD, "promote", "gh1459-conflict"], cwd=w, want=1)
    want = f"promoting gh1459-conflict conflicts in {', '.join(CONFLICTS)}; gh1459-conflict-lane "
    assert f"{want}unchanged" in r.err, r.err
    assert snapshot(s, w, "gh1459-conflict-lane") == before, "the lane branch changed"


# The whole-change case: the prototype renames app/old.py to app/new.py (and edits it), deletes
# app/gone.py, adds a dependency to pyproject.toml and its package to uv.lock; main, after the spec
# PR, edits app/old.py, bumps its version in both and pins requires-python in uv.lock.
OLD = "".join(f"def f{i}():\n    return {i}\n" for i in range(1, 13))
PYPROJECT = '[project]\nname = "t"\nversion = "0.1.0"\ndependencies = [\n    "attrs>=23",\n]\n'
LOCK = (
    'version = 1\n\n[[package]]\nname = "attrs"\nversion = "23.1.0"\n'
    'source = { registry = "x" }\n\n'
    '[[package]]\nname = "t"\nsource = { editable = "." }\nversion = "0.1.0"\n'
)
IDNA = '[[package]]\nname = "idna"\nversion = "3.7"\nsource = { registry = "x" }\n\n'
WHOLE_BASE: Files = {
    "README": "r\n",
    "app/old.py": OLD,
    "app/gone.py": "print('gone')\n",
    "pyproject.toml": PYPROJECT,
    "uv.lock": LOCK,
}
WHOLE_PROTO: Files = {
    "app/old.py": None,
    "app/new.py": OLD.replace("return 1\n", "return 100\n"),
    "app/gone.py": None,
    "pyproject.toml": PYPROJECT.replace('"attrs>=23",\n', '"attrs>=23",\n    "idna>=3",\n'),
    "uv.lock": LOCK.replace('[[package]]\nname = "t"', IDNA + '[[package]]\nname = "t"'),
}
WHOLE_MOVED: Files = {
    "app/old.py": OLD.replace("return 12\n", "return 1200\n"),
    "pyproject.toml": PYPROJECT.replace('"0.1.0"', '"0.2.0"'),
    "uv.lock": LOCK.replace("version = 1\n", 'version = 1\nrequires-python = ">=3.12"\n').replace(
        'version = "0.1.0"', 'version = "0.2.0"'
    ),
}
# The promoted files, written out by hand (main's change and the prototype's, both).
WHOLE_PROMOTED = {
    "app/new.py": OLD.replace("return 1\n", "return 100\n").replace("return 12\n", "return 1200\n"),
    "pyproject.toml": (
        '[project]\nname = "t"\nversion = "0.2.0"\ndependencies = [\n    "attrs>=23",\n'
        '    "idna>=3",\n]\n'
    ),
    "uv.lock": (
        'version = 1\nrequires-python = ">=3.12"\n\n[[package]]\nname = "attrs"\n'
        'version = "23.1.0"\nsource = { registry = "x" }\n\n[[package]]\nname = "idna"\n'
        'version = "3.7"\nsource = { registry = "x" }\n\n[[package]]\nname = "t"\n'
        'source = { editable = "." }\nversion = "0.2.0"\n'
    ),
}
# A git first on PATH that runs the real one (REAL_GIT), counting the calls its caller makes
# (git's own nested calls pass through, uncounted), and SIGKILLs its caller, the promote, once call
# KILL_AT has run: the command stopped between two of its steps, at every such point (a kill before
# call k leaves what a kill after call k-1 does; before the first, nothing ran).
KILLER = """#!/bin/sh
[ -n "$KILLER_INNER" ] && exec "$REAL_GIT" "$@"
n=$(( $(cat "$KILL_COUNT") + 1 )); echo "$n" > "$KILL_COUNT"
KILLER_INNER=1 "$REAL_GIT" "$@"; rc=$?
[ "$n" = "$KILL_AT" ] && kill -9 "$PPID"
exit "$rc"
"""


def promoted_whole(s: Scratch, w: Path, main_tip: str) -> str:
    """W's HEAD, asserted to be the promotion whole: one commit on MAIN_TIP, clean index and
    worktree, its change against main the rename, the deletion and both dependency files."""
    head = s.git(w, "rev-parse", "HEAD")
    assert s.git(w, "rev-list", f"{main_tip}..HEAD").split() == [head]
    assert s.git(w, "status", "--porcelain", "--untracked-files=all") == "", "not clean"
    changed = s.git(w, "diff", "-M", "--name-status", main_tip, "HEAD").splitlines()
    assert changed[0] == "D\tapp/gone.py", changed
    assert changed[1].startswith("R"), changed
    assert changed[1].endswith("\tapp/old.py\tapp/new.py"), changed
    assert changed[2:] == ["M\tpyproject.toml", "M\tuv.lock"], changed
    for f, text in WHOLE_PROMOTED.items():
        assert (w / f).read_text() == text, f
    assert not (w / "app" / "old.py").exists()
    assert not (w / "app" / "gone.py").exists()
    return head


def promote_whole(s: Scratch) -> None:
    """prototyping#acceptance-promotion, renames, deletion, dependencies and interruption: the
    prototype renames app/old.py to app/new.py (edited), deletes app/gone.py, adds idna to
    pyproject.toml and uv.lock; main, since the spec PR merged, edited app/old.py, bumped its
    version in both and pinned requires-python in uv.lock. In a fresh clone on lane branch `lane`,
    `octo-feather-lane promote p` exits 0: one commit on main, the rename with both edits in
    app/new.py, app/gone.py gone, pyproject.toml and uv.lock holding main's change and the
    prototype's (WHOLE_PROMOTED, written by hand), the tree clean. Then, per git call the command
    makes (N, counted on a clean run), in a fresh clone each: the command SIGKILLed once that call
    ran (KILLER): the lane is unchanged (byte-for-byte, as
    promote_conflict reads it) or promoted whole, and a rerun exits 0 promoted whole, the tree the
    clean run's."""
    origin = target(s, WHOLE_BASE, WHOLE_PROTO, WHOLE_MOVED)
    w = clone(s, origin, "lane")
    main_tip = s.git(w, "rev-parse", "origin/main")
    r = s.run([CMD, "promote", "p"], cwd=w)
    head = promoted_whole(s, w, main_tip)
    assert r.out.startswith(f"promote: ok {head} Promote prototype p onto main "), r.out
    tree = s.git(w, "rev-parse", "HEAD^{tree}")
    shim = s.root / "killer"
    shim.mkdir()
    (shim / "git").write_text(KILLER)
    (shim / "git").chmod(0o755)
    count = s.root / "count"
    real = shutil.which("git", path=s.env["PATH"])
    assert real, "no git"
    env = {"PATH": f"{shim}:{s.env['PATH']}", "REAL_GIT": real, "KILL_COUNT": str(count)}
    count.write_text("0")
    s.run([CMD, "promote", "p"], cwd=clone(s, origin, "counted"), env=env | {"KILL_AT": "0"})
    n = int(count.read_text())
    assert n > 3, n
    for at in range(1, n + 1):
        w = clone(s, origin, f"killed{at}")
        before = snapshot(s, w)
        count.write_text("0")
        s.run([CMD, "promote", "p"], cwd=w, env=env | {"KILL_AT": str(at)}, want=-9)
        if snapshot(s, w) != before:
            promoted_whole(s, w, main_tip)
        s.run([CMD, "promote", "p"], cwd=w)
        promoted_whole(s, w, main_tip)
        assert s.git(w, "rev-parse", "HEAD^{tree}") == tree, at


def promote_throwaway(s: Scratch) -> None:
    """prototyping#acceptance-disposable-no-promotion on the realcase demo (#1463): a fresh clone
    of realcase main after spec PR #66 merged (spec/gh1459-throwaway, shaped with a throwaway
    prototype: as gh lists it, merged with a merge commit, none of its commits a candidate or a
    removing commit; main still holds #62's removing commit of gh1459-demo), on a lane branch from
    it. `octo-feather-lane promote gh1459-throwaway` exits 1 saying a spike and a throwaway
    prototype have no promotion; the lane branch, every ref and the tree unchanged."""
    origin, w = s.root / "origin.git", s.root / "w"
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(origin))
    s.git(origin, "fetch", "-q", str(BUNDLE), "refs/*:refs/*")
    before = s.git(origin, "rev-parse", "main")
    s.git(origin, "fetch", "-q", str(THROWAWAY), "main:main")
    s.run(["git", "clone", "-q", str(origin), str(w)])
    s.git(w, "switch", "-q", "-c", "gh1459-throwaway-lane", "origin/main")
    pr = recorded("pr view 66 --json state,mergeCommit,headRefName,commits", THROWAWAY_PR)
    commits = cast("list[dict[str, str]]", pr["commits"])
    tip = s.git(w, "rev-parse", "HEAD")
    assert (pr["state"], pr["headRefName"]) == ("MERGED", "spec/gh1459-throwaway"), pr
    assert cast("dict[str, str]", pr["mergeCommit"])["oid"] == tip, (pr, tip)
    assert s.git(w, "rev-list", "--parents", "-n1", tip).split()[1:] == [
        before,
        commits[-1]["oid"],
    ]
    assert not [c for c in commits if "Prototype-" in c["messageBody"]], commits
    fmt = "--format=%(trailers:key=Prototype-Removed,valueonly)"
    assert s.git(w, "log", fmt, "origin/main").split(), "no other slug's removing commit"
    refs = s.git(w, "for-each-ref", "--format=%(refname) %(objectname)")
    r = s.run([CMD, "promote", "gh1459-throwaway"], cwd=w, want=1)
    assert NO_PROMOTION in r.err, r.err
    assert r.out == "", r.out
    assert s.git(w, "rev-parse", "HEAD") == tip
    assert s.git(w, "for-each-ref", "--format=%(refname) %(objectname)") == refs
    assert s.git(w, "status", "--porcelain", "--untracked-files=all") == ""


def promote_killed_checkout(s: Scratch) -> None:
    """prototyping#acceptance-promotion, killed inside the worktree's move (review gh1459,
    partial-promotion): the prototype changes a.txt and adds z.txt, whose smudge filter (the lane's
    .gitattributes, its config) touches a mark and, while a flag file exists, sleeps. Started in
    its own process group, `octo-feather-lane promote p` is SIGKILLed with its git once the filter
    runs: a.txt holds the prototype's text, HEAD main's tip, git's index lock left. Each of these
    makes the rerun refuse naming the path (`a run killed partway left changes no move between the
    trees leaves: <path>; nothing written`), the lane byte-for-byte unchanged (snapshot):
    a README edit (a path the promotion does not change); with the lock removed, README and then
    a.txt staged as "my staged work" with the worktree text put back to an allowed state (the
    staged text still in the index after); a.txt made executable (mode 0755 kept). Each undone,
    the rerun is killed the same way inside its own move; the next,
    the flag gone, exits 0 `(resumed: a run killed partway)`: the lane promoted whole, its tree
    clean, no pending ref left."""
    base: Files = {"README": "r\n", "a.txt": "a\n", ".gitattributes": "z.txt filter=slow\n"}
    origin = target(s, base, {"a.txt": "proto\n", "z.txt": "z\n"}, {"README": "r2\n"})
    w = clone(s, origin, "lane")
    main_tip = s.git(w, "rev-parse", "HEAD")
    mark, flag = s.root / "mark", s.root / "slow"
    flag.touch()
    slow = f"touch {mark}; [ -e {flag} ] && sleep 60; cat"
    s.git(w, "config", "filter.slow.smudge", slow)
    s.git(w, "config", "filter.slow.clean", "cat")

    def killed() -> None:
        mark.unlink(missing_ok=True)
        p = subprocess.Popen(
            [CMD, "promote", "p"],
            cwd=w,
            env=s.env,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        until = time.monotonic() + 30
        while not mark.exists() and p.poll() is None and time.monotonic() < until:
            time.sleep(0.02)
        assert mark.exists(), f"the smudge filter never ran (promote exited {p.poll()})"
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()

    killed()
    assert s.git(w, "rev-parse", "HEAD") == main_tip
    assert (w / "a.txt").read_text() == "proto\n", "not killed inside the move"
    assert (w / ".git" / "index.lock").exists(), "git's lock not left"

    def refused(what: str, path: str) -> None:
        before = snapshot(s, w)
        r = s.run([CMD, "promote", "p"], cwd=w, want=1)
        named = f"{LEFT}{path}; nothing written"
        assert named in r.err, (what, r.err)
        assert snapshot(s, w) == before, f"a refused rerun changed the lane: {what}"

    (w / "README").write_text("mine\n")
    refused("README edited", "README")
    (w / "README").write_text("r2\n")
    (w / ".git" / "index.lock").unlink()  # a user's stale-lock removal, as git add needs
    for path, kept in (("README", "r2\n"), ("a.txt", "proto\n")):
        (w / path).write_text("my staged work\n")
        s.git(w, "add", path)
        (w / path).write_text(kept)  # the worktree an allowed state; only the index differs
        refused(f"{path} staged", path)
        assert s.git(w, "show", f":{path}") == "my staged work", f"{path}'s staged text lost"
        s.git(w, "reset", "-q", "--", path)
    (w / "a.txt").chmod(0o755)
    refused("a.txt made executable", "a.txt")
    assert (w / "a.txt").stat().st_mode & 0o777 == 0o755, "a.txt's mode reset"
    (w / "a.txt").chmod(0o644)
    killed()
    flag.unlink()
    resumed_whole(s, w, main_tip)


def resumed_whole(s: Scratch, w: Path, main_tip: str) -> None:
    """promote_killed_checkout's last run: exit 0 resumed, the lane promoted whole on MAIN_TIP
    (a.txt changed, z.txt added), its tree clean, no pending ref; a rerun prints the same commit."""
    r = s.run([CMD, "promote", "p"], cwd=w)
    head = s.git(w, "rev-parse", "HEAD")
    assert r.out.startswith(f"promote: ok {head} Promote prototype p onto main "), r.out
    assert r.out.splitlines()[0].endswith("(resumed: a run killed partway)"), r.out
    assert s.git(w, "rev-list", f"{main_tip}..HEAD").split() == [head]
    changed = s.git(w, "diff", "--name-status", main_tip, "HEAD").splitlines()
    assert changed == ["M\ta.txt", "A\tz.txt"], changed
    assert (w / "a.txt").read_text() == "proto\n"
    assert (w / "z.txt").read_text() == "z\n"
    assert s.git(w, "status", "--porcelain", "--untracked-files=all") == ""
    assert s.git(w, "for-each-ref", "refs/octo-feather/promote/") == "", "pending ref left"
    again = s.run([CMD, "promote", "p"], cwd=w)
    assert again.out.startswith(f"promote: ok {head} "), again.out


# Every kind of change git's move from main's tree to the promotion's makes, in one prototype:
# modify m.txt, add add.txt, delete del.txt, rename old/r.py to new/r.py (a directory gone, one
# made), file f2d to directory f2d/child, directory d2f/x to file d2f, file tolink to a symlink and
# a new symlink lnk, mode of exe.sh 0644 to 0755. Every file goes through the smudge filter SMUDGE.
TRANSITIONS_BASE: Files = {
    ".gitattributes": "* filter=slow\n",
    "README": "r\n",
    "m.txt": "m\n",
    "del.txt": "d\n",
    "old/r.py": "r\n",
    "f2d": "f\n",
    "d2f/x": "x\n",
    "tolink": "t\n",
    "exe.sh": "echo\n",
}
TRANSITIONS_PROTO: Files = {
    "m.txt": "m2\n",
    "add.txt": "add\n",
    "del.txt": None,
    "old/r.py": None,
    "new/r.py": "r\n",
    "f2d": None,
    "f2d/child": "child\n",
    "d2f/x": None,
    "d2f": "file\n",
}
# The filter: logs each path git smudges; on KILL_ON (while SLOW exists) touches HIT and sleeps.
SMUDGE = """#!/bin/sh
[ "$1" = "$KILL_ON" ] && [ -e "$SLOW" ] && { touch "$HIT"; sleep 60; }
exec cat
"""


def transitions_shape(w: Path) -> None:
    (w / "tolink").unlink()
    (w / "tolink").symlink_to("m.txt")
    (w / "lnk").symlink_to("new/r.py")
    (w / "exe.sh").chmod(0o755)


def promote_killed_transitions(s: Scratch) -> None:
    """prototyping#acceptance-promotion, killed inside the worktree's move at every point a file is
    written (review gh1459, partial-promotion, rule over instances): the prototype makes each kind
    of change (TRANSITIONS_PROTO, transitions_shape). A clean run in a fresh clone promotes it,
    its tree T. Then, per file the move writes through the smudge filter (its log on the clean
    run), in a fresh clone: `octo-feather-lane promote p` SIGKILLed with its git while that file's
    smudge runs: HEAD still main's tip; the rerun exits 0 `(resumed: a run killed partway)`, HEAD's
    tree T, the tree clean, no pending ref. One more such kill, at f2d/child, with a user's file
    added inside the new directory f2d: the rerun refuses naming f2d/mine, nothing
    changed; the file removed, it resumes."""
    moved: Files = {"README": "r2\n"}
    origin = target(s, TRANSITIONS_BASE, TRANSITIONS_PROTO, moved, shape=transitions_shape)
    smudge = s.root / "smudge"
    smudge.write_text(SMUDGE)
    smudge.chmod(0o755)
    hit, slow = s.root / "hit", s.root / "slow"
    env = {"SLOW": str(slow), "HIT": str(hit)}

    def lane(name: str) -> Path:
        w = clone(s, origin, name)
        s.git(w, "config", "filter.slow.smudge", f"{smudge} %f")
        s.git(w, "config", "filter.slow.clean", "cat")
        return w

    def killed(w: Path, at: str) -> None:
        hit.unlink(missing_ok=True)
        slow.touch()
        p = subprocess.Popen(
            [CMD, "promote", "p"],
            cwd=w,
            env=s.env | env | {"KILL_ON": at},
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        until = time.monotonic() + 30
        while not hit.exists() and p.poll() is None and time.monotonic() < until:
            time.sleep(0.02)
        assert hit.exists(), f"{at}: never smudged (promote exited {p.poll()})"
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        slow.unlink()

    w = lane("clean")
    main_tip = s.git(w, "rev-parse", "HEAD")
    s.run([CMD, "promote", "p"], cwd=w, env=env)
    tree = s.git(w, "rev-parse", "HEAD^{tree}")
    kinds = s.git(w, "diff", "--name-status", "--no-renames", main_tip, "HEAD").splitlines()
    assert {k.split("\t")[0] for k in kinds} >= {"A", "D", "M", "T"}, kinds
    assert s.git(w, "ls-tree", "HEAD", "exe.sh", "lnk", "tolink").split()[::4] == [
        "100755",
        "120000",
        "120000",
    ]
    written = [p for p in TRANSITIONS_PROTO if TRANSITIONS_PROTO[p] is not None]
    for at in [*written, "exe.sh"]:
        w = lane(at.replace("/", "_"))
        killed(w, at)
        assert s.git(w, "rev-parse", "HEAD") == main_tip, at
        resumed_to(s, w, env, tree, at)
    w = lane("user-file")
    killed(w, "f2d/child")
    assert (w / "f2d").is_dir(), "f2d not yet a directory at its child's smudge"
    (w / "f2d" / "mine").write_text("mine\n")
    before = snapshot(s, w)
    r = s.run([CMD, "promote", "p"], cwd=w, env=env, want=1)
    named = f"{LEFT}f2d/mine; nothing written"
    assert named in r.err, r.err
    assert snapshot(s, w) == before, "a refused rerun changed the lane"
    (w / "f2d" / "mine").unlink()
    resumed_to(s, w, env, tree, "user-file")


def resumed_to(s: Scratch, w: Path, env: dict[str, str], tree: str, at: str) -> None:
    """The rerun in W after a kill at AT: exit 0 resumed, HEAD's tree TREE, clean, no pending
    ref."""
    r = s.run([CMD, "promote", "p"], cwd=w, env=env)
    assert r.out.splitlines()[0].endswith("(resumed: a run killed partway)"), (at, r.out)
    assert s.git(w, "rev-parse", "HEAD^{tree}") == tree, at
    assert s.git(w, "status", "--porcelain", "--untracked-files=all") == "", at
    assert s.git(w, "for-each-ref", "refs/octo-feather/promote/") == "", at


# The backup sweep's target: the prototype adds add_f, add_l, add_d and z.txt, removes old/
# (old/r.py renamed to new/r.py) and retypes d2f (directory d2f/x to file d2f). Strays, ignored
# by the lane's .gitignore (git's own move deletes ignored content it is in the way of): a file, a
# symlink and a directory at each of an added path, inside the removed directory and inside the
# retyped one.
SWEEP_BASE: Files = {
    ".gitignore": "add_*\ns_*\n.venv/\n",
    ".gitattributes": "z.txt filter=slow\n",
    "README": "r\n",
    "old/r.py": "r\n",
    "d2f/x": "x\n",
}
SWEEP_PROTO: Files = {
    "old/r.py": None,
    "new/r.py": "r\n",
    "d2f/x": None,
    "d2f": "file\n",
    "add_f": "a\n",
    "add_l": "a\n",
    "add_d": "a\n",
    "z.txt": "z\n",
}
STRAYS: dict[str, tuple[str, str]] = {  # path: ("file", text) or ("link", target)
    "add_f": ("file", "stray add_f\n"),
    "add_l": ("link", "README"),
    "add_d/x": ("file", "stray add_d\n"),
    "old/s_f": ("file", "stray old\n"),
    "old/s_l": ("link", "../README"),
    "old/s_d/x": ("file", "stray old dir\n"),
    "d2f/s_f": ("file", "stray d2f\n"),
    "d2f/s_l": ("link", "../README"),
    "d2f/s_d/x": ("file", "stray d2f dir\n"),
}


# The strays git's own move deletes before z.txt's smudge (an added path's, the retyped
# directory's): with only these, the resume's own backup and reset run (old/'s strays are
# unknown state to the resume's state check, which refuses).
NOT_OLD = {p for p in STRAYS if not p.startswith("old/")}


def strays(w: Path, which: set[str]) -> None:
    for path, (kind, what) in STRAYS.items():
        if path not in which:
            continue
        (w / path).parent.mkdir(parents=True, exist_ok=True)
        if kind == "file":
            (w / path).write_text(what)
        else:
            (w / path).symlink_to(what)


def stray_here(w: Path, path: str) -> bool:
    kind, what = STRAYS[path]
    f = w / path
    if kind == "link":
        return f.is_symlink() and str(f.readlink()) == what
    return not f.is_symlink() and f.is_file() and f.read_text() == what


def git_blob(data: bytes) -> str:
    """The sha1 id git gives a blob of DATA (the scratch repositories are sha1)."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()  # noqa: S324 git's own id


def held(s: Scratch, w: Path, kept: set[str], which: set[str]) -> None:
    """The backup sweep's invariant in W: every worktree file or symlink and every index entry is
    one of main's tree (HEAD^ of the promotion, or HEAD before it), the pending promotion's, a
    backup's (ref refs/octo-feather/promote-backup/lane, any of its reflog: worktree tree and
    index tree), or a stray as written; every stray is in the worktree as written or in a backup
    (KEPT: the strays found in a backup; WHICH: those written). .venv/ is untouched()'s."""
    backups = rev(w, "log", "-g", "--format=%H", BACKUP_REF)
    backups += "\n" + rev(w, "log", "-g", "--format=%H", RESTORE_BACKUP_REF)
    trees: list[str] = [f"{b}{x}" for b in backups.split() for x in ("^{tree}", "^2^{tree}")]
    trees += ["main^{tree}"]
    promoted = rev(w, "rev-parse", "-q", "--verify", "refs/octo-feather/promote/lane")
    head = s.git(w, "rev-parse", "HEAD")
    trees += [f"{head}^{{tree}}"] + ([f"{promoted}^{{tree}}"] if promoted else [])
    known: set[tuple[str, str, str]] = set()
    for tree in trees:
        for line in s.git(w, "ls-tree", "-r", "--full-tree", tree).splitlines():
            meta, path = line.split("\t", 1)
            known.add((path, meta.split()[0], meta.split()[2]))
    for line in s.git(w, "ls-files", "-s").splitlines():
        meta, path = line.split("\t", 1)
        assert (path, meta.split()[0], meta.split()[1]) in known, f"index {path} held nowhere"
    for f in sorted(w.rglob("*")):
        rel = str(f.relative_to(w))
        if rel.split("/", maxsplit=1)[0] in (".git", ".venv") or (
            f.is_dir() and not f.is_symlink()
        ):
            continue
        if rel in which and stray_here(w, rel):
            continue
        if f.is_symlink():
            oid = git_blob(os.fsencode(f.readlink()))
            entry = (rel, "120000", oid)
        else:
            mode = "100755" if os.access(f, os.X_OK) else "100644"
            entry = (rel, mode, git_blob(f.read_bytes()))  # the sweep's filters: cat
        assert entry in known, f"worktree {rel} held nowhere"
    for path in which:
        if stray_here(w, path):
            continue
        assert path in kept, f"stray {path} gone and in no backup"


BACKUP_REF = "refs/octo-feather/promote-backup/lane"
RESTORE_BACKUP_REF = "refs/octo-feather/promote-restore-backup/lane"


def rev(w: Path, *args: str) -> str:
    """git ARGS in W, its stdout; empty when git exits non-zero (a ref not there)."""
    argv = ["git", "-C", str(w), *args]
    p = subprocess.run(argv, capture_output=True, text=True, check=False)
    return p.stdout.strip() if p.returncode == 0 else ""


def untouched(d: Path) -> dict[str, tuple[str, int, bytes]]:
    """Every entry below D by kind, mode and bytes (a symlink's target): what a move must leave
    as it is when D is not reachable (--help, promote)."""
    out: dict[str, tuple[str, int, bytes]] = {}
    for f in sorted(d.rglob("*")):
        st = f.lstat()
        if f.is_symlink():
            out[str(f.relative_to(d))] = ("link", st.st_mode, os.fsencode(f.readlink()))
        elif f.is_file():
            out[str(f.relative_to(d))] = ("file", st.st_mode, f.read_bytes())
        else:
            out[str(f.relative_to(d))] = ("dir", st.st_mode, b"")
    return out


def restored(s: Scratch, w: Path) -> set[str]:
    """The strays the printed restore command (`octo-feather-lane promote --restore`) brings back,
    run in a copy of W (nothing when no backup was taken: then all must still be in W); a stale
    index.lock a kill left removed first, as promote's refusal says."""
    if not rev(w, "rev-parse", "-q", "--verify", BACKUP_REF):
        return set()
    copy = w.parent / f"{w.name}-restored"
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(w, copy, symlinks=True)
    (copy / ".git" / "index.lock").unlink(missing_ok=True)
    r = s.run([CMD, "promote", "--restore"], cwd=copy)
    assert r.out.splitlines()[-1].startswith(f"promote: restored {BACKUP_REF}: "), r.out
    back = {p for p in STRAYS if (copy / p).is_symlink() or (copy / p).exists()}
    back = {p for p in back if stray_here(copy, p)}
    shutil.rmtree(copy)
    return back


def promote_backup_sweep(s: Scratch, phase: str) -> None:
    """prototyping#acceptance-promotion, no content lost at any kill point (director ruling on
    #1462, option b), one PHASE per run (promotion, resume-all, resume-deleted; the gate runs
    them apart, in parallel): the lane holds STRAYS (ignored; a file, a symlink and a directory
    at a path the prototype adds, inside the directory it removes and inside the one it
    retypes). Phase promotion: per git call the clean run makes (counted through KILLER), a
    fresh clone killed once that call ran, then a rerun, which ends promoted. Phases resume-all
    and resume-deleted: a fresh clone whose first run is killed inside git's checkout (z.txt's
    smudge), then per git call its rerun makes, a fresh such clone whose rerun is killed once
    that call ran, then another rerun: with every stray (resume-all), the resume refuses (old/'s
    strays are unknown state); with only NOT_OLD (resume-deleted), it ends promoted through its
    own backup check and reset. After every run, killed or not, held(): every worktree and index
    entry is main's, the promotion's, a backup's or a stray as written, and every stray is in
    place or in a backup; the printed restore command (`octo-feather-lane promote --restore`),
    run in a copy, brings back every stray not in place; and the ignored .venv/ (files, an
    executable, a symlink), not reachable (--help, promote), is byte for byte and mode for mode
    as written. The clean run prints the restore line and ends promoted."""
    origin = target(s, SWEEP_BASE, SWEEP_PROTO, {"README": "r2\n"})
    sw = Sweep(s, origin)
    if phase == "promotion":
        w = sw.lane("clean")
        r = s.run([CMD, "promote", "p"], cwd=w)
        assert r.out.splitlines()[1].startswith(f"promote: backup {BACKUP_REF}, restore: "), r.out
        sw.check(w)
        assert sw.promote(sw.lane("counted"), 0) == 0
        for at in range(1, int(sw.count.read_text()) + 1):
            w = sw.lane(f"a{at}")
            assert sw.promote(w, at) == -9, at
            assert sw.promote(w, 0) == 0, at
        return
    sw.which, rc = {"resume-all": (set(STRAYS), 1), "resume-deleted": (NOT_OLD, 0)}[phase]
    assert sw.promote(sw.killed_in_checkout("k0"), 0) == rc, phase
    for at in range(1, int(sw.count.read_text()) + 1):
        w = sw.killed_in_checkout(f"k{at}")
        assert sw.promote(w, at) in (-9, rc), (phase, at)
        assert sw.promote(w, 0) == rc, (phase, at)


class Sweep:
    """promote_backup_sweep's lanes, runs and checks over ORIGIN."""

    def __init__(self, s: Scratch, origin: Path) -> None:
        self.s, self.origin, self.which = s, origin, set(STRAYS)
        self.venv: dict[str, tuple[str, int, bytes]] = {}
        shim = s.root / "killer"
        shim.mkdir()
        (shim / "git").write_text(KILLER)
        (shim / "git").chmod(0o755)
        self.count, self.flag, self.mark = s.root / "count", s.root / "slow", s.root / "mark"
        real = shutil.which("git", path=s.env["PATH"])
        assert real, "no git"
        self.env = {"PATH": f"{shim}:{s.env['PATH']}", "REAL_GIT": real}
        self.env["KILL_COUNT"] = str(self.count)

    def lane(self, name: str) -> Path:
        """A fresh clone on lane branch `lane`, z.txt's smudge slow while the flag exists, the
        strays written."""
        s, w = self.s, clone(self.s, self.origin, name)
        slow = f"touch {self.mark}; [ -e {self.flag} ] && sleep 60; cat"
        s.git(w, "config", "filter.slow.smudge", slow)
        s.git(w, "config", "filter.slow.clean", "cat")
        strays(w, self.which)
        venv = w / ".venv"
        (venv / "lib").mkdir(parents=True)
        (venv / "lib" / "site.py").write_text("site\n")
        (venv / "bin").mkdir()
        (venv / "bin" / "python").write_text("#!/bin/sh\n")
        (venv / "bin" / "python").chmod(0o755)
        (venv / "bin" / "python3").symlink_to("python")
        self.venv = untouched(venv)
        return w

    def check(self, w: Path) -> None:
        """held() in W, and every stray not in place brought back by the restore command."""
        back = restored(self.s, w)
        held(self.s, w, back, self.which)
        assert untouched(w / ".venv") == self.venv, "the unreachable .venv changed"
        missing = {p for p in self.which if not stray_here(w, p)} - back
        assert not missing, f"restore did not bring back {missing}"

    def promote(self, w: Path, at: int) -> int:
        """`octo-feather-lane promote p` in W, killed once its git call AT ran (0: never); its
        exit, after check()."""
        self.count.write_text("0")
        r = subprocess.run(
            [CMD, "promote", "p"],
            cwd=w,
            env=self.s.env | self.env | {"KILL_AT": str(at)},
            capture_output=True,
            text=True,
            check=False,
        )
        assert "Traceback" not in r.stderr, r.stderr
        self.check(w)
        return r.returncode

    def killed_in_checkout(self, name: str) -> Path:
        """A fresh lane whose promote was SIGKILLed with its git inside the checkout (z.txt's
        smudge), checked."""
        w = self.lane(name)
        self.mark.unlink(missing_ok=True)
        self.flag.touch()
        p = subprocess.Popen(
            [CMD, "promote", "p"],
            cwd=w,
            env=self.s.env,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        until = time.monotonic() + 30
        while not self.mark.exists() and p.poll() is None and time.monotonic() < until:
            time.sleep(0.02)
        assert self.mark.exists(), f"z.txt never smudged (promote exited {p.poll()})"
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        self.flag.unlink()
        self.check(w)
        return w


def promote_backup_raw(s: Scratch) -> None:
    """prototyping#acceptance-promotion, a lossy clean filter (review gh1459 at 9878014b): add_f,
    which the prototype adds, has filter strip (clean `tr a-z A-Z`, smudge cat) and is ignored on
    main; the lane holds an ignored add_f reading "irreplaceable user content". Promoted, the
    printed restore line names `octo-feather-lane promote --restore`, which brings that literal
    back. Again with the first run SIGKILLed inside git's checkout (z.txt's smudge): the rerun
    resumes, and the restore brings the literal back."""
    base: Files = {"README": "r\n", ".gitattributes": "add_f filter=strip\nz.txt filter=slow\n"}
    moved: Files = {"README": "r2\n", ".gitignore": "add_f\n"}
    origin = target(s, base, {"add_f": "prototype\n", "z.txt": "z\n"}, moved)
    literal = "irreplaceable user content\n"
    mark, flag = s.root / "mark", s.root / "slow"
    for name in ("clean", "killed"):
        w = clone(s, origin, name)
        s.git(w, "config", "filter.strip.clean", "tr a-z A-Z")
        s.git(w, "config", "filter.strip.smudge", "cat")
        s.git(w, "config", "filter.slow.clean", "cat")
        s.git(w, "config", "filter.slow.smudge", f"touch {mark}; [ -e {flag} ] && sleep 60; cat")
        (w / "add_f").write_text(literal)
        if name == "killed":
            mark.unlink(missing_ok=True)
            flag.touch()
            p = subprocess.Popen(
                [CMD, "promote", "p"],
                cwd=w,
                env=s.env,
                start_new_session=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            until = time.monotonic() + 30
            while not mark.exists() and p.poll() is None and time.monotonic() < until:
                time.sleep(0.02)
            assert mark.exists(), f"z.txt never smudged (promote exited {p.poll()})"
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            flag.unlink()
            assert (w / "add_f").read_text() == "prototype\n", "not killed after add_f's move"
        r = s.run([CMD, "promote", "p"], cwd=w)
        assert r.out.splitlines()[-1].endswith("restore: octo-feather-lane promote --restore"), (
            r.out
        )
        assert (w / "add_f").read_text() == "prototype\n"
        r = s.run([CMD, "promote", "--restore"], cwd=w)
        assert r.out.splitlines()[-1].startswith(f"promote: restored {BACKUP_REF}: "), r.out
        assert (w / "add_f").read_text() == literal, name


def promote_restore_refused(s: Scratch) -> None:
    """`octo-feather-lane promote --restore` refuses, before any write, to remove what neither the
    backup nor a checkout holds, a symlink to a directory included (review gh1459 at 0c47dc91):
    the lane's ignored add_f ("irreplaceable user content") is backed up and replaced by the
    promotion. Then (dirlink) add_f is made a symlink to a directory outside the lane: restore
    exits 1 naming add_f, the link and its directory kept; (nested) add_f is made a directory
    holding link, a symlink to that directory: restore, which would remove the directory add_f
    to write the file back, exits 1 naming add_f/link, kept. Each removed, restore exits 0 and
    the literal is back. (staged) README staged as "irreplaceable staged content" after the
    promotion, its worktree put back: restore exits 1 naming README, the staged text kept.
    (mode) add_f made 0600 before the promotion: restore brings the literal back at 0600."""
    moved: Files = {"README": "r2\n", ".gitignore": "add_f\n"}
    origin = target(s, {"README": "r\n"}, {"add_f": "prototype\n"}, moved)
    literal = "irreplaceable user content\n"
    outside = s.root / "outside"
    outside.mkdir()
    (outside / "mine").write_text("mine\n")
    for case, named in (("dirlink", "add_f"), ("nested", "add_f/link")):
        w = clone(s, origin, case)
        (w / "add_f").write_text(literal)
        s.run([CMD, "promote", "p"], cwd=w)
        (w / "add_f").unlink()
        if case == "nested":
            (w / "add_f").mkdir()
        (w / named).symlink_to(outside, target_is_directory=True)
        before = snapshot(s, w)
        r = s.run([CMD, "promote", "--restore"], cwd=w, want=1)
        assert f"would remove what neither it nor the index holds: {named};" in r.err, r.err
        assert snapshot(s, w) == before, f"{case}: a refused restore changed the lane"
        assert (w / named).is_symlink(), f"{case}: the link is gone"
        assert (outside / "mine").read_text() == "mine\n"
        (w / named).unlink()
        s.run([CMD, "promote", "--restore"], cwd=w)
        assert (w / "add_f").read_text() == literal, case
    w = clone(s, origin, "staged")
    (w / "add_f").write_text(literal)
    s.run([CMD, "promote", "p"], cwd=w)
    (w / "README").write_text("irreplaceable staged content\n")
    s.git(w, "add", "README")
    (w / "README").write_text("r2\n")
    before = snapshot(s, w)
    r = s.run([CMD, "promote", "--restore"], cwd=w, want=1)
    assert (
        "would replace index entries neither it, HEAD nor the pending commit holds: README;"
        in r.err
    )
    assert snapshot(s, w) == before, "a refused restore changed the lane"
    assert s.git(w, "show", ":README") == "irreplaceable staged content"
    w = clone(s, origin, "mode")
    (w / "add_f").write_text(literal)
    (w / "add_f").chmod(0o600)
    s.run([CMD, "promote", "p"], cwd=w)
    s.run([CMD, "promote", "--restore"], cwd=w)
    assert (w / "add_f").read_text() == literal
    assert (w / "add_f").stat().st_mode & 0o777 == 0o600, oct((w / "add_f").stat().st_mode)
    restore_refused_unmerged(s, origin, literal)


def restore_refused_unmerged(s: Scratch, origin: Path, literal: str) -> None:
    """promote_restore_refused's last cases (review gh1459 at 7b7f2d50): (unmerged) README given
    a stage-2 entry "irreplaceable conflict content" after the promotion: `promote --restore` and
    `promote p` each exit 1 naming README, the lane byte-for-byte unchanged, the stage-2 content
    kept; (newmode) add_f made 0600 after the promotion (a mode neither the backup nor a checkout
    holds): restore exits 1 naming add_f, its mode kept."""
    w = clone(s, origin, "unmerged")
    (w / "add_f").write_text(literal)
    s.run([CMD, "promote", "p"], cwd=w)
    oid = s.run(
        ["git", "hash-object", "-w", "--stdin"], cwd=w, stdin="irreplaceable conflict content\n"
    ).out
    s.run(
        ["git", "update-index", "--index-info"],
        cwd=w,
        stdin=f"0 {'0' * 40}\tREADME\n100644 {oid} 2\tREADME\n",
    )
    before = snapshot(s, w)
    for cmd in (["--restore"], ["p"]):
        r = s.run([CMD, "promote", *cmd], cwd=w, want=1)
        assert "the index has unmerged entries: README; nothing written" in r.err, r.err
        assert snapshot(s, w) == before, f"promote {cmd[0]} changed the lane"
    assert s.git(w, "show", ":2:README") == "irreplaceable conflict content"
    w = clone(s, origin, "newmode")
    (w / "add_f").write_text(literal)
    s.run([CMD, "promote", "p"], cwd=w)
    (w / "add_f").chmod(0o600)
    before = snapshot(s, w)
    r = s.run([CMD, "promote", "--restore"], cwd=w, want=1)
    assert "would remove what neither it nor the index holds: add_f;" in r.err, r.err
    assert snapshot(s, w) == before, "a refused restore changed the lane"
    assert (w / "add_f").stat().st_mode & 0o7777 == 0o600


def promote_restore_sweep(s: Scratch) -> None:
    """prototyping#acceptance-promotion, `promote --restore` killed at every git call it makes
    (director's principle applied to restore, review gh1459 at 7b7f2d50): the backup sweep's lane
    (STRAYS, an unreachable .venv/) promoted, which removes the strays git's move deletes. Per git
    call a clean restore makes (counted through KILLER), a fresh such lane whose restore is killed
    once that call ran: check() (every worktree and index entry main's, the promotion's, a
    backup's or restore backup's, any of their reflogs, or a stray as written; every stray in
    place or brought back by `promote --restore` in a copy; .venv untouched); then a rerun of the
    restore exits 0 and every stray is in place as written. Before the sweep, on the clean run: the
    printed undo, `promote --restore <restore backup>`, brings the promoted lane back (its git
    status as before the restore, add_f the promotion's), and restoring again brings every stray
    back."""
    origin = target(s, SWEEP_BASE, SWEEP_PROTO, {"README": "r2\n"})
    sw = Sweep(s, origin)

    def promoted(name: str) -> Path:
        w = sw.lane(name)
        s.run([CMD, "promote", "p"], cwd=w)
        return w

    def restore(w: Path, at: int) -> int:
        sw.count.write_text("0")
        r = subprocess.run(
            [CMD, "promote", "--restore"],
            cwd=w,
            env=s.env | sw.env | {"KILL_AT": str(at)},
            capture_output=True,
            text=True,
            check=False,
        )
        assert "Traceback" not in r.stderr, r.stderr
        sw.check(w)
        return r.returncode

    w = promoted("counted")
    promoted_status = s.git(w, "status", "--porcelain")
    assert restore(w, 0) == 0
    calls = int(sw.count.read_text())
    assert all(stray_here(w, p) for p in STRAYS)
    r = s.run([CMD, "promote", "--restore", RESTORE_BACKUP_REF], cwd=w)
    assert r.out.splitlines()[-1].startswith(f"promote: restored {RESTORE_BACKUP_REF}: "), r.out
    assert s.git(w, "status", "--porcelain") == promoted_status, (
        "undo did not bring the promotion back"
    )
    assert not stray_here(w, "add_f"), "undo left the restored stray"
    s.run([CMD, "promote", "--restore"], cwd=w)
    assert all(stray_here(w, p) for p in STRAYS)
    for at in range(1, calls + 1):
        w = promoted(f"r{at}")
        assert restore(w, at) == -9, at
        assert restore(w, 0) == 0, at
        missing = [p for p in STRAYS if not stray_here(w, p)]
        assert not missing, (at, missing)


def promote_hidden_edit(s: Scratch) -> None:
    """prototyping#acceptance-promotion, an edit git is told not to see (review gh1459 at
    386c250d): per flag (--assume-unchanged, --skip-worktree), README so marked in a fresh clone
    and edited to "irreplaceable hidden edit" (git diff shows nothing); `octo-feather-lane promote
    p` SIGKILLed inside git's checkout (z.txt's smudge): README still holds the edit and the
    promote backup holds its bytes; the rerun resumes (exit 0); `promote --restore` exits 0 and
    README holds the edit again."""
    base: Files = {"README": "r\n", "a.txt": "a\n", ".gitattributes": "z.txt filter=slow\n"}
    origin = target(s, base, {"a.txt": "proto\n", "z.txt": "z\n"}, {"other": "r2\n"})
    literal = "irreplaceable hidden edit\n"
    mark, flag = s.root / "mark", s.root / "slow"
    for bit in ("--assume-unchanged", "--skip-worktree"):
        w = clone(s, origin, bit[2:])
        s.git(w, "update-index", bit, "README")
        (w / "README").write_text(literal)
        assert s.git(w, "diff", "--name-only") == "", "git sees the hidden edit"
        s.git(w, "config", "filter.slow.smudge", f"touch {mark}; [ -e {flag} ] && sleep 60; cat")
        s.git(w, "config", "filter.slow.clean", "cat")
        mark.unlink(missing_ok=True)
        flag.touch()
        p = subprocess.Popen(
            [CMD, "promote", "p"],
            cwd=w,
            env=s.env,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        until = time.monotonic() + 30
        while not mark.exists() and p.poll() is None and time.monotonic() < until:
            time.sleep(0.02)
        assert mark.exists(), f"{bit}: z.txt never smudged (promote exited {p.poll()})"
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        flag.unlink()
        assert (w / "README").read_text() == literal, bit
        held = s.git(w, "cat-file", "blob", f"{BACKUP_REF}:README")
        assert held + "\n" == literal, (bit, held)
        r = s.run([CMD, "promote", "p"], cwd=w)
        assert r.out.splitlines()[0].endswith("(resumed: a run killed partway)"), r.out
        r = s.run([CMD, "promote", "--restore"], cwd=w)
        assert r.out.splitlines()[-1].startswith(f"promote: restored {BACKUP_REF}: "), r.out
        assert (w / "README").read_text() == literal, f"{bit}: the hidden edit is lost"


# promote_stopped's target: the prototype changes a.txt and adds app/new.py, local.cfg and z.txt
# (smudged last, through the slow filter); main moves README. The lane's own local.cfg, at a
# path the prototype adds: bytes no text filter keeps and a mode no git tree holds.
STOPPED_BASE: Files = {"README": "r\n", "a.txt": "a\n", ".gitattributes": "z.txt filter=slow\n"}
STOPPED_PROTO: Files = {
    "a.txt": "proto\n",
    "app/new.py": "new\n",
    "local.cfg": "p\n",
    "z.txt": "z\n",
}
MINE = b"\x00\xffmine\r\nno final newline"
MINE_MODE = 0o600


def promote_stopped(s: Scratch) -> None:
    """prototyping#acceptance-promotion-stopped: the lane holds its own local.cfg (MINE, mode
    0600, ignored by its .git/info/exclude) at a path the prototype adds (STOPPED_PROTO).
    `octo-feather-lane promote p`, stopped partway: SIGKILLed with its git inside the worktree's
    move (z.txt's smudge), HEAD still main's tip and local.cfg already written over with the
    prototype's (every other kill point, with such files: promote_backup_sweep). Then run again:
    exit 0 `(resumed: a run killed partway)`, and the lane
    branch's one commit on origin's main, its first, holds the accepted prototype's whole
    change: its diff against main the candidate's against its first parent, to the byte (the
    candidate found by its Prototype-Candidate trailer), the files M a.txt, A app/new.py, A
    local.cfg, A z.txt; the tree clean. Then `octo-feather-lane promote --restore` exits 0 and
    local.cfg is the lane's file again: a regular file, MINE byte for byte, mode 0600."""
    origin = target(s, STOPPED_BASE, STOPPED_PROTO, {"README": "r2\n"})
    w, mark, flag = clone(s, origin, "lane"), s.root / "mark", s.root / "slow"
    main_tip = s.git(w, "rev-parse", "origin/main")
    s.git(w, "config", "filter.slow.smudge", f"touch {mark}; [ -e {flag} ] && sleep 60; cat")
    s.git(w, "config", "filter.slow.clean", "cat")
    with (w / ".git" / "info" / "exclude").open("a") as f:
        f.write("local.cfg\n")
    (w / "local.cfg").write_bytes(MINE)
    (w / "local.cfg").chmod(MINE_MODE)
    flag.touch()
    p = subprocess.Popen(
        [CMD, "promote", "p"],
        cwd=w,
        env=s.env,
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    until = time.monotonic() + 30
    while not mark.exists() and p.poll() is None and time.monotonic() < until:
        time.sleep(0.02)
    assert mark.exists(), f"z.txt never smudged (promote exited {p.poll()})"
    os.killpg(p.pid, signal.SIGKILL)
    p.wait()
    flag.unlink()
    assert s.git(w, "rev-parse", "HEAD") == main_tip, "the branch moved"
    assert (w / "local.cfg").read_bytes() == b"p\n", "not stopped inside the move"
    r = s.run([CMD, "promote", "p"], cwd=w)
    head = s.git(w, "rev-parse", "HEAD")
    assert r.out.startswith(f"promote: ok {head} Promote prototype p onto main "), r.out
    assert r.out.splitlines()[0].endswith("(resumed: a run killed partway)"), r.out
    assert s.git(w, "rev-list", "--reverse", f"{main_tip}..lane").split() == [head]
    assert s.git(w, "rev-parse", "HEAD^") == main_tip
    fmt = "--format=%H %(trailers:key=Prototype-Candidate,valueonly)"
    found = [c for c in s.git(w, "log", fmt, main_tip).splitlines() if c.endswith(" p")]
    assert len(found) == 1, found
    c = found[0].split()[0]
    whole = s.git(w, "diff", "--binary", "--full-index", f"{c}^1", c)
    assert s.git(w, "diff", "--binary", "--full-index", main_tip, head) == whole
    changed = s.git(w, "diff", "--name-status", main_tip, head).splitlines()
    assert changed == ["M\ta.txt", "A\tapp/new.py", "A\tlocal.cfg", "A\tz.txt"], changed
    assert s.git(w, "status", "--porcelain", "--untracked-files=all") == ""
    r = s.run([CMD, "promote", "--restore"], cwd=w)
    assert r.out.splitlines()[-1].startswith(f"promote: restored {BACKUP_REF}: "), r.out
    st = (w / "local.cfg").lstat()
    assert stat.S_ISREG(st.st_mode), oct(st.st_mode)
    assert stat.S_IMODE(st.st_mode) == MINE_MODE, oct(st.st_mode)
    assert (w / "local.cfg").read_bytes() == MINE


def promote_help(s: Scratch) -> None:
    """`octo-feather-lane promote --help` and `-h`, in a directory that is no git repository:
    exit 0, stderr empty, stdout promote's entry of `octo-feather-lane --help` alone, naming
    itself, the recovery contract (a rerun finishes a run killed partway) and the restore
    command; nothing read or made (the directory stays empty)."""
    d = s.root / "empty"
    d.mkdir()
    whole = s.run([CMD, "--help"], cwd=d, want=64).err
    for flag in ("--help", "-h"):
        r = s.run([CMD, "promote", flag], cwd=d)
        assert r.err == "", r.err
        assert r.out.startswith("  octo-feather-lane promote SLUG   the lane's first commit"), r.out
        assert r.out.rstrip().endswith("uncommitted\nchanges refuse as above."), r.out
        assert r.out.rstrip() in whole, "not promote's entry of octo-feather-lane --help"
        for said in (
            "\n  octo-feather-lane promote -h|--help this entry alone, nothing read or made\n",
            "prototyping #to-main-promote-recovery",
            "killed inside it, a rerun finishes it",
            "(resumed: a\nrun killed partway)",
            "promote: backup <ref>, restore: octo-feather-lane\npromote --restore`",
            "`octo-feather-lane promote --restore [REF]`, run on the lane branch, writes",
        ):
            assert said in r.out, (said, r.out)
    assert list(d.iterdir()) == [], list(d.iterdir())


if __name__ == "__main__":
    main(
        promote_realcase,
        promote_refused,
        promote_conflict,
        promote_conflict_realcase,
        promote_whole,
        promote_throwaway,
        promote_killed_checkout,
        promote_killed_transitions,
        promote_backup_sweep,
        promote_backup_raw,
        promote_restore_refused,
        promote_restore_sweep,
        promote_hidden_edit,
        promote_stopped,
        promote_help,
    )
