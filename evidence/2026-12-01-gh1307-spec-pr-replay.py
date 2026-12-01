#!/usr/bin/env python3
"""Replay of the four spec publications of 24-25 Nov 2026 through octo-feather-spec-pr (#1307,
design #275, owner ruling 2026-11-25 on #275).

  evidence/2026-12-01-gh1307-spec-pr-replay.py [--scratch DIR]

From scratch, per publication (#1248, #1264, #1270, #1282): a local origin (a --shared mirror
clone of 0xTomDaniel/octo-feather, refs/pull/* included, its main reset to main as it stood at
that publication), a clone of it on spec/<slug> at the accepted commit, the PR's free text (its
body after the first paragraph, verbatim) as notes.md, then this worktree's
scripts/octo-feather-spec-pr --dry-run --notes notes.md run in that clone (GH_REPO names GitHub's
repo for its gh reads: the overlap step's open PRs, today's). Then:

  status  each status file the replay committed, byte for byte against the PR head's; a
          difference is listed per top-level key and per criterion row.
  body    the --dry-run body's facts (acceptance time, id and commit; per spec the new count,
          new ids, kept and built counts, removed ids; main merges; overlap; the notes verbatim)
          against the original body's, as read by hand into ORIGINAL below (each read pinned by
          the quote it was read from, which must appear in the live PR body).

Every difference must be in EXPLAINED with its cause, and every EXPLAINED entry must be seen
(a stale explanation fails too). Exit 0: no unexplained difference; 1: some; 2: setup failed.

The mirror (DIR/mirror.git, default /home/exedev/scratch/gh1307) is a cache of GitHub, fetched
on each run; everything else under DIR/run is deleted and rebuilt. Reads GitHub only (git
fetch, gh pr view, gh pr list); writes nothing outside DIR. Kept with its evidence file under
evidence/ (frozen records of past runs, outside the kit's lint and type sets: pyproject.toml).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
SPEC_PR = KIT / "scripts" / "octo-feather-spec-pr"
REPO = "0xTomDaniel/octo-feather"
IL = "issue-lifecycle"

# One publication: its PR, slug, accepted commit, the main replayed against and why, and an
# optional label for a second replay of the same PR against another main.
PUBS = [
    {
        "run": "1248",
        "pr": 1248,
        "slug": "merge-tiers",
        "accepted": "387211490351e1f775853b4e990f97b6dd205639",
        "main": "7b39556a",
        "why_main": "first parent of merge 38ae99ff; main's tip (19:41Z) when the status commit "
        "08548de5 was made (19:45Z). The branch itself last merged main at d13a1e62 (d5c0f3bc, "
        "before the second Accept); 7b39556a (#1245) landed after and was never merged in.",
    },
    {
        "run": "1264",
        "pr": 1264,
        "slug": "merge-guard",
        "accepted": "3e23fd46c7f0d39d18788e6b12000840fd64bc76",
        "main": "7f1c2bf5",
        "why_main": "first parent of merge e3f772dc; the main the director merged in (48e12510).",
    },
    {
        "run": "1270",
        "fix": ["docs/specs/quality.spec.html"],
        "pr": 1270,
        "slug": "proven-built",
        "accepted": "5e2116385f4bdcbfce1b27b9e9a28d1da416efec",
        "main": "e3f772dc",
        "why_main": "main's tip (since 21:31Z) when the status commit 03c12dd6 was made (23:43Z) "
        "and the branch's base. The merge's first parent, f91867d7 (#1265, 23:46Z), landed 3 "
        "minutes after the status commit: replayed too, as run 1270-f91867d7.",
    },
    {
        "run": "1270-f91867d7",
        "fix": ["docs/specs/quality.spec.html"],
        "pr": 1270,
        "slug": "proven-built",
        "accepted": "5e2116385f4bdcbfce1b27b9e9a28d1da416efec",
        "main": "f91867d7",
        "why_main": "the first parent of merge a386a1fc, as the ticket names it; main 3 minutes "
        "after the publication.",
    },
    {
        "run": "1282",
        "pr": 1282,
        "slug": "retire-fallback",
        "accepted": "d08cd606cc897be8a132accd612449f2f92047b0",
        "main": "a386a1fc",
        "why_main": "first parent of merge 32130e87; the main the director merged in (ad24f87c).",
    },
]

# The original bodies' facts, read by hand; QUOTES must each appear in the live body. A fact the
# original does not state is absent from its dict (compared as "not stated").
ORIGINAL: dict[int, dict[str, object]] = {
    1248: {
        "quotes": [
            '(2026-11-24T19:44:23Z), id spec:merge-tiers:octo-feather::docs/specs/'
            "issue-lifecycle.spec.html, commit 387211490351e1f775853b4e990f97b6dd205639",
            "Criteria: 24 new, all planned; the 70 existing rows kept as they were (47 built).",
        ],
        "at": ["2026-11-24T19:44:23Z"],
        "id": ["spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html"],
        "commit": ["387211490351e1f775853b4e990f97b6dd205639"],
        f"{IL}.new": 24,
        f"{IL}.kept": 70,
        f"{IL}.built": 47,
        "main": [],
        "prose": "(his second Accept today: the first, 7355f48b, was overtaken by PR #1153 on main)",
    },
    1264: {
        "quotes": [
            "(2026-11-24T20:52:07Z), id spec:merge-guard:octo-feather::docs/specs/"
            "issue-lifecycle.spec.html, commit 3e23fd46c7f0d39d18788e6b12000840fd64bc76.",
            "Criteria: 4 new, all planned (acceptance-merge-guard-owner, acceptance-merge-guard-"
            "order, acceptance-merge-guard-head, acceptance-merge-relay-director-only); the 94 "
            "existing rows kept as they were (49 built).",
            "main 7f1c2bf5 merged in by git, no conflict",
        ],
        "at": ["2026-11-24T20:52:07Z"],
        "id": ["spec:merge-guard:octo-feather::docs/specs/issue-lifecycle.spec.html"],
        "commit": ["3e23fd46c7f0d39d18788e6b12000840fd64bc76"],
        f"{IL}.new": 4,
        f"{IL}.ids": [
            "acceptance-merge-guard-owner",
            "acceptance-merge-guard-order",
            "acceptance-merge-guard-head",
            "acceptance-merge-relay-director-only",
        ],
        f"{IL}.kept": 94,
        f"{IL}.built": 49,
        "main": ["7f1c2bf5"],
    },
    1270: {
        "quotes": [
            "(quality 2026-11-24T22:51:57Z, issue-lifecycle 2026-11-24T23:42:05Z), id "
            "spec:proven-built:octo-feather (docs/specs/quality.spec.html and docs/specs/"
            "issue-lifecycle.spec.html), commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec.",
            "Criteria: 7 new, all planned (quality: acceptance-reprove-stale, -reprove-row, "
            "-reprove-missing, -reprove-main, -reprove-once, acceptance-built-needs-paths; "
            "issue-lifecycle: acceptance-status-record); every existing row kept as it was.",
        ],
        "at": ["2026-11-24T22:51:57Z", "2026-11-24T23:42:05Z"],
        "id": ["spec:proven-built:octo-feather"],
        "commit": ["5e2116385f4bdcbfce1b27b9e9a28d1da416efec"],
        "quality.new": 6,
        "quality.ids": [
            "acceptance-reprove-stale",
            "acceptance-reprove-row",
            "acceptance-reprove-missing",
            "acceptance-reprove-main",
            "acceptance-reprove-once",
            "acceptance-built-needs-paths",
        ],
        f"{IL}.new": 1,
        f"{IL}.ids": ["acceptance-status-record"],
        "main": [],
    },
    1282: {
        "quotes": [
            "(review row retire-fallback, 2026-11-25), commit "
            "d08cd606cc897be8a132accd612449f2f92047b0, for docs/specs/quality.spec.html, "
            "roles.spec.html, issue-lifecycle.spec.html and skills.spec.html (octo-feather-"
            "accepted exits 0 on each).",
            "Criteria: none added or removed; every row kept as it was",
            "main merged in by git, no conflict",
        ],
        "at": ["2026-11-25"],
        "id": [],
        "commit": ["d08cd606cc897be8a132accd612449f2f92047b0"],
        "quality.new": 0,
        "roles.new": 0,
        f"{IL}.new": 0,
        "skills.new": 0,
        "quality.removed": [],
        "roles.removed": [],
        f"{IL}.removed": [],
        "skills.removed": [],
        "main": ["(no commit named)"],
    },
}

# Causes, by the ticket's three classes.
DEFECT, HAND, CTX = "command defect", "hand error in the original", "changed context"
CTX_OVERLAP = (
    f"{CTX}: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original "
    "body has no overlap line (the step did not exist)"
)
MS = f"{HAND} (rounding): the Accept time written to the second; the command copies the hand-off's createdAt whole (same instant)"
NOT_REMOVED = f"{HAND} (omission): the body does not say none was removed; the command does (the PR's status diff removes no row)"
NOT_REWORDED = (
    f"{HAND} (omission): the body names no criterion whose text changed; the command names them "
    "(how wide its list is: the 'vs the PR's own' difference, when there is one)"
)
WIDE = (
    f"{DEFECT} (#1305, status step): 'criterion text changed' counts every kept criterion whose "
    "text differs from the spec at main's status accepted_commit, so it also names criteria "
    "lanes already reworded on main (spec calls) since that spec was last accepted; the PR's own "
    "change (main's tip vs the accepted commit) is the reference here"
)
FIRST_RUN = (
    f"{DEFECT} (#1305, status step, several specs): after the first spec's init the step runs "
    "octo-feather-spec-status check on the whole docs/specs dir, before the later specs' init, so "
    "a later spec that adds criteria fails the check (missing criterion, no call names it); the "
    "refusal's fix (init that spec) and a rerun pass. The original director ran init on every "
    "spec before any check"
)
EXPLAINED: dict[tuple[str, str], str] = {
    **{(r, "overlap"): CTX_OVERLAP for r in ("1248", "1264", "1270", "1270-f91867d7", "1282")},
    ("1248", "at"): MS,
    ("1264", "at"): MS,
    ("1248", "main"): (
        f"{HAND}: main 7b39556a (#1245, templates spec only) landed 4 min before the status "
        "commit and the director published without merging it (GitHub merged it at 38ae99ff); "
        "the command's main step merges a moved main by rule"
    ),
    ("1248", f"{IL}.ids"): f"{HAND} (omission): the body gives the count, not the 24 ids; the command lists them",
    ("1248", "prose"): f"{HAND}: prose in the fact paragraph; by the terms on #275 the command writes none, free text goes in --notes",
    ("1248", f"{IL}.removed"): NOT_REMOVED,
    ("1264", f"{IL}.removed"): NOT_REMOVED,
    ("1248", f"{IL}.reworded"): NOT_REWORDED,
    ("1248", f"{IL}.reworded vs the PR's own"): WIDE + " (29 of the 31 named were already reworded on main since 2f2a4d69)",
    **{
        (r, f): c
        for r in ("1270", "1270-f91867d7")
        for f, c in {
            "first run exit": FIRST_RUN,
            "at": f"{HAND} (merging and rounding): one line naming both specs' Accept times to the second; the command gives one line per distinct acceptance (the two rows' ids differ), createdAt whole",
            "id": f"{HAND} (merging): the two rows' ids written as one (spec:proven-built:octo-feather (quality and issue-lifecycle)); the command names each row's id",
            "commit": "same commit on both acceptance lines (one line per row id)",
            "quality.reworded": NOT_REWORDED,
            f"{IL}.reworded": NOT_REWORDED,
            "quality.reworded vs the PR's own": WIDE + " (the PR rewords no quality criterion; all named were reworded on main since 44c4b559)",
            **{
                k: f"{HAND} (omission): 'every existing row kept as it was', no counts; the command counts kept and built rows and names none removed"
                for k in ("quality.kept", "quality.built", f"{IL}.kept", f"{IL}.built", "quality.removed", f"{IL}.removed")
            },
        }.items()
    },
    ("1270-f91867d7", "main"): (
        f"{CTX}: main f91867d7 (#1265) landed 3 min after the status commit; replayed against it "
        "the command merges it (the original did not: GitHub merged it at a386a1fc)"
    ),
    **{
        ("1270-f91867d7", f"status docs/specs/{IL}.status.json {row}"): (
            f"{CTX}: #1265 (in main f91867d7) re-proved this built row (pr 1153 -> 1265, new record "
            "and commit); the replay merged main and keeps main's row, so its file equals what "
            "merged on main (a386a1fc's), byte for byte; the PR head predates #1265"
        )
        for row in ("acceptance-archive-tears-down", "acceptance-merge-starts-routine")
    },
    ("1282", "at"): f"{HAND} (omission): the Accept date only (2026-11-25); the command gives each row's createdAt",
    ("1282", "id"): f"{HAND} (omission): names the review row (retire-fallback), not the ids; the command gives the four row ids",
    ("1282", "commit"): "same commit on each of the four acceptance lines (one line per row id)",
    ("1282", "main"): f"{HAND} (omission): 'main merged in by git' names no commit; the command names a386a1fc",
    **{("1282", f"{s}.reworded"): NOT_REWORDED for s in ("quality", "roles", "skills")},
    ("1282", "skills.reworded vs the PR's own"): WIDE + " (acceptance-launch-refuses-unloaded and acceptance-browser were reworded on main since 72636f5e)",
    **{
        ("1282", f"{s}.{k}"): f"{HAND} (omission): 'every row kept as it was', no counts; the command counts kept and built rows"
        for s in ("quality", "roles", IL, "skills")
        for k in ("kept", "built")
    },
}


def said(p: subprocess.CompletedProcess[str]) -> str:
    """A run's output and exit, a newline kept before the exit (the notes end without one)."""
    text = p.stdout + p.stderr
    return f"{text}{'' if text.endswith(chr(10)) or not text else chr(10)}exit {p.returncode}\n"


