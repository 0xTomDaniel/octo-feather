"""The scenarios of tests/gate/kit/test_spec_pr_merge.py (its items), this file their command
(testkit.main): a spec PR merged by the lane's own commands (#1614; issue-lifecycle #gates-merge,
#acceptance-spec-pr-relay-merge, #acceptance-spec-pr-post-merge, #acceptance-spec-pr-digest).
`octo-feather-spec-pr` publishes it and writes its record apart from the lanes; the supervisor
named for it writes the PR body's `## Merge ask` section (gh pr edit, as a lane's supervisor
does); `octo-feather-lane merge` refuses it while it waits, `relay` records the director's relay,
`merge` merges it and runs the post-merge routine under spec-<slug>, and `digest` lists it.

Driven only as commands. GitHub answers only real gh's, unmodified: the realcase runs of
evidence/gh1612-merge/record-spec-pr-merge on 0xTomDaniel/octo-feather-realcase, a repository
and tracker other than the kit's (the director's condition 3 on #1505), one recording list per
phase in testkit/recordings/spec-pr-merge-<case>.json:
- live-loop: PR #90, the Spec Chat #25 shaped fixture's spec PR (tests/fixtures/spec-pr/
  build_live_loop.py; spec_pr.py publish replays its publication, spec-pr-live-loop.json) on
  live-loop-base; its section names an owner decision (tier 3, waiting for the owner). Its
  merge's step 4 stopped on the director's checkout holding the fixture's review spools; the
  director moved them and reran post-merge (the recording's `rerun`).
- main: PR #91, a small spec accepted off realcase main (tests/fixtures/spec-pr/
  build_main_spec.py, realcase main from spec-pr-merge-main.bundle), tier 1 but waiting for the
  director's order (open PR #44 conflicts with its head), relayed and merged into main, the
  default branch the digest reads.
The merge commit GitHub made is in spec-pr-merge-<case>-merged.bundle: fetched into the
director's checkout first (GitHub's objects, under refs/github/merged), so step 4 fast-forwards
it with no fetch.

The world (World): the testkit's Herdr stand-in with the director (w9:p99), lane gh8's
supervisor (zt2:p1, its record open on realcase) and the spec PR's supervisor (zt1:p1), idle,
under the kit's herdr-say; the state dir's director.toml naming w9:p99; a kit install whose
origin is the kit's URL. `merge` runs in the supervisor's environment, `relay` and `post-merge`
in the director's.
"""

from __future__ import annotations

import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

import tomllib
from spec_pr import Target, live_loop, publish
from testkit import FIXTURES, HERE, ROOT, clock, kit, main

if TYPE_CHECKING:
    from testkit import Ran, Scratch

LANE = kit("octo-feather-lane")
SPEC_PR = kit("octo-feather-spec-pr")
RECORDINGS = HERE / "recordings"
REPO = "0xTomDaniel/octo-feather-realcase"
ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"  # the kit's herdr-say
SUPERVISOR = {
    "OCTO_FEATHER_ROLE": "supervisor",
    "OCTO_FEATHER_PARENT": "w9:p99",
    "HERDR_PANE_ID": "zt1:p1",
    "HERDR_WORKSPACE_ID": "zt1",
}
DIRECTOR = {"HERDR_PANE_ID": "w9:p99", "HERDR_WORKSPACE_ID": "w9"}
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
    """S's gh answering CALLS only, in order (testkit/gh.py, tape mode); its call log emptied."""
    s.gh.store("tape.json", [{**c.__dict__, "source": "spec-pr-merge"} for c in calls])
    (s.gh.dir / "log").write_text("")


def edited(calls: list[Recording]) -> tuple[str, str]:
    """The `gh pr edit N --body-file - -R REPO` the supervisor ran in CALLS: its PR and the body."""
    req = calls[0].request
    assert req.startswith("pr edit "), req
    body = json.loads(req.split(" --body-file ", 1)[1].rsplit(" -R ", 1)[0])
    return req.split()[2], body


