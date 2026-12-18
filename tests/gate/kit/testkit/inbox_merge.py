"""Lane gh98's tier 3 merge ask in the owner's inbox, as the inbox's merge ask scenarios and the
factory report's owner queue set it up (inbox_merge_ask.py, inbox_words.py, inbox_ruling.py,
inbox_stale.py, lane_report.py; #1674): RealCase's repo (testkit/merge_tier.py: realcase PR #1 at
H), lane gh98's record naming that PR, supervisor zs1:p1, issue gh98 (realcase #98) and the
realcase, the director at zd1:p1, Herdr's panes (testkit/herdr.py, FAKE_HERDR); `raised` runs the
supervisor's merge ask, tier_failed's tape answering it (`Failed:` listing demo#acceptance-c: tier
3), so the ask is raised as `octo-feather-lane merge-ask` raises it. The owner's terminal is a
directory outside any git repo."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import cast

from testkit import ROOT, Ran, Scratch, clock, kit
from testkit.merge_tier import TAPES, RealCase
from testkit.realcase import repo_view

INBOX = kit("octo-feather-inbox")
ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"  # the kit's herdr-say
RECORDED = Path(__file__).parent / "recordings" / "inbox-merge-ask-98.json"
REPO = "0xTomDaniel/octo-feather-realcase"
DIRECTOR, SUPERVISOR = "zd1:p1", "zs1:p1"
EARLIER = "2026-12-10T22:15:52Z"  # the director's question, two hours before
AT = "2026-12-11T02:15:52Z"
GOAL = "the realcase tier lane"
RAISED = (
    "inbox: merge ask {id} (PR #1 at e8bfbde9214f) is in the owner's inbox; who waits: lane "
    f"gh98's supervisor ({SUPERVISOR})"
)
# The variables an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
AGENT = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")


class World:
    """S's factory: RealCase's repo, lane gh98's record naming PR (#1 by default), director.toml,
    Herdr's director and (unless GONE) supervisor panes."""

    def __init__(self, s: Scratch, *, gone: bool = False, pr: int = 1) -> None:
        self.s = s
        self.case = RealCase(s)
        for k in (*AGENT, "HERDR_SESSION"):
            s.env.pop(k, None)
        st = Path(s.env["XDG_STATE_HOME"]) / "octo-feather"
        lanes = st / "lanes"
        lanes.mkdir(parents=True)
        (lanes / "gh98.toml").write_text(
            f'supervisor = "{SUPERVISOR}"\nrepository = "{REPO}"\nissue = "gh98"\npr = {pr}\n'
            f'goal = "{GOAL}"\nstarted_at = "2026-12-10T00:00:00Z"\n'
        )
        (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        self.herdr = s.root / "herdr"
        self.herdr.mkdir()
        panes = [(DIRECTOR, "director")] + ([] if gone else [(SUPERVISOR, "gh98")])
        agents = {
            p: {"name": n, "pane_id": p, "workspace_id": p.split(":")[0], "agent_status": "idle"}
            | {"tab_id": p.replace(":p", ":t")}
            for p, n in panes
        }
        (self.herdr / "agents.json").write_text(json.dumps(agents))
        s.env |= {"FAKE_HERDR": str(self.herdr), "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}"}
        self.cwd = s.root / "cwd"  # the owner's terminal: outside any git repo
        self.cwd.mkdir()
        clock(s, AT)

    def tape(self, *groups: str) -> None:
        """The gh stand-in answering tier_failed's merge ask and its raise's read of the
        directory's repository (repo_view), then GROUPS' recordings in order."""
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        ours = cast("dict[str, list[dict[str, object]]]", json.loads(RECORDED.read_text()))
        raises = [*tapes["tier_failed"], repo_view()]  # merge-ask reads its directory's repo
        self.s.gh.store("tape.json", raises + [r for g in groups for r in ours[g]])

    def merge_ask(self, pr: int = 1) -> Ran:
        """The supervisor's merge ask of PR in the lane's checkout: tier 3, passing."""
        st = ["--status", "docs/specs/demo.status.json"]
        r = self.s.run(
            [kit("octo-feather-lane"), "merge-ask", str(pr), *st],
            cwd=self.case.r,
            env={"HERDR_PANE_ID": SUPERVISOR, "OCTO_FEATHER_ROLE": "supervisor"},
        )
        sys.stdout.write(f"$ octo-feather-lane merge-ask {pr}  # exit {r.rc}\n{r.err}\n")
        return r

    def inbox(self, *args: str, want: int = 0, env: dict[str, str] | None = None) -> Ran:
        r = self.s.run([INBOX, *args], want=want, cwd=self.cwd, env=env)
        sys.stdout.write(
            f"$ octo-feather-inbox {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}\n"
        )
        return r

    def prompts(self, pane: str) -> list[str]:
        p = self.herdr / "prompts"
        got = p.read_text().splitlines() if p.exists() else []
        return [x.split("\t", 1)[1] for x in got if x.startswith(f"{pane}\t")]

    def comments(self) -> list[str]:
        return [x for x in self.s.gh.log() if " issue comment " in f" {x}"]


def raised(w: World, aid: str) -> None:
    r = w.merge_ask()
    assert "Tier: 3" in r.out, r.out
    assert RAISED.format(id=aid) in r.err.splitlines(), r.err
