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

import json
from typing import TYPE_CHECKING, cast

from testkit import HERE, kit, main
from testkit.prototype import freeze

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Scratch

CMD = kit("octo-feather-lane")
RECORDINGS = HERE / "recordings"
BUNDLE = RECORDINGS / "prototype-realcase.bundle"
DRAFT = RECORDINGS / "lane-promote-realcase.json"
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


if __name__ == "__main__":
    main(promote_realcase, promote_refused, promote_throwaway)
