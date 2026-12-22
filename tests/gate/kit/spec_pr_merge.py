"""The scenarios of tests/gate/kit/test_spec_pr_merge.py (its items), this file their command
(testkit.main): a spec PR opened, checked and merged on the owner's Accept by
`octo-feather-spec-pr` alone, the shaper's command (#1826; issue-lifecycle #gates-merge,
#acceptance-spec-pr-merges-on-accept, -unaccepted-refused, -check-refused, -run-twice,
-post-merge, -digest, -record-closed, -record-superseded): no merge ask, no relay; the routine
runs under spec-<slug>, the owner's inbox gets the notice, and `octo-feather-lane digest` lists it.

Driven only as commands. GitHub answers only real gh's, unmodified: the realcase runs of
evidence/gh1612-accept/record-spec-pr-accept on 0xTomDaniel/octo-feather-realcase, a repository
other than the kit's, one recording list per phase in testkit/recordings/spec-pr-merge-<case>.json:
- accept: spec gh1826-accept (tests/fixtures/spec-pr/build_main_spec.py) off realcase main as
  spec-pr-merge-accept.bundle holds it; `unaccepted` a second page never accepted, refused;
  `merge` PR #118 opened and merged into main; `again` the command again, no gh call; `digest`.
- ends: gh1826-closed, whose accepted commit adds realcase/app/held.py: `held` PR #122 opened and
  refused at holds; `close` gh pr close 122; `closed` refused, #122 closed unmerged.
  gh1826-replaced: `newer-first` PR #123 opened, refused at validator (Spec Chat not linked yet);
  `close-b` closed; `open-c` PR #124 opened by hand; `newer` #123's record superseded, #124 merged.
The merge commit GitHub made is in spec-pr-merge-<case>-merged.bundle: fetched into the
director's checkout first (GitHub's objects, under refs/github/merged), so step 4 fast-forwards
it with no fetch; `again` reads origin as GitHub left it, that commit pushed to its main.

The world (World): the testkit's Herdr stand-in with the director (w9:p99) and lane gh8's
supervisor (zt2:p1, its record open on realcase), idle, under the kit's herdr-say; the state dir's
director.toml naming w9:p99; a kit install whose origin is the kit's URL; Spec Chat at the kit's
pin (check-vendored --extract spec-chat) linked as octo-feather-spec-chat links it; git's dates the
recording's, so the status commit is the recorded head; the clock at the recorded merge.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

import tomllib
from testkit import FIXTURES, HERE, ROOT, clock, kit, main

if TYPE_CHECKING:
    from testkit import Ran, Scratch

LANE = kit("octo-feather-lane")
SPEC_PR = kit("octo-feather-spec-pr")
INBOX = kit("octo-feather-inbox")
RECORDINGS = HERE / "recordings"
REPO = "0xTomDaniel/octo-feather-realcase"
ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"  # the kit's herdr-say
DIRECTOR = {"HERDR_PANE_ID": "w9:p99", "HERDR_WORKSPACE_ID": "w9"}
DATE = "1796800000 +0000"  # the recording's git dates (build_main_spec.py's)
MERGED_AT = "2026-12-18T20:46:30Z"  # the clock at #118's recorded merge: its step 1 day
NEXT_DAY = "2026-12-19T09:00:00Z"
STEPS = (
    "merged",
    "main CI",
    "kit refresh",
    "checkout",
    "coverage map",
    "stale agents",
    "tell supervisors",
    "teardown",
)


@dataclass(frozen=True)
class Recording:
    """One recorded gh call: its request line and what gh answered (testkit/gh.py's form)."""

    request: str
    out: str
    err: str
    exit: int


def tape(case: str) -> dict[str, list[Recording]]:
    """testkit/recordings/spec-pr-merge-CASE.json's phases, each recording validated once: a JSON
    object of phase lists, each recording a {request, out, err, exit, source} object."""
    raw: object = json.loads((RECORDINGS / f"spec-pr-merge-{case}.json").read_text())
    assert isinstance(raw, dict), f"spec-pr-merge-{case}.json: not an object of phases"
    out: dict[str, list[Recording]] = {}
    for phase, calls in cast("dict[str, object]", raw).items():
        assert isinstance(calls, list), f"{phase}: not a list"
        got: list[Recording] = []
        for c in cast("list[object]", calls):
            assert isinstance(c, dict), f"{phase}: a recording is no object"
            d = cast("dict[str, object]", c)
            assert set(d) == {"request", "out", "err", "exit", "source"}, f"{phase}: keys {set(d)}"
            assert all(isinstance(d[k], str) for k in ("request", "out", "err")), phase
            assert isinstance(d["exit"], int), phase
            got.append(Recording(str(d["request"]), str(d["out"]), str(d["err"]), int(d["exit"])))
        out[phase] = got
    return out


def play(s: Scratch, calls: list[Recording]) -> None:
    """S's gh answering CALLS only (testkit/gh.py, tape mode); its call log emptied."""
    s.gh.store("tape.json", [{**c.__dict__, "source": "spec-pr-merge"} for c in calls])
    (s.gh.dir / "log").write_text("")


def requests(calls: list[Recording]) -> list[str]:
    return [c.request for c in calls]


class World:
    """S made the merge's world (module docstring) for CASE's tape and bundles. Built before any
    command runs: it drops the caller's Herdr and octo-feather environment (a Herdr session, as the
    qc capture's HERDR_SESSION, moves the state dir: octo-feather-state)."""

    def __init__(self, s: Scratch, case: str) -> None:
        for k in [k for k in s.env if k.startswith(("HERDR_", "OCTO_FEATHER_"))]:
            if k != "OCTO_FEATHER_SCRATCH":
                s.env.pop(k)
        self.s, self.case, self.phases = s, case, tape(case)
        self.sc = s.root / "sc"
        caller_cache = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
        extract = [kit("check-vendored"), "--extract", "spec-chat", str(self.sc)]
        s.run(extract, env={"XDG_CACHE_HOME": caller_cache})
        self.herdr = s.root / "herdr"
        self.herdr.mkdir()
        agents = {
            p: {
                "name": n,
                "pane_id": p,
                "workspace_id": p.split(":")[0],
                "tab_id": f"{p.split(':')[0]}:t1",
                "agent_status": "idle",
                "ready_at": 0,
            }
            for p, n in (("w9:p99", "director"), ("zt2:p1", "gh8"))
        }
        (self.herdr / "agents.json").write_text(json.dumps(agents))
        install = s.root / "kit"
        s.git(s.root, "init", "-q", str(install))
        s.git(install, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather")
        dates = {
            f"GIT_{r}_{f}": v
            for r in ("AUTHOR", "COMMITTER")
            for f, v in (("NAME", "t"), ("EMAIL", "t@example.com"), ("DATE", DATE))
        }
        s.env |= {
            "FAKE_HERDR": str(self.herdr),
            "OCTO_FEATHER_KIT_INSTALL": str(install),
            "OCTO_FEATHER_CI_INTERVAL": "0",  # the CI wait's polls back to back
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
            **dates,
        }
        clock(s, MERGED_AT)

    def spec(self, slug: str, extra: str = "", *, linked: bool = True) -> Spec:
        """Spec SLUG built (build_main_spec.py, EXTRA its extra file) in its own dir, its state
        dir there (XDG_STATE_HOME), Spec Chat's validator linked into its worktree when LINKED."""
        d = self.s.root / slug
        bundle = RECORDINGS / f"spec-pr-merge-{self.case}.bundle"
        build = FIXTURES / "spec-pr" / "build_main_spec.py"
        more = [extra] if extra else []
        said = self.s.run(["python3", str(build), str(d), str(bundle), slug, *more])
        assert said.out.startswith("# S "), said.out
        t = Spec(self, d, slug)
        if linked:
            t.link()
        return t

    def told(self) -> list[str]:
        """Each prompt Herdr delivered, `<pane>\\t<text>`."""
        p = self.herdr / "prompts"
        return p.read_text().splitlines() if p.exists() else []

    def preload(self, checkout: Path) -> str:
        """GitHub's merge commit of the case fetched into CHECKOUT (refs/github/merged); it."""
        bundle = RECORDINGS / f"spec-pr-merge-{self.case}-merged.bundle"
        self.s.git(checkout, "fetch", "-q", str(bundle), "merged:refs/github/merged")
        return self.s.git(checkout, "rev-parse", "refs/github/merged")


class Spec:
    """One fixture spec of W: its dir D (origin.git, director, spec, xdg), slug and paths."""

    def __init__(self, w: World, d: Path, slug: str) -> None:
        self.w, self.s, self.d, self.slug = w, w.s, d, slug
        self.director, self.worktree = d / "director", d / "spec"
        self.top = d / "xdg" / "octo-feather"
        self.records = self.top / "spec-prs"
        self.env = {"XDG_STATE_HOME": str(d / "xdg")}
        (self.top / "lanes").mkdir(parents=True)
        (self.top / "director.toml").write_text('pane = "w9:p99"\n')
        (self.top / "lanes" / "gh8.toml").write_text(
            f'supervisor = "zt2:p1"\nrepository = "{REPO}"\nissue = "gh8"\ngoal = "g"\n'
            'started_at = "2026-12-08T00:00:00Z"\n'
        )

    def link(self) -> None:
        """Spec Chat's shape skill linked into the worktree, ignored (octo-feather-spec-chat)."""
        skills = self.worktree / ".agents" / "skills"
        skills.mkdir(parents=True, exist_ok=True)
        (skills / "spec-chat-shape").symlink_to(self.w.sc / "skill" / "shape-spec")
        git_path = ["rev-parse", "--path-format=absolute", "--git-path", "info/exclude"]
        with Path(self.s.git(self.worktree, *git_path)).open("a") as f:
            f.write("/.agents/skills/spec-chat-shape\n")

    def spec_pr(self, *args: str, want: int = 0) -> Ran:
        """`octo-feather-spec-pr ARGS` in the spec worktree, as the shaper runs it, exit WANT."""
        return self.s.run([SPEC_PR, *args], want=want, cwd=self.worktree, env=self.env)

    def lane(self, *args: str, want: int = 0) -> Ran:
        """`octo-feather-lane ARGS` in the director's checkout, in the director's pane."""
        return self.s.run([LANE, *args], want=want, cwd=self.director, env=self.env | DIRECTOR)

    def inbox(self) -> str:
        """`octo-feather-inbox list` as the owner reads it."""
        return self.s.run([INBOX, "list"], cwd=self.director, env=self.env).out

    def record(self, name: str) -> dict[str, object]:
        return tomllib.loads((self.records / name).read_text())


def ran_routine(t: Spec, r: Ran, pr: int, m: str) -> None:
    """R, the command's routine for spec PR PR merged as M, ended: every step ok (step 5's word
    skipped: no fast-map recipe), main CI read on M, gh8's supervisor told main moved from the
    routine of spec PR SLUG, the record archived and the director told the end, once."""
    for n, name in enumerate(STEPS, 1):
        word = "skipped" if n == 5 else "ok"
        assert any(x.startswith(f"step {n} {name}: {word}: ") for x in r.out.splitlines()), r.out
    assert f"step 2 main CI: ok: 1 push run on {m[:12]} concluded success: " in r.out, r.out
    archived = t.records / "archive" / f"{t.slug}-{pr}.toml"
    assert f"step 8 teardown: ok: spec PR {t.slug}: record archived to {archived}; " in r.out
    assert t.record(f"archive/{t.slug}-{pr}.toml")["reason"] == "merged"
    assert not (t.records / f"{t.slug}.toml").exists(), "the open record left"
    told = [x for x in t.w.told() if x.startswith("zt2:p1\t")]
    assert len(told) == 1, told
    assert told[0].startswith(f"zt2:p1\tmain moved to {m[:12]} (#{pr} "), told
    assert told[0].endswith(f"(from the post-merge routine of spec PR {t.slug})"), told
    ends = [x for x in t.w.told() if x.startswith(f"w9:p99\tspec PR {t.slug} merged: ")]
    assert len(ends) == 1, t.w.told()
    assert ends[0].startswith(f"w9:p99\tspec PR {t.slug} merged: PR #{pr} merged as {m[:12]}; ")
    assert " | main CI: 1 push run on " in ends[0], ends[0]
    assert " | kit refresh: kit install unchanged: " in ends[0], ends[0]
    assert " | tell supervisors: " in ends[0], ends[0]
    assert "told: gh8 zt2:p1;" in ends[0], ends[0]
    assert t.s.git(t.director, "rev-parse", "HEAD") == m, "the checkout not at the merge commit"


def merged(s: Scratch) -> tuple[World, Spec, Ran, str]:
    """The accept case's merge phase run: its world, spec, run and merge commit."""
    w = World(s, "accept")
    t = w.spec("gh1826-accept")
    m = w.preload(t.director)
    play(s, w.phases["merge"])
    r = t.spec_pr()
    assert requests(w.phases["merge"]) == s.gh.log(), s.gh.log()
    return w, t, r, m


def merges_on_accept(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-merges-on-accept and #acceptance-spec-pr-post-merge:
    spec gh1826-accept, its one page accepted at its commit. One run of the command opens PR #118,
    passes each spec check, merges it pinned to its head with no merge ask (no gh pr edit, no merge
    ask raised: the owner's inbox holds only the notice), records the post-merge ask `Tier: spec,
    owner accepted`, allowed `accepted`, runs the routine (every step ok, the director told the
    end) and raises the notice naming the spec, the PR and the merge commit. gh is asked exactly
    the recorded calls."""
    _, t, r, m = merged(s)
    head = t.s.git(t.worktree, "rev-parse", "HEAD")
    checks = ("accepted", "spec", "status", "commit", "push", "pr", "holds", "validator", "anchors")
    for step in checks:
        assert f"\n{step}: ok " in f"\n{r.out}", (step, r.out)
    assert f"merge: ok #118 merged at its head {head[:12]} as {m[:12]}, no merge ask\n" in r.out
    assert not any(c.startswith("pr edit") for c in t.s.gh.log()), t.s.gh.log()
    ask = json.loads((t.top / "post-merge" / "spec-gh1826-accept.json").read_text())["ask"]
    assert (ask["tier"], ask["allowed"]) == (["Tier: spec, owner accepted"], "accepted"), ask
    ran_routine(t, r, 118, m)
    title = f"spec gh1826-accept merged: PR #118 ({REPO}), merge {m[:12]}"
    assert r.out.endswith(f"inbox: notice director-1 is in the owner's inbox: {title}"), r.out
    listed = t.inbox()
    assert title in listed, listed
    assert "merge ask" not in listed.lower(), listed


def unaccepted(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-unaccepted-refused: gh1826-accept with a second page,
    extra.spec.html, added in a later commit and never accepted. Named alone, the accepted page
    leaves the other unchecked: the command refuses at accepted naming extra.spec.html changed and
    not named, gh asked nothing. Then with no SPEC it refuses at accepted naming that page, exit 1:
    nothing pushed (origin has no spec branch), no PR opened or merged (gh asked only the
    overlap's read), no record, no post-merge record, no notice."""
    w = World(s, "accept")
    t = w.spec("gh1826-accept")
    extra = "docs/specs/gh1826-accept/extra.spec.html"
    page = t.worktree / "docs" / "specs" / "gh1826-accept" / "gh1826-accept.spec.html"
    (t.worktree / extra).write_text(page.read_text())
    s.git(t.worktree, "add", extra)
    s.git(t.worktree, "commit", "-q", "-m", "spec: a page not accepted", "-m", "Owners: none")
    play(s, [])
    named = t.spec_pr(str(page), want=1)
    said = f"accepted: refused: the branch changes {extra} against origin/main, not named: "
    assert named.out.splitlines()[-1].startswith(said), named.out
    assert s.gh.log() == [], s.gh.log()
    play(s, w.phases["unaccepted"])
    r = t.spec_pr(want=1)
    lines = r.out.splitlines()
    assert lines[-1].startswith(f"accepted: refused: not accepted: SPEC_PATH {extra} "), r.out
    assert "merge:" not in r.out, r.out
    assert s.git(t.d / "origin.git", "branch", "--list", "spec/*") == "", "a spec branch pushed"
    assert requests(w.phases["unaccepted"]) == s.gh.log(), s.gh.log()
    assert not t.records.exists(), "a spec PR record written"
    assert not (t.top / "post-merge").exists(), "a post-merge record written"
    assert "spec gh1826-accept merged" not in t.inbox(), "a notice raised"


def run_twice(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-run-twice: PR #118 merged by the command (merged), main
    then as GitHub left it (its merge commit pushed to origin's main). The command run again
    prints `merged: ok already: HEAD <h> is in origin/main (PR #118 ..., its record archived at
    <path>); nothing done`, exit 0, and asks gh nothing: no push, PR, merge, routine or notice
    (the inbox as before)."""
    _, t, _, m = merged(s)
    s.git(t.director, "push", "-q", "origin", f"{m}:refs/heads/main")
    before = t.inbox()
    play(s, [])
    r = t.spec_pr()
    head = s.git(t.worktree, "rev-parse", "HEAD")
    archived = t.records / "archive" / "gh1826-accept-118.toml"
    want = (
        f"merged: ok already: HEAD {head[:12]} is in origin/main (PR #118 in {REPO}, its record "
        f"archived at {archived}); nothing done"
    )
    assert r.out == want, r.out
    assert s.gh.log() == [], s.gh.log()
    assert t.inbox() == before, "the inbox changed"


def digest(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-digest: PR #118 merged by the command at the recorded
    minute (merged); the next day the director's `digest 2026-12-18 --repo <realcase>` lists
    `#118 spec: gh1826-accept (tier spec, owner accepted, merged 20:46Z) <url>`, never `tier not
    recorded`. gh asked exactly the recorded calls."""
    w, t, _, _ = merged(s)
    clock(s, NEXT_DAY)
    play(s, w.phases["digest"])
    d = t.lane("digest", "2026-12-18", "--repo", REPO)
    listed = [x for x in d.out.splitlines() if x.startswith("#118 ")]
    url = f"https://github.com/{REPO}/pull/118"
    assert listed == [f"#118 spec: gh1826-accept (tier spec, owner accepted, merged 20:46Z) {url}"]
    assert "tier not recorded" not in d.out, d.out
    assert requests(w.phases["digest"]) == s.gh.log(), s.gh.log()


HELD = "realcase/app/held.py"


def held(s: Scratch, w: World) -> Spec:
    """gh1826-closed's run: PR #122 opened, refused at holds naming HELD, nothing merged."""
    t = w.spec("gh1826-closed", HELD)
    r = t.spec_pr(want=1)
    assert "pr: ok #122 " in r.out, r.out
    assert r.out.splitlines()[-1].startswith(
        f"holds: refused: the PR holds {HELD}, which a spec PR may not hold "
    ), r.out
    assert "merge:" not in r.out, r.out
    assert not any(c.startswith("pr merge") for c in s.gh.log()), s.gh.log()
    assert not (t.top / "post-merge").exists(), "a post-merge record written"
    return t


def check_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-check-refused: gh1826-closed, accepted, its accepted
    commit adding realcase/app/held.py. The command opens PR #122, then refuses at holds naming
    that file, exit 1: no gh pr merge asked, no routine, no notice. gh asked exactly the recorded
    calls."""
    w = World(s, "ends")
    play(s, w.phases["held"])
    t = held(s, w)
    assert requests(w.phases["held"]) == s.gh.log(), s.gh.log()
    assert "spec gh1826-closed merged" not in t.inbox(), "a notice raised"


def record_closed(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-record-closed: PR #122 (held), its record open, closed
    unmerged on GitHub (gh pr close). The command again: `pr: ok archived PR #122's record to
    <path> (closed)`, then refused naming #122 closed unmerged, exit 1: nothing merged, its record
    archived with reason closed, none open. gh asked exactly the recorded calls."""
    w = World(s, "ends")
    order = ("held", "close", "closed")
    play(s, [c for p in order for c in w.phases[p]])
    t = held(s, w)
    s.run(["gh", "pr", "close", "122"], cwd=t.worktree)
    r = t.spec_pr(want=1)
    to = t.records / "archive" / "gh1826-closed-122.toml"
    assert f"pr: ok archived PR #122's record to {to} (closed)\n" in r.out, r.out
    said = f"pr: refused: spec PR #122 https://github.com/{REPO}/pull/122 is closed unmerged: "
    assert r.out.splitlines()[-1].startswith(said + "nothing merged; "), r.out
    assert t.record("archive/gh1826-closed-122.toml")["reason"] == "closed"
    assert not (t.records / "gh1826-closed.toml").exists(), "the closed PR's open record left"
    assert [c for p in order for c in requests(w.phases[p])] == s.gh.log(), s.gh.log()


def record_superseded(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-record-superseded: gh1826-replaced's first run opens PR
    #123 and refuses at validator (Spec Chat not yet linked), nothing merged; #123 closed, and PR
    #124 opened for spec/gh1826-replaced by hand. Spec Chat linked, the command: #123's record
    archived `(superseded by PR #124)`, #124 recorded, checked and merged, its routine run; only
    #124 merged (no gh pr merge of #123). gh asked exactly the recorded calls."""
    w = World(s, "ends")
    order = ("newer-first", "close-b", "open-c", "newer")
    play(s, [c for p in order for c in w.phases[p]])
    t = w.spec("gh1826-replaced", linked=False)
    first = t.spec_pr(want=1)
    said = first.out.splitlines()[-1]
    assert said.startswith("validator: refused: Spec Chat's validator "), first.out
    s.run(["gh", "pr", "close", "123"], cwd=t.worktree)
    create = ["gh", "pr", "create", "--base", "main", "--head", "spec/gh1826-replaced", "--title"]
    s.run([*create, "spec: gh1826-replaced (again)", "--body", "Reopened by hand."], cwd=t.worktree)
    t.link()
    m = w.preload(t.director)
    r = t.spec_pr()
    to = t.records / "archive" / "gh1826-replaced-123.toml"
    assert f"pr: ok archived PR #123's record to {to} (superseded by PR #124)\n" in r.out, r.out
    assert t.record("archive/gh1826-replaced-123.toml")["reason"] == "superseded by PR #124"
    head = s.git(t.worktree, "rev-parse", "HEAD")
    assert f"merge: ok #124 merged at its head {head[:12]} as {m[:12]}, no merge ask\n" in r.out
    assert [c for c in s.gh.log() if c.startswith("pr merge")] == [
        f"pr merge 124 --merge --match-head-commit {head}"
    ], s.gh.log()
    ran_routine(t, r, 124, m)
    assert [c for p in order for c in requests(w.phases[p])] == s.gh.log(), s.gh.log()


if __name__ == "__main__":
    main(
        merges_on_accept,
        unaccepted,
        run_twice,
        digest,
        check_refused,
        record_closed,
        record_superseded,
    )
