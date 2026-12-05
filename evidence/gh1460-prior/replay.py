#!/usr/bin/env python3
"""replay.py: Spec Chat's first kit spec PR (0xTomDaniel/spec-chat#25) through octo-feather-spec-pr's status step,
prior rows included (issue-lifecycle #spec-status-prior; ticket #1487, design #1460 comment 7440983073).

  python3 evidence/gh1460-prior/replay.py [--repo SRC] [--pr N]

SRC (default https://github.com/0xTomDaniel/spec-chat, or a local clone of it) is cloned into a scratch dir and its
pull/N/head fetched (N default 25). From that head: the accepted commit (every status file's accepted_commit, one),
the main the PR merged in (the second parent of the newest merge on the head's first-parent line), the specs (each
docs/specs/*.status.json there, its *.spec.html). Then, as the spec PR's status step runs: a branch at the accepted
commit, main merged in (git merge --no-ff), the scratch origin's default branch set to that main (so
`octo-feather-gate base` finds it, as on the spec PR's branch), `scripts/octo-feather-spec-status init SPEC
<accepted>` per spec, then one `check`. Nothing is pushed; the scratch dir is removed.

Every number comes from the kit's public CLI, never its code: each row's status and the counts line are what
`octo-feather-spec-status show` prints for the file init wrote. Printed per spec and in total: prior; planned, split
by this script alone into new (the id is no criterion of main's spec) and changed (it is one there: init wrote it
planned, so its element there differs); removed (a criterion of main's spec the accepted one drops). Main's and the
accepted spec's criterion ids are read here with the standard library's HTML parser (`data-acceptance-criterion`
elements' `data-anchor`). The totals are then compared with the expected ones, established without the kit (ticket
#1487, from the issue's text analysis): 666 unchanged and 147 owed by text (27 new, 120 changed), 1 removed. Stdlib
only (a kit script's rule, AGENTS.md).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATUS = ROOT / "scripts" / "octo-feather-spec-status"
WHO = {"GIT_AUTHOR_NAME": "replay", "GIT_AUTHOR_EMAIL": "replay@example.invalid",
       "GIT_COMMITTER_NAME": "replay", "GIT_COMMITTER_EMAIL": "replay@example.invalid"}


def git(w: Path, *args: str) -> str:
    p = subprocess.run(["git", "-C", str(w), *args], capture_output=True, text=True, env=os.environ | WHO)
    if p.returncode:
        sys.exit(f"git {' '.join(args)} failed: {p.stderr.strip()}")
    return p.stdout.strip()


# The expected totals (ticket #1487, the issue's analysis by criterion text, not by this kit's code).
EXPECTED = {"prior": 666, "new": 27, "changed": 120, "removed": 1}
ROW = re.compile(r"^  (\S+): (planned|prior|built)\b")
COUNTS = re.compile(r"^  (\d+) planned, (\d+) prior, (\d+) built")


class Ids(HTMLParser):
    """The data-anchor of each data-acceptance-criterion element of a spec page."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if "data-acceptance-criterion" in a and a.get("data-anchor"):
            self.ids.append(str(a["data-anchor"]))


def shown(w: Path, status: str) -> tuple[dict[str, str], tuple[int, int, int]]:
    """`octo-feather-spec-status show STATUS`: each row's status, and its counts line (planned, prior, built)."""
    p = subprocess.run([sys.executable, str(STATUS), "show", status], cwd=w, capture_output=True, text=True)
    lines = p.stdout.splitlines()
    rows = {m.group(1): m.group(2) for x in lines if (m := ROW.match(x))}
    counts = [tuple(int(g) for g in m.groups()) for x in lines if (m := COUNTS.match(x))]
    if len(counts) != 1:
        sys.exit(f"show {status}: no counts line: {p.stdout}{p.stderr}")
    c = counts[0]
    return rows, (c[0], c[1], c[2])


def main_merged(w: Path, head: str) -> str:
    """The main the newest merge on HEAD's first-parent line brought in."""
    for line in git(w, "rev-list", "--first-parent", "--parents", head).splitlines():
        shas = line.split()
        if len(shas) == 3:
            return shas[2]
    sys.exit(f"no merge of main on {head[:12]}'s first-parent line")