def sh(*cmd: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> str:
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False)
    if p.returncode:
        sys.stderr.write(f"setup: {' '.join(cmd)} failed ({p.returncode}): {p.stderr.strip()}\n")
        sys.exit(2)
    return p.stdout


def replay_facts(body: str) -> dict[str, object]:
    """The facts the command's --dry-run body states (its line forms: octo-feather-spec-pr body())."""
    f: dict[str, object] = {"at": [], "id": [], "commit": [], "main": [], "overlap": None}
    for line in body.split("\n\n", 1)[0].splitlines():
        if m := re.match(r'Spec acceptance: owner "Accept spec" on the review page \((\S+)\), id (\S+), commit (\w+)\.$', line):
            for k, v in zip(("at", "id", "commit"), m.groups(), strict=True):
                f[k].append(v)  # type: ignore[union-attr]
        elif m := re.match(r"Criteria: (\S+): (.*)\.$", line):
            name, rest = m.groups()
            parts = rest.split("; ")
            n = re.match(r"(\d+) new, all planned \((.*)\)$", parts[0])
            f[f"{name}.new"] = int(n.group(1)) if n else 0
            f[f"{name}.ids"] = n.group(2).split(", ") if n else []
            k = re.match(r"(\d+) existing rows kept as they were \((\d+) built\)$", parts[1])
            assert k, line
            f[f"{name}.kept"], f[f"{name}.built"] = int(k.group(1)), int(k.group(2))
            f[f"{name}.reworded"] = parts[2].removeprefix("criterion text changed: ")
            gone = parts[3].removeprefix("removed: ")
            f[f"{name}.removed"] = [] if gone == "none" else gone.split(", ")
        elif m := re.match(r"Main (\w+) merged in by git", line):
            f["main"].append(m.group(1))  # type: ignore[union-attr]
        elif line.startswith("Open PRs on the same specs: "):
            f["overlap"] = line.removeprefix("Open PRs on the same specs: ")
        else:
            raise SystemExit(f"setup: unknown body line {line!r}")
    return f