class World:
    """S made the merge's world (module docstring), its state dir under XDG_STATE_HOME STATE. Built
    before any command runs: it drops the caller's Herdr and octo-feather environment (a Herdr
    session, as the qc capture's HERDR_SESSION, moves the state dir: octo-feather-state), and
    TOP is the state dir the kit's octo-feather-state then names."""

    def __init__(self, s: Scratch, state: Path) -> None:
        for k in [k for k in s.env if k.startswith(("HERDR_", "OCTO_FEATHER_"))]:
            if k != "OCTO_FEATHER_SCRATCH":
                s.env.pop(k)
        s.env["XDG_STATE_HOME"] = str(state)
        self.s, self.top = s, Path(s.run([kit("octo-feather-state")]).out)
        assert self.top == state / "octo-feather", self.top
        (self.top / "lanes").mkdir(parents=True, exist_ok=True)
        (self.top / "director.toml").write_text('pane = "w9:p99"\n')
        (self.top / "lanes" / "gh8.toml").write_text(
            f'supervisor = "zt2:p1"\nrepository = "{REPO}"\nissue = "gh8"\ngoal = "g"\n'
            'started_at = "2026-12-08T00:00:00Z"\n'
        )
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
            for p, n in (("w9:p99", "director"), ("zt2:p1", "gh8"), ("zt1:p1", "spec"))
        }
        (self.herdr / "agents.json").write_text(json.dumps(agents))
        install = s.root / "kit"
        s.git(s.root, "init", "-q", str(install))
        s.git(install, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather")
        s.env |= {
            "FAKE_HERDR": str(self.herdr),
            "OCTO_FEATHER_KIT_INSTALL": str(install),
            "OCTO_FEATHER_CI_INTERVAL": "0",  # the CI wait's polls back to back
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
        }

    def lane(self, cwd: Path, who: dict[str, str], *args: str, want: int = 0) -> Ran:
        """`octo-feather-lane ARGS` in CWD as WHO (SUPERVISOR or DIRECTOR), exit WANT."""
        return self.s.run([LANE, *args], want=want, cwd=cwd, env=who)

    def told(self) -> list[str]:
        """Each prompt Herdr delivered, `<pane>\\t<text>`."""
        p = self.herdr / "prompts"
        return p.read_text().splitlines() if p.exists() else []

    def director_log(self) -> list[dict[str, object]]:
        p = self.top / "director.handoffs.jsonl"
        return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

    def preload(self, checkout: Path, case: str) -> str:
        """GitHub's merge commit of CASE fetched into CHECKOUT (refs/github/merged); it."""
        bundle = RECORDINGS / f"spec-pr-merge-{case}-merged.bundle"
        self.s.git(checkout, "fetch", "-q", str(bundle), "merged:refs/github/merged")
        return self.s.git(checkout, "rev-parse", "refs/github/merged")


def record_of(path: Path) -> dict[str, object]:
    return tomllib.loads(path.read_text())


def relay_merge(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-relay-merge and #acceptance-spec-pr-post-merge on the
    Spec Chat #25 shaped spec PR #90 (live-loop). Published (spec_pr.publish): its record
    spec-prs/live-loop.toml holds slug, pr 90, the realcase repository, branch, head, opened_at
    and no supervisor. The supervisor's section (an owner decision: tier 3) on the body; `merge 90
    <head>` refuses, exit 1, `its merge waits for the owner, and no relay of its merge is on
    record`, nothing merged; the director's `relay 90 <head>` records it (lane spec-live-loop);
    `merge` then merges at that head (`merged: PR #90 at head <h> (spec PR live-loop)`), skips
    done, saying so, and runs the routine as spec-live-loop: steps 1-3 ok (no CI on live-loop-base,
    the kit install another repo's), step 4 stopped on the checkout's untracked review spools,
    the director told that stop. The director moves them to the spec worktree and reruns
    `post-merge 90 <head> --lane spec-live-loop`: steps 1-3 kept, step 4 fast-forwards the
    checkout to the merge commit, step 7 tells lane gh8's supervisor main moved, from the post-
    merge routine of spec PR live-loop, step 8 archives the record to
    spec-prs/archive/live-loop-90.toml, and the director gets the end: the main CI read, the kit
    refresh, the lanes told. gh is asked exactly the recorded calls; no record enters lanes/."""
    t = Target(s, "spec/live-loop")
    w = World(s, t.state)
    live_loop(t)
    r, _ = publish(t)
    head = t.git("rev-parse", "HEAD")
    rec_path = w.top / "spec-prs" / "live-loop.toml"
    assert f"pr: ok record {rec_path} (#90 at {head[:12]} in {REPO}, written)" in r.out, r.out
    rec = record_of(rec_path)
    assert {k: v for k, v in rec.items() if k != "opened_at"} == {
        "slug": "live-loop",
        "pr": 90,
        "repository": REPO,
        "branch": "spec/live-loop",
        "head": head,
        "supervisor": "",
    }, rec
    phases = tape("live-loop")
    t.git("checkout", "-q", "live-loop-base")
    spec = s.root / "spec"
    t.git("worktree", "add", "-q", str(spec), "spec/live-loop")
    m = w.preload(t.w, "live-loop")
    play(s, [c for p in ("edit", "refused", "relay", "merge", "rerun") for c in phases[p]])
    pr, body = edited(phases["edit"])
    assert pr == "90", pr
    assert "Owner decision: " in body, body
    assert f"Head: {head[:12]}" in body, body
    s.run(["gh", "pr", "edit", "90", "--body-file", "-", "-R", REPO], cwd=spec, stdin=body)
    no = w.lane(spec, SUPERVISOR, "merge", "90", head[:12], "--repo", REPO, want=1)
    waits = f"PR #90 at {head[:12]}: its merge waits for the owner, and no relay of its merge is on"
    assert waits in no.err, no.err
    assert "nothing merged, PR #90 stays open" in no.err, no.err
    assert not (w.top / "post-merge").exists(), "a refused merge recorded something"
    relayed = w.lane(spec, DIRECTOR, "relay", "90", head[:12], "--repo", REPO)
    assert relayed.out.startswith(f"relayed: PR #90 at head {head[:12]} (spec PR live-loop)")
    line = [x for x in w.director_log() if x.get("kind") == "relay"]
    assert [(x["lane"], x["pr"], x["head"]) for x in line] == [("spec-live-loop", 90, head[:12])]
    merged = w.lane(spec, SUPERVISOR, "merge", "90", head[:12], "--repo", REPO, want=1)
    out = merged.out.splitlines()
    assert out[:2] == [
        f"merged: PR #90 at head {head[:12]} (spec PR live-loop)",
        "done: skipped: a spec PR has no parent issue",
    ], merged.out
    assert f"step 4 checkout: stopped: checkout {t.w} is dirty (?? docs/)" in merged.out
    assert "on the director's relay of that head" in merged.err, merged.err
    assert w.told()[0].startswith("w9:p99\tpost-merge spec-live-loop PR #90 stopped: step 4 ")
    for review in sorted((t.w / "docs" / "specs").glob("*.review")):
        shutil.move(review, spec / "docs" / "specs" / review.name)
    again = w.lane(
        t.w, DIRECTOR, "post-merge", "90", head[:12], "--lane", "spec-live-loop", "--repo", REPO
    )
    end(w, again, 90, "live-loop", m)
    assert "step 2 main CI: ok: no CI: no workflow file" in again.out, again.out
    assert t.git("rev-parse", "HEAD") == m, "the checkout not at the merge commit"
    assert [
        str(c.request) for p in ("edit", "refused", "relay", "merge", "rerun") for c in phases[p]
    ] == s.gh.log(), s.gh.log()
    assert sorted(p.name for p in (w.top / "lanes").iterdir()) == ["gh8.toml"]


def end(w: World, r: Ran, pr: int, slug: str, m: str) -> None:
    """R, the routine of spec PR PR (SLUG) merged as M, ended: every step ok (step 5's word
    skipped: no fast-map recipe), gh8's supervisor told main moved from the routine of spec PR
    SLUG with its prod line, the record archived and the director told the end, once."""
    archived = w.top / "spec-prs" / "archive" / f"{slug}-{pr}.toml"
    for n, name in enumerate(STEPS, 1):
        word = "skipped" if n == 5 else "ok"
        assert any(x.startswith(f"step {n} {name}: {word}: ") for x in r.out.splitlines()), r.out
    sender = f"(from the post-merge routine of spec PR {slug})"
    told = [x for x in w.told() if x.startswith("zt2:p1\t")]
    assert len(told) == 1, told
    assert told[0].startswith(f"zt2:p1\tmain moved to {m[:12]} (#{pr} "), told
    assert told[0].endswith(sender), told
    prods = [x for x in w.director_log() if x.get("kind") == "prod"]
    assert [(x["issue"], str(x["note"]).endswith(sender)) for x in prods] == [("gh8", True)]
    assert f"step 8 teardown: ok: spec PR {slug}: record archived to {archived}; " in r.out
    assert record_of(archived)["pr"] == pr, archived
    assert not (w.top / "spec-prs" / f"{slug}.toml").exists(), "the open record left"
    ends = [x for x in w.told() if x.startswith(f"w9:p99\tspec PR {slug} merged: ")]
    assert len(ends) == 1, w.told()
    parts = ends[0].split(" | ")
    assert parts[0] == (
        f"w9:p99\tspec PR {slug} merged: PR #{pr} merged as {m[:12]}; post-merge "
        + "; ".join(f"step {n} {x} {'skipped' if n == 5 else 'ok'}" for n, x in enumerate(STEPS, 1))
    ), parts[0]
    assert parts[1] == "done: skipped: a spec PR has no parent issue", parts
    assert parts[2].startswith("main CI: "), parts
    assert parts[3].startswith("kit refresh: kit install "), parts
    assert parts[4].startswith("tell supervisors: "), parts
    assert "told: gh8 zt2:p1;" in parts[4], parts
    assert parts[5].startswith(f"teardown: spec PR {slug}: record archived to "), parts


MERGED_AT = "2026-12-08T10:49:00Z"  # the clock at #91's recorded merge: its step 1 day
NEXT_DAY = "2026-12-09T09:00:00Z"


def tier_one_digest(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-digest and #acceptance-spec-pr-post-merge on spec PR #91
    into realcase main (build_main_spec.py), the clock at its recorded merge day. Published by
    `octo-feather-spec-pr <page>` (its record written); the supervisor's section (tier 1); `merge`
    refuses while it waits for the director's order (open PR #44 conflicts with its head); the
    director relays it; `merge` merges it, skips done, and the routine as spec-gh1614-merge ends
    with every step ok: main CI read green on the merge commit, the checkout fast-forwarded, gh8
    told, the record archived, the director told the end. The next day, `digest --repo` (the due
    digest) lists `#91 spec: gh1614-merge (tier 1, merged 10:49Z, on the director's relay ...)`,
    never `tier not recorded`. gh is asked exactly the recorded calls."""
    clock(s, MERGED_AT)
    bundle = RECORDINGS / "spec-pr-merge-main.bundle"
    said = s.run(
        ["python3", str(FIXTURES / "spec-pr" / "build_main_spec.py"), str(s.root), str(bundle)]
    )
    assert said.out.startswith("# S "), said.out
    director, spec = s.root / "director", s.root / "spec"
    w = World(s, s.root / "xdg")
    phases = tape("main")
    order = ("publish", "edit", "refused", "relay", "merge")
    play(s, [c for p in order for c in phases[p]])
    date = "1796800000 +0000"  # the recording's identity and dates: its status commit
    who = {
        f"GIT_{r}_{f}": v
        for r in ("AUTHOR", "COMMITTER")
        for f, v in (("NAME", "t"), ("EMAIL", "t@example.com"), ("DATE", date))
    }
    page = "docs/specs/gh1614-merge/gh1614-merge.spec.html"
    r = s.run([SPEC_PR, page], cwd=spec, env=who)
    head = s.git(spec, "rev-parse", "HEAD")
    rec_path = w.top / "spec-prs" / "gh1614-merge.toml"
    assert f"pr: ok record {rec_path} (#91 at {head[:12]} in {REPO}, written)" in r.out, r.out
    m = w.preload(director, "main")
    pr, body = edited(phases["edit"])
    assert pr == "91", pr
    assert "Owner decision" not in body, body
    s.run(["gh", "pr", "edit", "91", "--body-file", "-", "-R", REPO], cwd=spec, stdin=body)
    no = w.lane(spec, SUPERVISOR, "merge", "91", head[:12], "--repo", REPO, want=1)
    assert "its merge waits for the director's order (PR #44: " in no.err, no.err
    w.lane(spec, DIRECTOR, "relay", "91", head[:12], "--repo", REPO)
    merged = w.lane(spec, SUPERVISOR, "merge", "91", head[:12], "--repo", REPO)
    assert merged.out.splitlines()[:2] == [
        f"merged: PR #91 at head {head[:12]} (spec PR gh1614-merge)",
        "done: skipped: a spec PR has no parent issue",
    ], merged.out
    end(w, merged, 91, "gh1614-merge", m)
    assert f"step 2 main CI: ok: 1 push run on {m[:12]} concluded success: " in merged.out
    assert s.git(director, "rev-parse", "HEAD") == m, "the checkout not at the merge commit"
    assert [c.request for p in order for c in phases[p]] == s.gh.log(), s.gh.log()
    clock(s, NEXT_DAY)
    play(s, phases["digest"])
    d = w.lane(director, DIRECTOR, "digest", "--repo", REPO)
    lines = d.out.splitlines()
    assert lines[0].startswith(f"Merge digest 2026-12-08 ({REPO}, "), d.out
    listed = [x for x in lines if x.startswith("#91 ")]
    want = "#91 spec: gh1614-merge (tier 1, merged 10:49Z, on the director's relay "
    assert len(listed) == 1, d.out
    assert listed[0].startswith(want), d.out
    assert listed[0].endswith(f") https://github.com/{REPO}/pull/91"), listed
    assert "tier not recorded" not in d.out, d.out
    assert [c.request for c in phases["digest"]] == s.gh.log(), s.gh.log()


ENDS = "gh1615-ends"
ENDS_DATES = ("1796900000 +0000", "1796900600 +0000")  # the recording's status commit, its amend


def dated(date: str) -> dict[str, str]:
    """The recording's git identity at DATE (its author and committer)."""
    return {
        f"GIT_{r}_{f}": v
        for r in ("AUTHOR", "COMMITTER")
        for f, v in (("NAME", "t"), ("EMAIL", "t@example.com"), ("DATE", date))
    }


def end_states(s: Scratch) -> None:
    """issue-lifecycle#acceptance-spec-pr-record-closed, -record-superseded and -record-head-moved
    (#1615) on spec gh1615-ends into realcase main (build_main_spec.py, its slug given), the
    recording's ends case: realcase PRs #92, #93 and #94 of one branch, spec/gh1615-ends.

    Closed: #92 published, then closed on GitHub; the supervisor's `merge 92 <head>` exits 1,
    printing `archived: ...` and refusing, closed unmerged, nothing merged; its record archived
    with reason closed, the open one gone. A later PR does not match it: republished, #93's record
    is written anew, nothing archived, #92's archived record as it was. Superseded: #93 closed,
    the spec published again as #94, #93's record archived with reason `superseded by PR #94`
    (the pr step's archive line); the director's `relay 93` and the supervisor's `merge 93` each
    exit 1 naming #94, nothing recorded or merged, no gh call. Head moved: #94's section (tier 3),
    the director's relay of its head H; spec/gh1615-ends force-pushed to H2 (the status commit
    amended); `merge 94 H` exits 1 naming the relayed head H and the new head H2, nothing merged,
    the record kept at H; `merge 94 H2` exits 1 too, the relay of H not carried to it. No
    post-merge record; gh asked exactly the recorded calls."""
    bundle = RECORDINGS / "spec-pr-merge-ends.bundle"
    build = FIXTURES / "spec-pr" / "build_main_spec.py"
    said = s.run(["python3", str(build), str(s.root), str(bundle), ENDS])
    assert said.out.startswith("# S "), said.out
    e = Ends(s, World(s, s.root / "xdg"))
    play(s, [c for calls in e.phases.values() for c in calls])
    head = e.closed()
    e.superseded(head)
    e.moved(head)
    assert not (e.w.top / "post-merge").exists(), "a refused merge recorded something"
    assert [c.request for calls in e.phases.values() for c in calls] == s.gh.log(), s.gh.log()


class Ends:
    """end_states' world: spec gh1615-ends' worktree, its records' paths and the ends tape."""

    def __init__(self, s: Scratch, w: World) -> None:
        self.s, self.w, self.spec, self.phases = s, w, s.root / "spec", tape("ends")
        self.specs = w.top / "spec-prs"
        self.open = self.specs / f"{ENDS}.toml"

    def publish(self) -> Ran:
        page = f"docs/specs/{ENDS}/{ENDS}.spec.html"
        return self.s.run([SPEC_PR, page], cwd=self.spec, env=dated(ENDS_DATES[0]))

    def written(self, r: Ran, pr: int, head: str) -> None:
        assert f"pr: ok record {self.open} (#{pr} at {head[:12]} in {REPO}, written)" in r.out, (
            r.out
        )

    def close(self, pr: str) -> None:
        self.s.run(["gh", "pr", "close", pr, "-R", REPO], cwd=self.spec)

    def lane(self, who: dict[str, str], *args: str) -> Ran:
        return self.w.lane(self.spec, who, *args, "--repo", REPO, want=1)

    def closed(self) -> str:
        """#92 closed unmerged, merge refused and its record archived; #93 matches nothing of it.
        Its head."""
        r = self.publish()
        head = self.s.git(self.spec, "rev-parse", "HEAD")
        self.written(r, 92, head)
        self.close("92")
        no = self.lane(SUPERVISOR, "merge", "92", head[:12])
        a92 = self.specs / "archive" / f"{ENDS}-92.toml"
        assert no.out == f"archived: spec PR {ENDS}'s record of PR #92 to {a92} (closed)", no.out
        refused = f"PR #92 (spec PR {ENDS}) is closed unmerged: nothing merged; its record archived"
        assert refused in no.err, no.err
        assert record_of(a92)["reason"] == "closed", record_of(a92)
        assert not self.open.exists(), "the closed PR's open record left"
        kept = a92.read_text()
        r = self.publish()
        self.written(r, 93, head)
        assert "pr: ok archived" not in r.out, r.out
        assert a92.read_text() == kept, "the closed PR's archived record changed"
        return head

    def superseded(self, head: str) -> None:
        """#93 superseded by #94 at publication; its relay and merge refused naming #94."""
        self.close("93")
        r = self.publish()
        a93 = self.specs / "archive" / f"{ENDS}-93.toml"
        assert f"pr: ok archived PR #93's record to {a93} (superseded by PR #94)" in r.out, r.out
        self.written(r, 94, head)
        assert record_of(a93)["reason"] == "superseded by PR #94", record_of(a93)
        assert record_of(self.open)["pr"] == 94, record_of(self.open)
        older = (
            f"PR #93 (spec PR {ENDS}) is superseded by spec PR #94: its record archived at {a93}"
        )
        for who, cmd, nothing in ((DIRECTOR, "relay", "recorded"), (SUPERVISOR, "merge", "merged")):
            no = self.lane(who, cmd, "93", head[:12])
            assert older in no.err, no.err
            assert f"; nothing {nothing}; relay or merge PR #94" in no.err, no.err
        assert self.w.director_log() == [], self.w.director_log()

    def moved(self, head: str) -> None:
        """#94 relayed at HEAD, then force-pushed: merge at HEAD and at the new head refused."""
        pr, body = edited(self.phases["edit"])
        assert pr == "94", pr
        edit = ["gh", "pr", "edit", "94", "--body-file", "-", "-R", REPO]
        self.s.run(edit, cwd=self.spec, stdin=body)
        self.w.lane(self.spec, DIRECTOR, "relay", "94", head[:12], "--repo", REPO)
        moved = dated(ENDS_DATES[1])
        amend = ["git", "commit", "-q", "--amend", "--no-edit", "--date", ENDS_DATES[1]]
        self.s.run(amend, cwd=self.spec, env=moved)
        self.s.run(["git", "push", "-q", "-f", "origin", f"spec/{ENDS}"], cwd=self.spec, env=moved)
        new = self.s.git(self.spec, "rev-parse", "HEAD")
        assert new != head, "the amend made no new head"
        no = self.lane(SUPERVISOR, "merge", "94", head[:12])
        both = f"relayed head {head[:12]}, new head {new[:12]}: nothing merged, PR #94 stays open"
        said = f"PR #94 (spec PR {ENDS}): its head moved after the director's relay: {both}"
        assert said in no.err, no.err
        assert record_of(self.open)["head"] == head, record_of(self.open)
        no = self.lane(SUPERVISOR, "merge", "94", new[:12])
        relay = f"PR #94: the director's relay on record allows head {head[:12]}, the merge was "
        assert f"{relay}given head {new[:12]} (" in no.err, no.err
        assert "nothing merged, PR #94 stays open" in no.err, no.err


if __name__ == "__main__":
    main(relay_merge, tier_one_digest, end_states)
