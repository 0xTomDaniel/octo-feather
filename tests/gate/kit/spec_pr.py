"""The scenarios of tests/gate/kit/test_spec_pr.py (its items), this file their command
(testkit.main): scripts/octo-feather-spec-pr, an owner-accepted spec on its shaping branch
spec/<slug> to an open, ready spec PR with its CI read (issue-lifecycle #acceptance-spec-pr;
#1304, #1305, #1306, design #275).

Driven only as a command, in a scratch clone of a bare local origin (git's remote). The owner's
Accept is a fixture in a scratch Spec Chat state dir (XDG_STATE_HOME), as tests/accepted.sh
writes one: a registry row and the review page's hand-off. GitHub answers only real gh's,
unmodified (the testkit's fake gh replaying a tape of testkit/recordings as $FAKE_GH/tape.json):
the realcase demos' runs of this command on 0xTomDaniel/octo-feather-realcase, with #44
(gh275-other, the overlap fixture) open on the same spec, re-recorded for #1487 (prior rows):
- spec-pr-realcase.json: spec/gh275-demo, a new spec whose main moved after its Accept, and its
  rerun (PR #73, merged after them). Realcase main then held no gh275-demo spec nor status file
  (PR #70 dropped them; PR #71 moved main after the Accept, the spec's accepted commit a09d58b5
  holding the text 8074386d, #1305's, held).
- spec-pr-revision.json: spec/gh275-demo-rev, a revision accepted on the review row of its own
  slug, main then holding #73's status file (PR #58, its body updated).
- spec-pr-status-push.json: #58 with its base set to gh275-ci (realcase main plus the kit's
  check.yml scope job, which realcase main's check.yml lacks), its branch pushed back to its
  merge of main, then a run (a status-only push, GitHub's PR head read again once, its run still
  running) and its rerun (the check job skipped: #58 closed and reopened once). Base restored to
  main after.
Their git side is that repo's own history (testkit/recordings/spec-pr-realcase.bundle: main-demo
and main as each demo found them, both branches at their accepted commits, push-base,
refs/pull/44 and 58/head as GitHub served them, tags published-demo, published-rev and
published-push, the heads each demo pushed), so the merge of main and the status commit this
command makes here, with the demo's identity and dates, are the demo's to the byte, and every
recorded request matches. The still-skipped refusal has no recording: the scope job leaves its
output empty on a reopened run, so the check job always runs then. The prototype demo (#1461;
`prototype`, its docstring) has its own bundle, testkit/recordings/prototype-realcase.bundle, and
tape, spec-pr-prototype.json. The live-loop fixture's spec PR (#1613; publish, its docstring) has
its tape, spec-pr-live-loop.json: the command run for real on that repository, PR #90 on its
live-loop-base, recorded by evidence/gh1612-pages/record-live-loop-pr; its git side the fixture
itself (tests/fixtures/spec-pr/build_live_loop.py, fixed identity and dates).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from typing import TYPE_CHECKING, NamedTuple, cast

from testkit import FIXTURES, HERE, ROOT, kit, main
from testkit.prototype import freeze

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Ran, Scratch

CMD = kit("octo-feather-spec-pr")
# Spec Chat's name for the owner's side of a spool, its directory and event actor, as on disk
# (scripts/octo-feather-accepted SPOOL_SIDE); joined, as tests/gate/kit/test_check_refs.py does,
# since check-refs bans the word outside that value
SIDE = "hu" + "man"
RECORDINGS = HERE / "recordings"
V1 = "9a91105876313c1c1c25cb0dbdb5244af32ea96fe36e4009b6a7373255c8991d"  # tests/accepted.sh V1
V2 = "9beb7ff92e817947ef4b7a4241d7cddf36d24f84c00cbe00058240d1610c7a86"  # tests/accepted.sh V2
NOTES = (  # the pilot demo's notes.md
    "Build notes (the shaper's, not spec text): the demo spec of lane gh275's pilot, #1304.\n"
    "One lane: greet with no name first, then --name.\n"
)
BUNDLE = RECORDINGS / "spec-pr-realcase.bundle"
NO_CI = RECORDINGS / "spec-pr-no-workflows.json"
WORKFLOWS = "api repos/{owner}/{repo}/actions/workflows"
STEPS = ("overlap", "accepted", "spec", "main", "status", "commit", "push", "pr", "ci")
DRY = ("overlap", "accepted", "spec", "main", "status", "commit")
OVERLAP = "pr list --state open --limit 1000 --json number,headRefName,files"
RUNS = "https://github.com/0xTomDaniel/octo-feather-realcase/actions/runs/"
WRITES = ("pr create", "pr edit", "pr close", "pr reopen", "api -X")
SPEC = "docs/specs/gh275-demo.spec.html"
CONFLICT = f"#44 gh275-other conflicts in {SPEC} (trial merge with HEAD, not acted on)"
STATUS = "docs/specs/gh275-demo.status.json"
REALCASE = RECORDINGS / "spec-pr-realcase.json"
REVISED = RECORDINGS / "spec-pr-revision.json"
STATUS_PUSH = RECORDINGS / "spec-pr-status-push.json"
MERGE_FIX = "the shaper merges main into the shaping branch, the owner accepts it again, then rerun"


class Demo(NamedTuple):
    """One realcase demo: its branch, the origin main it found (a bundle ref), the head it pushed
    (a bundle tag), the owner's Accept as Spec Chat holds it in the box's state (the registry
    row's id, slug and base; the review page's hand-off file, its name and text, unmodified), its
    --notes text and its gh tape."""

    branch: str
    main: str
    published: str
    row: dict[str, str]
    handoff: tuple[str, str]
    notes: str
    tape: Path
    start: str  # the bundle ref the branch stood at when the run began
    args: tuple[
        str, ...
    ]  # SPEC named (main holds the accepted commit: the default pick finds none)
    bundle: Path = BUNDLE  # the demo's git side (the module docstring)
    spec: str = SPEC  # the spec accepted


def handoff(stamp: str, hid: str, at: str, version: str) -> tuple[str, str]:
    """The review page's hand-off file of the realcase Accepts, as on disk."""
    return (
        f"{stamp}-handoff-{hid}.json",
        (
            f'{{"id": "{hid}", "event": "handoff", "anchorId": "", "target": null, '
            f'"quote": null, "text": "batch from http", "actor": "{SIDE}", '
            f'"createdAt": "{at}", "schemaVersion": 1, '
            '"browser": "85nvad2wmydo0idgzyb4", "author": "Durian", "version": '
            f'"{version}"}}'
        ),
    )


