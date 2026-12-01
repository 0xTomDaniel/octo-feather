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
evidence/ (frozen records of past runs, outside the kit's lint and type sets: pyproject.toml);
checked by hand with the kit's ruff config and basedpyright strict (the evidence file says how).
Python stdlib only, as the kit's own scripts (AGENTS.md): the JSON it reads (gh pr view, status
files) is validated by hand at its edge, as octo-feather-spec-pr's checked() does.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from collections.abc import Callable

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
SPEC_PR = KIT / "scripts" / "octo-feather-spec-pr"
SPEC_STATUS = KIT / "scripts" / "octo-feather-spec-status"
GIT = shutil.which("git") or "git"
GH = shutil.which("gh") or "gh"
REPO = "0xTomDaniel/octo-feather"
IL = "issue-lifecycle"
NOT_STATED = "(not stated)"
OWN = " vs the PR's own"

# A body fact: a count, a text, or a list of ids, commits or times.
Fact = int | str | list[str] | None


@dataclass(frozen=True)
class Pub:
    """One replay: its PR, slug, accepted commit, the main replayed against and why, and the
    specs the refusal's fix initializes before the rerun, when the first run refuses."""

    run: str
    pr: int
    slug: str
    accepted: str
    main: str
    why_main: str
    fix: tuple[str, ...] = ()


@dataclass(frozen=True)
class Original:
    """An original body's facts, read by hand; each QUOTE must appear in the live body. A fact
    the original does not state is absent from FACTS (compared as not stated)."""

    quotes: tuple[str, ...]
    facts: dict[str, Fact]
    prose: str | None = None


@dataclass(frozen=True)
class PrView:
    """gh pr view --json body,headRefOid,files, validated at its edge."""

    body: str
    head: str
    files: tuple[str, ...]


@dataclass(frozen=True)
class Diff:
    """One difference: the fact, the original's (or the reference's) value, the replay's."""

    fact: str
    orig: str
    rep: str


@dataclass(frozen=True)
class Clone:
    """A replay's clone on spec/<slug>, and the full main commit it replays against."""

    w: Path
    main: str


@dataclass
class Result:
    """One replay's output, its differences and its info lines (matches among them)."""

    out: str
    diffs: list[Diff]
    info: list[str]


PUBS = (
    Pub(
        run="1248",
        pr=1248,
        slug="merge-tiers",
        accepted="387211490351e1f775853b4e990f97b6dd205639",
        main="7b39556a",
        why_main="first parent of merge 38ae99ff; main's tip (19:41Z) when the status commit "
        "08548de5 was made (19:45Z). The branch itself last merged main at d13a1e62 (d5c0f3bc, "
        "before the second Accept); 7b39556a (#1245) landed after and was never merged in.",
    ),
    Pub(
        run="1264",
        pr=1264,
        slug="merge-guard",
        accepted="3e23fd46c7f0d39d18788e6b12000840fd64bc76",
        main="7f1c2bf5",
        why_main="first parent of merge e3f772dc; the main the director merged in (48e12510).",
    ),
    Pub(
        run="1270",
        pr=1270,
        slug="proven-built",
        accepted="5e2116385f4bdcbfce1b27b9e9a28d1da416efec",
        main="e3f772dc",
        why_main="main's tip (since 21:31Z) when the status commit 03c12dd6 was made (23:43Z) "
        "and the branch's base. The merge's first parent, f91867d7 (#1265, 23:46Z), landed 3 "
        "minutes after the status commit: replayed too, as run 1270-f91867d7.",
        fix=("docs/specs/quality.spec.html",),
    ),
    Pub(
        run="1270-f91867d7",
        pr=1270,
        slug="proven-built",
        accepted="5e2116385f4bdcbfce1b27b9e9a28d1da416efec",
        main="f91867d7",
        why_main="the first parent of merge a386a1fc, as the ticket names it; main 3 minutes "
        "after the publication.",
        fix=("docs/specs/quality.spec.html",),
    ),
    Pub(
        run="1282",
        pr=1282,
        slug="retire-fallback",
        accepted="d08cd606cc897be8a132accd612449f2f92047b0",
        main="a386a1fc",
        why_main="first parent of merge 32130e87; the main the director merged in (ad24f87c).",
    ),
)

