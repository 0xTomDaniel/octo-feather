"""roles spec #acceptance-worker-in-lane (#1734): a supervisor in lane workspace gh12 starts an
implementer for each of two ready tickets through the kit's herdr-spawn (`--workspace gh12 --role
implementer`, twice), and the testkit's Herdr stand-in (testkit/herdr.py, its FAKE_HERDR world)
shows both as their own tabs in gh12 and neither in any other workspace.

The world before the spawns: the director in w0, the supervisor in gh12 (the caller's pane), and
lane gh13's supervisor in gh13, so "no other workspace" has workspaces to land in. Every
observation is read back through Herdr's own commands (`herdr pane list`, `herdr agent list`,
`herdr tab get`, through testkit/jsonwalk.py), never from herdr-spawn's output or the stand-in's
files.

Clause map (posted on #1734 before tagging):
- Given a supervisor in workspace gh12: the caller's env is the supervisor's pane gh12:p2 (role
  supervisor, HERDR_WORKSPACE_ID gh12), that pane in gh12 in Herdr (setup); after the spawns Herdr
  still lists it at gh12:p2, tab gh12:t2, workspace gh12.
- with two ready tickets: two ticket worktrees, gh21 and gh22 (setup).
- When it starts an implementer for each: herdr-spawn --workspace gh12 --role implementer once
  per ticket, each exit 0 (A1).
- Then Herdr shows both implementers: Herdr's agent list holds exactly one agent named per
  implementer, its working directory its ticket's worktree (A2).
- as their own tabs: each implementer's tab is new (no tab Herdr held before the spawns) and
  labelled with that implementer's name, so the two are distinct tabs (a tab has one label) (A3).
- in gh12: each agent, its pane and its tab are in workspace gh12 (A4).
- and in no other workspace: no pane outside gh12 runs either implementer and no tab outside
  gh12 bears either's name, every other workspace holds exactly the panes and tabs it held before
  the spawns, and gh12 gained exactly the two tabs (A5).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import NamedTuple

from testkit import ROOT, Scratch, main, unroute
from testkit.jsonwalk import at, keys, seq

ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"
TICKETS = ("gh21", "gh22")


class Pane(NamedTuple):
    """A pane as `herdr pane list` shows it."""

    workspace: str
    tab: str
    pane: str


class Agent(NamedTuple):
    """An agent as `herdr agent list` shows it."""

    name: str
    pane: str
    tab: str
    workspace: str
    cwd: str


def show(line: str) -> None:
    """One observation on stdout, for the demo's output."""
    sys.stdout.write(line + "\n")


def text(v: object, *keys: str) -> str:
    """V's string at KEYS (jsonwalk.at)."""
    got = at(v, *keys)
    assert isinstance(got, str), f"{'.'.join(keys)}: no string: {got!r}"
    return got


def seated(pane: str, name: str) -> dict[str, object]:
    """An idle agent NAME in PANE (W:pN), its tab W:tN: the stand-in world's form (herdr.py)."""
    w, n = pane.split(":p")
    return {
        "name": name,
        "pane_id": pane,
        "workspace_id": w,
        "tab_id": f"{w}:t{n}",
        "agent_status": "idle",
        "ready_at": 0,
    }


def herdr(s: Scratch, *args: str) -> object:
    """Herdr's JSON answer to ARGS."""
    return json.loads(s.run(["herdr", *args]).out)


def panes(s: Scratch) -> list[Pane]:
    """Every pane Herdr lists."""
    got = seq(at(herdr(s, "pane", "list"), "result", "panes"))
    return [Pane(text(p, "workspace_id"), text(p, "tab_id"), text(p, "pane_id")) for p in got]


def agents(s: Scratch) -> dict[str, Agent]:
    """Every agent Herdr lists, by pane."""
    got = seq(at(herdr(s, "agent", "list"), "result", "agents"))
    listed = [
        Agent(
            text(a, "name"),
            text(a, "pane_id"),
            text(a, "tab_id"),
            text(a, "workspace_id"),
            text(a, "cwd") if "cwd" in keys(a) else "",
        )
        for a in got
    ]
    return {a.pane: a for a in listed}


def label_of(s: Scratch, tab: str) -> str:
    """TAB's label, as Herdr's `tab get` prints it."""
    return text(herdr(s, "tab", "get", tab), "result", "tab", "label")


