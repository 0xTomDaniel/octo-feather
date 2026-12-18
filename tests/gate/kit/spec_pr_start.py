"""The scenarios of tests/gate/kit/test_spec_pr_start.py (its items), this file their command
(testkit.main): the director names a spec PR's supervisor by `octo-feather-start --spec-pr`, and
the spec PR's post-merge teardown closes that supervisor's space (#1616; issue-lifecycle
#gates-merge, #acceptance-spec-pr-supervisor).

Seam (ticket #1616, recorded before any test): issue-lifecycle#acceptance-spec-pr-supervisor,
`octo-feather-start --spec-pr` run as a command, then `octo-feather-lane merge` as the supervisor
it started, in spec_pr_merge.py's World: the testkit's Herdr stand-in (testkit/herdr.py's
FAKE_HERDR world: the director w9:p99, lane gh8's supervisor) under the kit's herdr-spawn,
herdr-say and herdr-close, the caller's Herdr and octo-feather environment dropped, the state
dir under the scratch's XDG_STATE_HOME. Each command runs as the director (HERDR_PANE_ID w9:p99),
the merge as the supervisor in its own pane.

  started  first the refusals, each exit and line as scripts/start_spec_pr.py states them: no
           open record of PR 99, an archived record of PR 92 (closed), an open record whose
           supervisor is no Herdr pane id; each starting nothing (no Herdr call that makes a
           workspace, tab or agent). Then an open spec PR record of PR 91
           (spec-prs/gh1614-merge.toml, no supervisor): the start
           exits 0 printing the supervisor's pane and its space spec-gh1614-merge; Herdr shows one
           workspace of that label, holding one agent, spec-gh1614-merge, its role supervisor, at
           that pane, cwd the spec worktree; the record's `supervisor` is that pane, its other
           fields as they were; the pane got one prompt, the pointer: the record's path, PR #91,
           its head, merge-ask and `octo-feather-lane merge 91 <head>`; `octo-feather-handoff
           parent` as that supervisor (its session from the spawn line in the director log) names
           the director's pane. Run again: refused, its exit and line scripts/start_spec_pr.py's
           (check), naming the live supervisor, nothing started (no
           workspace create, tab create or agent start, no prompt), the record as it was. Its tab
           closed (Herdr no longer finds it): a third start exits 0, a new supervisor in a new
           workspace spec-gh1614-merge, the record naming the new pane. That one gone too while
           its workspace still stands (another agent left in it): a fourth start lands a new
           supervisor in that same workspace, no third workspace create.
  torn_down  spec PR #91 of spec_pr_merge.py's tier_one_digest (its realcase recordings: publish,
           the section, relay, merge), its supervisor named by the start; the supervisor's
           `merge 91 <head>` from its pane: steps 1-7 ok, step 8 pending (its space runs the
           routine), its teardown unit started (the testkit's systemd stand-in); once the unit
           ended, Herdr finds no workspace spec-gh1614-merge and no agent at the supervisor's
           pane, `post-merge --lane spec-gh1614-merge` reads step 8 ok, `supervisor <pane>'s
           space <space> closed`, the record archived, and the director got the end once, its
           teardown part naming the close. gh asked exactly the recorded calls.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, fields, replace
from typing import TYPE_CHECKING, cast

import tomllib
from spec_pr_merge import DIRECTOR, RECORDINGS, REPO, SPEC_PR, World, edited, play, tape
from testkit import FIXTURES, HERE, clock, kit, main, unit_ended

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Ran, Scratch

START = kit("octo-feather-start")
SLUG = "gh1614-merge"
NAME = f"spec-{SLUG}"
HEAD = "a" * 40
LEFT = "left"  # an agent left in the supervisor's workspace once it is gone (started)


def calls(w: World) -> list[str]:
    """The stand-in Herdr's calls that make something: workspace and tab creates, agent starts."""
    log = w.herdr / "log"
    made = ("workspace create", "tab create", "agent start")
    return [x for x in log.read_text().splitlines() if x.startswith(made)] if log.exists() else []


@dataclass(frozen=True)
class Record:
    """A spec PR record as octo-feather-spec-pr writes it (the state dir's spec-prs/)."""

    slug: str
    pr: int
    repository: str
    branch: str
    head: str
    opened_at: str
    supervisor: str