NEW = Demo(
    "spec/gh275-demo",
    "main-demo",
    "published-demo",
    {
        "id": f"spec:gh275-demo:octo-feather-realcase::{SPEC}",
        "slug": "gh275-demo",
        "base": "a09d58b5104abab5ecebd6c13df0f29e6b1398c4",
    },
    handoff(
        "1796088826744506264",
        "hmx40wwagakbe",
        "2026-12-01T01:33:46.744Z",
        "a53942d701a665e47af204178ac658a579193e09accf8fe402395e423d40f823",
    ),
    "Build notes (the shaper's, not spec text): the demo spec of lane gh275, #1305.\n"
    "One lane: greet with no name first, then --name.\n",
    REALCASE,
    "spec/gh275-demo",
    (SPEC,),
)
REVISION = Demo(
    "spec/gh275-demo-rev",
    "main",
    "published-rev",
    {
        "id": f"spec:gh275-demo-rev:octo-feather-realcase::{SPEC}",
        "slug": "gh275-demo-rev",
        "base": "c27030238da22592fd9034e79b86864aaeee3dde",
    },
    handoff(
        "1796088822449019067",
        "hmx40wsz4i3rg",
        "2026-12-01T01:33:42.448Z",
        "b5adc9628998df8b782882a036b54858d60f4fccefc531b5479f4a447895dcbc",
    ),
    "Build notes (the shaper's, not spec text): the revision demo of lane gh275, #1305.\n"
    "Trim the name before greeting; then add --json.\n",
    REVISED,
    "spec/gh275-demo-rev",
    (),
)
PUSHED = REVISION._replace(published="published-push", tape=STATUS_PUSH, start="push-base")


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
        """The owner's Accept of SPEC at BASE: registry row RID (added to the registry) and the
        page's hand-off (file name, text) in the owner's side of the spool, as tests/accepted.sh
        writes them."""
        reg = self.state / "spec-chat" / "hosting" / "default"
        reg.mkdir(parents=True, exist_ok=True)
        with (reg / "registry.toml").open("a") as f:
            f.write(
                f'[[resource]]\nid = "{rid}"\nslug = "{slug}"\nroot = "{self.w}"\n'
                f'spec = "{spec}"\nbase = "{base}"\nupdated_at = "2026-11-25T16:40:09Z"\n'
            )
        spool = self.w / f"{spec}.review" / SIDE
        spool.mkdir(parents=True)
        (spool / handoff[0]).write_text(handoff[1])

    def run(self, want: int, *args: str) -> Ran:
        return self.s.run([CMD, *args], want=want, cwd=self.w)

    def on_origin(self) -> str:
        return self.s.git(self.origin, "for-each-ref", "--format=%(refname) %(objectname)")

    def scratch(self, branch: str, files: dict[str, str]) -> None:
        """A bare origin whose main holds FILES (path: text) and the clone on BRANCH from it."""
        self.s.git(self.s.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.s.git(self.s.root, "clone", "-q", str(self.origin), str(self.w))
        self.commit("main", files)
        self.git("push", "-q", "origin", "main")
        self.git("remote", "set-head", "origin", "main")
        self.git("checkout", "-q", "-b", branch)

    def commit(self, msg: str, files: dict[str, str]) -> str:
        """FILES (path: text) written and committed with MSG; the commit."""
        for path, text in files.items():
            (self.w / path).parent.mkdir(parents=True, exist_ok=True)
            (self.w / path).write_text(text)
        self.git("add", "-A", "--", *files)
        self.git("commit", "-q", "-m", msg, "-m", "Owners: none")
        return self.git("rev-parse", "HEAD")

    def move_main(self, files: dict[str, str]) -> str:
        """Origin's main moved: a commit on the first main writing FILES, force-pushed; the
        branch checked out again. The new main's commit."""
        self.git("checkout", "-q", "-B", "moved", self.git("rev-list", "--max-parents=0", "HEAD"))
        tip = self.commit("main moved", files)
        self.git("push", "-q", "-f", "origin", "moved:main")
        self.git("checkout", "-q", self.branch)
        return tip

    def first_parents(self, since: str) -> list[str]:
        """HEAD's first-parent commits after SINCE, newest first."""
        return self.git("rev-list", "--first-parent", f"{since}..HEAD").split()


def overlaps(s: Scratch) -> None:
    """gh answering only the open PR list, from the realcase demos' reads (no open PR there touches
    a scratch target's specs); any other gh call fails: no recording."""
    tapes = (REALCASE, REVISED, STATUS_PUSH)
    s.gh.store(
        "tape.json",
        [r for f in tapes for r in json.loads(f.read_text()) if r["request"] == OVERLAP],
    )


def fixture(name: str) -> str:
    return (FIXTURES / "accepted" / name).read_text()


def nxt(w: Target, n: int) -> str:
    """The last line of a run that read CI: the step naming PR #N's supervisor, in W's worktree."""
    step = f"octo-feather-start --spec-pr {n} --cwd {os.path.realpath(w.w)}"
    return f"next: name the PR's supervisor: {step}"


def oks(out: str, steps: tuple[str, ...]) -> None:
    """OUT's lines start with each of STEPS' ok, in order."""
    got = [ln.split(": ", 1)[0] for ln in out.splitlines() if ": ok " in ln]
    assert tuple(dict.fromkeys(got)) == steps, out


def dry_run(s: Scratch) -> None:
    """A refusal names its fix and changes nothing; `--dry-run` stops before the push and prints
    the body. Scratch target: main holds the kit's scripts/check-owner-field (so the range is
    checked by it), spec/a-flow adds tests/fixtures/accepted/a.spec.html (one
    criterion). Before the Accept: exit 1, `accepted: refused: <octo-feather-accepted's reason>;
    fix: ...`, no commit. After it: `--dry-run --notes` exits 0, each step ok through commit
    (check-owner-field passed), then `push: dry run...` and the body: the acceptance line citing
    the Accept's time, id and accepted commit, the criteria line, the notes verbatim. The one
    commit after the accepted one adds docs/specs/a.status.json alone, every criterion planned,
    its message `spec status: a-flow accepted at <short>, 1 new criterion planned` and
    `Owners: none`. Origin holds no spec/a-flow; no gh call made."""
    t = Target(s, "spec/a-flow")
    s.git(s.root, "init", "-q", "--bare", "-b", "main", str(t.origin))
    s.git(s.root, "clone", "-q", str(t.origin), str(t.w))
    (t.w / "scripts").mkdir()
    # the kit's own, by link: it runs the kit's octo-feather-lane beside it, as in the kit
    (t.w / "scripts" / "check-owner-field").symlink_to(ROOT / "scripts" / "check-owner-field")
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "main", "-m", "Owners: none")
    t.git("push", "-q", "origin", "main")
    t.git("remote", "set-head", "origin", "main")
    t.git("checkout", "-q", "-b", "spec/a-flow")
    (t.w / "docs" / "specs").mkdir(parents=True)
    shutil.copy(FIXTURES / "accepted" / "a.spec.html", t.w / "docs" / "specs")
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "spec", "-m", "Owners: none")
    c = t.git("rev-parse", "HEAD")
    overlaps(s)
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
    oks(r.out, DRY)
    assert "check-owner-field passed" in r.out, r.out
    head, body = r.out.split("push: dry run, stopped before the push; the PR body:\n")
    assert body == (
        'Spec acceptance: owner "Accept spec" on the review page (2026-11-25T16:41:00.000Z), '
        f"id {rid}, commit {c}.\n"
        "Criteria: a: 1 new and 0 changed planned (acceptance-one); 0 prior; 0 existing rows "
        "kept as they were (0 built); removed: none.\n"
        "Open PRs on the same specs: none.\n\n" + NOTES.rstrip("\n")
    ), body
    assert t.git("rev-list", f"{c}..HEAD").split() == [t.git("rev-parse", "HEAD")], head
    assert t.git("show", "--name-only", "--format=", "HEAD") == "docs/specs/a.status.json"
    msg = f"spec status: a-flow accepted at {c[:8]}, 1 new criterion planned\n\nOwners: none"
    assert t.git("log", "-1", "--format=%B") == msg
    status = json.loads((t.w / "docs" / "specs" / "a.status.json").read_text())
    assert status["accepted_commit"] == c, status
    assert status["criteria"] == {"acceptance-one": {"status": "planned", "pr": None}}, status
    assert "refs/heads/spec/a-flow" not in t.on_origin(), t.on_origin()
    files = "docs/specs/a.calls.jsonl, docs/specs/a.spec.html, docs/specs/a.status.json"
    assert r.out.startswith(f"overlap: ok none: no other open PR touches {files}\n"), r.out
    assert s.gh.log() == [OVERLAP, OVERLAP], s.gh.log()


def owner_range(s: Scratch) -> None:
    """The rule (#1415; scripts/octo-feather-spec-pr --help, commit). Scratch target: main
    holds the kit's scripts/check-owner-field; spec/a-flow holds a writer commit editing README
    with no Owners field, then a.spec.html, accepted. The run (no --dry-run): exit 1, refused at
    commit with check-owner-field's line for the writer commit, `check-owner-field: <short>
    readme: <why>` (its reason its own); origin has no spec/a-flow; the only gh call the open PR
    list (no PR opened). `--help` names the range checked."""
    t = Target(s, "spec/a-flow")
    spec = "docs/specs/a.spec.html"
    t.scratch("spec/a-flow", {"README": "r\n"})
    t.git("checkout", "-q", "main")
    (t.w / "scripts").mkdir()
    (t.w / "scripts" / "check-owner-field").symlink_to(ROOT / "scripts" / "check-owner-field")
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "check", "-m", "Owners: none")
    t.git("push", "-q", "origin", "main")
    t.git("checkout", "-q", "spec/a-flow")
    t.git("merge", "-q", "--ff-only", "main")
    (t.w / "README").write_text("writer\n")
    t.git("commit", "-q", "-am", "readme")
    writer = t.git("rev-parse", "HEAD")
    c = t.commit("spec", {spec: fixture("a.spec.html")})
    t.accept(spec, "a-flow", "spec:a-flow:p::" + spec, c, acc("acc1", V1))
    overlaps(s)
    r = t.run(1, "--notes", str(t.notes))
    oks(r.out, DRY[:-1])
    said = f"commit: refused: check-owner-field: {writer[:12]} readme: "
    assert any(x.startswith(said) for x in r.out.splitlines()), r.out
    assert "refs/heads/spec/a-flow" not in t.on_origin(), t.on_origin()
    assert s.gh.log() == [OVERLAP], s.gh.log()
    usage = t.run(0, "--help").out
    assert "check-owner-field --base <origin's default branch> --head HEAD" in usage, usage