def worker_in_lane(s: Scratch) -> None:
    """The module docstring: its clause map, A1 to A5."""
    world = s.root / "herdr"
    world.mkdir()
    before = {
        "w0:p1": seated("w0:p1", "director"),
        "gh12:p2": seated("gh12:p2", "gh12"),
        "gh13:p3": seated("gh13:p3", "gh13"),
    }
    (world / "agents.json").write_text(json.dumps(before))
    unroute(s)
    s.env["FAKE_HERDR"] = str(world)
    s.identity()
    supervisor = {
        "OCTO_FEATHER_ROLE": "supervisor",
        "OCTO_FEATHER_PARENT": "w0:p1",
        "HERDR_PANE_ID": "gh12:p2",
        "HERDR_WORKSPACE_ID": "gh12",
    }
    first = panes(s)
    held_before = {p.tab for p in first}
    elsewhere = sorted(p for p in first if p.workspace != "gh12")
    gh12_tabs = {p.tab for p in first if p.workspace == "gh12"}

    spawned: dict[str, Path] = {}
    for ticket in TICKETS:
        wt = s.root / "worktrees" / ticket
        wt.mkdir(parents=True)
        name = f"implementer-{ticket}"
        cmd = [str(ASSETS / "herdr-spawn"), "--workspace", "gh12", "--role", "implementer"]
        ran = s.run([*cmd, "--name", name, "--cwd", str(wt)], env=supervisor)  # A1: exit 0
        show(f"$ herdr-spawn --workspace gh12 --role implementer --name {name}: {ran.out}")
        spawned[name] = wt.resolve()

    listed = panes(s)
    by_pane = agents(s)
    for p in listed:
        show(f"herdr: {p.workspace} {p.tab} {p.pane} {getattr(by_pane.get(p.pane), 'name', '')}")

    # The Given holds after: the supervisor still in its pane and tab in gh12.
    sup = by_pane.get("gh12:p2")
    assert sup is not None, "the supervisor's pane gh12:p2 gone"
    assert (sup.name, sup.tab, sup.workspace) == ("gh12", "gh12:t2", "gh12"), sup

    # A2: Herdr lists exactly one agent per implementer.
    mine = {n: [a for a in by_pane.values() if a.name == n] for n in spawned}
    assert all(len(v) == 1 for v in mine.values()), f"agents per implementer: {mine}"
    agent_of = {n: v[0] for n, v in mine.items()}

    # A3: their own tabs: each new and labelled its implementer's name (so two distinct tabs).
    for n, a in agent_of.items():
        assert a.tab not in held_before, f"{n} is in tab {a.tab}, held before the spawns"
        label = label_of(s, a.tab)
        assert label == n, f"{n}'s tab {a.tab} labelled {label!r}"

    # A2, each at its ticket's worktree (after A3: a held pane's agent has no cwd of a spawn).
    for n, a in agent_of.items():
        assert a.cwd, f"{n}: Herdr shows no working directory"
        assert Path(a.cwd) == spawned[n], (n, a.cwd, spawned[n])

    # A4: in gh12: each implementer, its pane and its tab in gh12.
    for n, a in agent_of.items():
        row = next(p for p in listed if p.pane == a.pane)
        assert a.workspace == row.workspace == "gh12", (n, a, row)
        assert row.tab == a.tab, (n, a, row)
        assert a.tab.startswith("gh12:"), (n, a.tab)

    # A5: no other workspace: none of either outside gh12, the others as before, gh12 + 2 tabs.
    outside = [p for p in listed if p.workspace != "gh12"]
    theirs = [p for p in outside if getattr(by_pane.get(p.pane), "name", "") in spawned]
    theirs += [p for p in outside if label_of(s, p.tab) in spawned]
    assert not theirs, f"an implementer outside gh12: {theirs}"
    assert sorted(outside) == elsewhere, f"other workspaces changed: {elsewhere} -> {outside}"
    gh12_now = {p.tab for p in listed if p.workspace == "gh12"}
    want = gh12_tabs | {a.tab for a in agent_of.values()}
    assert gh12_now == want, f"gh12 tabs {gh12_tabs} -> {gh12_now}"


if __name__ == "__main__":
    main(worker_in_lane)
