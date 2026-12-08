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
    """prototyping#acceptance-promotion, renames, deletion and dependencies: the prototype renames
    app/old.py to app/new.py (edited), deletes app/gone.py, adds idna to pyproject.toml and
    uv.lock; main, since the spec PR merged, edited app/old.py, bumped its version in both and
    pinned requires-python in uv.lock. In a fresh clone on lane branch `lane`,
    `octo-feather-lane promote p` exits 0: one commit on main, the rename with both edits in
    app/new.py, app/gone.py gone, pyproject.toml and uv.lock holding main's change and the
    prototype's (WHOLE_PROMOTED, written by hand), the tree clean. (Stopped partway, then rerun:
    promote_killed.)"""
    origin = target(s, WHOLE_BASE, WHOLE_PROTO, WHOLE_MOVED)
    w = clone(s, origin, "lane")
    main_tip = s.git(w, "rev-parse", "origin/main")
    r = s.run([CMD, "promote", "p"], cwd=w)
    head = promoted_whole(s, w, main_tip)
    assert r.out.startswith(f"promote: ok {head} Promote prototype p onto main "), r.out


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


# The ignored .venv the lane holds outside every path a promotion touches: promote and its rerun
# leave it byte for byte and mode for mode (prototyping #to-main-promote-recovery).
def venv(w: Path) -> dict[str, tuple[str, int, bytes]]:
    """W's ignored .venv written (files, an executable, a symlink; ignored by .git/info/exclude),
    and returned as untouched() reads it."""
    with (w / ".git" / "info" / "exclude").open("a") as f:
        f.write(".venv/\n")
    (w / ".venv" / "bin").mkdir(parents=True)
    (w / ".venv" / "lib.py").write_text("site\n")
    (w / ".venv" / "bin" / "python").write_text("#!/bin/sh\n")
    (w / ".venv" / "bin" / "python").chmod(0o755)
    (w / ".venv" / "bin" / "python3").symlink_to("python")
    return untouched(w / ".venv")


def untouched(d: Path) -> dict[str, tuple[str, int, bytes]]:
    """Every entry below D by kind, mode and bytes (a symlink's target)."""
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


# A git first on PATH that runs the real one (REAL_GIT; git's own nested calls pass through) and,
# once a call whose arguments start with KILL_AFTER has run while SLOW exists, touches HIT and
# sleeps: promote held between two of its steps, for the test to kill.
KILLER = """#!/bin/sh
[ -n "$KILLER_INNER" ] && exec "$REAL_GIT" "$@"
KILLER_INNER=1 "$REAL_GIT" "$@"; rc=$?
if [ -n "$KILL_AFTER" ] && [ -e "$SLOW" ]; then
  case "$*" in "$KILL_AFTER"*) touch "$HIT"; sleep 60;; esac
fi
exit "$rc"
"""
# The smudge filter every file goes through: on path KILL_ON, while SLOW exists, touches HIT and
# sleeps (git's checkout held with the index still the tip's).
SMUDGE = """#!/bin/sh
[ "$1" = "$KILL_ON" ] && [ -e "$SLOW" ] && { touch "$HIT"; sleep 60; }
exec cat
"""
# The lane's reference-transaction hook: preparing an update of KILL_REF while SLOW exists, touches
# HIT and sleeps (git's move held after the index and worktree are written, before the branch).
HOOK = """#!/bin/sh
[ "$1" = prepared ] && [ -n "$KILL_REF" ] && [ -e "$SLOW" ] && grep -q "$KILL_REF" && {
  touch "$HIT"; sleep 60; }
exit 0
"""


