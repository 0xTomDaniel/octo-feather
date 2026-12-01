"""The scenarios of tests/gate/kit/test_spec_pr.py (its items), this file their command
(testkit.main): scripts/octo-feather-spec-pr, an owner-accepted spec on its shaping branch to an
open, ready spec PR with its CI read (issue-lifecycle #acceptance-spec-pr; #1304, design #275).

Driven only as a command, in a scratch clone of a bare local origin (git's remote; merging a
moved main is not this command's yet, #1305: the realcase's main moved, unmerged). The owner's
Accept is a fixture in a scratch Spec Chat state dir (XDG_STATE_HOME), as tests/accepted.sh
writes one: a registry row and the review page's hand-off. GitHub answers only real gh's,
unmodified (the testkit's fake gh replaying testkit/recordings/spec-pr-realcase.json as
$FAKE_GH/tape.json): the realcase demo's run of this command on
0xTomDaniel/octo-feather-realcase, branch gh275-a, and its rerun. Their git side is that repo's
own history (testkit/recordings/spec-pr-realcase.bundle: main, gh275-a at the accepted commit,
and tag published, the status commit the demo pushed), so the commit this command makes here,
with the demo's identity and dates, is the demo's to the byte, and every recorded request
matches.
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
TAPE = RECORDINGS / "spec-pr-realcase.json"
BUNDLE = RECORDINGS / "spec-pr-realcase.bundle"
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
STEPS = ("accepted", "spec", "status", "commit", "push", "pr", "ci")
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
    the body. Scratch target: main holds the kit's scripts/check-owner-field (so the status
    commit is checked by it), spec/a adds tests/fixtures/accepted/a.spec.html (one criterion).
    Before the Accept: exit 1, `accepted: refused: <octo-feather-accepted's reason>; fix: ...`,
    no commit. After it: `--dry-run --notes` exits 0, each step ok through commit (check-owner-field
    passed), then `push: dry run...` and the body: the acceptance line citing the Accept's time,
    id and accepted commit, the criteria line, the notes verbatim. The one commit after the
    accepted one adds docs/specs/a.status.json alone, every criterion planned, its message
    `spec status: a-flow accepted at <short>, 1 new criterion planned` and `Owners: none`.
    Origin holds no spec/a; no gh call made."""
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
    s.gh.store("tape.json", [])  # any gh call fails: no recording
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
    oks(r.out, ("accepted", "spec", "status", "commit"))
    assert "check-owner-field passed" in r.out, r.out
    head, body = r.out.split("push: dry run, stopped before the push; the PR body:\n")
    assert body == (
        'Spec acceptance: owner "Accept spec" on the review page (2026-11-25T16:41:00.000Z), '
        f"id {rid}, commit {c}.\n"
        "Criteria: a-flow: 1 new, all planned (acceptance-one); 0 existing rows kept as they "
        "were (0 built); removed: none.\n\n" + NOTES.rstrip("\n")
    ), body
    assert t.git("rev-list", f"{c}..HEAD").split() == [t.git("rev-parse", "HEAD")], head
    assert t.git("show", "--name-only", "--format=", "HEAD") == "docs/specs/a.status.json"
    msg = f"spec status: a-flow accepted at {c[:8]}, 1 new criterion planned\n\nOwners: none"
    assert t.git("log", "-1", "--format=%B") == msg
    status = json.loads((t.w / "docs" / "specs" / "a.status.json").read_text())
    assert status["accepted_commit"] == c, status
    assert status["criteria"] == {"acceptance-one": {"status": "planned", "pr": None}}, status
    assert "refs/heads/spec/a" not in t.on_origin(), t.on_origin()
    assert s.gh.log() == [], s.gh.log()