ORIGINAL: dict[int, Original] = {
    1248: Original(
        quotes=(
            (
                "(2026-11-24T19:44:23Z), id spec:merge-tiers:octo-feather::docs/specs/"
                "issue-lifecycle.spec.html, commit 387211490351e1f775853b4e990f97b6dd205639"
            ),
            "Criteria: 24 new, all planned; the 70 existing rows kept as they were (47 built).",
        ),
        facts={
            "at": ["2026-11-24T19:44:23Z"],
            "id": ["spec:merge-tiers:octo-feather::docs/specs/issue-lifecycle.spec.html"],
            "commit": ["387211490351e1f775853b4e990f97b6dd205639"],
            f"{IL}.new": 24,
            f"{IL}.kept": 70,
            f"{IL}.built": 47,
            "main": [],
        },
        prose="(his second Accept today: the first, 7355f48b, was overtaken by PR #1153 on main)",
    ),
    1264: Original(
        quotes=(
            (
                "(2026-11-24T20:52:07Z), id spec:merge-guard:octo-feather::docs/specs/"
                "issue-lifecycle.spec.html, commit 3e23fd46c7f0d39d18788e6b12000840fd64bc76."
            ),
            (
                "Criteria: 4 new, all planned (acceptance-merge-guard-owner, acceptance-merge-"
                "guard-order, acceptance-merge-guard-head, acceptance-merge-relay-director-only); "
                "the 94 existing rows kept as they were (49 built)."
            ),
            "main 7f1c2bf5 merged in by git, no conflict",
        ),
        facts={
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
    ),
    1270: Original(
        quotes=(
            (
                "(quality 2026-11-24T22:51:57Z, issue-lifecycle 2026-11-24T23:42:05Z), id "
                "spec:proven-built:octo-feather (docs/specs/quality.spec.html and docs/specs/"
                "issue-lifecycle.spec.html), commit 5e2116385f4bdcbfce1b27b9e9a28d1da416efec."
            ),
            (
                "Criteria: 7 new, all planned (quality: acceptance-reprove-stale, -reprove-row, "
                "-reprove-missing, -reprove-main, -reprove-once, acceptance-built-needs-paths; "
                "issue-lifecycle: acceptance-status-record); every existing row kept as it was."
            ),
        ),
        facts={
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
    ),
    1282: Original(
        quotes=(
            (
                "(review row retire-fallback, 2026-11-25), commit "
                "d08cd606cc897be8a132accd612449f2f92047b0, for docs/specs/quality.spec.html, "
                "roles.spec.html, issue-lifecycle.spec.html and skills.spec.html (octo-feather-"
                "accepted exits 0 on each)."
            ),
            "Criteria: none added or removed; every row kept as it was",
            "main merged in by git, no conflict",
        ),
        facts={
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
    ),
}

# Causes, by the ticket's three classes.
DEFECT, HAND, CTX = "command defect", "hand error in the original", "changed context"
CTX_OVERLAP = (
    f"{CTX}: the overlap step reads today's open PRs (gh pr list), not 24 Nov's; the original "
    "body has no overlap line (the step did not exist)"
)
MS = (
    f"{HAND} (rounding): the Accept time written to the second; the command copies the "
    "hand-off's createdAt whole (same instant)"
)
NOT_REMOVED = (
    f"{HAND} (omission): the body does not say none was removed; the command does (the PR's "
    "status diff removes no row)"
)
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
NO_COUNTS_1270 = (
    f"{HAND} (omission): 'every existing row kept as it was', no counts; the command counts kept "
    "and built rows and names none removed"
)
NO_COUNTS_1282 = (
    f"{HAND} (omission): 'every row kept as it was', no counts; the command counts kept and "
    "built rows"
)
CAUSES_1270: dict[str, str] = {
    "first run exit": FIRST_RUN,
    "at": (
        f"{HAND} (merging and rounding): one line naming both specs' Accept times to the second; "
        "the command gives one line per distinct acceptance (the two rows' ids differ), "
        "createdAt whole"
    ),
    "id": (
        f"{HAND} (merging): the two rows' ids written as one (spec:proven-built:octo-feather "
        "(quality and issue-lifecycle)); the command names each row's id"
    ),
    "commit": "same commit on both acceptance lines (one line per row id)",
    "quality.reworded": NOT_REWORDED,
    f"{IL}.reworded": NOT_REWORDED,
    f"quality.reworded{OWN}": WIDE
    + " (the PR rewords no quality criterion; all named were reworded on main since 44c4b559)",
    **dict.fromkeys(
        (
            "quality.kept",
            "quality.built",
            f"{IL}.kept",
            f"{IL}.built",
            "quality.removed",
            f"{IL}.removed",
        ),
        NO_COUNTS_1270,
    ),
}
ROW_1265 = (
    f"{CTX}: #1265 (in main f91867d7) re-proved this built row (pr 1153 -> 1265, new record "
    "and commit); the replay merged main and keeps main's row, so its file equals what "
    "merged on main (a386a1fc's), byte for byte; the PR head predates #1265"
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
    ("1248", f"{IL}.ids"): (
        f"{HAND} (omission): the body gives the count, not the 24 ids; the command lists them"
    ),
    ("1248", "prose"): (
        f"{HAND}: prose in the fact paragraph; by the terms on #275 the command writes none, "
        "free text goes in --notes"
    ),
    ("1248", f"{IL}.removed"): NOT_REMOVED,
    ("1264", f"{IL}.removed"): NOT_REMOVED,
    ("1248", f"{IL}.reworded"): NOT_REWORDED,
    ("1248", f"{IL}.reworded{OWN}"): WIDE
    + " (29 of the 31 named were already reworded on main since 2f2a4d69)",
    **{(r, f): c for r in ("1270", "1270-f91867d7") for f, c in CAUSES_1270.items()},
    ("1270-f91867d7", "main"): (
        f"{CTX}: main f91867d7 (#1265) landed 3 min after the status commit; replayed against it "
        "the command merges it (the original did not: GitHub merged it at a386a1fc)"
    ),
    **{
        ("1270-f91867d7", f"status docs/specs/{IL}.status.json {row}"): ROW_1265
        for row in ("acceptance-archive-tears-down", "acceptance-merge-starts-routine")
    },
    ("1282", "at"): (
        f"{HAND} (omission): the Accept date only (2026-11-25); the command gives each row's "
        "createdAt"
    ),
    ("1282", "id"): (
        f"{HAND} (omission): names the review row (retire-fallback), not the ids; the command "
        "gives the four row ids"
    ),
    ("1282", "commit"): "same commit on each of the four acceptance lines (one line per row id)",
    ("1282", "main"): (
        f"{HAND} (omission): 'main merged in by git' names no commit; the command names a386a1fc"
    ),
    **{("1282", f"{s}.reworded"): NOT_REWORDED for s in ("quality", "roles", "skills")},
    ("1282", f"skills.reworded{OWN}"): WIDE
    + (
        " (acceptance-launch-refuses-unloaded and acceptance-browser were reworded on main since"
        " 72636f5e)"
    ),
    **{
        ("1282", f"{s}.{k}"): NO_COUNTS_1282
        for s in ("quality", "roles", IL, "skills")
        for k in ("kept", "built")
    },
}

ACCEPT_LINE = re.compile(
    r'Spec acceptance: owner "Accept spec" on the review page \((\S+)\), id (\S+), commit (\w+)\.$'
)
CRITERIA_LINE = re.compile(r"Criteria: (\S+): (.*)\.$")
NEW_PART = re.compile(r"(\d+) new, all planned \((.*)\)$")
KEPT_PART = re.compile(r"(\d+) existing rows kept as they were \((\d+) built\)$")
MAIN_LINE = re.compile(r"Main (\w+) merged in by git")
OVERLAP = "Open PRs on the same specs: "


class SetupError(Exception):
    """The replay could not be set up or read (exit 2)."""


def out(text: str = "") -> None:
    sys.stdout.write(text + "\n")


def said(p: subprocess.CompletedProcess[str]) -> str:
    """A run's output and exit, a newline kept before the exit (the notes end without one)."""
    text = p.stdout + p.stderr
    gap = "" if text.endswith("\n") or not text else "\n"
    return f"{text}{gap}exit {p.returncode}\n"


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "GH_REPO": REPO}
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False)


def sh(*cmd: str) -> str:
    p = run(list(cmd))
    if p.returncode:
        msg = f"{' '.join(cmd)} failed ({p.returncode}): {p.stderr.strip()}"
        raise SetupError(msg)
    return p.stdout


def git(w: Path, *args: str) -> str:
    return sh(GIT, "-C", str(w), *args)


def show(w: Path, rev: str, path: str) -> str:
    """PATH at REV, empty when absent."""
    return run([GIT, "-C", str(w), "show", f"{rev}:{path}"]).stdout


def blob(w: Path, rev: str, path: str) -> bytes:
    """PATH at REV as bytes, empty when absent."""
    cmd = [GIT, "-C", str(w), "show", f"{rev}:{path}"]
    return subprocess.run(cmd, capture_output=True, check=False).stdout


def as_object(what: str, v: object) -> dict[str, object]:
    if not isinstance(v, dict):
        msg = f"{what} is not a JSON object"
        raise SetupError(msg)
    return cast("dict[str, object]", v)


def as_str(what: str, v: object) -> str:
    if not isinstance(v, str):
        msg = f"{what} is not a string"
        raise SetupError(msg)
    return v


def pr_view(n: int) -> PrView:
    """gh pr view N, its three fields validated."""
    what = f"gh pr view {n}"
    said_ = sh(GH, "pr", "view", str(n), "-R", REPO, "--json", "body,headRefOid,files")
    d = as_object(what, json.loads(said_))
    files = d.get("files")
    if not isinstance(files, list):
        msg = f"{what} files is not a list"
        raise SetupError(msg)
    paths = tuple(
        as_str(f"{what} file path", as_object(f"{what} file", f).get("path"))
        for f in cast("list[object]", files)
    )
    return PrView(
        body=as_str(f"{what} body", d.get("body")),
        head=as_str(f"{what} headRefOid", d.get("headRefOid")),
        files=paths,
    )


def status_json(what: str, text: str | bytes) -> tuple[dict[str, object], dict[str, object]]:
    """A status file's top-level object and its criteria object."""
    top = as_object(what, json.loads(text))
    return top, as_object(f"{what} criteria", top.get("criteria", {}))


def criteria_line(f: dict[str, Fact], line: str, name: str, rest: str) -> None:
    """One `Criteria: <name>: ...` line's facts into F."""
    parts = rest.split("; ")
    n = NEW_PART.match(parts[0])
    k = KEPT_PART.match(parts[1])
    if not k:
        msg = f"unknown criteria line {line!r}"
        raise SetupError(msg)
    f[f"{name}.new"] = int(n.group(1)) if n else 0
    f[f"{name}.ids"] = n.group(2).split(", ") if n else []
    f[f"{name}.kept"], f[f"{name}.built"] = int(k.group(1)), int(k.group(2))
    f[f"{name}.reworded"] = parts[2].removeprefix("criterion text changed: ")
    gone = parts[3].removeprefix("removed: ")
    f[f"{name}.removed"] = [] if gone == "none" else gone.split(", ")


def replay_facts(body: str) -> dict[str, Fact]:
    """The facts the --dry-run body states (its line forms: octo-feather-spec-pr body())."""
    at: list[str] = []
    ids: list[str] = []
    commits: list[str] = []
    mains: list[str] = []
    f: dict[str, Fact] = {"at": at, "id": ids, "commit": commits, "main": mains, "overlap": None}
    for line in body.split("\n\n", 1)[0].splitlines():
        if m := ACCEPT_LINE.match(line):
            at.append(m.group(1))
            ids.append(m.group(2))
            commits.append(m.group(3))
        elif m := CRITERIA_LINE.match(line):
            criteria_line(f, line, m.group(1), m.group(2))
        elif m := MAIN_LINE.match(line):
            mains.append(m.group(1))
        elif line.startswith(OVERLAP):
            f["overlap"] = line.removeprefix(OVERLAP)
        else:
            msg = f"unknown body line {line!r}"
            raise SetupError(msg)
    return f


def same_fact(key: str, orig: Fact, rep: Fact) -> bool:
    """Equal, a main commit named short in the original matching the replay's in full."""
    if key == "main" and isinstance(orig, list) and isinstance(rep, list) and len(orig) == len(rep):
        return all(r.startswith(o) for o, r in zip(orig, rep, strict=True))
    return orig == rep


def anchors() -> Callable[[str], dict[str, str]]:
    """octo-feather-spec-status's anchors(), loaded as octo-feather-spec-pr loads it."""
    loader = SourceFileLoader("octo_feather_spec_status", str(SPEC_STATUS))
    mod = ModuleType(loader.name)
    loader.exec_module(mod)
    return cast("Callable[[str], dict[str, str]]", mod.anchors)


def own_rewording(w: Path, name: str, main: str, accepted: str, head: str) -> str:
    """Ground truth from git: the kept criteria (rows in both main's and the PR head's status
    file) whose criterion element differs between main's tip and the accepted commit, by
    octo-feather-spec-status's own anchors(), in the status file's order; 'none' when none."""
    spec, status = f"docs/specs/{name}.spec.html", f"docs/specs/{name}.status.json"
    on_main = status_json(f"{main}:{status}", show(w, main, status) or '{"criteria": {}}')[1]
    kept = [i for i in status_json(f"{head}:{status}", show(w, head, status))[1] if i in on_main]
    read = anchors()
    a, b = read(show(w, main, spec)), read(show(w, accepted, spec))
    return ", ".join(i for i in kept if a.get(i) != b.get(i)) or "none"


def status_rows(a: bytes, b: bytes) -> list[str]:
    """Top-level keys and criterion rows that differ between status files A and B."""
    (ja, ca), (jb, cb) = status_json("PR head status", a), status_json("replay status", b)
    rows = [k for k in sorted(set(ja) | set(jb)) if k != "criteria" and ja.get(k) != jb.get(k)]
    rows += [i for i in sorted(set(ca) | set(cb)) if ca.get(i) != cb.get(i)]
    if not rows and list(ca) != list(cb):
        rows.append("criteria order")
    return rows or ["bytes (same JSON, different formatting)"]


def scratch_clone(pub: Pub, d: Path, mirror: Path) -> Clone:
    """The replay's origin (main reset) and its clone on spec/<slug> at the accepted commit."""
    origin, w = d / "origin.git", d / "w"
    main = git(mirror, "rev-parse", f"{pub.main}^{{commit}}").strip()
    sh(GIT, "clone", "-q", "--mirror", "--shared", str(mirror), str(origin))
    git(origin, "update-ref", "refs/heads/main", main)
    sh(GIT, "clone", "-q", "--shared", str(origin), str(w))
    git(w, "checkout", "-q", "-b", f"spec/{pub.slug}", pub.accepted)
    git(w, "config", "user.name", "gh1307 replay")
    git(w, "config", "user.email", "gh1307-replay@example.invalid")
    return Clone(w, main)


def compare_status(w: Path, pr: PrView, res: Result) -> None:
    """Each status file the PR or the replay changed, byte for byte."""
    ours = git(w, "diff", "--name-only", "HEAD^", "HEAD").split()
    mine = git(w, "rev-parse", "--short=8", "HEAD").strip()
    for s in sorted({f for f in pr.files if f.endswith(".status.json")} | set(ours)):
        a, b = blob(w, pr.head, s), blob(w, "HEAD", s)
        state = "byte for byte equal" if a == b else "differs"
        res.info.append(f"status {s}: {state} (PR {pr.head[:8]} vs replay {mine})")
        if a != b:
            res.diffs += [Diff(f"status {s} {r}", "PR head", "replay") for r in status_rows(a, b)]


def compare_body(pub: Pub, c: Clone, pr: PrView, text: str, res: Result) -> None:
    """The --dry-run body's facts against the original's, and its criterion text changes
    against the PR's own."""
    orig = ORIGINAL[pub.pr]
    for q in orig.quotes:
        if q not in pr.body:
            msg = f"#{pub.pr} body no longer holds the quote {q!r}"
            raise SetupError(msg)
    rep = replay_facts(text)
    for key in [k for k in rep if k.endswith(".reworded")]:
        own = own_rewording(c.w, key.removesuffix(".reworded"), c.main, pub.accepted, pr.head)
        if rep[key] != own:
            res.diffs.append(Diff(f"{key}{OWN}", json.dumps(own), json.dumps(rep[key])))
    for key in sorted(set(orig.facts) | set(rep)):
        if key.endswith(".reworded") and rep[key] == "none" and key not in orig.facts:
            continue  # the originals state no reworded criterion; none is their implicit fact
        if key.endswith(".ids") and rep[key] == [] and orig.facts.get(key[:-4] + ".new") == 0:
            continue  # "none added": no ids to name
        o, r = orig.facts.get(key, NOT_STATED), rep.get(key, NOT_STATED)
        if key == "overlap" or not same_fact(key, o, r):
            res.diffs.append(Diff(key, json.dumps(o), json.dumps(r)))
        else:
            res.info.append(f"match: {key}: original {json.dumps(o)}; replay {json.dumps(r)}")
    if orig.prose:
        res.diffs.append(Diff("prose", json.dumps(orig.prose), "(in no line: not in --notes)"))


def replay(pub: Pub, root: Path, mirror: Path, pr: PrView) -> Result:
    """One publication replayed: the command run (its refusal's fix and rerun when PUB names
    one), then the status files and the body compared."""
    d = root / pub.run
    d.mkdir(parents=True)
    c = scratch_clone(pub, d, mirror)
    w = c.w
    notes = pr.body.split("\n\n", 1)[1] if "\n\n" in pr.body else ""
    (d / "notes.md").write_text(notes)
    cmd = [str(SPEC_PR), "--dry-run", "--notes", str(d / "notes.md")]
    shown = f"$ cd {w} && GH_REPO={REPO} {SPEC_PR} --dry-run --notes {d / 'notes.md'}\n"
    p = run(cmd, w)
    res = Result(shown + said(p), [], [f"main replayed: {c.main[:12]} ({pub.why_main})"])
    if p.returncode and pub.fix:
        # the refusal's own fix ("as octo-feather-spec-status check says": the spec it names
        # initialized at the accepted commit), then the rerun the command's help prescribes
        res.diffs.append(Diff("first run exit", "0", str(p.returncode)))
        for spec in pub.fix:
            fix = [str(SPEC_STATUS), "init", spec, pub.accepted]
            res.out += f"$ {' '.join(fix)}\n" + said(run(fix, w))
        p = run(cmd, w)
        res.out += shown + said(p)
    if p.returncode:
        res.diffs.append(Diff("exit", "0", str(p.returncode)))
        return res
    compare_status(w, pr, res)
    subj = git(w, "log", "-1", "--format=%s", "HEAD").strip()
    was = git(w, "log", "-1", "--format=%s", pr.head).strip()
    res.info.append(
        f"status commit subject: original {was!r}; replay {subj!r} (prose, not compared)"
    )
    text = p.stdout.split("the PR body:\n", 1)[1]
    verbatim = text.endswith("\n\n" + notes)
    res.info.append(f"notes verbatim: {'yes' if verbatim else 'NO'}")
    if not verbatim:
        res.diffs.append(Diff("notes", "verbatim", "not verbatim"))
    compare_body(pub, c, pr, text, res)
    return res


def report(pub: Pub, res: Result, seen: set[tuple[str, str]]) -> tuple[str, int]:
    """RES printed, each difference with its cause; its table row and unexplained count."""
    out(f"## run {pub.run} (#{pub.pr} spec/{pub.slug})\n\n```\n{res.out}```\n")
    for line in res.info:
        out(f"- {line}")
    out()
    bad = 0
    for d in res.diffs:
        cause = EXPLAINED.get((pub.run, d.fact))
        seen.add((pub.run, d.fact))
        bad += cause is None
        ref = "git reference (main's tip vs the accepted commit)"
        side = ref if d.fact.endswith(OWN) else "original"
        why = f"; cause: {cause}" if cause else ""
        label = "difference" if cause else "UNEXPLAINED"
        out(f"- {label}: {d.fact}: {side} {d.orig}; replay {d.rep}{why}")
    out()
    named = {d.fact for d in res.diffs}
    exits = "1" if "exit" in named else "0"
    if "first run exit" in named:
        exits = "1 then 0 (fix, rerun)"
    files = [line for line in res.info if line.startswith("status docs/")]
    equal = sum("byte for byte equal" in line for line in files)
    body = [
        d for d in res.diffs if not d.fact.startswith("status ") and "exit" not in d.fact.split()
    ]
    matched = sum(line.startswith("match: ") for line in res.info)
    row = (
        f"| {pub.run} | #{pub.pr} | {exits} | {equal}/{len(files)} byte equal | {matched} | "
        f"{len(body)} | {len(res.diffs) - bad} / {bad} |"
    )
    return row, bad


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--scratch", default="/home/exedev/scratch/gh1307")
    scratch = Path(cast("str", ap.parse_args().scratch))
    mirror, root = scratch / "mirror.git", scratch / "run"
    seen: set[tuple[str, str]] = set()
    unexplained = 0
    table = [
        (
            "| run | PR | command (exit) | status files | body facts matched | body facts "
            "differing | differences explained / unexplained |"
        ),
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    try:
        if mirror.is_dir():
            git(mirror, "fetch", "-q", "--prune", "origin")
        else:
            sh(GIT, "clone", "-q", "--mirror", f"https://github.com/{REPO}.git", str(mirror))
        shutil.rmtree(root, ignore_errors=True)
        root.mkdir(parents=True)
        prs = {n: pr_view(n) for n in sorted({p.pr for p in PUBS})}
        for pub in PUBS:
            row, bad = report(pub, replay(pub, root, mirror, prs[pub.pr]), seen)
            table.append(row)
            unexplained += bad
    except SetupError as e:
        sys.stderr.write(f"setup: {e}\n")
        return 2
    stale = sorted(set(EXPLAINED) - seen)
    for r, fact in stale:
        out(f"- STALE explanation (difference not seen): run {r} {fact}")
    out("\n".join(table))
    out(f"\nreplay: {unexplained} unexplained, {len(stale)} stale explanations")
    return 1 if unexplained or stale else 0


if __name__ == "__main__":
    sys.exit(main())