def record_of(path: Path) -> Record:
    """The spec PR record at PATH, validated once: exactly Record's keys (an archived one adds a
    `reason` string), each a string but `pr`, an int."""
    raw = tomllib.loads(path.read_text())
    keys = {f.name for f in fields(Record)}
    assert set(raw) - {"reason"} == keys, raw
    assert isinstance(raw.get("reason", ""), str), raw
    for k in keys:
        want = int if k == "pr" else str
        assert isinstance(raw[k], want), (k, raw)
        assert not isinstance(raw[k], bool), (k, raw)
    return Record(**{k: raw[k] for k in keys})


@dataclass(frozen=True)
class Agent:
    """One agent of the stand-in Herdr's world (testkit/herdr.py, agents.json)."""

    pane: str
    name: str
    space: str
    tab: str
    role: str  # OCTO_FEATHER_ROLE in its env, "" when none


def world(w: World) -> dict[str, dict[str, object]]:
    """The stand-in's agents.json, validated once: pane id to an agent object holding name,
    pane_id, workspace_id and tab_id strings and, when given, an env object of strings."""
    raw: object = json.loads((w.herdr / "agents.json").read_text())
    assert isinstance(raw, dict), raw
    out = cast("dict[str, object]", raw)
    for pane, a in out.items():
        assert isinstance(a, dict), (pane, a)
        d = cast("dict[str, object]", a)
        ids = ("name", "pane_id", "workspace_id", "tab_id")
        assert all(isinstance(d.get(k), str) for k in ids), (pane, d)
        env = d.get("env", {})
        assert isinstance(env, dict), (pane, d)
        assert all(isinstance(v, str) for v in cast("dict[str, object]", env).values()), (pane, d)
    return cast("dict[str, dict[str, object]]", out)


def agents(w: World) -> dict[str, Agent]:
    """The stand-in's agents (world), as Agent records."""
    out: dict[str, Agent] = {}
    for pane, d in world(w).items():
        env = cast("dict[str, str]", d.get("env", {}))
        name, space, tab = (str(d[k]) for k in ("name", "workspace_id", "tab_id"))
        out[pane] = Agent(pane, name, space, tab, env.get("OCTO_FEATHER_ROLE", ""))
    return out


def spaces(w: World) -> list[str]:
    """The ids of the workspaces labelled NAME, from `herdr workspace list` validated once:
    result.workspaces a list of objects, each a workspace_id and a label string."""
    got: object = json.loads(w.s.run(["herdr", "workspace", "list"]).out)
    res = cast("dict[str, object]", got).get("result") if isinstance(got, dict) else None
    each = cast("dict[str, object]", res).get("workspaces") if isinstance(res, dict) else None
    assert isinstance(each, list), got
    found: list[tuple[str, str]] = []
    for x in cast("list[object]", each):
        d = cast("dict[str, object]", x) if isinstance(x, dict) else {}
        wid, label = d.get("workspace_id"), d.get("label")
        assert isinstance(wid, str), x
        assert isinstance(label, str), x
        found.append((wid, label))
    return [wid for wid, label in found if label == NAME]


def target(s: Scratch) -> Path:
    """A spec worktree: one git commit, the role's tracker GitHub (no .octo-feather.toml)."""
    spec = s.root / "spec"
    s.git(s.root, "init", "-q", "-b", f"spec/{SLUG}", str(spec))
    s.git(spec, "commit", "-q", "--allow-empty", "-m", "spec")
    return spec


def record(w: World, pr: int, supervisor: str = "") -> Path:
    """The open spec PR record of PR, as octo-feather-spec-pr writes it (lane_cli.SpecPrs)."""
    rec = {"slug": SLUG, "pr": pr, "repository": REPO, "branch": f"spec/{SLUG}", "head": HEAD}
    rec |= {"opened_at": "2026-12-08T10:00:00+00:00", "supervisor": supervisor}
    path = w.top / "spec-prs" / f"{SLUG}.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{k} = {json.dumps(v)}\n" for k, v in rec.items()))
    return path


def start(w: World, spec: Path, pr: str, want: int = 0) -> Ran:
    return w.s.run([START, "--spec-pr", pr, "--cwd", str(spec)], cwd=spec, env=DIRECTOR, want=want)


