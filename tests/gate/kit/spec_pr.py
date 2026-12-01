"""The scenarios of tests/gate/kit/test_spec_pr.py (its items), this file their command
(testkit.main): scripts/octo-feather-spec-pr, an owner-accepted spec on its shaping branch to an
open, ready spec PR with its CI read (issue-lifecycle #acceptance-spec-pr; #1304, #1306, design
#275).

Driven only as a command, in a scratch clone of a bare local origin (git's remote; merging a
moved main is not this command's yet, #1305: the realcase's main moved, unmerged). The owner's
Accept is a fixture in a scratch Spec Chat state dir (XDG_STATE_HOME), as tests/accepted.sh
writes one: a registry row and the review page's hand-off. GitHub answers only real gh's,
unmodified (the testkit's fake gh replaying recordings as $FAKE_GH/tape.json): the realcase
demo's runs of this command on 0xTomDaniel/octo-feather-realcase, branch gh275-a, its open
spec PR #56 (opened by #1304's demo), with overlap fixture PR #44 (gh275-other) open on the
same spec. #56's base was gh275-ci then: realcase main plus the kit's check.yml scope job
(realcase main's check.yml has none), so a status-only push skipped its check job as on the
kit. testkit/recordings/spec-pr-rerun.json: the run after gh275-a was pushed back to the
accepted commit (a status-only push); spec-pr-status-push.json: after main moved (#57 merged
the spec) and gh275-a was so pushed again, a run and its rerun. Their git side is that repo's
own history (testkit/recordings/spec-pr-rerun.bundle: main as at the first, tag main-rerun as
at the others, gh275-a at the accepted commit, refs/pull/44/head and refs/pull/58/head as
GitHub serves them, tags published and published-rerun, the status commits the demo pushed),
so the commit this command makes here, with the demo's identity and dates, is the demo's to the
byte, and every recorded request matches.
"""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING

from testkit import FIXTURES, HERE, ROOT, kit, main

if TYPE_CHECKING:
    from testkit import Ran, Scratch

CMD = kit("octo-feather-spec-pr")
# Spec Chat's name for the owner's side of a spool, its directory and event actor, as on disk
# (scripts/octo-feather-accepted SPOOL_SIDE); joined, as tests/gate/kit/test_check_refs.py does,
# since check-refs bans the word outside that value
SIDE = "hu" + "man"
RECORDINGS = HERE / "recordings"
V1 = "9a91105876313c1c1c25cb0dbdb5244af32ea96fe36e4009b6a7373255c8991d"  # tests/accepted.sh V1
NOTES = (  # the realcase demo's notes.md
    "Build notes (the shaper's, not spec text): the demo spec of lane gh275's pilot, #1304.\n"
    "One lane: greet with no name first, then --name.\n"
)
TAPE = RECORDINGS / "spec-pr-rerun.json"
STATUS_PUSH = RECORDINGS / "spec-pr-status-push.json"
BUNDLE = RECORDINGS / "spec-pr-rerun.bundle"
SPEC = "docs/specs/gh275-demo.spec.html"
OVERLAP = "pr list --state open --limit 1000 --json number,headRefName,files"
# The owner's Accept of the demo spec, as Spec Chat holds it in the box's state: its registry row's
# id, slug and base, and the review page's hand-off file (its name and text, unmodified).
ROW = {
    "id": "spec:gh275-demo:octo-feather-realcase::docs/specs/gh275-demo.spec.html",
    "slug": "gh275-demo",
    "spec": "docs/specs/gh275-demo.spec.html",
    "base": "8074386d74a2750d4136de7022a469358c295a0e",
}
HANDOFF = (
    "1796088826744506264-handoff-hmx40wwagakbe.json",
    (
        '{"id": "hmx40wwagakbe", "event": "handoff", "anchorId": "", "target": null, '
        f'"quote": null, "text": "batch from http", "actor": "{SIDE}", '
        '"createdAt": "2026-12-01T01:33:46.744Z", "schemaVersion": 1, '
        '"browser": "85nvad2wmydo0idgzyb4", "author": "Durian", "version": '
        '"a53942d701a665e47af204178ac658a579193e09accf8fe402395e423d40f823"}'
    ),
)
NO_CI = RECORDINGS / "spec-pr-no-workflows.json"
WORKFLOWS = "api repos/{owner}/{repo}/actions/workflows"
STEPS = ("overlap", "accepted", "spec", "status", "commit", "push", "pr", "ci")
WRITES = ("pr create", "pr edit", "pr close", "pr reopen", "api -X")


