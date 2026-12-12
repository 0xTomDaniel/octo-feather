"""roles spec #acceptance-worker-in-lane (#1734): a supervisor in lane workspace gh12 starts an
implementer for each of two ready tickets through the kit's herdr-spawn (`--workspace gh12 --role
implementer`, twice), and the testkit's Herdr stand-in (testkit/herdr.py, its FAKE_HERDR world)
shows both as their own tabs in gh12 and neither in any other workspace.

The world before the spawns: the director in w0, the supervisor in gh12 (the caller's pane), and
lane gh13's supervisor in gh13, so "no other workspace" has workspaces to land in. Every
observation is read back from Herdr (`herdr pane list`, `herdr agent list`, `herdr tab get`),
never from herdr-spawn's own output.

Clause map (posted on #1734 before tagging):
- Given a supervisor in workspace gh12: the caller's env is the supervisor's pane gh12:p2 (role
  supervisor, HERDR_WORKSPACE_ID gh12), that pane in gh12 in Herdr (setup, asserted held after).
- with two ready tickets: two ticket worktrees, gh21 and gh22 (setup).
- When it starts an implementer for each: herdr-spawn --workspace gh12 --role implementer once
  per ticket, each exit 0 (A1).
- Then Herdr shows both implementers: Herdr's agent list holds exactly one agent named per
  implementer, each launched as an implementer (its tab's OCTO_FEATHER_ROLE) at its ticket's
  worktree (A2).
- as their own tabs: each implementer's tab is new (no tab Herdr held before the spawns) and
  labelled with that implementer's name, so the two are distinct tabs (a tab has one label) (A3).
- in gh12: each agent, its pane and its tab are in workspace gh12 (A4).
- and in no other workspace: no pane outside gh12 runs either implementer and no tab outside
  gh12 bears either's name, every other workspace holds exactly the panes and tabs it held before
  the spawns, and gh12 gained exactly the two tabs (A5).
The Given holds after: the supervisor still in its pane in gh12.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from testkit import ROOT, Scratch, main, unroute

ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"
TICKETS = ("gh21", "gh22")


def show(line: str) -> None:
    """One observation on stdout, for the demo's output."""
    sys.stdout.write(line + "\n")


def seated(pane: str, name: str) -> dict[str, object]:
    """An idle agent NAME in PANE (W:pN), its tab W:tN."""
    w, n = pane.split(":p")
    return {
        "name": name,
        "pane_id": pane,
        "workspace_id": w,
        "tab_id": f"{w}:t{n}",
        "agent_status": "idle",
        "ready_at": 0,
    }


def panes(s: Scratch) -> list[dict[str, str]]:
    """Every pane Herdr lists, as {pane, tab, workspace}."""
    got = json.loads(s.run(["herdr", "pane", "list"]).out)["result"]["panes"]
    return [{"pane": p["pane_id"], "tab": p["tab_id"], "workspace": p["workspace_id"]} for p in got]


def agents(s: Scratch) -> dict[str, dict[str, str]]:
    """Every agent Herdr lists, by pane: its name, tab and workspace."""
    got = json.loads(s.run(["herdr", "agent", "list"]).out)["result"]["agents"]
    return {a["pane_id"]: {k: a[k] for k in ("name", "tab_id", "workspace_id")} for a in got}


def label_of(s: Scratch, tab: str) -> str:
    """TAB's label, as Herdr's `tab get` prints it."""
    return json.loads(s.run(["herdr", "tab", "get", tab]).out)["result"]["tab"]["label"]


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
    held_before = {p["tab"] for p in first}
    elsewhere = sorted(
        (p["workspace"], p["tab"], p["pane"]) for p in first if p["workspace"] != "gh12"
    )
    gh12_tabs = {p["tab"] for p in first if p["workspace"] == "gh12"}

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
    store = json.loads((world / "agents.json").read_text())  # each tab's env and cwd as made
    for p in listed:
        a = by_pane.get(p["pane"], {})
        show(f"herdr: {p['workspace']} {p['tab']} {p['pane']} {a.get('name', '')}")

    # The Given holds after: the supervisor still in its pane and tab in gh12.
    held = by_pane.get("gh12:p2")
    assert held == {"name": "gh12", "tab_id": "gh12:t2", "workspace_id": "gh12"}, held

    # A2: Herdr lists exactly one agent per implementer, launched as one at its ticket's worktree.
    mine = {n: [p for p, a in by_pane.items() if a["name"] == n] for n in spawned}
    assert all(len(v) == 1 for v in mine.values()), f"agents per implementer: {mine}"
    pane_of = {n: v[0] for n, v in mine.items()}

    # A3: their own tabs: each new and labelled its implementer's name (so two distinct tabs).
    tab_of = {n: by_pane[p]["tab_id"] for n, p in pane_of.items()}
    for n, t in tab_of.items():
        assert t not in held_before, f"{n} is in tab {t}, held before the spawns"
        label = label_of(s, t)
        assert label == n, f"{n}'s tab {t} labelled {label!r}"

    # A2, launched as an implementer at its ticket's worktree (its tab's env and cwd as made).
    for n, p in pane_of.items():
        env, cwd = store[p].get("env", {}), store[p].get("cwd", "")
        assert env.get("OCTO_FEATHER_ROLE") == "implementer", (n, env)
        assert Path(cwd) == spawned[n], (n, cwd, spawned[n])

    # A4: in gh12: each implementer, its pane and its tab in gh12.
    for n, p in pane_of.items():
        row = next(x for x in listed if x["pane"] == p)
        assert by_pane[p]["workspace_id"] == row["workspace"] == "gh12", (n, by_pane[p], row)
        assert tab_of[n].startswith("gh12:"), (n, tab_of[n])

    # A5: no other workspace: none of either outside gh12, the others as before, gh12 + 2 tabs.
    outside = [p for p in listed if p["workspace"] != "gh12"]
    theirs = [p for p in outside if by_pane.get(p["pane"], {}).get("name") in spawned]
    theirs += [p for p in outside if label_of(s, p["tab"]) in spawned]
    assert not theirs, f"an implementer outside gh12: {theirs}"
    now = sorted((p["workspace"], p["tab"], p["pane"]) for p in outside)
    assert now == elsewhere, f"other workspaces changed: {elsewhere} -> {now}"
    gh12_now = {p["tab"] for p in listed if p["workspace"] == "gh12"}
    assert gh12_now == gh12_tabs | set(tab_of.values()), f"gh12 tabs {gh12_tabs} -> {gh12_now}"


if __name__ == "__main__":
    main(worker_in_lane)