def named(w: World, r: Ran, path: Path, pr: int, head: str) -> str:
    """R, a start that named a supervisor for PR's record at PATH: its pane, after checking what
    it printed, Herdr's one workspace and agent, the record and the one pointer."""
    said = {k: v for k, _, v in (x.partition("=") for x in r.out.split()) if v}
    pane, space = said["pane"], said["workspace"]
    assert said["name"] == NAME, r.out
    assert f"spec PR #{pr}: supervisor {pane} in space {NAME} ({space}); record {path}" in r.out
    assert spaces(w) == [space], spaces(w)
    mine = {p: a for p, a in agents(w).items() if a.space == space and a.name != LEFT}
    assert list(mine) == [pane], mine
    assert (mine[pane].name, mine[pane].role) == (NAME, "supervisor"), mine
    assert record_of(path).supervisor == pane, record_of(path)
    pointer = [x for x in w.told() if x.startswith(f"{pane}\t")]
    assert len(pointer) == 1, w.told()
    for part in (
        str(path),
        f"PR #{pr} ",
        head,
        "merge-ask",
        f"octo-feather-lane merge {pr} {head}",
    ):
        assert part in pointer[0], (part, pointer)
    return pane


def refusals(w: World, spec: Path) -> None:
    """started's refusals: no record, an archived one, a malformed one; nothing started."""
    no = start(w, spec, "99", want=66)
    specs = w.top / "spec-prs"
    assert f"no open spec PR record in {specs} has pr = 99 (none): nothing started" in no.err
    assert "octo-feather-spec-pr" in no.err, no.err
    archived = specs / "archive" / f"{SLUG}-92.toml"
    path = record(w, 92)
    archived.parent.mkdir()
    path.rename(archived)
    with archived.open("a") as f:
        f.write('reason = "closed"\n')
    no = start(w, spec, "92", want=66)
    assert f"has pr = 92 (its record ended (closed, {archived}))" in no.err, no.err
    bad = record(w, 93, supervisor="not a pane")
    no = start(w, spec, "93", want=65)
    said = f"spec PR record {bad} is no record (supervisor 'not a pane' is neither \"\" nor a Herdr"
    assert said in no.err, no.err
    assert calls(w) == [], calls(w)
    assert spaces(w) == [], spaces(w)


def started(s: Scratch) -> None:
    w = World(s, s.root / "xdg")
    s.identity()
    spec = target(s)
    refusals(w, spec)
    path = record(w, 91)
    before = record_of(path)
    r = start(w, spec, "91")
    pane = named(w, r, path, 91, HEAD)
    print(f"started: {r.out}")  # noqa: T201
    assert replace(record_of(path), supervisor="") == before, (record_of(path), before)
    spawn = [x for x in w.director_log() if x.get("kind") == "spawn" and x.get("pane") == pane]
    assert len(spawn) == 1, w.director_log()
    session = spawn[0].get("session")
    assert isinstance(session, str), spawn
    assert session, spawn
    who = {"OCTO_FEATHER_SESSION_ID": session, "OCTO_FEATHER_ROLE": "supervisor"}
    parent = s.run([kit("octo-feather-handoff"), "parent", "x"], env=who | {"HERDR_PANE_ID": pane})
    assert parent.out == "w9:p99", parent.out
    made, told, rec = calls(w), w.told(), path.read_text()
    no = start(w, spec, "91", want=73)
    print(f"again: {no.err}")  # noqa: T201
    assert f"spec PR #91 ({SLUG}) has a live supervisor: {pane} (Herdr agent {NAME}" in no.err
    assert "nothing started" in no.err, no.err
    assert (calls(w), w.told(), path.read_text()) == (made, told, rec)
    s.run(["herdr", "tab", "close", agents(w)[pane].tab])
    again = start(w, spec, "91")
    new = named(w, again, path, 91, HEAD)
    assert new != pane, (new, pane)
    print(f"replaced: {again.out}")  # noqa: T201
    raw = world(w)
    gone = raw.pop(new)
    space = str(gone["workspace_id"])
    left = {"name": LEFT, "pane_id": f"{space}:p90", "tab_id": f"{space}:t90"}
    raw[f"{space}:p90"] = gone | left
    (w.herdr / "agents.json").write_text(json.dumps(raw))
    kept = start(w, spec, "91")
    last = named(w, kept, path, 91, HEAD)
    assert f"\nworkspace={space} name={NAME} " in kept.out, kept.out
    assert len([x for x in calls(w) if x.startswith("workspace create")]) == 2, calls(w)
    print(f"in its workspace {space}, left standing: {last}")  # noqa: T201


