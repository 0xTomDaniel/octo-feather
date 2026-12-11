#!/usr/bin/env python3
"""Replay of the relay carry rule (#1607; spec issue-lifecycle #gates-merge-guard) against the director's relays
of seven merged PRs, each from its approved head to its relayed head, through the public command only:
`octo-feather-lane relay <PR> <head> --approved <sha>` run as the director, its printed lines read back.

  python3 evidence/2026-12-07-gh1535-relay-carry-replay.py --out FILE [--pr N]... [--log FILE] [--scratch DIR]

Run in a checkout of 0xTomDaniel/octo-feather holding every commit (git fetch origin). For each PR (every one of
PRS, or each --pr), its last relay line in the director's log (--log, default $(octo-feather-state)/
director.handoffs.jsonl, kind relay, with "approved") gives the lane, the approved head A and the head H. The base is
main as it stood when the PR merged: the first parent of the merge commit on origin/main whose second parent is H.

Isolation (nothing of the box's state is written): per PR, under --scratch (default a temporary dir, removed after),
a `git clone --shared` of this checkout, detached at H, its origin/main set to that base and the gate's full-pass
notes (refs/notes/octo-feather-gate) fetched in; a state dir of its own (XDG_STATE_HOME) holding director.toml (the
pane the command runs from, HERDR_PANE_ID) and the lane's record naming the PR, so a carried relay is recorded only
in that scratch director.handoffs.jsonl. The qc reports and eval runs the command reads are the box's
(OCTO_FEATHER_QC_DIR, OCTO_FEATHER_QA_DIR), read only. gh reads are live. The command is this checkout's
scripts/octo-feather-lane: it replays the rule as committed here.

Writes --out (required; never a default over a tracked file): the table, then per PR the command, its exit and its
output verbatim, and how the result stands against the director's by-hand call (DIFFERS: why one differs; a PR that
differs with no entry is `unexplained`, an entry for one that agrees `stale explanation`). Exit 0 written; 2 setup.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "scripts" / "octo-feather-lane"
REPO = "0xTomDaniel/octo-feather"
PRS = (1506, 1501, 1537, 1516, 1561, 1525, 1556)
PANE = "replay:p1"  # the scratch director's pane
# The director's by-hand call on each relay: its log line's "owner" link is this ruling when the director applied
# the ruling of 2026-12-06 by hand, else the owner's own word.
RULING = "https://github.com/0xTomDaniel/octo-feather/issues/1535#issuecomment-7461544515"
DIFFERS = {
    1556: (
        "the director carried the relay under the ruling, naming 6e9315a5, 479f971d and 9239d516; the landing "
        "9239d516 also brings in 746663d4, the worker's earlier merge of main (f2dd8d32) that the approved head "
        "7f354113 does not hold. Its resolution adds a line to tests/gate/kit/agent_scope.py (`git show "
        "--remerge-diff 746663d4 -- tests/gate/kit/agent_scope.py`: a command typed after the spawn), a file with "
        "no conflict in that merge: a fix with no text conflict, which the ruling never carries. The rule rightly "
        "sends it to the owner."
    ),
}


def run(
    cmd: list[str], cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False)


def git(cwd: Path, *args: str) -> str:
    p = run(["git", *args], cwd)
    if p.returncode:
        sys.exit(f"replay: git {' '.join(args)} in {cwd}: {p.stderr.strip()}")
    return p.stdout.strip()


def relay_line(log: Path, pr: int) -> dict[str, object]:
    rows = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
    got = [x for x in rows if x.get("kind") == "relay" and x.get("pr") == pr and x.get("approved")]
    if not got:
        sys.exit(f"replay: no relay of PR #{pr} with an approved head in {log}")
    return got[-1]


def base_of(head: str) -> str:
    for ln in git(
        ROOT, "log", "--merges", "--first-parent", "--format=%H %P", "origin/main"
    ).splitlines():
        _, *parents = ln.split()
        if len(parents) == 2 and parents[1] == head:  # noqa: PLR2004
            return parents[0]
    sys.exit(f"replay: no merge of {head[:12]} on origin/main's first-parent line")


def world(d: Path, lane: str, pr: int, head: str, base: str) -> tuple[Path, dict[str, str]]:
    """PR's isolated world under D (the docstring): the clone and the command's environment."""
    clone, xdg = d / "repo", d / "xdg"
    git(d, "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(clone))
    git(
        clone,
        "fetch",
        "-q",
        str(ROOT),
        "+refs/notes/octo-feather-gate:refs/notes/octo-feather-gate",
    )
    git(clone, "update-ref", "refs/remotes/origin/main", base)
    git(clone, "checkout", "-q", "--detach", head)
    st = xdg / "octo-feather"
    (st / "lanes").mkdir(parents=True)
    (st / "director.toml").write_text(f'pane = "{PANE}"\n')
    (st / "lanes" / f"{lane}.toml").write_text(
        f'supervisor = "replay:p2"\nrepository = "{REPO}"\nissue = "{lane}"\npr = {pr}\ngoal = "replay"\n'
        'started_at = "2026-12-07T00:00:00Z"\n'
    )
    box = Path(
        git(ROOT, "rev-parse", "--show-toplevel")
    )  # the box's state, read only, as the command reads it
    state = Path(run(["octo-feather-state"], box).stdout.strip())
    env = {k: v for k, v in os.environ.items() if k not in ("HERDR_SESSION",)}
    env |= {
        "XDG_STATE_HOME": str(xdg),
        "HERDR_PANE_ID": PANE,
        "OCTO_FEATHER_QC_DIR": os.environ.get("OCTO_FEATHER_QC_DIR") or str(state / "qc"),
        "OCTO_FEATHER_QA_DIR": os.environ.get("OCTO_FEATHER_QA_DIR") or str(state / "qa"),
    }
    return clone, env


def replay(d: Path, x: dict[str, object]) -> tuple[list[str], list[str]]:
    """One PR's (table row, section)."""
    pr, lane = int(str(x["pr"])), str(x["lane"])
    approved, head = str(x["approved"]), str(x["head"])
    base = base_of(head)
    clone, env = world(d, lane, pr, head, base)
    cmd = [str(LANE), "relay", str(pr), head, "--approved", approved]
    p = run(cmd, clone, env)
    carried = p.returncode == 0
    owner = str(x.get("owner", ""))
    by_hand = "the ruling applied by hand" if owner == RULING else f"the owner's word ({owner})"
    note = DIFFERS.get(pr, "")
    if (owner == RULING) == carried:
        against = "stale explanation" if note else "agrees"
    else:
        against = "differs" if note else "unexplained"
    lines = (p.stdout + p.stderr).replace(str(d), "<scratch>").splitlines()
    marker = "commits after "
    i = next((n for n, ln in enumerate(lines) if ln.startswith(marker)), None)
    owed = [ln.split()[0] for ln in lines[i + 1 :] if ln.startswith("  ")] if i is not None else []
    tool = "carries by the tool alone" if carried else "needs the owner"
    row = [
        f"| #{pr} | {approved[:12]} | {head[:12]} | {base[:12]} | {tool} | {', '.join(owed) or 'none'} | "
        f"{by_hand} | {against} |"
    ]
    shown = " ".join(["octo-feather-lane", *cmd[1:]])
    section = [
        f"### PR #{pr}: {approved[:12]} to {head[:12]} (base {base[:12]})",
        "",
        f"`$ {shown}` (exit {p.returncode})",
        "",
        "```text",
        *lines,
        "```",
        "",
        f"Against the director's call: {against}" + (f". {note}" if note else ""),
        "",
    ]
    return row, section


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pr", type=int, action="append")
    ap.add_argument("--log", type=Path)
    ap.add_argument("--scratch", type=Path)
    a = ap.parse_args()
    state = run(["octo-feather-state"], ROOT).stdout.strip()
    log = a.log or Path(state) / "director.handoffs.jsonl"
    prs = tuple(a.pr or PRS)
    top = a.scratch or Path(tempfile.mkdtemp(prefix="relay-replay-"))
    rows: list[str] = []
    sections: list[str] = []
    try:
        for pr in prs:
            d = top / str(pr)
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True)
            row, section = replay(d, relay_line(log, pr))
            rows += row
            sections += section
            print(row[0], flush=True)
    finally:
        if not a.scratch:
            shutil.rmtree(top, ignore_errors=True)
    out = [
        "# Relay carry rule replay (#1607, lane gh1535)",
        "",
        f"Built by `{Path(__file__).relative_to(ROOT)}` (its docstring says how: the public relay command as the "
        f"director, in an isolated state dir and clone per PR), at kit commit {git(ROOT, 'rev-parse', 'HEAD')[:12]}. "
        "No relay recorded in the box's state.",
        "",
        "| PR | approved | head | base | the rule | commits needing the owner | the director's call | against it |",
        "|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        *sections,
    ]
    a.out.write_text("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