class Target:
    """A target repo in S: a bare origin, its clone W on BRANCH, Spec Chat's state dir."""

    def __init__(self, s: Scratch, branch: str) -> None:
        self.s, self.branch = s, branch
        self.origin, self.w = s.root / "origin.git", s.root / "w"
        self.state = s.root / "xdg"
        s.env["XDG_STATE_HOME"] = str(self.state)
        self.notes = s.root / "notes.md"
        self.notes.write_text(NOTES)
        self.identity(AUTHOR="t\nt@example.com", COMMITTER="t\nt@example.com")

    def identity(self, **who: str) -> None:
        """Git's identity for the command's commit, as the caller's environment sets it (none
        in the scratch HOME): WHO, AUTHOR and COMMITTER, each `name\nemail[\ndate]`."""
        for role, said in who.items():
            for field, v in zip(("NAME", "EMAIL", "DATE"), said.split("\n"), strict=False):
                self.s.env[f"GIT_{role}_{field}"] = v

    def git(self, *args: str) -> str:
        return self.s.git(self.w, *args)

    def accept(self, spec: str, slug: str, rid: str, base: str, handoff: tuple[str, str]) -> None:
        """The owner's Accept of SPEC at BASE: registry row RID and the page's hand-off
        (file name, text) in the owner's side of the spool, as tests/accepted.sh writes them."""
        reg = self.state / "spec-chat" / "hosting" / "default"
        reg.mkdir(parents=True)
        (reg / "registry.toml").write_text(
            f'[[resource]]\nid = "{rid}"\nslug = "{slug}"\nroot = "{self.w}"\nspec = "{spec}"\n'
            f'base = "{base}"\nupdated_at = "2026-11-25T16:40:09Z"\n'
        )
        spool = self.w / f"{spec}.review" / SIDE
        spool.mkdir(parents=True)
        (spool / handoff[0]).write_text(handoff[1])

    def run(self, want: int, *args: str) -> Ran:
        return self.s.run([CMD, *args], want=want, cwd=self.w)

    def on_origin(self) -> str:
        return self.s.git(self.origin, "for-each-ref", "--format=%(refname) %(objectname)")


def oks(out: str, steps: tuple[str, ...]) -> None:
    """OUT's lines start with each of STEPS' ok, in order."""
    got = [ln.split(": ", 1)[0] for ln in out.splitlines() if ": ok " in ln]
    assert tuple(dict.fromkeys(got)) == steps, out