def acc(hid: str, version: str) -> tuple[str, str]:
    """A hand-off file of the review page's Accept of VERSION (as tests/accepted.sh writes one)."""
    event = {
        "id": hid,
        "event": "handoff",
        "anchorId": "",
        "actor": SIDE,
        "createdAt": "2026-11-25T16:41:00.000Z",
        "schemaVersion": 1,
        "version": version,
    }
    return f"1792509686764211101-handoff-{hid}.json", json.dumps(event)


def merge_rules(s: Scratch) -> None:
    """The rule (owner ruling 2026-11-25 on #275; #1305 re-cut): a branch not named spec/<slug>
    refuses naming the fix; main is merged only when git merges it alone, leaving the spec as
    accepted. Scratch target, `--dry-run` (gh: the open PR list only): main holds a.spec.html;
    branch a-flow edits its criterion (tests/fixtures/accepted/a-edited.spec.html), accepted on row
    slug a-flow. On a-flow: `branch: refused: branch a-flow is not named spec/<slug>; fix: ...`.
    Renamed spec/a-flow, main moved to an edit of the same line: `main: refused: merging origin/main
    <short> conflicts in docs/specs/a.spec.html; fix: ...`, HEAD the accepted commit, no merge in
    progress, the tree clean. Main moved instead to an edit of the spec's description, a merge git
    does alone: refused, the merge would change the spec from the accepted text, nothing merged.
    Main moved to a README edit: exit 0; HEAD's first-parent commits after the accepted one are the
    status commit and a merge whose parents are the accepted commit and main; the spec is the
    accepted text; the body states the main commit merged."""
    t = Target(s, "a-flow")
    spec = "docs/specs/a.spec.html"
    t.scratch("a-flow", {spec: fixture("a.spec.html"), "README": "r\n"})
    c = t.commit("spec edit", {spec: fixture("a-edited.spec.html")})
    t.accept(spec, "a-flow", "spec:a-flow:p::" + spec, c, acc("acc2", V2))
    overlaps(s)
    r = t.run(1, "--dry-run")
    last = r.out.splitlines()[-1]
    fix = "rename it to spec/<slug>, <slug> its review row's (git branch -m spec/<slug>), rerun"
    assert last == f"branch: refused: branch a-flow is not named spec/<slug>; fix: {fix}", r.out
    t.git("branch", "-m", "spec/a-flow")
    t.branch = "spec/a-flow"

    conflicting = fixture("a.spec.html").replace("one version", "a third version")
    tip = t.move_main({spec: conflicting})
    r = t.run(1, "--dry-run")
    want = f"main: refused: merging origin/main {tip[:12]} conflicts in {spec}; fix: {MERGE_FIX}"
    assert r.out.splitlines()[-1] == want, r.out
    assert t.git("rev-parse", "HEAD") == c
    assert s.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], want=1, cwd=t.w)
    assert t.git("status", "--porcelain", "--untracked-files=no") == ""

    described = fixture("a.spec.html").replace("Fixture spec", "Fixture spec, described")
    tip = t.move_main({spec: described})
    r = t.run(1, "--dry-run")
    want = (
        f"main: refused: merging origin/main {tip[:12]} changes {spec} from the accepted text; "
        f"fix: {MERGE_FIX}"
    )
    assert r.out.splitlines()[-1] == want, r.out
    assert t.git("rev-parse", "HEAD") == c

    tip = t.move_main({"README": "moved\n"})
    r = t.run(0, "--dry-run")
    oks(r.out, DRY)
    after = t.first_parents(c)
    assert len(after) == 2, after
    assert t.git("show", "--name-only", "--format=", after[0]) == "docs/specs/a.status.json"
    assert t.git("rev-list", "--parents", "-n1", after[1]).split()[1:] == [c, tip]
    assert t.git("diff", c, "HEAD", "--", spec) == ""
    main_line = f"Main {tip} merged in by git, no conflict; each spec file identical to the "
    assert main_line + "accepted commit." in r.out.splitlines(), r.out


def kept_row(s: Scratch) -> None:
    """The rule: a kept status row changed refuses. Main holds a.spec.html and its status file,
    acceptance-one built in PR 3; spec/a-flow, accepted at its commit, edits the criterion and
    puts that row back to planned. `--dry-run`: `status: refused: kept rows acceptance-one
    differ from origin/main's docs/specs/a.status.json; fix: ...`, the status file restored (the
    tree clean), no commit."""
    t = Target(s, "spec/a-flow")
    spec, status = "docs/specs/a.spec.html", "docs/specs/a.status.json"
    t.scratch("spec/a-flow", {spec: fixture("a.spec.html")})
    first = t.git("rev-parse", "HEAD")

    def row(state: str, pr: int | None) -> str:
        criteria = {"acceptance-one": {"status": state, "pr": pr}}
        return json.dumps({"spec": "a.spec.html", "accepted_commit": first, "criteria": criteria})

    t.git("checkout", "-q", "main")
    t.commit("status", {status: row("built", 3)})
    t.git("push", "-q", "origin", "main")
    t.git("checkout", "-q", "spec/a-flow")
    t.git("merge", "-q", "--ff-only", "main")
    c = t.commit("revision", {spec: fixture("a-edited.spec.html"), status: row("planned", None)})
    t.accept(spec, "a-flow", "spec:a-flow:p::" + spec, c, acc("acc2", V2))
    overlaps(s)
    r = t.run(1, "--dry-run")
    last = r.out.splitlines()[-1]
    assert last.startswith(
        f"status: refused: kept rows acceptance-one differ from origin/main's {status}; fix: "
    ), r.out
    assert t.git("status", "--porcelain", "--untracked-files=no") == ""
    assert t.git("rev-parse", "HEAD") == c


def several(s: Scratch) -> None:
    """The rule: several specs at once, one acceptance line per distinct acceptance. spec/two
    adds a.spec.html and b.spec.html (a-edited's text), each accepted on its own row of slug two.
    `--dry-run`: exit 0, the body's acceptance lines the two rows', once each, a criteria line
    per spec; one commit after the accepted one, adding both status files alone, its subject
    `spec status: two accepted at <short>, 2 new criteria planned`."""
    t = Target(s, "spec/two")
    a, b = "docs/specs/a.spec.html", "docs/specs/b.spec.html"
    t.scratch("spec/two", {"README": "r\n"})
    c = t.commit("specs", {a: fixture("a.spec.html"), b: fixture("a-edited.spec.html")})
    t.accept(a, "two", "spec:two:p::" + a, c, acc("acc1", V1))
    t.accept(b, "two", "spec:two:p::" + b, c, acc("acc2", V2))
    overlaps(s)
    r = t.run(0, "--dry-run")
    body = r.out.split("the PR body:\n")[1].splitlines()
    on = 'Spec acceptance: owner "Accept spec" on the review page (2026-11-25T16:41:00.000Z), id'
    assert body[:2] == [f"{on} spec:two:p::{a}, commit {c}.", f"{on} spec:two:p::{b}, commit {c}."]
    assert [x.split(":")[1] for x in body[2:4]] == [" a", " b"], body
    assert t.first_parents(c) == [t.git("rev-parse", "HEAD")]
    assert t.git("show", "--name-only", "--format=", "HEAD").split() == [
        "docs/specs/a.status.json",
        "docs/specs/b.status.json",
    ]
    want = f"spec status: two accepted at {c[:8]}, 2 new criteria planned"
    assert t.git("log", "-1", "--format=%s") == want


def page(*criteria: str) -> str:
    """A spec page holding CRITERIA (id: text, as `id|text`), every meta Spec Chat's served page
    would add already in it, so the version its review events record is the SHA-256 of these
    bytes (scripts/octo-feather-accepted served_version, pinned by tests/accepted.sh)."""
    rows = "".join(
        f'<p data-acceptance-criterion data-anchor="{c.split("|")[0]}">{c.split("|")[1]}</p>\n'
        for c in criteria
    )
    meta = "".join(
        f'<meta {k}="{n}" content="{"article" if n == "og:type" else "B"}">\n'
        for k, n in (
            ("name", "description"),
            ("property", "og:type"),
            ("property", "og:title"),
            ("property", "og:description"),
        )
    )
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"{meta}<title>B</title>\n</head>\n<body>\n{rows}</body>\n</html>\n"
    )


