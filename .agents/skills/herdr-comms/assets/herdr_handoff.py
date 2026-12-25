#!/usr/bin/env python3
"""herdr_handoff.py: herdr-spawn's goal and hand-off for a shaper (roles spec #roles-shaper).

  herdr_handoff.py check ROLE [--resume] [--goal TEXT] [--brief-file FILE]
  herdr_handoff.py send PANE --goal TEXT --brief-file FILE

check, before any tab: a fresh shaper needs both, a non-blank goal and a hand-off file holding a
word; each one missing, blank, unreadable or empty is named, exit 64. Any other role, and a
--resume (its session already holds them), takes neither: given, exit 64. Exit 0 otherwise.

send, once the shaper in PANE takes prompts: `/goal TEXT`, then the file's text, each with
herdr-say beside this script and each read back in PANE before the next step. Shown means PANE's
recent text, folded to its letters and digits (Pi wraps, pads and renders a message), holds the
goal, and the hand-off's first and last lines that hold a word. Exit 0 once both are shown; else
69 naming the step (goal, hand-off) and why. Closing the tab is the caller's. Standard library
only (AGENTS.md: kit scripts).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOWN_WITHIN = 20.0  # s a delivered message gets to show in the pane
POLL = 0.25  # s between pane reads
LINES = "2000"  # of the pane's recent text read back


def fold(text: str) -> str:
    return "".join(c for c in text.casefold() if c.isalnum())


def handoff(args: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="herdr_handoff.py", add_help=False)
    p.add_argument("--goal")
    p.add_argument("--brief-file")
    p.add_argument("--resume", action="store_true")
    return p.parse_args(args)


def missing(goal: str | None, brief_file: str | None) -> list[str]:
    """What a fresh shaper's spawn lacks, each named."""
    out = list[str]()
    if goal is None:
        out.append("no --goal")
    elif not goal.strip():
        out.append("--goal is blank")
    if brief_file is None:
        out.append("no --brief-file")
        return out
    try:
        text = Path(brief_file).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        out.append(f"--brief-file {brief_file} unreadable ({e})")
        return out
    if not fold(text):
        out.append(f"--brief-file {brief_file} is empty")
    return out


def check(role: str, ns: argparse.Namespace) -> int:
    given = ns.goal is not None or ns.brief_file is not None
    if role != "shaper" or ns.resume:
        if not given:
            return 0
        why = "a resumed agent keeps them" if ns.resume else f"not for --role {role}"
        sys.stderr.write(
            f"herdr-spawn: --goal and --brief-file are a fresh shaper's only ({why}); spawn bare,"
            " then send the brief with herdr-say; not started\n"
        )
        return 64
    if lacks := missing(ns.goal, ns.brief_file):
        sys.stderr.write(
            "herdr-spawn: a shaper starts with its goal and the director's hand-off (roles spec"
            f" #roles-shaper): {'; '.join(lacks)}; not started, no tab opened\n"
        )
        return 64
    return 0


def pane_text(pane: str) -> str:
    cmd = ["herdr", "pane", "read", pane, "--source", "recent-unwrapped", "--lines", LINES]
    p = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return p.stdout if p.returncode == 0 else ""


def shown(pane: str, wants: list[str]) -> bool:
    """Whether PANE shows each of WANTS (folded), read again until SHOWN_WITHIN has passed."""
    end = time.monotonic() + SHOWN_WITHIN
    while True:
        text = fold(pane_text(pane))
        if all(fold(w) in text for w in wants):
            return True
        if time.monotonic() >= end:
            return False
        time.sleep(POLL)


def say(pane: str, step: str, text: str, wants: list[str]) -> str | None:
    """TEXT sent to PANE and read back as STEP; why not, else None."""
    p = subprocess.run(
        [str(HERE / "herdr-say"), pane, text],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    if p.returncode != 0:
        said = (p.stderr or p.stdout).strip().splitlines()
        last = said[-1][:300] if said else "no output"
        return f"step {step}: herdr-say {pane} exit {p.returncode} ({last})"
    if not shown(pane, wants):
        return f"step {step}: delivered, but pane {pane} does not show it within {SHOWN_WITHIN:g} s"
    return None


def send(pane: str, ns: argparse.Namespace) -> int:
    goal = str(ns.goal)
    brief = Path(str(ns.brief_file)).read_text(encoding="utf-8")
    worded = [x for x in brief.splitlines() if fold(x)]
    steps = [
        ("goal", f"/goal {goal}", [goal]),
        ("hand-off", brief, [worded[0], worded[-1]]),
    ]
    for step, text, wants in steps:
        if why := say(pane, step, text, wants):
            sys.stderr.write(f"herdr-spawn: the shaper's {why}\n")
            return 69
    return 0


def main(argv: list[str]) -> int:
    verb, target = [*argv, "", ""][:2]
    if verb not in ("check", "send") or not target:
        sys.stderr.write(__doc__ or "")
        return 64
    ns = handoff(argv[2:])
    return check(target, ns) if verb == "check" else send(target, ns)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
