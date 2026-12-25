"""The scenarios of tests/gate/kit/test_shaper_handoff.py, this file their command (testkit.main):
a shaper the director starts for the owner, through the kit's `herdr-spawn --role shaper` (roles
spec #roles-shaper), end to end in a copy of the kit with the testkit's Herdr and systemd stand-ins
(lane_stale.Factory: what each stands for).

refused (roles#acceptance-shaper-handoff-refused): without the goal, the hand-off file or both, or
with an empty hand-off file, the spawn is refused naming each missing one, and no tab opens.
landed (roles#acceptance-shaper-handoff): with both, `/goal TEXT` then the hand-off reach the new
shaper's pane, and the tab line prints only after the pane was read back showing both.
send_fails (roles#acceptance-shaper-handoff): Herdr refuses the goal's prompt; the spawn exits
non-zero naming the step, prints no tab line, and the tab is closed."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from lane_stale import Factory
from testkit import Scratch, main

if TYPE_CHECKING:
    from testkit import Ran

GOAL = "shape the usage pace view with the owner"
HANDOFF = "# Hand-off: usage pace\n\nOwner's words: show me the pace.\n\n- Open: which window?\n"


def spawn(f: Factory, *extra: str, want: int = 0) -> Ran:
    """The director's spawn of a shaper in F's worktree, EXTRA added; WANT its exit."""
    cmd = [str(f.kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn")]
    cmd += ["--role", "shaper", "--workspace", "w1", "--name", "shaper", "--label", "shaper"]
    return f.s.run([*cmd, "--cwd", str(f.wt), *extra], want=want)


def calls(f: Factory) -> list[str]:
    """Each call the Herdr world logged, in order."""
    log = f.d / "log"
    return log.read_text().splitlines() if log.exists() else []


def refused(s: Scratch) -> None:
    f = Factory(s)
    try:
        brief, empty = s.root / "handoff.md", s.root / "empty.md"
        brief.write_text(HANDOFF)
        empty.write_text("\n  \n")
        cases = {
            (): ["no --goal", "no --brief-file"],
            ("--goal", GOAL): ["no --brief-file"],
            ("--brief-file", str(brief)): ["no --goal"],
            ("--goal", GOAL, "--brief-file", str(empty)): [f"--brief-file {empty} is empty"],
        }
        for extra, named in cases.items():
            err = spawn(f, *extra, want=64).err
            assert all(n in err for n in named), (extra, err)
            assert ("no --goal" in err) == ("no --goal" in named), (extra, err)
        opened = [c for c in calls(f) if c.startswith("tab create")]
        assert not opened, f"a tab opened for a refused shaper: {opened}"
    finally:
        f.close()


def landed(s: Scratch) -> None:
    f = Factory(s)
    try:
        brief = s.root / "handoff.md"
        brief.write_text(HANDOFF)
        out = spawn(f, "--goal", GOAL, "--brief-file", str(brief)).out
        line = dict(x.split("=", 1) for x in out.split())
        pane = line["pane"]
        assert line["role"] == "shaper", out
        log = calls(f)
        goal = next(
            i for i, c in enumerate(log) if c.startswith(f"agent prompt {pane} /goal {GOAL} ")
        )
        handoff = log.index(f"agent prompt {pane} # Hand-off: usage pace")
        read = max(i for i, c in enumerate(log) if c.startswith(f"pane read {pane} "))
        assert goal < handoff < read, (goal, handoff, read, log)
        shown = s.run(["herdr", "pane", "read", pane]).out
        assert f"/goal {GOAL}" in shown, shown
        assert "- Open: which window?" in shown, shown
    finally:
        f.close()


def send_fails(s: Scratch) -> None:
    f = Factory(s)
    try:
        brief = s.root / "handoff.md"
        brief.write_text(HANDOFF)
        (f.d / "prompt-down").write_text("")
        ran = spawn(f, "--goal", GOAL, "--brief-file", str(brief), want=69)
        assert "tab=" not in ran.out, ran.out
        assert "step goal" in ran.err, ran.err
        agents: dict[str, object] = json.loads(Path(f.d / "agents.json").read_text())
        assert not agents, f"the shaper's tab left open: {agents}"
        assert any(c.startswith("tab close ") for c in calls(f)), calls(f)
    finally:
        f.close()


if __name__ == "__main__":
    main(refused, landed, send_fails)