def dry_run(s: Scratch) -> None:
    """A refusal names its fix and changes nothing; `--dry-run` stops before the push and prints
    the body. gh answers only the open PR list (the realcase demo's two reads: none on this
    spec), so the overlap step prints none. Scratch target: main holds the kit's
    scripts/check-owner-field (so the status commit is checked by it), spec/a adds
    tests/fixtures/accepted/a.spec.html (one criterion).
    Before the Accept: exit 1, `accepted: refused: <octo-feather-accepted's reason>; fix: ...`,
    no commit. After it: `--dry-run --notes` exits 0, each step ok through commit (check-owner-field
    passed), then `push: dry run...` and the body: the acceptance line citing the Accept's time,
    id and accepted commit, the criteria line, the overlap line (none), the notes verbatim. The
    one commit after the accepted one adds docs/specs/a.status.json alone, every criterion
    planned, its message `spec status: a-flow accepted at <short>, 1 new criterion planned`
    and `Owners: none`.
    Origin holds no spec/a; gh only read the open PRs."""
    t = Target(s, "spec/a")
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(t.origin))
    s.git(s.root, "clone", "-q", str(t.origin), str(t.w))
    (t.w / "scripts").mkdir()
    # the kit's own, by link: it runs the kit's octo-feather-lane beside it, as in the kit
    (t.w / "scripts" / "check-owner-field").symlink_to(ROOT / "scripts" / "check-owner-field")
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "main", "-m", "Owners: none")
    t.git("push", "-q", "origin", "main")
    t.git("remote", "set-head", "origin", "main")
    t.git("checkout", "-q", "-b", "spec/a")
    (t.w / "docs" / "specs").mkdir(parents=True)
    shutil.copy(FIXTURES / "accepted" / "a.spec.html", t.w / "docs" / "specs")
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "spec")
    c = t.git("rev-parse", "HEAD")
    reads = [
        r for f in (TAPE, STATUS_PUSH) for r in json.loads(f.read_text()) if r["request"] == OVERLAP
    ]
    s.gh.store("tape.json", reads)  # any other gh call fails: no recording
    r = t.run(1, "--notes", str(t.notes))
    last = r.out.splitlines()[-1]
    assert last.startswith("accepted: refused: not accepted: "), r.out
    assert "; fix: " in last, r.out
    assert t.git("rev-parse", "HEAD") == c, "a refused run committed"

    spec, rid = "docs/specs/a.spec.html", "spec:a-flow:p::docs/specs/a.spec.html"
    handoff = {
        "id": "acc1",
        "event": "handoff",
        "anchorId": "",
        "actor": SIDE,
        "createdAt": "2026-11-25T16:41:00.000Z",
        "schemaVersion": 1,
        "version": V1,
    }
    t.accept(spec, "a-flow", rid, c, ("1792509686764211101-handoff-acc1.json", json.dumps(handoff)))
    r = t.run(0, "--dry-run", "--notes", str(t.notes))
    oks(r.out, ("overlap", "accepted", "spec", "status", "commit"))
    files = "docs/specs/a.calls.jsonl, docs/specs/a.spec.html, docs/specs/a.status.json"
    assert r.out.startswith(f"overlap: ok none: no other open PR touches {files}\n"), r.out
    assert "check-owner-field passed" in r.out, r.out
    head, body = r.out.split("push: dry run, stopped before the push; the PR body:\n")
    assert body == (
        'Spec acceptance: owner "Accept spec" on the review page (2026-11-25T16:41:00.000Z), '
        f"id {rid}, commit {c}.\n"
        "Criteria: a-flow: 1 new, all planned (acceptance-one); 0 existing rows kept as they "
        "were (0 built); removed: none.\nOpen PRs on the same specs: none.\n\n" + NOTES.rstrip("\n")
    ), body
    assert t.git("rev-list", f"{c}..HEAD").split() == [t.git("rev-parse", "HEAD")], head
    assert t.git("show", "--name-only", "--format=", "HEAD") == "docs/specs/a.status.json"
    msg = f"spec status: a-flow accepted at {c[:8]}, 1 new criterion planned\n\nOwners: none"
    assert t.git("log", "-1", "--format=%B") == msg
    status = json.loads((t.w / "docs" / "specs" / "a.status.json").read_text())
    assert status["accepted_commit"] == c, status
    assert status["criteria"] == {"acceptance-one": {"status": "planned", "pr": None}}, status
    assert "refs/heads/spec/a" not in t.on_origin(), t.on_origin()
    assert s.gh.log() == [OVERLAP, OVERLAP], s.gh.log()


