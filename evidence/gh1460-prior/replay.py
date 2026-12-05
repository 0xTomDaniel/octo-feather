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

Printed per spec and in total, counted as octo-feather-spec-pr counts a written status file: prior (rows init wrote
prior), new planned (planned, the id not in main's spec or its text there unchanged), changed planned (planned, its
text on main differs from the accepted one) and removed (a criterion of main's spec the accepted one drops). Stdlib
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
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
STATUS = ROOT / "scripts" / "octo-feather-spec-status"
WHO = {"GIT_AUTHOR_NAME": "replay", "GIT_AUTHOR_EMAIL": "replay@example.invalid",
       "GIT_COMMITTER_NAME": "replay", "GIT_COMMITTER_EMAIL": "replay@example.invalid"}


def git(w: Path, *args: str) -> str:
    p = subprocess.run(["git", "-C", str(w), *args], capture_output=True, text=True, env=os.environ | WHO)
    if p.returncode:
        sys.exit(f"git {' '.join(args)} failed: {p.stderr.strip()}")
    return p.stdout.strip()


def spec_status() -> ModuleType:
    """octo-feather-spec-status as a module, for its criterion reader and anchors (as octo-feather-spec-pr loads it)."""
    sys.path.insert(0, str(STATUS.parent))
    loader = SourceFileLoader("octo_feather_spec_status", str(STATUS))
    mod = ModuleType(loader.name)
    loader.exec_module(mod)
    return mod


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
    mod = spec_status()
    total = {"prior": 0, "new": 0, "changed": 0, "removed": 0}
    print(f"{'spec':<28} {'prior':>6} {'new':>6} {'changed':>8} {'removed':>8}")
    for s in specs:
        p = subprocess.run([sys.executable, str(STATUS), "init", s, acc], cwd=w, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"init {s}: {(p.stderr or p.stdout).strip()}")
        rows = json.loads((w / s.replace(".spec.html", ".status.json")).read_text())["criteria"]
        on_main = subprocess.run(["git", "-C", str(w), "show", f"{main}:{s}"], capture_output=True, text=True)
        before = mod.anchors(on_main.stdout) if on_main.returncode == 0 else {}
        now = mod.anchors(git(w, "show", f"{acc}:{s}"))
        old = tmp / "main.spec.html"
        old.write_text(on_main.stdout if on_main.returncode == 0 else "")
        was = set(mod.criteria(old)) if on_main.returncode == 0 else set()
        planned = [i for i, r in rows.items() if r["status"] == "planned"]
        changed = [i for i in planned if i in before and before[i] != now.get(i)]
        n = {"prior": sum(r["status"] == "prior" for r in rows.values()), "new": len(planned) - len(changed),
             "changed": len(changed), "removed": len(was - set(rows))}
        total = {k: total[k] + v for k, v in n.items()}
        name = Path(s).name.removesuffix(".spec.html")
        print(f"{name:<28} {n['prior']:>6} {n['new']:>6} {n['changed']:>8} {n['removed']:>8}")
    print(f"{'total':<28} {total['prior']:>6} {total['new']:>6} {total['changed']:>8} {total['removed']:>8}")
    print(f"planned {total['new'] + total['changed']} ({total['new']} new, {total['changed']} changed), "
          f"prior {total['prior']}, removed {total['removed']}")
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
