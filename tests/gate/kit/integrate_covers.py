"""`just integrate`'s hand-in runs `octo-feather-qc --covers` (the rule: its --help; correction
lane #1519) before any gate. Through octo-feather-integrate and
`octo-feather-qc --covers` in a scratch target whose qc.toml declares its tag collector (`tags`, a
copy of the tracked tags.json: which tests carry which criteria). Main already holds one gap,
s#acceptance-old tagged with no entry: an older gap, never this hand-in's.

uncovered: worker w1 tags s#acceptance-new and adds no entry: integrate exits 3 naming the class,
the criterion and the fix, `hand-in:`, never a gate tier; the lane back at its start. covered: w2
tags it and adds its [demo] entry with covers: integrate passes the hand-in, saying s#acceptance-old
was already without one, and runs the gate. replay: `octo-feather-qc --covers FROM AT` on the
commits alone, from main's worktree: w1's tip refused naming the class, w2's passing, exit 1 and 0;
with no FROM, main's own s#acceptance-old is named too. rejected: a commit whose qc.toml
octo-feather-contract refuses (format = 999) and whose setup would touch a sentinel: `--covers
HEAD HEAD` exits 64 naming the contract, and the sentinel is absent (review of #1526). rooted: a
direct `--covers HEAD~1 HEAD`, no root of its caller's, on a commit whose setup records its cwd and
`octo-feather-scratch list`: the clone is inside a live qc root that list shows, and the run leaves
the factory dir and its caller's TMPDIR empty (#1560)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from testkit import Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

REFUSED = 3
CONTRACT = """format = 2
tags = 'cp tags.json "$OCTO_FEATHER_QC_TAGS"'

[entry]
command = "true"

[capture]
prefix_env = "GATE_CASE_PREFIX"
results_env = "GATE_RESULTS"

[services]

[fixture]

[values]
"""
ENTRY = '\n[demo."s#acceptance-new"]\ncovers = ["f"]\n'
OLD = {"t::old": ["s#acceptance-old"]}
NEW = OLD | {"t::new": ["s#acceptance-new"]}
CLASS = "octo-feather-qc: class qc-contract-missing: s#acceptance-new: a test carries it (t::new)"
WHO = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
}


def world(s: Scratch) -> tuple[Path, Path]:
    """S's target: main (qc.toml, tags.json with OLD, a gate that passes), lane worktree gh7, worker
    branches w1 (tags NEW, no entry) and w2 (tags NEW with ENTRY), integrate's commit identity WHO
    in S's env. Returns the repo and the lane."""
    r, lane = s.root / "repo", s.root / "lane"
    s.env |= WHO
    r.mkdir()
    (r / "justfile").write_text("check:\n    true\n")
    (r / "qc.toml").write_text(CONTRACT)
    (r / "tags.json").write_text(json.dumps(OLD))
    (r / "f").write_text("a\n")
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "base")
    s.git(r, "worktree", "add", "-q", "-b", "gh7", str(lane))
    for b, entry in (("w1", ""), ("w2", ENTRY)):
        wt = s.root / b
        s.git(r, "worktree", "add", "-q", "-b", b, str(wt), "main")
        (wt / "tags.json").write_text(json.dumps(NEW))
        (wt / "qc.toml").write_text(CONTRACT + entry)
        s.git(wt, "add", "-A")
        s.git(wt, "commit", "-qm", b)
    return r, lane


def uncovered(s: Scratch) -> None:
    repo, lane = world(s)
    start = s.git(lane, "rev-parse", "HEAD")
    ran = s.run([kit("octo-feather-integrate"), "7", "w1"], cwd=repo, want=REFUSED)
    out = ran.out + "\n" + ran.err
    assert "hand-in: w1 refused, after integrating:" in ran.err, out
    assert CLASS in ran.err, out
    assert 'fix: add [demo."s#acceptance-new"] covers = ' in ran.err, out
    assert "s#acceptance-old: a test carries it" not in out, out
    assert "tier:" not in out, out
    assert s.git(lane, "rev-parse", "HEAD") == start, f"{lane} not reset"
    assert s.git(lane, "status", "--porcelain") == "", f"{lane} left dirty"


def covered(s: Scratch) -> None:
    repo, _ = world(s)
    ran = s.run([kit("octo-feather-integrate"), "7", "w2"], cwd=repo)
    out = ran.out + "\n" + ran.err
    assert "already without a covered path at" in ran.out, out
    assert "s#acceptance-old" in ran.out, out
    assert "qc-contract-missing" not in out, out
    assert "tier: full" in ran.out, out
    assert "integrated=1 branch=gh7" in ran.out, out


def replay(s: Scratch) -> None:
    repo, _ = world(s)
    base = s.git(repo, "rev-parse", "main")
    refused = s.run([kit("octo-feather-qc"), "--covers", base, "w1"], cwd=repo, want=1)
    assert CLASS in refused.err, refused.err
    assert " at w1, " in refused.err, refused.err
    passed = s.run([kit("octo-feather-qc"), "--covers", base, "w2"], cwd=repo)
    assert "has a covered path in qc.toml" in passed.out, passed.out + passed.err
    alone = s.run([kit("octo-feather-qc"), "--covers"], cwd=repo, want=1)
    old = "class qc-contract-missing: s#acceptance-old: a test carries it (t::old)"
    assert old in alone.err, alone.err
    assert s.git(repo, "worktree", "list").count("\n") == 3, "a worktree was added"


def rejected(s: Scratch) -> None:
    repo, _ = world(s)
    sentinel = s.root / "sentinel"
    bad = CONTRACT.replace("format = 2", f"format = 999\nsetup = 'touch {sentinel}'")
    (repo / "qc.toml").write_text(bad)
    s.git(repo, "commit", "-qam", "bad contract")
    ran = s.run([kit("octo-feather-qc"), "--covers", "HEAD", "HEAD"], cwd=repo, want=64)
    assert "octo-feather-contract" in ran.err, ran.err
    assert not sentinel.exists(), f"setup ran from a rejected contract: {sentinel} exists"


def rooted(s: Scratch) -> None:
    repo, _ = world(s)
    probe, tmp, factory = s.root / "probe", s.root / "tmp", s.root / "factory"
    probe.mkdir()
    for k in ("OCTO_FEATHER_SCRATCH_ROOT", "OCTO_FEATHER_SCRATCH_KIND"):
        s.env.pop(k, None)
    setup = f"pwd > {probe}/cwd; {kit('octo-feather-scratch')} list > {probe}/list"
    (repo / "qc.toml").write_text(CONTRACT.replace("format = 2", f"format = 2\nsetup = '{setup}'"))
    s.git(repo, "commit", "-qam", "setup records where it runs")
    ran = s.run([kit("octo-feather-qc"), "--covers", "HEAD~1", "HEAD"], cwd=repo)
    cwd, listed = (probe / "cwd").read_text().strip(), (probe / "list").read_text()
    rows = [r.split() for r in listed.splitlines()[1:]]
    assert any(r[0] == "qc" and "live" in r and cwd.startswith(r[-1] + "/") for r in rows), (
        f"clone {cwd} in no live qc root listed:\n{listed}\n{ran.out}{ran.err}"
    )
    left = sorted(p.name for d in (tmp, factory) if d.exists() for p in d.iterdir())
    assert left == [], f"left after the run: {left}"


if __name__ == "__main__":
    main(uncovered, covered, replay, rejected, rooted)