def revised_pair(s: Scratch) -> None:
    """The rule on several specs (#1307's replay of #1270): every spec's status initialized, then
    one check; a criterion's text changed counted only when this PR changes it. Main holds
    a.spec.html and b.spec.html with their status files (one planned criterion each), then
    rewords a's criterion (a-edited, as a lane's call would). spec/two from that main adds a
    second criterion to b, both specs accepted on rows of slug two. With a stray status file
    whose spec is gone in docs/specs, `--dry-run a b`: exit 1, `status: refused: ...`, both
    status files as before (the tree clean), no commit. Without it: exit 0; a's line `added
    none; removed none; criterion text changed none; 1 kept unchanged`, b's `added
    acceptance-two; removed none; criterion text changed none; 1 kept unchanged`; one commit
    after the accepted one, both status files alone."""
    t = Target(s, "spec/two")
    a, b = "docs/specs/a.spec.html", "docs/specs/b.spec.html"
    one, two = "acceptance-one|Then it is one.", "acceptance-two|Then it is two."
    t.scratch("spec/two", {a: fixture("a.spec.html"), b: page(one)})
    first = t.git("rev-parse", "HEAD")

    def status(name: str) -> str:
        crit = {"acceptance-one": {"status": "planned", "pr": None}}
        return json.dumps({"spec": name, "accepted_commit": first, "criteria": crit}, indent=2)

    t.git("checkout", "-q", "main")
    t.commit("status", {a.replace("spec.html", "status.json"): status("a.spec.html")})
    t.commit("status", {b.replace("spec.html", "status.json"): status("b.spec.html")})
    t.commit("a lane rewords a", {a: fixture("a-edited.spec.html")})
    t.git("push", "-q", "origin", "main")
    t.git("checkout", "-q", "spec/two")
    t.git("merge", "-q", "--ff-only", "main")
    c = t.commit("b adds acceptance-two", {b: page(one, two)})
    t.accept(a, "two", "spec:two:p::" + a, c, acc("acc1", V2))
    version = hashlib.sha256(page(one, two).encode()).hexdigest()
    t.accept(b, "two", "spec:two:p::" + b, c, acc("acc2", version))
    overlaps(s)
    stray = t.w / "docs" / "specs" / "gone.status.json"
    stray.write_text(json.dumps({"spec": "gone.spec.html", "accepted_commit": c, "criteria": {}}))
    r = t.run(1, a, b, "--dry-run")
    assert r.out.splitlines()[-1].startswith("status: refused: "), r.out
    assert t.git("status", "--porcelain", "--untracked-files=no") == ""
    assert t.git("rev-parse", "HEAD") == c
    stray.unlink()
    r = t.run(0, a, b, "--dry-run")
    lines = r.out.splitlines()
    tail = "; check passed"
    assert (
        f"status: ok docs/specs/a.status.json: added none; removed none; criterion text changed "
        f"none; 1 kept unchanged{tail}"
    ) in lines, r.out
    assert (
        f"status: ok docs/specs/b.status.json: added acceptance-two; removed none; criterion text "
        f"changed none; 1 kept unchanged{tail}"
    ) in lines, r.out
    assert t.first_parents(c) == [t.git("rev-parse", "HEAD")]
    assert t.git("show", "--name-only", "--format=", "HEAD").split() == [
        "docs/specs/a.status.json",
        "docs/specs/b.status.json",
    ]


def prior_counts(s: Scratch) -> None:
    """issue-lifecycle#acceptance-status-prior-init and #acceptance-spec-pr-prior-counts: a spec
    already on main with no status file there. Main holds b.spec.html, criteria one, two, three;
    spec/prior rewords two and adds four, accepted on a row of slug prior. `--dry-run`: exit 0;
    the one commit after the accepted one adds docs/specs/b.status.json alone: one and three
    prior, two and four planned, its prior_at main's commit; its subject `spec status: prior
    accepted at <short>, 1 new and 1 changed planned, 2 prior`; the body's criteria line counts
    them apart and lists only four and two."""
    t = Target(s, "spec/prior")
    b = "docs/specs/b.spec.html"
    one, three = "acceptance-one|Then it is one.", "acceptance-three|Then it is three."
    t.scratch("spec/prior", {b: page(one, "acceptance-two|Then it is two.", three)})
    main_at = t.git("rev-parse", "HEAD")
    now = page(one, "acceptance-two|Then it is two, reworded.", three, "acceptance-four|Four.")
    c = t.commit("reword two, add four", {b: now})
    version = hashlib.sha256(now.encode()).hexdigest()
    t.accept(b, "prior", "spec:prior:p::" + b, c, acc("acc1", version))
    overlaps(s)
    r = t.run(0, "--dry-run")
    oks(r.out, DRY)
    status = json.loads((t.w / "docs" / "specs" / "b.status.json").read_text())
    assert status["prior_at"] == main_at, status
    assert status["criteria"] == {
        "acceptance-one": {"status": "prior", "pr": None},
        "acceptance-two": {"status": "planned", "pr": None},
        "acceptance-three": {"status": "prior", "pr": None},
        "acceptance-four": {"status": "planned", "pr": None},
    }, status
    assert t.first_parents(c) == [t.git("rev-parse", "HEAD")]
    assert t.git("show", "--name-only", "--format=", "HEAD") == "docs/specs/b.status.json"
    want = f"spec status: prior accepted at {c[:8]}, 1 new and 1 changed planned, 2 prior"
    assert t.git("log", "-1", "--format=%s") == want
    body = r.out.split("the PR body:\n")[1].splitlines()
    assert body[1] == (
        "Criteria: b: 1 new and 1 changed planned (acceptance-four, acceptance-two); 2 prior; "
        "0 existing rows kept as they were (0 built); removed: none."
    ), body


def prior_revision(s: Scratch) -> None:
    """issue-lifecycle#acceptance-status-prior-revision through the spec PR: main holds b.spec.html
    (criteria one, two) and its status file, both prior, prior_at main's spec commit; spec/rev
    rewords two, accepted on a row of slug rev. `--dry-run`: exit 0 (the prior row's demotion is
    the one kept-row change allowed); the status commit holds one prior, two planned with pr
    null, prior_at unmoved; subject `spec status: rev accepted at <short>, 1 changed criterion
    planned, 1 prior`; the body's criteria line lists acceptance-two alone. A kept row changed
    otherwise still refuses (kept_row)."""
    t = Target(s, "spec/rev")
    b, st = "docs/specs/b.spec.html", "docs/specs/b.status.json"
    one = "acceptance-one|Then it is one."
    t.scratch("spec/rev", {b: page(one, "acceptance-two|Then it is two.")})
    at = t.git("rev-parse", "HEAD")
    prior = {"status": "prior", "pr": None}
    crit = {"acceptance-one": prior, "acceptance-two": prior}
    t.git("checkout", "-q", "main")
    data = {"spec": "b.spec.html", "accepted_commit": at, "prior_at": at, "criteria": crit}
    t.commit("status", {st: json.dumps(data, indent=2) + "\n"})
    t.git("push", "-q", "origin", "main")
    t.git("checkout", "-q", "spec/rev")
    t.git("merge", "-q", "--ff-only", "main")
    now = page(one, "acceptance-two|Then it is two, reworded.")
    c = t.commit("reword two", {b: now})
    t.accept(b, "rev", "spec:rev:p::" + b, c, acc("acc1", hashlib.sha256(now.encode()).hexdigest()))
    overlaps(s)
    r = t.run(0, "--dry-run")
    oks(r.out, DRY)
    status = json.loads((t.w / st).read_text())
    assert status["prior_at"] == at, status
    assert status["criteria"] == {
        "acceptance-one": {"status": "prior", "pr": None},
        "acceptance-two": {"status": "planned", "pr": None},
    }, status
    assert t.first_parents(c) == [t.git("rev-parse", "HEAD")]
    want = f"spec status: rev accepted at {c[:8]}, 1 changed criterion planned, 1 prior"
    assert t.git("log", "-1", "--format=%s") == want
    body = r.out.split("the PR body:\n")[1].splitlines()
    assert body[1] == (
        "Criteria: b: 0 new and 1 changed planned (acceptance-two); 1 prior; "
        "2 existing rows kept as they were (0 built); removed: none."
    ), body