def replay(src: str, pr: int, tmp: Path) -> int:
    w = tmp / "w"
    subprocess.run(["git", "clone", "-q", "--no-checkout", src, str(w)], check=True)
    git(w, "fetch", "-q", "origin", f"pull/{pr}/head")
    head = git(w, "rev-parse", "FETCH_HEAD")
    main = main_merged(w, head)
    statuses = sorted(p for p in git(w, "ls-tree", "--name-only", head, "docs/specs/").split()
                      if p.endswith(".status.json"))
    accepted = {json.loads(git(w, "show", f"{head}:{s}"))["accepted_commit"] for s in statuses}
    if len(accepted) != 1:
        sys.exit(f"status files at {head[:12]} name {len(accepted)} accepted commits: {sorted(accepted)}")
    acc = accepted.pop()
    specs = [s.removesuffix(".status.json") + ".spec.html" for s in statuses]
    print(f"{src} #{pr}: head {head}, accepted {acc}, main merged {main}, {len(specs)} specs")
    git(w, "update-ref", "refs/remotes/origin/main", main)
    git(w, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    git(w, "checkout", "-q", "-b", "spec/replay", acc)
    git(w, "merge", "-q", "--no-ff", "--no-edit", main)
    for s in specs:
        if git(w, "diff", "--name-only", acc, "HEAD", "--", s):
            sys.exit(f"merging main changes {s} from the accepted text")
    had = [s for s in statuses if (w / s).exists()]
    print(f"status files in the merged tree before init: {', '.join(had) or 'none'}")
    total = {"prior": 0, "new": 0, "changed": 0, "removed": 0}
    print(f"{'spec':<28} {'prior':>6} {'new':>6} {'changed':>8} {'removed':>8}")
    for s in specs:
        p = subprocess.run([sys.executable, str(STATUS), "init", s, acc], cwd=w, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"init {s}: {(p.stderr or p.stdout).strip()}")
        rows, (n_planned, n_prior, n_built) = shown(w, s.replace(".spec.html", ".status.json"))
        on_main = subprocess.run(["git", "-C", str(w), "show", f"{main}:{s}"], capture_output=True, text=True)
        was = set(Ids(on_main.stdout).ids) if on_main.returncode == 0 else set()
        now = set(Ids(git(w, "show", f"{acc}:{s}")).ids)
        if set(rows) != now or n_built or [n_planned, n_prior] != [
                sum(v == "planned" for v in rows.values()), sum(v == "prior" for v in rows.values())]:
            sys.exit(f"show {s}: rows or counts disagree with the spec's criteria")
        changed = [i for i, v in rows.items() if v == "planned" and i in was]
        n = {"prior": n_prior, "new": n_planned - len(changed), "changed": len(changed), "removed": len(was - now)}
        total = {k: total[k] + v for k, v in n.items()}
        name = Path(s).name.removesuffix(".spec.html")
        print(f"{name:<28} {n['prior']:>6} {n['new']:>6} {n['changed']:>8} {n['removed']:>8}")
    print(f"{'total':<28} {total['prior']:>6} {total['new']:>6} {total['changed']:>8} {total['removed']:>8}")
    print(f"planned {total['new'] + total['changed']} ({total['new']} new, {total['changed']} changed), "
          f"prior {total['prior']}, removed {total['removed']}")
    print(f"expected (by text, ticket #1487): planned {EXPECTED['new'] + EXPECTED['changed']} ({EXPECTED['new']} new, "
          f"{EXPECTED['changed']} changed), prior {EXPECTED['prior']}, removed {EXPECTED['removed']}")
    gap = {k: total[k] - EXPECTED[k] for k in total if total[k] != EXPECTED[k]}
    print(f"difference: {gap or 'none'}" + (" (README.md: mockups#acceptance-reader-prototype, attribute only)"
                                            if gap == {"prior": -1, "changed": 1} else ""))
    p = subprocess.run([sys.executable, str(STATUS), "check", "docs/specs"], cwd=w, capture_output=True, text=True)
    print(f"octo-feather-spec-status check docs/specs: exit {p.returncode}: {(p.stdout + p.stderr).strip()}")
    return p.returncode


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="https://github.com/0xTomDaniel/spec-chat", help="the spec-chat clone or URL")
    ap.add_argument("--pr", type=int, default=25)
    a = ap.parse_args(argv)
    tmp = Path(tempfile.mkdtemp(prefix="gh1460-prior-"))
    try:
        return replay(a.repo, a.pr, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
