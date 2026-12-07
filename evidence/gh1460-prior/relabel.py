#!/usr/bin/env python3
"""relabel.py: the kit's flipped rows become prior by the set-once path (ticket #1488, owner ruling 2026-12-04
#1460; rule: issue-lifecycle #spec-status-prior).

The rows: each B3 row of evidence/gh1410-flip/flip-list (built with no evidence record and no proof at head, flipped
to planned by PR #1432) that each docs/specs/*.status.json at the working tree still holds planned with pr null,
recounted every run, never the committed list. The set: prior_at, the default branch's commit (`octo-feather-gate
base`: HEAD's merge base with it), whose spec text those rows describe.

Run from the kit root:
  list    write prior-list (spec, anchor, reason) beside this file and print it with the count; no row left (after
          apply): says so and leaves the committed list as it is.
  apply   each status file with no prior_at gets the set: prior_at, and each of its rows prior ({"status": "prior",
          "pr": null}, the form scripts/octo-feather-spec-status writes); a file with no such row gets prior_at
          alone (an empty set: it can gain none later). A file that has prior_at is left as it is (written once).
          Then `scripts/octo-feather-spec-status check docs/specs`. A second apply changes nothing.
A row whose element text (scripts/spec_anchors.py's reading, as check reads it) differs between prior_at and the
working tree stays planned: check fails a prior row whose text changed since prior_at. list names each B3 row not
relabelled, with why.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FLIP_LIST = ROOT / "evidence/gh1410-flip/flip-list"
PRIOR_LIST = HERE / "prior-list"
SPEC_STATUS = ROOT / "scripts/octo-feather-spec-status"
sys.path.insert(0, str(ROOT / "scripts"))
from spec_anchors import anchors  # noqa: E402  # the kit's one reader of a spec's anchors, as check reads them

PLANNED = {"status": "planned", "pr": None}
PRIOR = {"status": "prior", "pr": None}
REASON = ("flipped by PR #1432 (B3: built, no evidence record, no proof at head), planned with pr null at the working "
          "tree; prior by the set-once path (owner ruling 2026-12-04 #1460)")


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def base() -> str:
    """The default branch's commit the set describes: `octo-feather-gate base`, as spec-status init writes it."""
    p = subprocess.run([sys.executable, str(ROOT / "scripts/octo-feather-gate"), "base"], cwd=ROOT,
                       capture_output=True, text=True)
    if p.returncode or not p.stdout.split():
        sys.exit(f"relabel: no default branch readable (octo-feather-gate base: {p.stderr.strip() or p.stdout})")
    return p.stdout.split()[0]


def b3() -> list[tuple[str, str]]:
    """flip-list's B3 rows: (spec, anchor)."""
    lines = FLIP_LIST.read_text(encoding="utf-8").splitlines()[1:]
    return [(c[0], c[1]) for c in (ln.split("\t") for ln in lines) if c[3] == "B3"]


def status_files() -> list[Path]:
    return sorted((ROOT / "docs/specs").glob("*.status.json"))


def unchanged(spec: str, at: str) -> set[str]:
    """The anchors of docs/specs/SPEC.spec.html whose element text at AT equals the working tree's."""
    rel = f"docs/specs/{spec}.spec.html"
    p = git("show", f"{at}:{rel}")
    if p.returncode:
        return set()
    old, new = anchors(p.stdout), anchors((ROOT / rel).read_text(encoding="utf-8"))
    return {k for k, v in old.items() if new.get(k) == v}


def rows(at: str) -> tuple[list[tuple[str, str]], list[tuple[str, str, str]]]:
    """(the rows that become prior, in flip-list's order; each B3 row left out, with why), the working tree read."""
    data = {f.name.removesuffix(".status.json"): json.loads(f.read_text(encoding="utf-8")) for f in status_files()}
    same = {spec: unchanged(spec, at) for spec in data}
    take, left = [], []
    for spec, anchor in b3():
        row = data.get(spec, {}).get("criteria", {}).get(anchor)
        if row != PLANNED:
            left.append((spec, anchor, f"held {json.dumps(row)} at the working tree, not planned with pr null"))
        elif "prior_at" in data[spec]:
            left.append((spec, anchor, f"its file has prior_at {data[spec]['prior_at']} already (written once)"))
        elif anchor not in same[spec]:
            left.append((spec, anchor, f"its text differs between {at[:12]} and the working tree"))
        else:
            take.append((spec, anchor))
    return take, left


def do_list() -> None:
    at = base()
    take, left = rows(at)
    for spec, anchor, why in left:
        print(f"relabel: not relabelled: {spec}#{anchor}: {why}")
    if not take:
        print(f"relabel: no B3 row planned with pr null: nothing to relabel; {PRIOR_LIST.name} left as committed")
        return
    text = "spec\tanchor\treason\n" + "".join(f"{s}\t{a}\t{REASON}\n" for s, a in take)
    PRIOR_LIST.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    print(f"relabel: {len(take)} rows become prior at {at[:12]} ({len(left)} B3 rows not relabelled): "
          f"{HERE.name}/{PRIOR_LIST.name}")


def do_apply() -> None:
    at = base()
    take, _ = rows(at)
    for f in status_files():
        data = json.loads(f.read_text(encoding="utf-8"))
        if "prior_at" in data:
            print(f"relabel: {f.name}: prior_at {data['prior_at']} already: left as it is")
            continue
        spec = f.name.removesuffix(".status.json")
        ids = [a for s, a in take if s == spec]
        crit = {k: dict(PRIOR) if k in ids else v for k, v in data["criteria"].items()}
        out = {k: v for k, v in data.items() if k != "criteria"} | {"prior_at": at, "criteria": crit}
        f.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")  # as spec-status writes a file
        print(f"relabel: {f.name}: prior_at {at[:12]}, {len(ids)} rows prior")
    sys.stdout.flush()  # before check's own output
    subprocess.run([str(SPEC_STATUS), "check", "docs/specs"], cwd=ROOT, check=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("apply")
    a = ap.parse_args()
    if a.cmd == "list":
        do_list()
    else:
        do_apply()


if __name__ == "__main__":
    main()