LIVE_PAGES = [f"docs/specs/p{i:02}.spec.html" for i in range(1, 20)]
MOCKUPS = "docs/specs/mockups.spec.html"
TEST_FIX = "tests/test_directions.sh"
SKILL = "skills/live-loop/SKILL.md"
LIVE_LOOP = FIXTURES / "spec-pr" / "build_live_loop.py"


def live_loop(t: Target) -> tuple[str, str, str, str]:
    """Spec Chat #25's shape (0xTomDaniel/spec-chat#25, issue #1545) on spec/live-loop, built by
    its one fixture, tests/fixtures/spec-pr/build_live_loop.py, as T's origin, clone and Spec Chat
    state: main holds the test and README; commit A adds 19 pages, the mockups page and the
    live-loop skill text, the 19 pages accepted at A on their rows; A+1 adds a criterion to
    mockups, accepted at A+1 on its row; then a test fix following the spec and a commit holding
    back the skill text. (A, A+1, the test fix, the hold.)"""
    said = t.s.run([str(LIVE_LOOP), str(t.s.root)]).out.splitlines()[0].split()
    a, a1 = said[2], said[6]
    return a, a1, t.git("rev-parse", "HEAD~1"), t.git("rev-parse", "HEAD")


LIVE_TAPE = RECORDINGS / "spec-pr-live-loop.json"
LIVE_NOTES = "Build notes (the shaper's, not spec text): the live-loop fixture of #1613.\n"
LIVE_PR = "https://github.com/0xTomDaniel/octo-feather-realcase/pull/90"


def publish(t: Target, extra: tuple[str, ...] = ()) -> tuple[Ran, list[str]]:
    """The live-loop branch in T published as recorded (evidence/gh1612-pages/record-live-loop-pr:
    the command run for real on 0xTomDaniel/octo-feather-realcase, PR #90 based on its
    live-loop-base): `octo-feather-spec-pr --notes notes.md`, gh replaying that tape, its ci step
    answered by the no-workflows recording as no_ci's (the fixture has no workflow: the recorded
    run found none and refused after its wait), each of EXTRA's requests answered once first by
    the tape's own recording (an earlier run's read). The run and the body gh pr create sent."""
    tape = json.loads(LIVE_TAPE.read_text())
    first = [next(r for r in tape if r["request"] == x) for x in extra]
    kept = [r for r in tape if not str(r["request"]).startswith((WORKFLOWS, "run "))]
    t.s.gh.store("tape.json", first + kept + json.loads(NO_CI.read_text()))
    # the recording's identity and dates: the status commit the command makes is the recorded head
    date = "1796700000 +0000"
    t.identity(AUTHOR=f"t\nt@example.com\n{date}", COMMITTER=f"t\nt@example.com\n{date}")
    (t.s.root / "live-notes.md").write_text(LIVE_NOTES)
    r = t.run(0, "--notes", str(t.s.root / "live-notes.md"))
    oks(r.out, STEPS)
    made = [x for x in t.s.gh.log() if x.startswith("pr create ")]
    assert len(made) == 1, t.s.gh.log()
    assert made[0].startswith("pr create --base live-loop-base --head spec/live-loop "), made
    sent = json.loads(made[0].split(" --body-file ", 1)[1])
    return r, sent.splitlines()


