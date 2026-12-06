#!/usr/bin/env python3
"""Replay the status-file merge driver on real merges: for each merge, each docs/specs/*.status.json both parents
changed since their merge base, run `octo-feather-spec-status merge` on base, first parent (ours), second (theirs) and
compare its output with the committed merge's file, bytes and rows. Scratch for gh1484, read-only on the repo."""
import json, subprocess, sys, tempfile, os
S = sys.argv[1]
def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True)
def blob(rev, f):
    p = git("show", f"{rev}:{f}"); return p.stdout if p.returncode == 0 else ""
tot_files = tot_same = tot_rows = tot_rows_same = 0
for c in sys.argv[2:]:
    p1, p2 = git("rev-list", "--parents", "-n1", c).stdout.split()[1:]
    mb = git("merge-base", p1, p2).stdout.strip()
    ch = lambda a, b: set(git("diff", "--name-only", a, b, "--", "docs/specs/*.status.json").stdout.split())
    files = sorted(ch(mb, p1) & ch(mb, p2))
    print(f"== {c[:10]} ({len(files)} status files both sides changed)")
    for f in files:
        with tempfile.TemporaryDirectory() as d:
            paths = [os.path.join(d, n) for n in ("O", "A", "B")]
            for pth, rev in zip(paths, (mb, p1, p2)):
                open(pth, "w").write(blob(rev, f))
            r = subprocess.run([S, "merge", *paths, f], capture_output=True, text=True)
            out = open(paths[1]).read()
        want = blob(c, f)
        O, A, B, H = (json.loads(x or "{}").get("criteria", {}) for x in (blob(mb, f), blob(p1, f), blob(p2, f), want))
        M = json.loads(out).get("criteria", {}) if r.returncode == 0 else {}
        both = [i for i in set(A) | set(B) if A.get(i) != O.get(i) and B.get(i) != O.get(i) and A.get(i) != B.get(i)]
        same_rows = sum(M.get(i) == H.get(i) for i in both)
        for i in sorted((set(M) | set(H)) - set(both)):
            if M.get(i) != H.get(i):
                st = lambda x: None if x is None else f"{x['status']} {x.get('record')}"
                print(f"   other row differs: {f.split('/')[-1]}#{i}: base {st(O.get(i))}, ours {st(A.get(i))}, "
                      f"theirs {st(B.get(i))}, driver {st(M.get(i))}, hand {st(H.get(i))}")
        took = len([l for l in r.stderr.splitlines() if "took main's row" in l])
        refusal = "; ".join(l for l in r.stderr.splitlines() if "took main's row" not in l)
        tot_files += 1; tot_same += out == want; tot_rows += len(both); tot_rows_same += same_rows
        print(f"   {f.split('/')[-1]}: exit {r.returncode}, file {'==' if out == want else '!='} hand resolution, "
              f"rows both changed {len(both)}, equal to hand {same_rows}, printed as taken from main {took} {refusal}")
print(f"total: files {tot_same} of {tot_files} byte-equal; rows both changed equal to hand {tot_rows_same} of {tot_rows}")