def same_fact(key: str, orig: object, rep: object) -> bool:
    if key == "main" and isinstance(orig, list) and isinstance(rep, list) and len(orig) == len(rep):
        return all(isinstance(o, str) and r.startswith(o) for o, r in zip(orig, rep, strict=True))
    return orig == rep


def own_rewording(w: Path, name: str, main: str, accepted: str, head: str) -> str:
    """Ground truth from git: the kept criteria (rows in both main's and the PR head's status
    file) whose criterion element differs between main's tip and the accepted commit, by
    octo-feather-spec-status's own anchors(), in the status file's order; 'none' when none."""
    spec, status = f"docs/specs/{name}.spec.html", f"docs/specs/{name}.status.json"
    loader = SourceFileLoader("octo_feather_spec_status", str(KIT / "scripts" / "octo-feather-spec-status"))
    mod = ModuleType(loader.name)
    loader.exec_module(mod)
    show = lambda rev, path: subprocess.run(["git", "-C", str(w), "show", f"{rev}:{path}"], capture_output=True, text=True, check=False).stdout  # noqa: E731
    on_main = json.loads(show(main, status) or '{"criteria": {}}')["criteria"]
    kept = [i for i in json.loads(show(head, status))["criteria"] if i in on_main]
    a, b = mod.anchors(show(main, spec)), mod.anchors(show(accepted, spec))
    return ", ".join(i for i in kept if a.get(i) != b.get(i)) or "none"