def torn_down(s: Scratch) -> None:
    clock(s, "2026-12-08T10:49:00Z")
    bundle = RECORDINGS / "spec-pr-merge-main.bundle"
    built = s.run(
        ["python3", str(FIXTURES / "spec-pr" / "build_main_spec.py"), str(s.root), str(bundle)]
    )
    assert built.out.startswith("# S "), built.out
    director, spec = s.root / "director", s.root / "spec"
    w = World(s, s.root / "xdg")
    s.identity()
    (s.bin / "systemd-run").symlink_to(HERE / "systemd.py")
    log = s.root / "systemd.log"
    s.env["FAKE_SYSTEMD_LOG"] = str(log)
    phases = tape("main")
    order = ("publish", "edit", "relay", "merge")
    play(s, [c for p in order for c in phases[p]])
    date = "1796800000 +0000"  # the recording's identity and dates: its status commit
    who = {
        f"GIT_{r}_{f}": v
        for r in ("AUTHOR", "COMMITTER")
        for f, v in (("NAME", "t"), ("EMAIL", "t@example.com"), ("DATE", date))
    }
    s.run([SPEC_PR, f"docs/specs/{SLUG}/{SLUG}.spec.html"], cwd=spec, env=who)
    head = s.git(spec, "rev-parse", "HEAD")
    path = w.top / "spec-prs" / f"{SLUG}.toml"
    m = w.preload(director, "main")
    _, body = edited(phases["edit"])
    s.run(["gh", "pr", "edit", "91", "--body-file", "-", "-R", REPO], cwd=spec, stdin=body)
    pane = named(w, start(w, spec, "91"), path, 91, head)
    space = pane.split(":", 1)[0]
    w.lane(spec, DIRECTOR, "relay", "91", head[:12], "--repo", REPO)
    sup = {"OCTO_FEATHER_ROLE": "supervisor", "OCTO_FEATHER_PARENT": "w9:p99"}
    sup |= {"HERDR_PANE_ID": pane, "HERDR_WORKSPACE_ID": space}
    merged = w.lane(spec, sup, "merge", "91", head[:12], "--repo", REPO)
    print(merged.out)  # noqa: T201
    runs = f"step 8 teardown: pending: spec PR {SLUG}: record archived to "
    assert runs in merged.out, merged.out
    assert (
        f"supervisor {pane}'s space {space} runs this routine: its teardown unit closes it"
        in merged.out
    )
    assert f"teardown: started unit octo-feather-teardown-{NAME} " in merged.out, merged.out
    unit_ended(log, f"octo-feather-teardown-{NAME}", wait=True)
    assert spaces(w) == [], spaces(w)
    assert pane not in agents(w), agents(w)
    shown = w.lane(director, DIRECTOR, "post-merge", "--lane", NAME)
    print(shown.out)  # noqa: T201
    assert f"supervisor {pane}'s space {space} closed" in shown.out, shown.out
    assert "step 8 teardown: ok at " in shown.out, shown.out
    archived = w.top / "spec-prs" / "archive" / f"{SLUG}-91.toml"
    assert record_of(archived).supervisor == pane, archived
    ends = [x for x in w.told() if x.startswith(f"w9:p99\tspec PR {SLUG} merged: ")]
    assert len(ends) == 1, w.told()
    assert f"| teardown: spec PR {SLUG}: record already archived to {archived}; " in ends[0], ends
    assert ends[0].endswith(f"supervisor {pane}'s space {space} closed"), ends
    assert m == s.git(director, "rev-parse", "HEAD"), "the checkout not at the merge commit"
    assert [c.request for p in order for c in phases[p]] == s.gh.log(), s.gh.log()


if __name__ == "__main__":
    main(started, torn_down)
