#!/usr/bin/env python3
"""octo-feather-start --spec-pr's steps: a spec PR's supervisor named by the director (#1616;
issue-lifecycle #gates-merge, #acceptance-spec-pr-supervisor). octo-feather-start (its header)
runs this file around its own spawn, so the launch is the one every supervisor gets.

check PR: the open spec PR record whose `pr` is PR (lane_cli.SpecPrs of). Prints its name
spec-<slug>, a tab, and the supervisor it names now ("" when none, or one Herdr no longer finds
under that name: `herdr agent get <pane>` names no agent spec-<slug> there; a new one replaces
it). Refused, nothing started: no open record, exit 66, naming why (an archived one's reason) and
the fix; the record naming a supervisor Herdr finds there under its name, exit 73, naming it.

named PR WAS: reads herdr-spawn's line (name= ... pane= ...) on stdin; writes its pane as the
record's `supervisor` while the record still names WAS (SpecPrs supervise), then sends it one
pointer with herdr-say (POINTER: the record, the PR and head, its one job; the rules stay with
the commands it names). Prints `spec PR #<n>: supervisor <pane> in space spec-<slug> (<space id>);
record <path>; pointer sent`. A record not written exits 1 naming the pane to close; a pointer
not delivered exits 1 with the herdr-say that re-sends it by hand.

Its parent is the director: herdr-spawn records its spawn line in the director's log (the caller
owns director.toml's pane), which octo-feather-handoff parent resolves to director.toml's pane.
It owns no hand-off log (it spawns no worker): `octo-feather-handoff spawn --caller` finds none
for its pane, so a spawn of its own records nothing. Herdr's answers are read through
herdr_scope.py (agent_name), as director_relaunch.py reads them. Standard library only (AGENTS.md
Rules, kit scripts).
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

from lane_cli import Refuse, SpecPrs, pr_number, state_dir

KIT = Path(__file__).resolve().parent.parent
ASSETS = KIT / ".agents" / "skills" / "herdr-comms" / "assets"
ME = "octo-feather-start --spec-pr"
POINTER = (
    "Spec PR supervisor (octo-feather-start --spec-pr): PR #{pr} ({repository}, branch {branch}) at"
    " head {head}; its record {path}. Your one job: the PR body's ## Merge ask section, as a lane's"
    " supervisor writes it; then `octo-feather-lane merge-ask {pr}`; then"
    " `octo-feather-lane merge {pr} {head}`, which waits for a relay as a lane's does."
    " Nothing else."
)


def _load(name: str, path: Path) -> Any:  # noqa: ANN401 (a kit file loaded by path: untyped)
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    assert spec
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class Stop(Exception):  # noqa: N818 (a refusal with its exit)
    def __init__(self, rc: int, why: str) -> None:
        super().__init__(why)
        self.rc = rc


def check(pr: int) -> str:
    """The `check` line (module docstring)."""
    specs = SpecPrs(state_dir(), Refuse)
    rec = specs.of(pr)
    if rec is None:
        ended = specs.ended(pr)
        why = f"its record ended ({ended.reason}, {ended.path})" if ended else "none"
        msg = (
            f"no open spec PR record in {specs.dir} has pr = {pr} ({why}): nothing started; name"
            " an open spec PR, or publish it with octo-feather-spec-pr on its spec/<slug>"
            " branch, then rerun"
        )
        raise Stop(66, msg)
    if rec.supervisor:
        scope = _load("herdr_scope", ASSETS / "herdr_scope.py")
        try:
            found = scope.agent_name(rec.supervisor)
        except scope.HerdrFailedError as e:
            msg = f"herdr agent get {rec.supervisor} failed ({e}): nothing started"
            raise Stop(e.rc, msg) from e
        except scope.BadAnswerError as e:
            raise Stop(scope.BAD_ANSWER, f"{e}: nothing started") from e
        if found == rec.name:
            msg = (
                f"spec PR #{pr} ({rec.slug}) has a live supervisor: {rec.supervisor} (Herdr agent"
                f" {rec.name}, in {specs.dir / (rec.slug + '.toml')}); nothing started"
            )
            raise Stop(73, msg)
    return f"{rec.name}\t{rec.supervisor}"


def named(pr: int, was: str, line: str) -> str:
    """The `named` line (module docstring)."""
    got = dict(w.split("=", 1) for w in line.split() if "=" in w)
    pane = got.get("pane", "")
    if ":" not in pane:
        raise Stop(1, f"herdr-spawn printed no pane ({line.strip()[:200]!r}): nothing recorded")
    try:
        path, rec = SpecPrs(state_dir(), Refuse).supervise(pr, was, pane)
    except Refuse as e:
        raise Stop(1, f"supervisor {pane} started, not recorded: {e}") from e
    text = POINTER.format(
        pr=pr, repository=rec.repository, branch=rec.branch, head=rec.head, path=path
    )
    p = subprocess.run(
        [str(ASSETS / "herdr-say"), pane, text],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    if p.returncode:
        said = (p.stderr or p.stdout).strip().splitlines()
        msg = (
            f"supervisor {pane} recorded in {path}, pointer not delivered (herdr-say exit"
            f" {p.returncode}: {said[-1][:200] if said else 'no output'}): look at the pane, and"
            f" when it lacks it re-send by hand: herdr-say {shlex.quote(pane)} {shlex.quote(text)}"
        )
        raise Stop(1, msg)
    space = pane.split(":", 1)[0]
    said = f"spec PR #{pr}: supervisor {pane} in space {rec.name} ({space})"
    return f"{said}; record {path}; pointer sent"


def main(argv: list[str]) -> int:
    try:
        match argv:
            case ["check", pr]:
                print(check(pr_number(pr)))  # noqa: T201
            case ["named", pr, was]:
                print(named(pr_number(pr), was, sys.stdin.read()))  # noqa: T201
            case _:
                sys.stderr.write(f"usage: {Path(__file__).name} check PR | named PR WAS\n")
                return 64
    except Stop as e:
        sys.stderr.write(f"{ME}: {e}\n")
        return e.rc
    except Refuse as e:
        sys.stderr.write(f"{ME}: {e}; nothing started\n")
        return 65
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
