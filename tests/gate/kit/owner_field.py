"""scripts/check-owner-field on a scratch lane, as scenarios (testkit.main).

The lane's history: an old writer commit made before the check existed, then a main merge that
brings in the commit adding the check, then a writer commit with the message of real commit
6391de1b (lane gh906, #977), whose writer carried no Owner field. The check passes the old commit
with its notice line, refuses the new one naming the fix, and passes once the fix its refusal names
is done: `git commit --amend` on the last commit, `git rebase -i --rebase-merges <sha>^` with
`reword` on an older one. What the field is: .agents/skills/code-review/SKILL.md, Verdict step.

A spec branch shaped like PR #1405 (shaper commits without the field, main merges, a status
commit moving accepted_commit) passes its accepted history with a notice per commit, while a
writer commit without the field is still refused (scripts/check-owner-field --help, Who owes it).

A spec branch accepted at a prototype candidate after a second freeze (lane 1's layout,
testkit/prototype.py) passes the prototyper's commits and the withdrawing commit without the field,
each with its notice line, and still refuses a writer's (#1461).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, kit, main
from testkit.prototype import freeze

if TYPE_CHECKING:
    from pathlib import Path

REAL = """docs(evidence): run-slots pass-over and manual-move smoke, demo and owed eval (#977)

Summary:
- evidence/2026-11-18-run-slots-pass-over.md: drive record 20261118T044043Z-da119200 (22
  cases), tests, the revoke demo transcript (scratch state).
- docs/owed-evals/977.md: the director's revoke-then-grant and revoke-to-dequeue.

Rationale:
- a changed verify map needs a Smoke: line and an owed eval in the same diff (docs/adr/0008).

Validation:
- just check-behavior-smoke, check-dashes.
"""


def _commit(s: Scratch, repo: Path, name: str, msg: str) -> str:
    (repo / name).write_text(name + "\n")
    s.git(repo, "add", "-A")
    s.git(repo, "commit", "-q", "-m", msg)
    return s.git(repo, "rev-parse", "HEAD")


def _lane(s: Scratch) -> Path:
    """A repo whose lane branch gh7 holds an old commit, main's check merged in, then REAL."""
    repo = s.root / "repo"
    s.git(s.root, "init", "-q", "-b", "main", str(repo))
    _commit(s, repo, "base", "base")
    s.git(repo, "checkout", "-q", "-b", "gh7")
    _commit(s, repo, "old", "feat: an old writer commit, before the check")
    s.git(repo, "checkout", "-q", "main")
    (repo / "scripts").mkdir()
    src = ROOT / "scripts" / "check-owner-field"
    (repo / "scripts" / "check-owner-field").write_text(src.read_text())
    s.git(repo, "add", "-A")
    s.git(repo, "commit", "-q", "-m", "feat: check-owner-field\n\nOwners: none")
    s.git(repo, "checkout", "-q", "gh7")
    s.git(repo, "merge", "-q", "--no-edit", "main")
    _commit(s, repo, "new", REAL)
    return repo


def check(s: Scratch, repo: Path, want: int) -> tuple[str, str]:
    ran = s.run([kit("check-owner-field"), "--repo", str(repo), "--base", "main"], want=want)
    return ran.out, ran.err


def refuse_then_amend(s: Scratch) -> None:
    """The real commit without the field is refused naming it and the fix; the old one passes
    with a notice; `git commit --amend` adding `Owners: none` makes the check pass."""
    repo = _lane(s)
    out, err = check(s, repo, 1)
    assert "1 commit(s) older than the check" in out, out
    for said in (
        "run-slots pass-over",
        "report names no owned rule",
        "`Owners: none` when there is none",
    ):
        assert said in err, err
    for fix in ("git commit --amend", "--rebase-merges <sha>^"):
        assert fix in err, err
    s.git(repo, "commit", "-q", "--amend", "-m", REAL + "\nOwners: none\n")
    out, _ = check(s, repo, 0)
    assert "ok (1 commit(s)" in out, out  # the amended one; the old one only noticed


def reword_older(s: Scratch) -> None:
    """A commit without the field under a later one is fixed by the rebase its refusal names,
    `reword` on it; the lane's main merge and the old commit stay as they were."""
    repo = _lane(s)
    _commit(s, repo, "later", "feat: a later commit\n\nOwners: none")
    old = s.git(repo, "log", "-1", "--format=%H", "--grep", "an old writer commit")
    _, err = check(s, repo, 1)
    bad = next(w for w in err.split() if len(w) == 12 and all(c in "0123456789abcdef" for c in w))
    editor = s.root / "add-owners"
    editor.write_text('#!/bin/sh\nprintf "\\nOwners: none\\n" >> "$1"\n')
    editor.chmod(0o755)
    seq = "sed -i '0,/^pick/s/^pick/reword/'"
    ident = ["-c", "user.email=t@example.com", "-c", "user.name=t"]
    rebase = ["rebase", "-q", "-i", "--rebase-merges", f"{bad}^"]
    s.run(
        ["git", "-C", str(repo), *ident, *rebase],
        env={"GIT_SEQUENCE_EDITOR": seq, "GIT_EDITOR": str(editor)},
    )
    check(s, repo, 0)
    assert s.git(repo, "log", "-1", "--format=%H", "--grep", "an old writer commit") == old
    assert (repo / "later").exists()


def qc_status_commit(s: Scratch) -> None:
    """The qc status-only commit rule (scripts/check-owner-field --help, Who owes it) on the
    message and file of real commit db00d5a8 (lane gh1076), then the same message with another
    file, then a writer commit with no field."""
    repo = _lane(s)
    s.git(repo, "commit", "-q", "--amend", "-m", REAL + "\nOwners: none\n")
    (repo / "docs" / "specs").mkdir(parents=True)
    qc = (
        "qc: built acceptance-checkout-follows-main acceptance-checkout-kept "
        "acceptance-stale-agents (judged 5b87ad5f1419)"
    )
    _commit(s, repo, "docs/specs/issue-lifecycle.status.json", qc)
    out, _ = check(s, repo, 0)
    notice = [ln for ln in out.splitlines() if "qc status commit(s)" in ln]
    assert len(notice) == 1, out
    assert "1 qc status commit(s) without it passed" in notice[0], out
    assert "ok (1 commit(s)" in out, out
    (repo / "docs" / "specs" / "issue-lifecycle.status.json").write_text("{}\n")
    _commit(s, repo, "other", qc)
    _, err = check(s, repo, 1)
    assert "qc: built" in err, err
    assert "report names no owned rule" in err, err
    s.git(repo, "reset", "-q", "--hard", "HEAD^")
    _commit(s, repo, "writer", "feat: a writer commit with no field")
    _, err = check(s, repo, 1)
    assert "a writer commit with no field" in err, err


# Real commit a5ff2cbf (lane gh1758, PR #1781, #1809): the wind-down commit, empty, no field.
WIND_DOWN = (
    "WIP(gh1758): wind down for usage throttle; 64646f93 (#1767 round 2) merged but its "
    "integrate gate was stopped, unproven"
)


def empty_commit_passes(s: Scratch) -> None:
    """#1809 replayed: a lane whose only unchecked commit is the wind-down commit a5ff2cbf, empty
    and with no Owner field, passes with one notice line naming it (scripts/check-owner-field
    --help, Who owes it: a commit that changes no file)."""
    repo = _lane(s)
    s.git(repo, "commit", "-q", "--amend", "-m", REAL + "\nOwners: none\n")
    s.git(repo, "commit", "-q", "--allow-empty", "-m", WIND_DOWN)
    sha = s.git(repo, "rev-parse", "HEAD")
    out, _ = check(s, repo, 0)
    assert any(
        ln.startswith(f"owner field: {sha[:12]} WIP(gh1758)") and "changes no file" in ln
        for ln in out.splitlines()
    ), out
    assert "ok (1 commit(s)" in out, out


def changed_commit_refused(s: Scratch) -> None:
    """The same wind-down message on a commit that changes a file still owes the field: refused,
    named with the fix."""
    repo = _lane(s)
    s.git(repo, "commit", "-q", "--amend", "-m", REAL + "\nOwners: none\n")
    sha = _commit(s, repo, "wip", WIND_DOWN)
    _, err = check(s, repo, 1)
    assert f"{sha[:12]} WIP(gh1758)" in err, err
    assert "`Owners: none` when there is none" in err, err


def _write(s: Scratch, repo: Path, files: dict[str, str], msg: str) -> str:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    s.git(repo, "add", "-A")
    s.git(repo, "commit", "-q", "-m", msg)
    return s.git(repo, "rev-parse", "HEAD")


def _status(accepted: str, criteria: dict[str, object] | None = None) -> str:
    return json.dumps(
        {"spec": "a.spec.html", "accepted_commit": accepted, "criteria": criteria or {}}
    )


def _spec(s: Scratch) -> tuple[Path, str]:
    """A repo whose main holds an accepted spec a (its status file naming the base commit) and
    the check, and a branch spec/x cut from it; the base sha."""
    repo = s.root / "repo"
    s.git(s.root, "init", "-q", "-b", "main", str(repo))
    base = _write(s, repo, {"docs/specs/a.spec.html": "a\n"}, "base")
    src = (ROOT / "scripts" / "check-owner-field").read_text()
    files = {"docs/specs/a.status.json": _status(base), "scripts/check-owner-field": src}
    _write(s, repo, files, "feat: check-owner-field\n\nOwners: none")
    s.git(repo, "checkout", "-q", "-b", "spec/x")
    return repo, base


def _main_merge(s: Scratch, repo: Path, name: str) -> None:
    s.git(repo, "checkout", "-q", "main")
    _write(s, repo, {name: name + "\n"}, f"feat: {name} on main\n\nOwners: none")
    s.git(repo, "checkout", "-q", "spec/x")
    s.git(repo, "merge", "-q", "--no-edit", "main")


def accepted_history(s: Scratch) -> None:
    """PR #1405's shape: shaper commits without the field (spec html, an ADR, GLOSSARY.md) around
    main merges, then a status commit with `Owners: none` moving a's accepted_commit and adding
    b's: exit 0, one notice line per passed commit naming its accepted_commit (an accepted commit
    its own, one under it the one it sits under)."""
    repo, _ = _spec(s)
    first = _write(
        s,
        repo,
        {"docs/specs/b.spec.html": "b\n", "docs/adr/0001-b.md": "b\n", "GLOSSARY.md": "b\n"},
        "spec(b): seed",
    )
    _main_merge(s, repo, "one")
    mid = _write(s, repo, {"docs/specs/a.spec.html": "a2\n"}, "spec(a): review batch 1")
    second = _write(s, repo, {"docs/specs/a.spec.html": "a3\n"}, "spec(a): review batch 2")
    _main_merge(s, repo, "two")
    status = {
        "docs/specs/a.status.json": _status(second),
        "docs/specs/b.status.json": _status(first),
    }
    _write(s, repo, status, "spec status: a and b accepted\n\nOwners: none")
    out, _ = check(s, repo, 0)
    notices = [ln for ln in out.splitlines() if "accepted_commit" in ln]
    assert len(notices) == 3, out
    for sha, acc in ((first, first), (mid, second), (second, second)):
        assert any(
            f"{sha[:12]} " in ln and f"accepted_commit {acc[:12]}" in ln for ln in notices
        ), out
    assert "ok (1 commit(s)" in out, out


def writer_refused(s: Scratch) -> None:
    """A commit without the field is still refused when it touches a file outside the shaper set
    under a moved accepted_commit, when it is doc-only and no accepted_commit moved, and when it
    is doc-only but no ancestor of the moved accepted_commit."""
    repo, base = _spec(s)
    outside = _write(
        s, repo, {"docs/specs/a.spec.html": "a2\n", "scripts/x": "x\n"}, "feat: spec and a script"
    )
    later = _write(s, repo, {"docs/adr/0002-c.md": "c\n"}, "docs: an ADR after the acceptance")
    _write(s, repo, {"docs/specs/a.status.json": _status(outside)}, "status\n\nOwners: none")
    _, err = check(s, repo, 1)
    assert "spec and a script" in err, err
    assert "an ADR after the acceptance" in err, err
    assert later[:12] in err, err
    s.git(repo, "reset", "-q", "--hard", "main")
    _write(s, repo, {"docs/specs/a.spec.html": "a3\n"}, "spec(a): doc-only, nothing accepted")
    planned = _status(base, {"c": {"status": "planned"}})
    _write(s, repo, {"docs/specs/a.status.json": planned}, "spec status: c planned\n\nOwners: none")
    _, err = check(s, repo, 1)
    assert "doc-only, nothing accepted" in err, err


def prototype_history(s: Scratch) -> None:
    """prototyping#acceptance-spec-pr-artifacts, the owner field's side (scripts/check-owner-field
    --help, Who owes it, the prototype rule): spec/x seeds b.spec.html (a shaper's, no field); the
    prototyper's commits (no field, app.py and lib.py outside docs/) frozen twice into candidates
    C1 and C2, W withdrawing C1 between them; the spec PR's removing commit (`Owners: none`, as
    octo-feather-spec-pr writes it) and a status commit moving a's accepted_commit to C2. Exit 0:
    one notice per prototype commit naming its candidate and C2, one naming W as the withdrawal of
    C1. Then a writer's commit without the field on top: exit 1, only it named. Then the same
    prototype history with no accepted_commit moved: the prototype commits are refused."""
    repo, _ = _spec(s)
    seed = _write(s, repo, {"docs/specs/b.spec.html": "b\n"}, "spec(b): seed")
    s.git(repo, "branch", "prototype/x", seed)

    def proto(name: str, text: str) -> str:
        s.git(repo, "checkout", "-q", "prototype/x")
        tip = _write(s, repo, {name: text}, f"prototype: {name}")
        s.git(repo, "checkout", "-q", "spec/x")
        return tip

    def git(*args: str) -> str:
        return s.git(repo, *args)

    p1 = proto("app.py", "v1\n")
    c1 = freeze(git, "x", seed, p1)
    p2 = proto("lib.py", "l\n")
    c2 = freeze(git, "x", seed, p2)
    w = s.git(repo, "rev-parse", f"{c2}^1")
    removing = f"Remove prototype x from the spec PR\n\nOwners: none\nPrototype-Removed: {c2}"
    r = s.git(repo, "commit-tree", f"{c2}^1^{{tree}}", "-p", c2, "-m", removing)
    s.git(repo, "reset", "-q", "--hard", r)
    _write(s, repo, {"docs/specs/a.status.json": _status(c2)}, "spec status\n\nOwners: none")
    out, _ = check(s, repo, 0)
    for sha, what in (
        (p1, f"prototype commit of candidate {c1[:12]}"),
        (p2, f"prototype commit of candidate {c2[:12]}"),
        (w, f"withdrawal of candidate {c1[:12]}"),
    ):
        want = f"passed without it, {what} under accepted_commit {c2[:12]}"
        assert any(
            ln.startswith(f"owner field: {sha[:12]} ") and want in ln for ln in out.splitlines()
        ), out
    writer = _write(s, repo, {"app.py": "writer\n"}, "feat: a writer edits app.py")
    _, err = check(s, repo, 1)
    named = [
        ln for ln in err.splitlines() if ln.startswith("check-owner-field: ") and " fix: " not in ln
    ]
    assert named, err
    assert all(writer[:12] in ln for ln in named), err
    s.git(repo, "reset", "-q", "--hard", c2)
    _, err = check(s, repo, 1)
    assert p1[:12] in err, err
    assert p2[:12] in err, err


if __name__ == "__main__":
    main(
        refuse_then_amend,
        reword_older,
        qc_status_commit,
        empty_commit_passes,
        changed_commit_refused,
        accepted_history,
        writer_refused,
        prototype_history,
    )
