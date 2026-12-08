#!/usr/bin/env python3
"""build_live_loop.py DIR: Spec Chat #25's shape (0xTomDaniel/spec-chat#25, issue #1545) as a
target repo, with plain git: the one fixture of #1613's tests (tests/gate/kit/spec_pr.py
live_loop), its verify drive (verify-octo-feather drive spec-pr, the pages-accepted and
other-commit cases) and its demo (evidence/gh1612-pages/README.md).

DIR (made if missing; none of the three below in it yet) gets: origin.git, a bare origin whose
default branch, live-loop-base (its name on 0xTomDaniel/octo-feather-realcase, where #1613's
recorded spec PR is based), holds README and tests/test_directions.sh; w, its clone on
spec/live-loop: commit A adds 19 pages docs/specs/p01..p19.spec.html, the mockups page and skill
text; A+1 adds a criterion to mockups; then a test fix and a commit holding back the skill text;
xdg, a Spec Chat state dir: the 19 pages' review rows at A, the mockups row at A+1, each with the
review page's Accept of its page (as tests/accepted.sh writes one). Git's environment is the
caller's, its identity t <t@example.com> and its dates fixed (every build the same commits).
Prints `# A <commit> (19 pages), A+1 <commit> (mockups)`, then the shell lines that run the
demo. Writes nothing outside DIR.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

SIDE = "hu" + "man"  # Spec Chat's owner side of a spool (scripts/octo-feather-accepted SPOOL_SIDE)
PAGES = [f"docs/specs/p{i:02}.spec.html" for i in range(1, 20)]
MOCKUPS = "docs/specs/mockups.spec.html"
TEST_FIX = "tests/test_directions.sh"
SKILL = "skills/live-loop/SKILL.md"
ENV = {
    **os.environ,
    **{
        f"GIT_{r}_{f}": "t" if f == "NAME" else "t@example.com"
        for r in ("AUTHOR", "COMMITTER")
        for f in ("NAME", "EMAIL")
    },
    # fixed dates: every build makes the same commits, so a recorded PR's head and body replay
    "GIT_AUTHOR_DATE": "1796700000 +0000",
    "GIT_COMMITTER_DATE": "1796700000 +0000",
}
BASE = "live-loop-base"  # origin's default branch, as on 0xTomDaniel/octo-feather-realcase


def page(*criteria: str) -> str:
    """tests/gate/kit/spec_pr.py page: every meta Spec Chat's served page adds already in it."""
    rows = "".join(
        f'<p data-acceptance-criterion data-anchor="{c.split("|")[0]}">{c.split("|")[1]}</p>\n'
        for c in criteria
    )
    meta = "".join(
        f'<meta {k}="{n}" content="{"article" if n == "og:type" else "B"}">\n'
        for k, n in (
            ("name", "description"),
            ("property", "og:type"),
            ("property", "og:title"),
            ("property", "og:description"),
        )
    )
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"{meta}<title>B</title>\n</head>\n<body>\n{rows}</body>\n</html>\n"
    )


def git(cwd: Path, *args: str) -> str:
    """git ARGS in CWD, as the caller's PATH finds it, with the fixture's identity."""
    return subprocess.run(
        ["git", *args],  # noqa: S607
        cwd=cwd,
        env=ENV,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def commit(w: Path, msg: str, files: dict[str, str]) -> str:
    for path, text in files.items():
        (w / path).parent.mkdir(parents=True, exist_ok=True)
        (w / path).write_text(text)
    git(w, "add", "-A", "--", *files)
    git(w, "commit", "-q", "-m", msg, "-m", "Owners: none")
    return git(w, "rev-parse", "HEAD")


def accept(w: Path, spec: str, base: str, hid: str, text: str) -> None:
    """The owner's Accept of SPEC's TEXT at BASE: its row in the registry of the Spec Chat state
    beside W, the review page's hand-off HID in W's spool."""
    reg = w.parent / "xdg" / "spec-chat" / "hosting" / "default"
    reg.mkdir(parents=True, exist_ok=True)
    with (reg / "registry.toml").open("a") as f:
        f.write(
            f'[[resource]]\nid = "spec:live-loop:p::{spec}"\nslug = "live-loop"\nroot = "{w}"\n'
            f'spec = "{spec}"\nbase = "{base}"\nupdated_at = "2026-11-25T16:40:09Z"\n'
        )
    spool = w / f"{spec}.review" / SIDE
    spool.mkdir(parents=True)
    event = {
        "id": hid,
        "event": "handoff",
        "anchorId": "",
        "actor": SIDE,
        "createdAt": "2026-11-25T16:41:00.000Z",
        "schemaVersion": 1,
        "version": hashlib.sha256(text.encode()).hexdigest(),
    }
    (spool / f"1792509686764211101-handoff-{hid}.json").write_text(json.dumps(event))


def main(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    root = root.resolve()
    origin, w = root / "origin.git", root / "w"
    git(root, "init", "-q", "--bare", "-b", BASE, str(origin))
    git(root, "clone", "-q", str(origin), str(w))
    git(w, "symbolic-ref", "HEAD", f"refs/heads/{BASE}")
    commit(w, "main", {"README": "r\n", TEST_FIX: "grep -q directions\n"})
    git(w, "push", "-q", "origin", BASE)
    git(w, "remote", "set-head", "origin", BASE)
    git(w, "checkout", "-q", "-b", "spec/live-loop")
    pages = {p: page(f"acceptance-p{i:02}|Then page {i} holds.") for i, p in enumerate(PAGES)}
    mock = page("acceptance-mock-one|Then a mockup shows.")
    a = commit(w, "spec: live loop", {**pages, MOCKUPS: mock, SKILL: "live loop\n"})
    for i, (p, text) in enumerate(pages.items()):
        accept(w, p, a, f"a{i}", text)
    mock = page(
        "acceptance-mock-one|Then a mockup shows.",
        "acceptance-mock-commit|Then a prototype mockup names its commit.",
    )
    a1 = commit(w, "spec(mockups): the commit its prototype runs from", {MOCKUPS: mock})
    accept(w, MOCKUPS, a1, "am", mock)
    commit(w, "test: follow the reworded directions", {TEST_FIX: "grep -q Directions\n"})
    git(w, "rm", "-q", SKILL)
    git(w, "commit", "-q", "-m", "skill: hold the live-loop text", "-m", "Owners: none")
    sys.stdout.write(f"# A {a} (19 pages), A+1 {a1} (mockups)\ncd {w}\n")
    sys.stdout.write(f"export XDG_STATE_HOME={root / 'xdg'}\n")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