def pages_accepted(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-page-accepted on Spec Chat #25's shape (live_loop): 19
    pages accepted at A, mockups at A+1, each on its own row at its real base, published (publish:
    the recorded realcase PR #90). Exit 0, every step ok in order; the pr line names #90, opened,
    open, ready, at HEAD, body as written; origin's spec/live-loop reads HEAD, the head the
    recording's PR read; each page at HEAD as at its own accepted commit; each status file's
    accepted_commit its spec's own (A for the 19, A+1 for mockups); one commit after the last,
    the status files alone, its subject naming both commits; the body gh pr create sent cites each
    acceptance with its commit, 19 at A and one at A+1; the only gh writes that pr create. The
    registry is byte-for-byte as the fixture wrote it: no row registered again."""
    t = Target(s, "spec/live-loop")
    a, a1, _, hold = live_loop(t)
    registry = t.state / "spec-chat" / "hosting" / "default" / "registry.toml"
    rows = registry.read_bytes()
    r, body = publish(t)
    head = t.git("rev-parse", "HEAD")
    pr = f"pr: ok #90 {LIVE_PR} (opened; open, ready, head {head[:12]}, body as written)"
    assert pr in r.out.splitlines(), r.out
    assert f"refs/heads/spec/live-loop {head}" in t.on_origin(), t.on_origin()
    viewed = [x for x in json.loads(LIVE_TAPE.read_text()) if x["request"].startswith("pr view ")]
    assert json.loads(viewed[-1]["out"])["headRefOid"] == head, viewed[-1]["out"]
    pages = {**dict.fromkeys(LIVE_PAGES, a), MOCKUPS: a1}
    for p, c in pages.items():
        assert t.git("diff", c, "HEAD", "--", p) == "", p
        status = json.loads((t.w / p.replace(".spec.html", ".status.json")).read_text())
        assert status["accepted_commit"] == c, (p, status)
    assert t.first_parents(hold) == [head]
    files = t.git("show", "--name-only", "--format=", "HEAD").split()
    assert files == sorted(p.replace(".spec.html", ".status.json") for p in pages), files
    want = f"spec status: live-loop accepted at {a[:8]}, {a1[:8]}, 21 new criteria planned"
    assert t.git("log", "-1", "--format=%s") == want
    cited = [x for x in body if x.startswith("Spec acceptance: ")]
    assert len(cited) == len(pages), body
    for p, c in pages.items():
        assert any(f"id spec:live-loop:p::{p}, commit {c}." in x for x in cited), (p, body)
    writes = [x for x in s.gh.log() if x.startswith(WRITES)]
    assert [x.split(" --")[0] for x in writes] == ["pr create"], writes
    assert registry.read_bytes() == rows, "a review row was registered again"


def other_commit(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-other-commit on Spec Chat #25's shape (live_loop), whose
    test fix and skill hold follow both acceptances. First a commit changing mockups away from its
    accepted text: exit 1, `spec: refused: docs/specs/mockups.spec.html in HEAD differs from its
    accepted commit <A+1>`, its fix restoring the accepted text (git checkout <A+1>), nothing
    committed, nothing pushed; that fix's checkout gives mockups its accepted bytes again. Then the
    branch without that edit, published (publish: the recorded realcase PR #90): exit 0, origin's
    spec/live-loop at HEAD, every page as accepted, and the body gh pr create sent names each
    commit after an acceptance that is no page's own with the files it changes, oldest first: the
    test fix (tests/test_directions.sh) and the skill hold (skills/live-loop/SKILL.md), then the
    notes."""
    t = Target(s, "spec/live-loop")
    a, a1, fix, hold = live_loop(t)
    edited = t.commit("mockups edited after its Accept", {MOCKUPS: page("acceptance-x|Then x.")})
    s.gh.store(
        "tape.json", [r for r in json.loads(LIVE_TAPE.read_text()) if r["request"] == OVERLAP]
    )
    r = t.run(1, "--notes", str(t.notes))
    last = r.out.splitlines()[-1]
    want = f"spec: refused: {MOCKUPS} in HEAD differs from its accepted commit {a1[:12]}"
    assert last.startswith(want), r.out
    assert f"git checkout {a1[:12]} -- {MOCKUPS}" in last.split("; fix: ", 1)[1], r.out
    assert t.git("rev-parse", "HEAD") == edited
    assert "refs/heads/spec/live-loop" not in t.on_origin(), t.on_origin()
    t.git("checkout", a1[:12], "--", MOCKUPS)
    assert t.git("diff", a1, "--", MOCKUPS) == "", "the fix lost the accepted mockups"
    t.git("reset", "-q", "--hard", hold)
    r, body = publish(t, (OVERLAP,))
    head = t.git("rev-parse", "HEAD")
    assert f"refs/heads/spec/live-loop {head}" in t.on_origin(), t.on_origin()
    for p, c in {**dict.fromkeys(LIVE_PAGES, a), MOCKUPS: a1}.items():
        assert t.git("diff", c, "HEAD", "--", p) == "", p
    named = [x for x in body if x.startswith("Commit ")]
    tail = "; every page stays as accepted."
    assert named == [
        f"Commit {fix} after the acceptance at {a1}, no page's own, changes {TEST_FIX}{tail}",
        f"Commit {hold} after the acceptance at {a1}, no page's own, changes {SKILL}{tail}",
    ], body
    assert body[-1] == LIVE_NOTES.rstrip("\n"), body


class Realcase(Target):
    """A realcase demo's target in S: origin from the bundle, its main the one DEMO found, the
    clone on DEMO's branch at the accepted commit, the owner's Accept as the demo's, the demo's
    commit identity and dates, gh replaying TAPE."""

    def __init__(self, s: Scratch, demo: Demo, tape: list[dict[str, object]]) -> None:
        super().__init__(s, demo.branch)
        s.git(s.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        s.git(self.origin, "fetch", "-q", str(demo.bundle), "refs/*:refs/*")
        self.main = s.git(self.origin, "rev-parse", demo.main)
        s.git(self.origin, "update-ref", "refs/heads/main", self.main)
        s.git(self.origin, "update-ref", f"refs/heads/{demo.branch}", f"{demo.start}^{{commit}}")
        s.run(["git", "clone", "-q", "-b", demo.branch, str(self.origin), str(self.w)])
        self.git("remote", "set-head", "origin", "main")
        self.accepted = demo.row["base"]
        self.args = demo.args
        self.published = s.git(self.origin, "rev-parse", f"{demo.published}^{{commit}}")
        who = "--format=%an%n%ae%n%ad%n%cn%n%ce%n%cd"
        said = s.git(self.origin, "log", "-1", who, "--date=raw", self.published)
        a = said.split("\n")
        self.identity(AUTHOR="\n".join(a[:3]), COMMITTER="\n".join(a[3:]))
        assert s.git(self.origin, "rev-parse", f"{demo.branch}~0") != "", demo.branch
        self.accept(demo.spec, demo.row["slug"], demo.row["id"], demo.row["base"], demo.handoff)
        self.notes.write_text(demo.notes)
        s.gh.store("tape.json", tape)

    def pr_create(self) -> str:
        """The logged `pr create` call."""
        made = [x for x in self.s.gh.log() if x.startswith("pr create ")]
        assert len(made) == 1, self.s.gh.log()
        return made[0]

    def pr_body(self) -> str:
        """The body the logged `pr create` sent (its `--body-file -` text)."""
        return json.loads(self.pr_create().split(" --body-file ", 1)[1])

    def go(self) -> Ran:
        """The demo's command: `octo-feather-spec-pr [SPEC] --notes notes.md`."""
        return self.run(0, *self.args, "--notes", str(self.notes))

    def writes(self, since: int = 0) -> list[str]:
        """The gh calls from the SINCEth on that change GitHub (each, as the log keeps it)."""
        return [x for x in self.s.gh.log()[since:] if x.startswith(WRITES)]

    def parents(self, rev: str) -> list[str]:
        return self.git("rev-list", "--parents", "-n1", rev).split()[1:]


def rerun(w: Realcase, head: str) -> None:
    """A second run exits 0 and changes nothing: same HEAD and origin, no gh write."""
    n = len(w.s.gh.log())
    again = w.go()
    oks(again.out, STEPS)
    assert w.git("rev-parse", "HEAD") == head, "the rerun moved HEAD"
    assert f"refs/heads/{w.branch} {head}" in w.on_origin(), w.on_origin()
    assert not [x for x in w.s.gh.log()[n:] if x.startswith(WRITES)], w.s.gh.log()[n:]


def spec_pr(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr, the overlap, the CI read and the rerun, on the realcase
    demo of a new spec whose main moved after its Accept (gh: its real answers; PR #73), SPEC named.
    `--notes` exits 0, every step ok in order. Then, part by part: (a) a pull request from
    spec/<slug>: gh pr create sent --head spec/gh275-demo, the pr line names the PR's URL, origin's
    spec/gh275-demo reads HEAD; (b) the commits after the accepted one, HEAD's first-parent line,
    are two: HEAD, the demo's status commit to the byte (the bundle's tag published-demo), adding
    docs/specs/gh275-demo.status.json alone, every criterion planned, and (c) under it a merge whose
    parents are the accepted commit and the main origin held, the spec at HEAD and at the merge the
    accepted text; (d) the body gh pr create sent cites the Accept's id and the accepted commit,
    then the notes verbatim; (e) no lane parent issue while it is open: no gh call of the run writes
    an issue (every call recorded, none `issue ...` nor an api write). The first line prints #44's
    trial merge, a conflict on the spec, and the body carries every open PR's result; never acted
    on: no gh write names #44, origin's refs/pull/44/head unchanged. The ci lines print each run on
    the head with its URL and state. A rerun changes nothing. The demo's first run list on the head
    found no run yet: its replay waits one 10 s step."""
    w = Realcase(s, NEW, json.loads(NEW.tape.read_text()))
    pull = s.git(w.origin, "rev-parse", "refs/pull/44/head")
    r = w.go()
    oks(r.out, STEPS)
    head = w.git("rev-parse", "HEAD")
    # Then part (a), a pull request from spec/<slug>
    assert w.pr_create().startswith("pr create --base main --head spec/gh275-demo "), w.pr_create()
    pr = "pr: ok #73 https://github.com/0xTomDaniel/octo-feather-realcase/pull/73 (opened; "
    assert any(x.startswith(pr) for x in r.out.splitlines()), r.out
    assert f"refs/heads/spec/gh275-demo {head}" in w.on_origin(), w.on_origin()
    # Then part (b), the status commit, every criterion planned
    assert head == w.published, f"HEAD {head}, the demo pushed {w.published}"
    after = w.git("rev-list", "--first-parent", f"{w.accepted}..HEAD").split()
    assert len(after) == 2, after
    assert after[0] == head, after
    assert w.git("show", "--name-only", "--format=", head) == STATUS
    data = json.loads((w.w / STATUS).read_text())
    assert data["accepted_commit"] == w.accepted, data
    assert set(data["criteria"]) == {"acceptance-greet-default", "acceptance-greet-name"}, data
    assert {v["status"] for v in data["criteria"].values()} == {"planned"}, data
    # Then part (c), the merge of main, the spec as accepted
    assert w.main == "ff9a78a5741d3f64bcac7f1a99206724ad41ff5c", w.main
    assert w.parents(after[1]) == [w.accepted, w.main], w.parents(after[1])
    assert w.git("diff", w.accepted, "HEAD", "--", SPEC) == ""
    assert w.git("diff", w.accepted, after[1], "--", SPEC) == ""
    # Then part (d), the body cites the acceptance id and commit
    body = w.pr_body()
    assert f"id {NEW.row['id']}, commit {w.accepted}." in body.splitlines()[0], body
    assert body.endswith("\n\n" + NEW.notes), body
    # Then part (e), no issue written
    calls = s.gh.log()
    assert not [x for x in calls if x.startswith(("issue ", "api -X"))], calls
    ci = [x for x in r.out.splitlines() if x.startswith("ci: ok ")]
    assert ci, r.out
    for x in ci:
        state, url = x.split(") ", 1)[1].rsplit(" ", 1)
        assert state.split(" ")[0] in ("running", "passed", "failed"), x
        assert url.startswith(RUNS), x
    assert r.out.splitlines()[0] == f"overlap: ok {CONFLICT}", r.out
    assert r.out.splitlines()[-1] == nxt(w, 73), r.out
    line = (
        f"Open PRs on the same specs: #44 (gh275-other) conflicts in {SPEC}; "
        "#58 (spec/gh275-demo-rev) clean."
    )
    assert line in body.splitlines(), body
    assert not [x for x in w.writes() if " 44" in x], w.writes()
    assert s.git(w.origin, "rev-parse", "refs/pull/44/head") == pull
    rerun(w, head)


def revision(s: Scratch) -> None:
    """The rule on a revision whose status is on main, main moved after its Accept: the realcase
    demo on spec/gh275-demo-rev (PR #58, open at another body; gh: its real answers), accepted
    on its own slug's row at c2703023 while the spec's other row, gh275-demo, holds a later
    Accept. Main then held PR #73's merge, the spec's status file. `--notes` exits 0, each step
    ok: the acceptance is c2703023's row; main cac4997b merged in by git; the status line prints
    added acceptance-greet-json, criterion text changed acceptance-greet-name, 2 kept unchanged;
    the two kept rows read as on main; HEAD is the demo's status commit to the byte over a merge
    of that main; #58's body updated (`gh pr edit 58`, no `gh pr create`, the pr line saying so):
    one acceptance line, its main merge line, the notes. Its run list found the run GitHub
    already had on that head (#1487 re-recorded it at the first recording's dates, so the same
    commits): no wait."""
    w = Realcase(s, REVISION, json.loads(REVISION.tape.read_text()))
    r = w.go()
    oks(r.out, STEPS)
    lines = r.out.splitlines()
    assert any(x.startswith(f"accepted: ok {SPEC} at c27030238da2 ") for x in lines), r.out
    assert w.main == "cac4997b24046ce9d00fa447f54df4faad55d623", w.main
    merged = (
        "main: ok origin/main cac4997b2404 merged in by git, no conflict; each spec as accepted"
    )
    assert merged in lines, r.out
    assert (
        f"status: ok {STATUS}: added acceptance-greet-json; removed none; criterion text "
        "changed acceptance-greet-name; 2 kept unchanged; check passed"
    ) in lines, r.out
    head = w.git("rev-parse", "HEAD")
    assert head == w.published, f"HEAD {head}, the demo pushed {w.published}"
    after = w.git("rev-list", "--first-parent", f"{w.accepted}..HEAD").split()
    assert len(after) == 2, after
    assert after[0] == head, after
    assert w.parents(after[1]) == [w.accepted, w.main]
    on_main = json.loads(w.git("show", f"origin/main:{STATUS}"))["criteria"]
    now = json.loads((w.w / STATUS).read_text())["criteria"]
    assert list(on_main) == ["acceptance-greet-default", "acceptance-greet-name"], on_main
    assert {i: now[i] for i in on_main} == on_main, now
    assert now["acceptance-greet-json"] == {"status": "planned", "pr": None}, now
    edits = [x for x in w.writes() if x.startswith("pr edit 58 --body-file ")]
    assert len(edits) == len(w.writes()) == 1, w.writes()
    assert any(x.startswith("pr: ok #58 ") and "(already open, body updated; " in x for x in lines)
    body = json.loads(edits[0].split(" --body-file ", 1)[1]).splitlines()
    assert sum(x.startswith("Spec acceptance: ") for x in body) == 1, body
    assert f"id {REVISION.row['id']}, commit {w.accepted}." in body[0], body
    assert (
        f"Main {w.main} merged in by git, no conflict; each spec file identical to the "
        "accepted commit."
    ) in body, body


def status_push(s: Scratch) -> None:
    """The rule's skipped check (owner ruling 2026-11-25 on #275), on the realcase demo: #58 open,
    its base gh275-ci (the kit's scope job), its branch at its merge of main (push-base). The run
    commits the status, pushes it (a status-only push), reads #58 again until GitHub shows the
    pushed head (the demo's first view read the old head: one 10 s step) and reads its run still
    running: no close or reopen, the ci line running, then the next step's line. Its rerun
    changes no commit (already there) nor the body, finds the check job skipped on that run (the
    jobs read): one `gh pr close 58` then one `gh pr reopen 58`, one printed line naming the job
    and the run, then the runs read again and the new run printed, passed, then the next line.
    No `gh pr create` in either; #44's conflict printed by both."""
    w = Realcase(s, PUSHED, json.loads(STATUS_PUSH.read_text()))
    r = w.go()
    oks(r.out, STEPS)
    head = w.git("rev-parse", "HEAD")
    assert head == w.published, f"HEAD {head}, the demo pushed {w.published}"
    assert w.git("show", "--name-only", "--format=", head) == STATUS
    assert f"push: ok origin/spec/gh275-demo-rev at {head[:12]} (pushed)" in r.out.splitlines()
    assert w.writes() == [], w.writes()
    assert r.out.splitlines()[-2:] == [
        f"ci: ok check (pull_request) running {RUNS}47546714451",
        nxt(w, 58),
    ]
    assert s.gh.log().count("pr view 58 --json number,url,headRefOid,body,isDraft,state") == 2
    n = len(s.gh.log())
    again = w.go()
    oks(again.out, STEPS)
    assert w.git("rev-parse", "HEAD") == head, "the rerun moved HEAD"
    lines = again.out.splitlines()
    assert f"push: ok origin/spec/gh275-demo-rev at {head[:12]} (already there)" in lines
    assert [x.split(" --")[0] for x in w.writes(n)] == ["pr close 58", "pr reopen 58"]
    log = s.gh.log()
    at = log.index("pr close 58")
    assert log[at - 1] == "run view 47546714451 --json jobs", log
    assert log[at + 2].startswith("run list --commit "), log
    shut = [x for x in lines if "closed and reopened" in x]
    assert shut == [f"ci: ok #58 closed and reopened: job check skipped on check {RUNS}47546714451"]
    passed = f"ci: ok check (pull_request) passed {RUNS}47546841373"
    assert lines[-2:] == [passed, nxt(w, 58)], again.out
    for out in (r.out, again.out):
        assert f"overlap: ok {CONFLICT}" in out.splitlines(), out
    assert not [x for x in s.gh.log() if x.startswith("pr create")], s.gh.log()


def no_ci(s: Scratch) -> None:
    """The rule (owner ruling 2026-11-25 on #275): a target with no workflow prints that it has
    none and exits 0. The new-spec demo's answers up to the CI read, then GitHub's workflow list
    of a repo with no .github/workflows (octocat/Hello-World: only GitHub's dynamic Copilot ones,
    recorded unmodified): `ci: ok none in 0xTomDaniel/octo-feather-realcase: ...`, then the
    last line, the next step naming #73's supervisor; no run list read."""
    tape = [
        r
        for r in json.loads(NEW.tape.read_text())
        if not str(r["request"]).startswith((WORKFLOWS, "run ", "pr close", "pr reopen"))
    ]
    w = Realcase(s, NEW, tape + json.loads(NO_CI.read_text()))
    r = w.go()
    oks(r.out, STEPS)
    last, after = r.out.splitlines()[-2:]
    assert last.startswith("ci: ok none in 0xTomDaniel/octo-feather-realcase: "), r.out
    assert after == nxt(w, 73), r.out
    assert not [x for x in s.gh.log() if x.startswith("run list")], s.gh.log()


PROTO_SPEC = "docs/specs/gh1459-demo.spec.html"
PROTO_STATUS = "docs/specs/gh1459-demo.status.json"
PROTOTYPED = RECORDINGS / "spec-pr-prototype.json"
# The realcase repository's merge commit setting, allowed, as the kickoff check reads it on a
# candidate (scripts/octo-feather-accepted --help, Merge mode; #1464): recorded after the demo.
MERGE_ALLOWED = RECORDINGS / "merge-mode-allowed.json"
# The prototype's files across both freezes: the accepted (second) candidate's two, and the one
# its first candidate added that the second freeze withdrew.
PROTO_FILES = ("realcase/app/greet.py", "realcase/app/test_greet.sh")
WITHDRAWN = "realcase/app/notes.txt"
PROTOTYPE = Demo(
    "spec/gh1459-demo",
    "main-before",
    "published",
    {
        "id": f"spec:gh1459-demo:octo-feather-realcase::{PROTO_SPEC}",
        "slug": "gh1459-demo",
        "base": "50429368a030ad7ef48fd948591bfe614215562e",
    },
    (
        "1796492000000000000-handoff-hgh1459demo1.json",
        (
            '{"id": "hgh1459demo1", "event": "handoff", "anchorId": "", "target": null, '
            f'"quote": null, "text": "batch from http", "actor": "{SIDE}", '
            '"createdAt": "2026-12-04T17:31:00.000Z", "schemaVersion": 1, "version": '
            '"8d88720df59f8c9808eb5e2f433576ea331fe9d1893ed79501668b98e8aff461"}'
        ),
    ),
    "Build notes (the shaper's, not spec text): the prototype demo of lane gh1459, #1461.\n"
    "One lane owns the prototype: it promotes it first.\n",
    PROTOTYPED,
    "accepted",
    (),
    RECORDINGS / "prototype-realcase.bundle",
    PROTO_SPEC,
)


def recorded(tape: Path, request: str) -> object:
    """The answer TAPE recorded for REQUEST, parsed."""
    return json.loads(
        next(r["out"] for r in json.loads(tape.read_text()) if r["request"] == request)
    )


def prototype(s: Scratch) -> None:
    """prototyping#acceptance-spec-pr-artifacts on the realcase demo (#1461): spec/gh1459-demo
    accepted at a prototype candidate after a second freeze (lane 1's layout, built with plain
    git by testkit/prototype.py: seed, candidate 1, a spec edit, the withdrawing commit,
    candidate 2), whose prototype changes code outside docs/. Its git side: testkit/recordings/
    prototype-realcase.bundle (main-before, the main the run found; accepted; published, the
    head the run pushed; merged, PR #81's merge into gh1459-proto-base, a branch at main-before;
    main, realcase main after #62 and #64); gh: the reads of the command's rerun on PR #81, its
    check passed, and the PR's files and commits, recorded before the merge
    (spec-pr-prototype.json). Re-recorded after #1506 (prior_at in the status file; the first
    demo was PR #62): this command on main-before made the head, pushed to spec/gh1459-demo, and
    #81 was opened by hand on base gh1459-proto-base with the body the command writes (capture
    records reads only), so main's later commits stay out of the run. Also the kickoff check's
    read of realcase's merge commit setting, allowed (merge-mode-allowed.json, #1464). The run
    exits 0, every step ok in order, strip after spec; HEAD is the demo's head to the byte,
    pushed; the first-parent commits after the accepted one are the status commit over the
    removing commit: one parent, the candidate; its tree the candidate's first parent's;
    trailers `Owners: none` and `Prototype-Removed: <candidate>`. The PR's files (git's
    three-dot diff, and gh's list) are the spec and its status file alone; its commits end with
    the candidate, the removing commit and the status commit; its check passed; PR #81 merged
    with a merge commit whose parents are that main and the head, its tree the spec and status
    file and none of the prototype's files, either freeze's. The body names the removing commit,
    the open PR's as is (no gh write)."""
    tape = json.loads(PROTOTYPED.read_text()) + json.loads(MERGE_ALLOWED.read_text())
    w = Realcase(s, PROTOTYPE, tape)
    r = w.go()
    oks(r.out, ("overlap", "accepted", "spec", "strip", *STEPS[3:]))
    head, c = w.git("rev-parse", "HEAD"), w.accepted
    assert head == w.published, f"HEAD {head}, the demo pushed {w.published}"
    assert f"refs/heads/spec/gh1459-demo {head}" in w.on_origin(), w.on_origin()
    after = w.git("rev-list", "--first-parent", f"{c}..HEAD").split()
    assert len(after) == 2, after
    removing = after[1]
    assert w.parents(removing) == [c], w.parents(removing)
    assert w.git("rev-parse", f"{removing}^{{tree}}") == w.git("rev-parse", f"{c}^1^{{tree}}")
    msg = w.git("log", "-1", "--format=%B", removing).splitlines()
    assert msg[-2:] == ["Owners: none", f"Prototype-Removed: {c}"], msg
    assert w.git("show", "--name-only", "--format=", head) == PROTO_STATUS
    assert sorted(w.git("diff", "--name-only", c, removing).split()) == list(PROTO_FILES)
    # the PR's files and commits: git's and gh's
    files = sorted(w.git("diff", "--name-only", f"{w.main}...{head}").split())
    assert files == [PROTO_SPEC, PROTO_STATUS], files
    pr = cast(
        "dict[str, list[dict[str, str]]]", recorded(PROTOTYPED, "pr view 81 --json files,commits")
    )
    assert sorted(f["path"] for f in pr["files"]) == files, pr["files"]
    assert [x["oid"] for x in pr["commits"]][-3:] == [c, removing, head], pr["commits"]
    ci = [x for x in r.out.splitlines() if x.startswith("ci: ok ")]
    assert ci == [f"ci: ok check (pull_request) passed {RUNS}47729031108"], r.out
    # merged with a merge commit; main's tree without the prototype
    merged = s.git(w.origin, "rev-parse", "merged^{commit}")
    assert s.git(w.origin, "rev-list", "--parents", "-n1", merged).split()[1:] == [w.main, head]
    tree = s.git(w.origin, "ls-tree", "-r", "--name-only", merged).split()
    assert not set(tree) & {*PROTO_FILES, WITHDRAWN}, tree
    assert {PROTO_SPEC, PROTO_STATUS} <= set(tree), tree
    # the body the run wrote is the open PR's (no pr edit), and names the removing commit
    assert w.writes() == [], w.writes()
    view = "pr view 81 --json number,url,headRefOid,body,isDraft,state"
    body = cast("dict[str, str]", recorded(PROTOTYPED, view))["body"]
    line = f"Prototype: candidate {c} removed by {removing} "
    assert any(x.startswith(line) for x in body.splitlines()), body


def prototype_rules(s: Scratch) -> None:
    """The strip and its checks on a scratch target (scripts/octo-feather-spec-pr --help, spec,
    strip, commit; #1461): main holds the kit's scripts/check-owner-field; spec/p seeds a.spec.html
    (no Owners field, a shaper's), freezes a prototype twice (testkit/prototype.py; the
    prototyper's commits, changing app.py and lib.py outside docs/, without the field), accepted at
    the second candidate. `--dry-run`: exit 0, strip ok (committed), commit ok with
    check-owner-field passed over the range, prototype commits and withdrawal included; HEAD's
    first-parent line after the candidate the status commit over the removing commit. Its rerun:
    strip ok, already there. Then a commit after the candidate that is not its removing commit (the
    branch reset to the candidate, a writer's edit of app.py on it): exit 1,
    `spec: refused: commit <short> after the accepted one changes app.py; fix: ...`."""
    t = Target(s, "spec/p")
    spec = "docs/specs/a.spec.html"
    t.scratch("spec/p", {"README": "r\n"})
    t.git("checkout", "-q", "main")
    (t.w / "scripts").mkdir()
    (t.w / "scripts" / "check-owner-field").symlink_to(ROOT / "scripts" / "check-owner-field")
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "check", "-m", "Owners: none")
    t.git("push", "-q", "origin", "main")
    t.git("checkout", "-q", "spec/p")
    t.git("merge", "-q", "--ff-only", "main")
    (t.w / "docs" / "specs").mkdir(parents=True)
    shutil.copy(FIXTURES / "accepted" / "a.spec.html", t.w / spec)
    t.git("add", "-A")
    t.git("commit", "-q", "-m", "spec(a): seed")
    base = t.git("rev-parse", "HEAD")

    def proto(files: dict[str, str], msg: str) -> str:
        t.git("checkout", "-q", "prototype/p")
        for path, text in files.items():
            (t.w / path).write_text(text)
        t.git("add", "-A")
        t.git("commit", "-q", "-m", msg)
        tip = t.git("rev-parse", "HEAD")
        t.git("checkout", "-q", "spec/p")
        return tip

    t.git("branch", "prototype/p", base)
    freeze(t.git, "p", base, proto({"app.py": "v1\n"}, "prototype: v1"))
    c = freeze(t.git, "p", base, proto({"app.py": "v2\n", "lib.py": "l\n"}, "prototype: v2"))
    t.accept(spec, "p", "spec:p:p::" + spec, c, acc("acc1", V1))
    overlaps(s)
    # the kickoff check's read on the candidate: realcase's answer, merge commits allowed (#1464)
    allowed = json.loads(MERGE_ALLOWED.read_text())
    s.gh.store("tape.json", json.loads((s.gh.dir / "tape.json").read_text()) + allowed * 3)
    r = t.run(0, "--dry-run")
    oks(r.out, ("overlap", "accepted", "spec", "strip", *DRY[3:]))
    assert any(x.startswith("strip: ok ") and "committed" in x for x in r.out.splitlines()), r.out
    assert "check-owner-field passed" in r.out, r.out
    after = t.first_parents(c)
    assert len(after) == 2, after
    assert t.git("rev-list", "--parents", "-n1", after[1]).split()[1:] == [c]
    assert t.git("ls-files", "app.py", "lib.py") == "", "the removing commit left prototype files"
    again = t.run(0, "--dry-run")
    assert any(
        x.startswith(f"strip: ok {after[1][:12]} ") and "already there" in x
        for x in again.out.splitlines()
    ), again.out
    t.git("reset", "-q", "--hard", c)
    writer = t.commit("writer: app.py on the candidate", {"app.py": "v3\n"})
    r = t.run(1, "--dry-run")
    want = f"spec: refused: commit {writer[:12]} after the accepted one changes app.py; fix: "
    assert r.out.splitlines()[-1].startswith(want), r.out


if __name__ == "__main__":
    main(
        dry_run,
        owner_range,
        merge_rules,
        kept_row,
        several,
        revised_pair,
        prior_counts,
        prior_revision,
        spec_pr,
        revision,
        status_push,
        no_ci,
        prototype,
        prototype_rules,
        pages_accepted,
        other_commit,
    )
