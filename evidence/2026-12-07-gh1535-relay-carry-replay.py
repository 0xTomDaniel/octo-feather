#!/usr/bin/env python3
"""Replay of the relay carry rule (#1607; spec issue-lifecycle #gates-merge-guard) against the director's relays
of seven merged PRs, each from its approved head to its relayed head, read-only: nothing is relayed or recorded.

  uv run --locked python evidence/2026-12-07-gh1535-relay-carry-replay.py [--log FILE] [--out FILE]

Run in a checkout of 0xTomDaniel/octo-feather holding every commit (git fetch origin). For each PR of PRS, its last
relay line in the director's log (--log, default $(octo-feather-state)/director.handoffs.jsonl, kind relay, the
line with "approved") gives the approved head A and the head H; the base is main as it stood when the PR merged
(the first parent of the merge commit on origin/main whose second parent is H), as merge's own read had it before
the merge. The PR is read as the relay reads it (post_merge's ask_of, its gh reads live, every docs/specs status
file), then the rule itself runs: merge_ask.relay_proof (carried, with its proof, or why not) and
post_merge.relay_left (each commit that still needs the owner). Writes the table and each PR's lines as markdown
to --out (default the evidence file beside this script, .md for .py). Kit modules are imported from this checkout's
scripts/: this replays the rule as committed here. REPLAY_PRS (PR numbers, space-separated) narrows the run, for a
smoke. Each PR's result is set against the director's call (DIFFERS: why one differs).
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import merge_ask  # noqa: E402
import post_merge  # noqa: E402

REPO = "0xTomDaniel/octo-feather"
PRS = tuple(int(x) for x in os.environ.get("REPLAY_PRS", "1506 1501 1537 1516 1561 1525 1556").split())
# the director's by-hand call on each relay (its log line's "owner" link: the owner's word, or the ruling of
# 2026-12-06 the director applied by hand, #1535 comment 7461544515)
RULING = "https://github.com/0xTomDaniel/octo-feather/issues/1535#issuecomment-7461544515"
# Why the rule's result differs from the director's by-hand call, per PR, read from git (a PR whose result differs and
# has no entry here is printed `unexplained`; an entry for a PR that agrees is printed `stale`).
DIFFERS = {
    1556: (
        "the director carried the relay under the ruling, naming 6e9315a5, 479f971d and 9239d516; the landing "
        "9239d516 also brings in 746663d4, the worker's earlier merge of main (f2dd8d32) that the approved head "
        "7f354113 does not hold. Its resolution adds a line to tests/gate/kit/agent_scope.py (`git show "
        "--remerge-diff 746663d4 -- tests/gate/kit/agent_scope.py`: line 199, a command typed after the spawn), a "
        "file with no conflict in that merge: a fix with no text conflict, which the ruling never carries. The rule "
        "rightly sends it to the owner."
    ),
}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, cwd=ROOT).stdout


def relay_line(log: Path, pr: int) -> dict[str, object]:
    rows = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
    got = [x for x in rows if x.get("kind") == "relay" and x.get("pr") == pr and x.get("approved")]
    if not got:
        sys.exit(f"replay: no relay of PR #{pr} with an approved head in {log}")
    return got[-1]


def base_of(head: str) -> str:
    for ln in git("log", "--merges", "--first-parent", "--format=%H %P", "origin/main").splitlines():
        c, *parents = ln.split()
        if len(parents) == 2 and parents[1] == head:  # noqa: PLR2004
            return parents[0]
    sys.exit(f"replay: no merge of {head[:12]} on origin/main's first-parent line")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--log", type=Path)
    ap.add_argument("--out", type=Path, default=Path(__file__).with_suffix(".md"))
    a = ap.parse_args()
    state = subprocess.run(["octo-feather-state"], capture_output=True, text=True, check=True).stdout.strip()
    log = a.log or Path(state) / "director.handoffs.jsonl"
    os.chdir(ROOT)
    files = [str(p) for p in sorted((ROOT / "docs" / "specs").glob("*.status.json"))]
    rows: list[str] = []
    detail: list[str] = []
    for pr in PRS:
        x = relay_line(log, pr)
        approved, head = str(x["approved"]), str(x["head"])
        base = base_of(head)
        with contextlib.redirect_stderr(io.StringIO()):
            s, _ = merge_ask.ask_of(pr, REPO, files, base)
        proof, why = merge_ask.relay_proof(s, approved, head)
        left = post_merge.relay_left(s, approved, head)
        owner = str(x.get("owner", ""))
        by_hand = "the ruling applied by hand" if owner == RULING else f"the owner's word ({owner})"
        tool = "carries by the tool alone" if proof else "needs the owner"
        agrees = (owner == RULING) == bool(proof)
        why = DIFFERS.get(pr, "")
        said = ("agrees" if not why else "stale explanation") if agrees else ("differs" if why else "unexplained")
        rows.append(
            f"| #{pr} | {approved[:12]} | {head[:12]} | {base[:12]} | {tool} | "
            f"{', '.join(ln.split()[0] for ln in left) or 'none'} | {by_hand} | {said} |"
        )
        detail += [f"### PR #{pr}: {approved[:12]} to {head[:12]} (base {base[:12]})", ""]
        detail += [f"carried: {proof}"] if proof else ["refused:", *(f"- {w}" for w in why)]
        detail += ["", "commits that do not carry, for the owner:", *(f"- `{ln.strip()}`" for ln in left or ["none"])]
        detail += ["", f"against the director's call: {said}{': ' + why if why else ''}", ""]
    out = [
        "# Relay carry rule replay (#1607, lane gh1535)",
        "",
        f"Built by `{Path(__file__).relative_to(ROOT)}` (its docstring says how), at kit commit "
        f"{git('rev-parse', 'HEAD').strip()[:12]}, read-only: no relay recorded.",
        "",
        "| PR | approved | head | base | the rule | commits needing the owner | the director's call | against it |",
        "|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        *detail,
    ]
    a.out.write_text("\n".join(out))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