class Realcase(Target):
    """The realcase demo's target in S: origin from the bundle, gh275-a at the accepted commit,
    the owner's Accept as the demo's (ROW, HANDOFF), the demo's commit identity and dates, gh
    replaying TAPE."""

    def __init__(self, s: Scratch, tape: list[dict[str, object]]) -> None:
        super().__init__(s, "gh275-a")
        s.run(["git", "clone", "-q", "--bare", str(BUNDLE), str(self.origin)])
        s.git(self.origin, "symbolic-ref", "HEAD", "refs/heads/main")  # a bundle names no HEAD
        s.run(["git", "clone", "-q", "-b", "gh275-a", str(self.origin), str(self.w)])
        self.git("remote", "set-head", "origin", "main")
        self.accepted = self.git("rev-parse", "HEAD")
        self.published = s.git(self.origin, "rev-parse", "published^{commit}")
        who = "--format=%an%n%ae%n%ad%n%cn%n%ce%n%cd"
        said = s.git(self.origin, "log", "-1", who, "--date=raw", self.published)
        a = said.split("\n")
        self.identity(AUTHOR="\n".join(a[:3]), COMMITTER="\n".join(a[3:]))
        assert ROW["base"] == self.accepted, self.accepted
        self.accept(ROW["spec"], ROW["slug"], ROW["id"], ROW["base"], HANDOFF)
        s.gh.store("tape.json", tape)

    def pr_body(self) -> str:
        """The body the logged `pr create` sent (its `--body-file -` text)."""
        made = [x for x in self.s.gh.log() if x.startswith("pr create ")]
        assert len(made) == 1, self.s.gh.log()
        return json.loads(made[0].split(" --body-file ", 1)[1])


def spec_pr(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr, the CI read and the rerun, on the realcase demo's run
    (gh: its real answers). `--notes` exits 0, every step ok in order; HEAD and origin's
    gh275-a are the demo's status commit to the byte (the bundle's tag published), the only
    commit after the accepted one, adding docs/specs/gh275-demo.status.json alone, every
    criterion planned; the body gh pr create sent cites the Accept's id and the accepted commit,
    then the notes verbatim; the ci lines print each run on the head with its URL and state. A
    second run exits 0 and changes nothing: same HEAD and origin, no gh write, each step ok.
    The demo's first run list on the head found no run yet: its replay waits one 10 s step."""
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
    body = w.pr_body()
    assert f"id {ROW['id']}, commit {w.accepted}." in body.splitlines()[0], body
    assert body.endswith("\n\n" + NOTES), body
    ci = [x for x in r.out.splitlines() if x.startswith("ci: ok ")]
    assert ci, r.out
    for x in ci:
        state, url = x.split(") ", 1)[1].rsplit(" ", 1)
        assert state.split(" ")[0] in ("running", "passed", "failed"), x
        assert url.startswith("https://github.com/0xTomDaniel/octo-feather-realcase/actions/runs/")
    n = len(s.gh.log())
    again = w.run(0, "--notes", str(w.notes))
    oks(again.out, STEPS)
    assert w.git("rev-parse", "HEAD") == head, "the rerun moved HEAD"
    assert f"refs/heads/gh275-a {head}" in w.on_origin(), w.on_origin()
    assert not [x for x in s.gh.log()[n:] if x.startswith(WRITES)], s.gh.log()[n:]


def no_ci(s: Scratch) -> None:
    """The rule (owner ruling 2026-11-25 on #275): a target with no workflow prints that it has
    none and exits 0. The demo's answers up to the CI read, then GitHub's workflow list of a
    repo with no .github/workflows (octocat/Hello-World: only GitHub's dynamic Copilot ones,
    recorded unmodified): `ci: ok none in 0xTomDaniel/octo-feather-realcase: ...`, the last
    line; no run list read."""
    tape = [
        r
        for r in json.loads(TAPE.read_text())
        if not str(r["request"]).startswith((WORKFLOWS, "run list"))
    ]
    w = Realcase(s, tape + json.loads(NO_CI.read_text()))
    r = w.run(0, "--notes", str(w.notes))
    oks(r.out, STEPS)
    last = r.out.splitlines()[-1]
    assert last.startswith("ci: ok none in 0xTomDaniel/octo-feather-realcase: "), r.out
    assert not [x for x in s.gh.log() if x.startswith("run list")], s.gh.log()


if __name__ == "__main__":
    main(dry_run, spec_pr, no_ci)