def status_rows(a: bytes, b: bytes) -> list[str]:
    """Top-level keys and criterion rows that differ between status files A and B."""
    ja, jb = json.loads(a), json.loads(b)
    out = [k for k in sorted(set(ja) | set(jb)) if k != "criteria" and ja.get(k) != jb.get(k)]
    ca, cb = ja.get("criteria", {}), jb.get("criteria", {})
    out += [i for i in sorted(set(ca) | set(cb)) if ca.get(i) != cb.get(i)]
    if not out and list(ca) != list(cb):
        out.append("criteria order")
    return out or ["bytes (same JSON, different formatting)"]


def replay(pub: dict[str, str], root: Path, mirror: Path, pr: dict[str, object]) -> tuple[str, list[tuple[str, str, str]], list[str]]:
    """One publication replayed: its output, its differences (fact, original, replay), info lines."""
    d = root / pub["run"]
    origin, w = d / "origin.git", d / "w"
    d.mkdir(parents=True)
    main = sh("git", "-C", str(mirror), "rev-parse", f"{pub['main']}^{{commit}}").strip()
    sh("git", "clone", "-q", "--mirror", "--shared", str(mirror), str(origin))
    sh("git", "-C", str(origin), "update-ref", "refs/heads/main", main)
    sh("git", "clone", "-q", "--shared", str(origin), str(w))
    sh("git", "-C", str(w), "checkout", "-q", "-b", f"spec/{pub['slug']}", pub["accepted"])
    sh("git", "-C", str(w), "config", "user.name", "gh1307 replay")
    sh("git", "-C", str(w), "config", "user.email", "gh1307-replay@example.invalid")
    body = str(pr["body"])
    notes = body.split("\n\n", 1)[1] if "\n\n" in body else ""
    (d / "notes.md").write_text(notes)
    env = {**os.environ, "GH_REPO": REPO}
    cmd = [str(SPEC_PR), "--dry-run", "--notes", str(d / "notes.md")]
    shown = f"$ cd {w} && GH_REPO={REPO} {SPEC_PR} --dry-run --notes {d / 'notes.md'}\n"
    p = subprocess.run(cmd, cwd=w, env=env, capture_output=True, text=True, check=False)
    out = shown + said(p)
    diffs: list[tuple[str, str, str]] = []
    info = [f"main replayed: {main[:12]} ({pub['why_main']})"]
    if p.returncode and pub.get("fix"):
        # the refusal's own fix ("as octo-feather-spec-status check says": the spec it names
        # initialized at the accepted commit), then the rerun the command's help prescribes
        diffs.append(("first run exit", "0", str(p.returncode)))
        for spec in pub["fix"]:
            fix = [str(KIT / "scripts" / "octo-feather-spec-status"), "init", spec, pub["accepted"]]
            f = subprocess.run(fix, cwd=w, capture_output=True, text=True, check=False)
            out += f"$ {' '.join(fix)}\n" + said(f)
        p = subprocess.run(cmd, cwd=w, env=env, capture_output=True, text=True, check=False)
        out += shown + said(p)
    if p.returncode:
        return out, [*diffs, ("exit", "0", str(p.returncode))], info
    head = str(pr["headRefOid"])
    statuses = sorted(
        {str(f["path"]) for f in pr["files"] if str(f["path"]).endswith(".status.json")}  # type: ignore[union-attr]
        | set(sh("git", "-C", str(w), "diff", "--name-only", "HEAD^", "HEAD").split())
    )
    for s in statuses:
        a = subprocess.run(["git", "-C", str(w), "show", f"{head}:{s}"], capture_output=True, check=False).stdout
        b = subprocess.run(["git", "-C", str(w), "show", f"HEAD:{s}"], capture_output=True, check=False).stdout
        same = a == b
        info.append(f"status {s}: {'byte for byte equal' if same else 'differs'} (PR {head[:8]} vs replay {sh('git', '-C', str(w), 'rev-parse', '--short=8', 'HEAD').strip()})")
        if not same:
            diffs += [(f"status {s} {r}", "PR head", "replay") for r in status_rows(a, b)]
    subj = sh("git", "-C", str(w), "log", "-1", "--format=%s", "HEAD").strip()
    orig_subj = sh("git", "-C", str(w), "log", "-1", "--format=%s", head).strip()
    info.append(f"status commit subject: original {orig_subj!r}; replay {subj!r} (prose, not compared)")
    text = p.stdout.split("the PR body:\n", 1)[1]
    rep = replay_facts(text)
    info.append(f"notes verbatim: {'yes' if text.endswith(chr(10) * 2 + notes) else 'NO'}")
    if not text.endswith("\n\n" + notes):
        diffs.append(("notes", "verbatim", "not verbatim"))
    orig = ORIGINAL[int(pub["pr"])]
    for q in orig["quotes"]:  # type: ignore[union-attr]
        if q not in body:
            raise SystemExit(f"setup: #{pub['pr']} body no longer holds the quote {q!r}")
    for key in [k for k in rep if k.endswith(".reworded")]:
        own = own_rewording(w, key.removesuffix(".reworded"), main, pub["accepted"], head)
        if rep[key] != own:
            diffs.append((f"{key} vs the PR's own", json.dumps(own), json.dumps(rep[key])))
    for key in sorted((set(orig) | set(rep)) - {"quotes", "prose"}):
        if key.endswith(".reworded") and rep[key] == "none" and key not in orig:
            continue  # the originals state no reworded criterion; none is their implicit fact
        if key.endswith(".ids") and rep[key] == [] and orig.get(key.replace(".ids", ".new")) == 0:
            continue  # "none added": no ids to name
        o, r = orig.get(key, "(not stated)"), rep.get(key, "(not stated)")
        if key == "overlap" or not same_fact(key, o, r):
            diffs.append((key, json.dumps(o), json.dumps(r)))
        else:
            info.append(f"match: {key}: original {json.dumps(o)}; replay {json.dumps(r)}")
    if "prose" in orig:
        diffs.append(("prose", json.dumps(orig["prose"]), "(in no line: not in --notes)"))
    return out, diffs, info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scratch", default="/home/exedev/scratch/gh1307")
    a = ap.parse_args()
    scratch = Path(a.scratch)
    mirror, root = scratch / "mirror.git", scratch / "run"
    if mirror.is_dir():
        sh("git", "-C", str(mirror), "fetch", "-q", "--prune", "origin")
    else:
        sh("git", "clone", "-q", "--mirror", f"https://github.com/{REPO}.git", str(mirror))
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    prs = {
        n: json.loads(sh("gh", "pr", "view", str(n), "-R", REPO, "--json", "body,headRefOid,files"))
        for n in sorted({int(p["pr"]) for p in PUBS})
    }
    seen: set[tuple[str, str]] = set()
    unexplained = 0
    table = [
        "| run | PR | command (exit) | status files | body facts matched | body facts differing | differences explained / unexplained |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for pub in PUBS:
        out, diffs, info = replay(pub, root, mirror, prs[int(pub["pr"])])
        print(f"## run {pub['run']} (#{pub['pr']} spec/{pub['slug']})\n\n```\n{out}```\n")
        for line in info:
            print(f"- {line}")
        print()
        bad = 0
        for fact, o, r in diffs:
            cause = EXPLAINED.get((pub["run"], fact))
            seen.add((pub["run"], fact))
            bad += cause is None
            side = "git reference (main's tip vs the accepted commit)" if fact.endswith("vs the PR's own") else "original"
            print(f"- {'difference' if cause else 'UNEXPLAINED'}: {fact}: {side} {o}; replay {r}" + (f"; cause: {cause}" if cause else ""))
        unexplained += bad
        files = [line for line in info if line.startswith("status docs/")]
        st = f"{sum('byte for byte equal' in line for line in files)}/{len(files)} byte equal"
        facts = [f for f, _, _ in diffs if not f.startswith("status ")]
        runs = "1 then 0 (fix, rerun)" if any(f == "first run exit" for f, _, _ in diffs) else ("1" if any(f == "exit" for f, _, _ in diffs) else "0")
        facts = [f for f in facts if f not in ("first run exit", "exit")]
        matched = sum(line.startswith("match: ") for line in info)
        table.append(f"| {pub['run']} | #{pub['pr']} | {runs} | {st} | {matched} | {len(facts)} | {len(diffs) - bad} / {bad} |")
        print()
    stale = sorted(set(EXPLAINED) - seen)
    for run, fact in stale:
        print(f"- STALE explanation (difference not seen): run {run} {fact}")
    print("\n".join(table))
    print(f"\nreplay: {unexplained} unexplained, {len(stale)} stale explanations")
    return 1 if unexplained or stale else 0


if __name__ == "__main__":
    sys.exit(main())