class Stops:
    """Lanes of ORIGIN whose promote can be held at a chosen point (KILLER, SMUDGE, HOOK) and
    SIGKILLed there with every git it runs."""

    def __init__(self, s: Scratch, origin: Path) -> None:
        self.s, self.origin = s, origin
        bin_ = s.root / "stops"
        bin_.mkdir()
        for name, text in (("git", KILLER), ("smudge", SMUDGE), ("hook", HOOK)):
            (bin_ / name).write_text(text)
            (bin_ / name).chmod(0o755)
        self.bin, self.hit, self.slow = bin_, s.root / "hit", s.root / "slow"
        real = shutil.which("git", path=s.env["PATH"])
        assert real, "no git"
        self.env = {"PATH": f"{bin_}:{s.env['PATH']}", "REAL_GIT": real}
        self.env |= {"HIT": str(self.hit), "SLOW": str(self.slow)}

    def lane(self, name: str) -> Path:
        """A fresh clone on lane branch `lane`, every file smudged through SMUDGE, HOOK its
        reference-transaction hook."""
        w = clone(self.s, self.origin, name)
        self.s.git(w, "config", "filter.slow.smudge", f"{self.bin / 'smudge'} %f")
        self.s.git(w, "config", "filter.slow.clean", "cat")
        shutil.copy(self.bin / "hook", w / ".git" / "hooks" / "reference-transaction")
        return w

    def killed(self, w: Path, at: dict[str, str]) -> None:
        """`octo-feather-lane promote p` in W, started in its own process group, held where AT
        says (KILL_AFTER, KILL_ON or KILL_REF) and SIGKILLed there."""
        self.hit.unlink(missing_ok=True)
        self.slow.touch()
        p = subprocess.Popen(
            [CMD, "promote", "p"],
            cwd=w,
            env=self.s.env | self.env | at,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        until = time.monotonic() + 30
        while not self.hit.exists() and p.poll() is None and time.monotonic() < until:
            time.sleep(0.02)
        assert self.hit.exists(), f"{at}: never held (promote exited {p.poll()})"
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        self.slow.unlink()

    def rerun(self, w: Path, want: int = 0) -> str:
        """The same command again in W, nothing held; its stdout, or its stderr when refused."""
        r = self.s.run([CMD, "promote", "p"], cwd=w, env=self.env, want=want)
        return r.out if want == 0 else r.err


# promote_killed's target: every kind of change git's move from main's tree to the promotion's
# makes: modify m.txt, add add.txt, delete del.txt, rename old/r.py to new/r.py (a directory gone,
# one made), file f2d to directory f2d/child, directory d2f/x to file d2f, file tolink to a symlink
# and a new symlink lnk, mode of exe.sh 0644 to 0755. Every file goes through the smudge filter.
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
# The kill points that differ in what the rerun sees (each a fresh lane): the git call promote's
# step ends with, the file whose smudge it is held in, or the ref git's move is preparing.
STOPS: dict[str, dict[str, str]] = {
    # the pending ref recorded, nothing moved: HEAD, index and worktree the tip's
    "before the move": {"KILL_AFTER": "update-ref refs/octo-feather/promote/"},
    # inside git's checkout: part of the worktree written, the index the tip's, its lock left
    "mid-checkout": {"KILL_ON": "f2d/child"},
    # index and worktree the promotion's, HEAD the tip, the locks of HEAD and the branch left
    "before the ref": {"KILL_REF": "refs/heads/lane"},
    # the move done, HEAD the promotion, its pending ref and pid file left
    "after the move": {"KILL_AFTER": "merge -q --ff-only"},
}


LANE_LOCK = "refs/heads/lane.lock"
# The promotion of TRANSITIONS_PROTO on main (README moved to r2), written out by hand: each
# worktree entry outside .git and .venv as (kind, exec bit, bytes or link target), and HEAD's tree
# as git modes. del.txt, old/r.py, d2f/x and the file f2d are gone.
PROMOTED_TRANSITIONS: dict[str, tuple[str, bool, bytes]] = {
    ".gitattributes": ("file", False, b"* filter=slow\n"),
    "README": ("file", False, b"r2\n"),
    "docs/specs/p.spec.html": ("file", False, b"<p>p</p>\n"),  # the spec PR's, target()'s seed
    "m.txt": ("file", False, b"m2\n"),
    "add.txt": ("file", False, b"add\n"),
    "new/r.py": ("file", False, b"r\n"),
    "f2d/child": ("file", False, b"child\n"),
    "d2f": ("file", False, b"file\n"),
    "exe.sh": ("file", True, b"echo\n"),
    "tolink": ("link", False, b"m.txt"),
    "lnk": ("link", False, b"new/r.py"),
}
PROMOTED_MODES = {
    x: "120000" if k == "link" else "100755" if ex else "100644"
    for x, (k, ex, _) in PROMOTED_TRANSITIONS.items()
}


def promoted_transitions(s: Scratch, w: Path, at: str) -> None:
    """W's HEAD tree and worktree the hand-written PROMOTED_TRANSITIONS: every path and git mode
    of HEAD's tree, and every worktree entry outside .git and .venv by kind, bytes or link target
    and permission bits (0777 or 0666 less the umask, as git writes an executable or plain file);
    no other entry, no leftover directory (old/)."""
    tree = s.git(w, "ls-tree", "-r", "--full-tree", "HEAD").splitlines()
    modes = {x.split("\t", 1)[1]: x.split()[0] for x in tree}
    assert modes == PROMOTED_MODES, (at, modes)
    mask = os.umask(0)
    os.umask(mask)
    seen: dict[str, tuple[str, bool, bytes]] = {}
    for root, subdirs, names in os.walk(w, followlinks=False):
        here = Path(root)
        subdirs[:] = [d for d in subdirs if not (here == w and d in (".git", ".venv"))]
        assert names or subdirs or here == w, (at, f"empty directory {here.relative_to(w)}")
        for x in names + [d for d in subdirs if (here / d).is_symlink()]:
            f = here / x
            rel = f.relative_to(w).as_posix()
            if f.is_symlink():
                seen[rel] = ("link", False, os.fsencode(f.readlink()))
                continue
            bits = stat.S_IMODE(f.lstat().st_mode)
            ex = bits == 0o777 & ~mask
            assert ex or bits == 0o666 & ~mask, (at, rel, oct(bits))
            seen[rel] = ("file", ex, f.read_bytes())
    assert seen == PROMOTED_TRANSITIONS, (at, seen)


def transitions_shape(w: Path) -> None:
    (w / "tolink").unlink()
    (w / "tolink").symlink_to("m.txt")
    (w / "lnk").symlink_to("new/r.py")
    (w / "exe.sh").chmod(0o755)


def promote_killed(s: Scratch) -> None:
    """prototyping#acceptance-promotion-stopped, a promotion stopped partway finished by its rerun
    (prototyping #to-main-promote-recovery), every kind of change (TRANSITIONS_PROTO,
    transitions_shape) and an ignored .venv outside the promotion's paths. A clean run promotes
    it to the hand-written PROMOTED_TRANSITIONS (promoted_transitions()). Then per kill point
    (STOPS), in a fresh lane: `octo-feather-lane promote p` SIGKILLed with its git there, the state
    the kill point names asserted (HEAD, the pending ref, the locks); the rerun exits 0 `(resumed:
    a run killed partway)`, HEAD and the worktree PROMOTED_TRANSITIONS on main's tip, the checkout
    clean, no pending ref, the .venv byte for byte as written. Mid-checkout and before the ref,
    first: unchanged_refusals()."""
    origin = target(s, TRANSITIONS_BASE, TRANSITIONS_PROTO, {"README": "r2\n"}, transitions_shape)
    st = Stops(s, origin)
    w = st.lane("clean")
    main_tip = s.git(w, "rev-parse", "HEAD")
    st.rerun(w)
    promoted_transitions(s, w, "clean")
    pending = "refs/octo-feather/promote/lane"
    for name, at in STOPS.items():
        w = st.lane(name.replace(" ", "-"))
        kept = venv(w)
        st.killed(w, at)
        locks = sorted(str(x.relative_to(w / ".git")) for x in (w / ".git").rglob("*.lock"))
        p = s.git(w, "rev-parse", "--verify", pending)
        head = s.git(w, "rev-parse", "HEAD")
        assert head == (p if name == "after the move" else main_tip), (name, head)
        staged = s.git(w, "--no-optional-locks", "diff", "--cached", "--name-only", p)
        assert (staged == "") == (name in ("before the ref", "after the move")), (name, staged)
        want = {"mid-checkout": ["index.lock"], "before the ref": ["HEAD.lock", LANE_LOCK]}
        assert locks == want.get(name, []), (name, locks)
        if name in ("mid-checkout", "before the ref"):
            unchanged_refusals(s, st, w, name)
        out = st.rerun(w)
        assert out.splitlines()[0].endswith("(resumed: a run killed partway)"), (name, out)
        promoted_transitions(s, w, name)
        assert s.git(w, "rev-parse", "HEAD^") == main_tip, name
        assert s.git(w, "status", "--porcelain", "--untracked-files=all") == "", name
        assert s.git(w, "for-each-ref", "refs/octo-feather/promote/") == "", name
        assert untouched(w / ".venv") == kept, f"{name}: the .venv changed"


def unchanged_refusals(s: Scratch, st: Stops, w: Path, name: str) -> None:
    """promote_killed's refused reruns: README, a path the promotion does not touch, edited
    (mid-checkout, git's index lock left) or staged with its worktree put back (before the ref,
    the index free): the rerun exits 1 naming it, the lane byte-for-byte unchanged, the staged
    text kept; undone. Mid-checkout, m.txt, a path it touches, is then edited: the rerun takes
    it."""
    refused = "would overwrite changes at paths it does not touch: README; nothing written"
    (w / "README").write_text("my work\n")
    if name == "before the ref":
        s.git(w, "add", "README")
        (w / "README").write_text("r2\n")
    before = snapshot(s, w)
    assert refused in st.rerun(w, want=1), name
    assert snapshot(s, w) == before, f"a refused rerun changed the lane: {name}"
    if name == "before the ref":
        assert s.git(w, "show", ":README") == "my work", "the staged text lost"
        s.git(w, "reset", "-q", "--", "README")
    (w / "README").write_text("r2\n")
    if name == "mid-checkout":
        (w / "m.txt").write_text("mine\n")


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
    0600, untracked) at a path the prototype adds (STOPPED_PROTO), and an ignored .venv elsewhere.
    `octo-feather-lane promote p` exits 1 naming local.cfg (`untracked or ignored at a path the
    promotion touches: local.cfg; nothing written`): HEAD, the branch, the index and every
    worktree file byte-for-byte as they were. local.cfg moved out of the checkout (still MINE,
    0600), promote is SIGKILLed with its git inside the worktree's move (z.txt's smudge), HEAD
    still main's tip, then run again: exit 0 `(resumed: a run killed partway)`, and the lane
    branch's one commit on origin's main, its first, holds the accepted prototype's whole change:
    its diff against main the candidate's against its first parent, to the byte (the candidate
    found by its Prototype-Candidate trailer), the files M a.txt, A app/new.py, A local.cfg, A
    z.txt; the tree clean; the .venv byte for byte as written."""
    origin = target(s, STOPPED_BASE, STOPPED_PROTO, {"README": "r2\n"})
    st = Stops(s, origin)
    w = st.lane("lane")
    main_tip = s.git(w, "rev-parse", "origin/main")
    kept = venv(w)
    (w / "local.cfg").write_bytes(MINE)
    (w / "local.cfg").chmod(MINE_MODE)
    before = snapshot(s, w)
    r = s.run([CMD, "promote", "p"], cwd=w, want=1)
    named = "untracked or ignored at a path the promotion touches: local.cfg; nothing written"
    assert named in r.err, r.err
    assert snapshot(s, w) == before, "a refused promotion changed the lane"
    aside = s.root / "local.cfg"
    (w / "local.cfg").rename(aside)
    st.killed(w, {"KILL_ON": "z.txt"})
    assert s.git(w, "rev-parse", "HEAD") == main_tip, "the branch moved"
    assert (w / "local.cfg").read_bytes() == b"p\n", "not stopped inside the move"
    out = st.rerun(w)
    head = s.git(w, "rev-parse", "HEAD")
    assert out.startswith(f"promote: ok {head} Promote prototype p onto main "), out
    assert out.splitlines()[0].endswith("(resumed: a run killed partway)"), out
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
    assert untouched(w / ".venv") == kept, "the .venv changed"
    assert aside.read_bytes() == MINE
    assert stat.S_IMODE(aside.lstat().st_mode) == MINE_MODE


def promote_unclean(s: Scratch) -> None:
    """prototyping#acceptance-promotion-stopped, the clean-checkout precondition (prototyping
    #to-main-promote-recovery) on promote_stopped's target, its lane holding an ignored .venv
    throughout: each of these makes `octo-feather-lane promote p` exit 1 naming the path under its
    kind, nothing written (HEAD, the branch, the index and every worktree file byte-for-byte as
    they were), and is undone: README staged (`staged or unmerged: README`); README given an
    unmerged entry (the same); README edited, a path the promotion does not touch (`changed:
    README`); at the paths it touches an ignored z.txt, an untracked file app where it adds
    app/new.py, and an untracked file inside a directory local.cfg where it adds that file
    (`untracked or ignored at a path the promotion touches: app, local.cfg/inner, z.txt`). Then
    it promotes: exit 0, the .venv never named and byte for byte as written."""
    origin = target(s, STOPPED_BASE, STOPPED_PROTO, {"README": "r2\n"})
    w = clone(s, origin, "lane")
    kept = venv(w)

    def refused(what: str) -> None:
        before = snapshot(s, w)
        r = s.run([CMD, "promote", "p"], cwd=w, want=1)
        assert f"the lane checkout is not clean, {what}; nothing written" in r.err, r.err
        assert ".venv" not in r.err, r.err
        assert snapshot(s, w) == before, f"a refused promotion changed the lane: {what}"

    (w / "README").write_text("staged\n")
    s.git(w, "add", "README")
    (w / "README").write_text("r2\n")
    refused("staged or unmerged: README")
    s.git(w, "reset", "-q", "--", "README")
    oid = s.run(["git", "hash-object", "-w", "--stdin"], cwd=w, stdin="theirs\n").out
    entry = f"0 {'0' * 40}\tREADME\n100644 {oid} 2\tREADME\n"
    s.run(["git", "update-index", "--index-info"], cwd=w, stdin=entry)
    refused("staged or unmerged: README")
    s.git(w, "reset", "-q", "--", "README")
    (w / "README").write_text("mine\n")
    refused("changed: README")
    s.git(w, "checkout", "--", "README")
    with (w / ".git" / "info" / "exclude").open("a") as f:
        f.write("z.txt\n")
    (w / "z.txt").write_text("ignored\n")
    (w / "app").write_text("untracked\n")
    (w / "local.cfg").mkdir()
    (w / "local.cfg" / "inner").write_text("below\n")
    refused("untracked or ignored at a path the promotion touches: app, local.cfg/inner, z.txt")
    for f in ("z.txt", "app", "local.cfg/inner"):
        (w / f).unlink()
    (w / "local.cfg").rmdir()
    r = s.run([CMD, "promote", "p"], cwd=w)
    assert r.out.startswith("promote: ok "), r.out
    assert untouched(w / ".venv") == kept, "the .venv changed"


def promote_help(s: Scratch) -> None:
    """`octo-feather-lane promote --help` and `-h`, in a directory that is no git repository:
    exit 0, stderr empty, stdout promote's entry of `octo-feather-lane --help` alone, naming
    itself and the recovery contract (a clean checkout, a rerun finishes a run stopped partway, no
    restore); no `--restore`; nothing read or made (the directory stays empty)."""
    d = s.root / "empty"
    d.mkdir()
    whole = s.run([CMD, "--help"], cwd=d, want=64).err
    for flag in ("--help", "-h"):
        r = s.run([CMD, "promote", flag], cwd=d)
        assert r.err == "", r.err
        assert r.out.startswith("  octo-feather-lane promote SLUG   the lane's first commit"), r.out
        assert r.out.rstrip().endswith("overwritten by\nthe rerun."), r.out
        assert r.out.rstrip() in whole, "not promote's entry of octo-feather-lane --help"
        for said in (
            "\n  octo-feather-lane promote -h|--help this entry alone, nothing read or made\n",
            "prototyping #to-main-promote-recovery",
            "It runs only in a clean lane checkout",
            "a rerun of the same command\nfinishes it",
            "(resumed: a run killed partway)",
            "No copy is kept and there is no restore",
        ):
            assert said in r.out, (said, r.out)
        assert "--restore" not in r.out, r.out
    assert list(d.iterdir()) == [], list(d.iterdir())


if __name__ == "__main__":
    main(
        promote_realcase,
        promote_refused,
        promote_conflict,
        promote_conflict_realcase,
        promote_whole,
        promote_throwaway,
        promote_killed,
        promote_unclean,
        promote_stopped,
        promote_help,
    )
