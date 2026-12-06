#!/usr/bin/env python3
"""Replay main-into-lane merges: does a docs/specs/*.status.json conflict? Scratch analysis for gh1477."""
import subprocess, sys

def git(*a, ok=(0,)):
    p = subprocess.run(["git", *a], capture_output=True, text=True)
    if p.returncode not in ok:
        raise SystemExit(f"git {a}: {p.stderr}")
    return p.returncode, p.stdout

import os
DRV = ["-c", "merge.octo-status.driver=" + os.environ["DRV"]] if os.environ.get("DRV") else []
main = "origin/main"
line = set(git("rev-list", "--first-parent", main)[1].split())
since_sha = sys.argv[1]  # the #1432 merge on main
since_t = int(git("show", "-s", "--format=%ct", since_sha)[1])
refs = git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes")[1].split()
merges = git("rev-list", "--merges", "--format=%H %P %ct", *refs, "--since=2026-11-25")[1]
rows = []
for ln in merges.splitlines():
    if ln.startswith("commit "):
        continue
    parts = ln.split()
    if len(parts) != 4:
        continue
    c, p1, p2, t = parts
    if c in line or p2 not in line:
        continue  # main's own merges; merges of something other than main
    rows.append((int(t), c, p1, p2))
rows.sort()
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
picked = rows[-n:]
stats = {"before": [0, 0, 0], "since": [0, 0, 0]}  # merges, any-conflict, status-conflict
for t, c, p1, p2 in picked:
    rc, out = git(*DRV, "merge-tree", "--write-tree", "--name-only", "--no-messages", p1, p2, ok=(0, 1))
    files = out.splitlines()[1:] if rc else []
    st = [f for f in files if f.startswith("docs/specs/") and f.endswith(".status.json")]
    # p2 (main) contains #1432's merge?
    k = "since" if subprocess.run(["git", "merge-base", "--is-ancestor", since_sha, p2]).returncode == 0 else "before"
    s = stats[k]
    s[0] += 1; s[1] += bool(rc); s[2] += bool(st)
    subj = git("show", "-s", "--format=%cI %s", c)[1].strip()
    print(f"{c[:10]} {k:6} conflict={'y' if rc else 'n'} status={len(st)} {' '.join(x.split('/')[-1] for x in st)} | {subj[:90]}")
for k, (m, a, s) in stats.items():
    print(f"{k}: merges {m}, conflicted {a}, status-file conflict {s}")