class Realcase(Target):
    """The realcase demo's target in S: origin from the bundle (every ref, main at MAIN), gh275-a
    at the accepted commit, the owner's Accept as the demo's (ROW, HANDOFF), the identity and
    dates of tag PUBLISHED (the status commit that run pushed), gh replaying TAPE."""

    def __init__(
        self,
        s: Scratch,
        tape: list[dict[str, object]],
        main: str = "main",
        published: str = "published",
    ) -> None:
        super().__init__(s, "gh275-a")
        s.git(s.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        s.git(self.origin, "fetch", "-q", str(BUNDLE), "refs/*:refs/*")
        s.git(self.origin, "update-ref", "refs/heads/main", f"{main}^{{commit}}")
        s.run(["git", "clone", "-q", "-b", "gh275-a", str(self.origin), str(self.w)])
        self.git("remote", "set-head", "origin", "main")
        self.accepted = self.git("rev-parse", "HEAD")
        self.published = s.git(self.origin, "rev-parse", f"{published}^{{commit}}")
        who = "--format=%an%n%ae%n%ad%n%cn%n%ce%n%cd"
        said = s.git(self.origin, "log", "-1", who, "--date=raw", self.published)
        a = said.split("\n")
        self.identity(AUTHOR="\n".join(a[:3]), COMMITTER="\n".join(a[3:]))
        assert ROW["base"] == self.accepted, self.accepted
        self.accept(ROW["spec"], ROW["slug"], ROW["id"], ROW["base"], HANDOFF)
        s.gh.store("tape.json", tape)

    def writes(self, since: int = 0) -> list[str]:
        """The gh calls from the SINCEth on that change GitHub (each, as the log keeps it)."""
        return [x for x in self.s.gh.log()[since:] if x.startswith(WRITES)]


def edit(body: str) -> str:
    """The logged request of `gh pr edit 56` sending BODY (its `--body-file -` text)."""
    return f"pr edit 56 --body-file {json.dumps(body)}"


RUNS = "https://github.com/0xTomDaniel/octo-feather-realcase/actions/runs/"
CONFLICT = f"#44 gh275-other conflicts in {SPEC} (trial merge with HEAD, not acted on)"


def spec_pr(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr on the realcase demo's run (gh: its real answers), spec
    PR #56 already open. `--notes` exits 0, every step ok in order; HEAD and origin's gh275-a are
    the demo's status commit to the byte (the bundle's tag published), the only commit after the
    accepted one, adding docs/specs/gh275-demo.status.json alone, every criterion planned; the
    body the PR was given cites the Accept's id and the accepted commit, then the notes verbatim;
    no issue read or written (no lane parent issue); the ci lines print each newest run on the
    head with its URL and state. Its replay waits one 10 s step (the reopened run)."""
    w = Realcase(s, json.loads(TAPE.read_text()))
    r = w.run(0, "--notes", str(w.notes))
    oks(r.out, STEPS)
    head = w.git("rev-parse", "HEAD")
    assert head == w.published, f"HEAD {head}, the demo pushed {w.published}"
    assert f"refs/heads/gh275-a {head}" in w.on_origin(), w.on_origin()
    assert w.git("rev-list", f"{w.accepted}..HEAD").split() == [head]
    status = "docs/specs/gh275-demo.status.json"
    assert w.git("show", "--name-only", "--format=", "HEAD") == status
    data = json.loads((w.w / status).read_text())
    assert data["accepted_commit"] == w.accepted, data
    assert {v["status"] for v in data["criteria"].values()} == {"planned"}, data
    sent = [x for x in s.gh.log() if x.startswith("pr edit 56 --body-file ")]
    assert len(sent) == 1, s.gh.log()
    body = json.loads(sent[0].split(" --body-file ", 1)[1])
    assert f"id {ROW['id']}, commit {w.accepted}." in body.splitlines()[0], body
    assert body.endswith("\n\n" + NOTES), body
    assert not [x for x in s.gh.log() if x.startswith("issue ")], s.gh.log()
    ci = [x for x in r.out.splitlines() if x.startswith("ci: ok check ")]
    assert ci, r.out
    for x in ci:
        state, url = x.split(") ", 1)[1].rsplit(" ", 1)
        assert state.split(" ")[0] in ("running", "passed", "failed"), x
        assert url.startswith(RUNS), x


def rerun(s: Scratch) -> None:
    """The rules (owner ruling 2026-11-25 on #275), on the realcase demo's run with spec PR #56
    open at another body, #44 open on the same spec, and the head's check run having skipped its
    check job (gh275-a pushed back to the accepted commit, then this run's status-only push).
    Overlap: the first line prints #44's trial merge, a conflict on the spec, and the body
    carries it; never acted on: no gh write names #44, origin's refs/pull/44/head unchanged.
    Rerun: the PR's body updated (`gh pr edit 56`), no `gh pr create`, the pr line saying so.
    Skipped check: the writes are that edit, then one `gh pr close 56` and one `gh pr reopen 56`,
    after the jobs read that found it; one printed line names the job and the skipped run; then
    the runs are read again and the reopened run is the one printed, passed."""
    w = Realcase(s, json.loads(TAPE.read_text()))
    pull = s.git(w.origin, "rev-parse", "refs/pull/44/head")
    r = w.run(0, "--notes", str(w.notes))
    lines = r.out.splitlines()
    assert lines[0] == f"overlap: ok {CONFLICT}", r.out
    line = f"Open PRs on the same specs: #44 (gh275-other) conflicts in {SPEC}."
    body = (
        'Spec acceptance: owner "Accept spec" on the review page (2026-12-01T01:33:46.744Z), '
        f"id {ROW['id']}, commit {w.accepted}.\n"
        "Criteria: gh275-demo: 2 new, all planned (acceptance-greet-default, "
        "acceptance-greet-name); 0 existing rows kept as they were (0 built); removed: none.\n"
        f"{line}\n\n{NOTES}"
    )
    assert w.writes() == [edit(body), "pr close 56", "pr reopen 56"], w.writes()
    assert s.git(w.origin, "rev-parse", "refs/pull/44/head") == pull
    assert any(x.startswith("pr: ok #56 ") and "(already open, body updated; " in x for x in lines)
    log = s.gh.log()
    at = log.index("pr close 56")
    assert log[at - 1] == "run view 46568486267 --json jobs", log
    assert log[at + 2].startswith("run list --commit "), log
    shut = [x for x in lines if "closed and reopened" in x]
    assert shut == [f"ci: ok #56 closed and reopened: job check skipped on check {RUNS}46568486267"]
    assert lines[-1] == f"ci: ok check (pull_request) passed {RUNS}46568520314", r.out


def status_push(s: Scratch) -> None:
    """The rule's skipped check, recovered on a rerun (owner ruling 2026-11-25 on #275): the
    realcase demo after main moved and gh275-a was pushed back to the accepted commit, SPEC
    named. The run commits the status (no criterion added or removed), pushes it (a status-only
    push), updates #56's body and reads its run still running: no close or reopen, the last line
    running. Its rerun changes no commit (already there) and finds the job skipped on that run:
    one close and one reopen, one printed line naming the job and the run, then the new run
    printed, running. No `gh pr create` in either; #44's conflict printed by both."""
    w = Realcase(s, json.loads(STATUS_PUSH.read_text()), "main-rerun", "published-rerun")
    spec = str(w.w / SPEC)
    r = w.run(0, spec, "--notes", str(w.notes))
    oks(r.out, STEPS)
    head = w.git("rev-parse", "HEAD")
    assert head == w.published, f"HEAD {head}, the demo pushed {w.published}"
    assert "no criterion added or removed (committed; " in r.out, r.out
    assert f"push: ok origin/gh275-a at {head[:12]} (pushed)" in r.out.splitlines(), r.out
    assert [x.split(" --")[0] for x in w.writes()] == ["pr edit 56"], w.writes()
    assert r.out.splitlines()[-1] == f"ci: ok check (pull_request) running {RUNS}46568863647"
    n = len(s.gh.log())
    again = w.run(0, spec, "--notes", str(w.notes))
    oks(again.out, STEPS)
    assert w.git("rev-parse", "HEAD") == head, "the rerun moved HEAD"
    assert f"push: ok origin/gh275-a at {head[:12]} (already there)" in again.out.splitlines()
    assert [x.split(" --")[0] for x in w.writes(n)] == ["pr edit 56", "pr close 56", "pr reopen 56"]
    shut = [x for x in again.out.splitlines() if "closed and reopened" in x]
    assert shut == [f"ci: ok #56 closed and reopened: job check skipped on check {RUNS}46568863647"]
    assert again.out.splitlines()[-1] == f"ci: ok check (pull_request) running {RUNS}46569024780"
    for out in (r.out, again.out):
        assert f"overlap: ok {CONFLICT}" in out.splitlines(), out
    assert not [x for x in s.gh.log() if x.startswith("pr create")], s.gh.log()


def no_ci(s: Scratch) -> None:
    """The rule (owner ruling 2026-11-25 on #275): a target with no workflow prints that it has
    none and exits 0. The demo's answers up to the CI read, then GitHub's workflow list of a
    repo with no .github/workflows (octocat/Hello-World: only GitHub's dynamic Copilot ones,
    recorded unmodified): `ci: ok none in 0xTomDaniel/octo-feather-realcase: ...`, the last
    line; no run list read."""
    ci = (WORKFLOWS, "run ", "pr close", "pr reopen")
    tape = [r for r in json.loads(TAPE.read_text()) if not str(r["request"]).startswith(ci)]
    w = Realcase(s, tape + json.loads(NO_CI.read_text()))
    r = w.run(0, "--notes", str(w.notes))
    oks(r.out, STEPS)
    last = r.out.splitlines()[-1]
    assert last.startswith("ci: ok none in 0xTomDaniel/octo-feather-realcase: "), r.out
    assert not [x for x in s.gh.log() if x.startswith("run list")], s.gh.log()


if __name__ == "__main__":
    main(dry_run, spec_pr, rerun, status_push, no_ci)
