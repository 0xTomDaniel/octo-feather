#!/usr/bin/env python3
"""build_main_spec.py DIR BUNDLE [SLUG [EXTRA]]: a small spec accepted on a shaping branch off the
default branch of 0xTomDaniel/octo-feather-realcase, with plain git: the fixture of #1826's spec PR
merge tests (tests/gate/kit/spec_pr_merge.py) and their recording
(evidence/gh1612-merge/record-spec-pr-merge). The digest lists only merges into the default
branch, which the Spec Chat #25 shaped fixture (build_live_loop.py) never merges into.

BUNDLE holds realcase main as the recording found it (refs/heads/main) and the heads of the open
PRs on it then (refs/pull/<n>/head, as GitHub serves them: the merge ask's merge order fetches
them). DIR (made if missing;
none of the below in it yet) gets: origin.git, a mirror clone of BUNDLE (its default branch main);
director, its clone on main (the director's checkout); spec, a linked worktree of it on
spec/<SLUG> (default gh1614-merge) whose one commit adds docs/specs/<SLUG>/<SLUG>.spec.html (one
criterion, a page Spec Chat's validator passes: the starter spec's shape, templates/python) and
the stylesheet it links, docs/specs/<SLUG>/.style/spec.css (the kit's copy), and EXTRA when given
(a file a spec PR may not hold, one line); xdg, a
Spec Chat state dir holding that page's review row at the commit and the review page's Accept
of it (as tests/accepted.sh writes one). Git's identity t <t@example.com> and its dates fixed
(every build the same commit). Prints `# S <commit>`. Writes nothing outside DIR.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

SIDE = "hu" + "man"  # Spec Chat's owner side of a spool (scripts/octo-feather-accepted SPOOL_SIDE)
SLUG = "gh1614-merge"
TEXT = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="B">
<meta property="og:type" content="article">
<meta property="og:title" content="B">
<meta property="og:description" content="B">
<title>B - spec</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="./.style/spec.css">
</head>
<body>
<article class="spec" data-spec-version="1" data-spec-contract="shaped-sections-v1">

<header data-anchor="header">
<h1 data-anchor="title">B</h1>
<p class="lede" data-anchor="context">A spec whose spec pull request merges on its Accept.</p>
</header>

<section data-spec-section="user-stories" data-anchor="user-stories" id="user-stories">
<h2>User stories</h2>
<p data-user-story data-user-facing="true" data-guided-journey="no" data-anchor="story-merged">As \
an owner, I accept a spec and its pull request merges.</p>
</section>

<section data-spec-section="acceptance" data-anchor="acceptance" id="acceptance">
<h2>Acceptance criteria</h2>
<p data-acceptance-criterion data-anchor="acceptance-merged" data-story="story-merged"><span \
data-acceptance-scenario>Given an accepted spec, When its spec pull request command runs,</span> \
<span data-acceptance-observable>Then the spec pull request merges.</span></p>
</section>

<section data-spec-section="modular-boundaries" data-anchor="modular-boundaries" \
id="modular-boundaries">
<h2>Modular boundaries</h2>
<p data-modular-boundary data-anchor="boundary-spec"><span data-boundary-responsibility>The spec \
owns its criteria.</span> <span data-boundary-seam>Caller-facing seam: the spec pull \
request.</span> <span data-boundary-dependency>Dependency direction: self-contained.</span> <span \
data-boundary-scope>Observable scope: the merged pull request.</span></p>
</section>

</article>
</body>
</html>
"""
CSS = Path(__file__).resolve().parents[3] / "docs" / "specs" / ".style" / "spec.css"
ENV = {
    **os.environ,
    **{
        f"GIT_{r}_{f}": "t" if f == "NAME" else "t@example.com"
        for r in ("AUTHOR", "COMMITTER")
        for f in ("NAME", "EMAIL")
    },
    "GIT_AUTHOR_DATE": "1796800000 +0000",
    "GIT_COMMITTER_DATE": "1796800000 +0000",
}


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


def main(root: Path, bundle: Path, slug: str = SLUG, extra: str = "") -> None:
    spec_page = f"docs/specs/{slug}/{slug}.spec.html"  # own dir: status check reads only it
    css = f"docs/specs/{slug}/.style/spec.css"
    root.mkdir(parents=True, exist_ok=True)
    root = root.resolve()
    origin, d, w = root / "origin.git", root / "director", root / "spec"
    git(root, "clone", "-q", "--mirror", str(bundle.resolve()), str(origin))
    git(origin, "symbolic-ref", "HEAD", "refs/heads/main")  # a bundle names no HEAD
    git(root, "clone", "-q", "-b", "main", str(origin), str(d))
    git(d, "worktree", "add", "-q", "-b", f"spec/{slug}", str(w), "main")
    (w / spec_page).parent.mkdir(parents=True, exist_ok=True)
    (w / spec_page).write_text(TEXT)
    (w / css).parent.mkdir()
    (w / css).write_bytes(CSS.read_bytes())
    git(w, "add", spec_page, css)
    if extra:
        (w / extra).parent.mkdir(parents=True, exist_ok=True)
        (w / extra).write_text("print('a lane builds this')\n")
        git(w, "add", extra)
    git(w, "commit", "-q", "-m", f"spec: {slug}", "-m", "Owners: none")
    s = git(w, "rev-parse", "HEAD")
    reg = root / "xdg" / "spec-chat" / "hosting" / "default"
    reg.mkdir(parents=True)
    (reg / "registry.toml").write_text(
        f'[[resource]]\nid = "spec:{slug}:p::{spec_page}"\nslug = "{slug}"\nroot = "{w}"\n'
        f'spec = "{spec_page}"\nbase = "{s}"\nupdated_at = "2026-12-08T03:00:00Z"\n'
    )
    spool = w / f"{spec_page}.review" / SIDE
    spool.mkdir(parents=True)
    event = {
        "id": "m1",
        "event": "handoff",
        "anchorId": "",
        "actor": SIDE,
        "createdAt": "2026-12-08T03:01:00.000Z",
        "schemaVersion": 1,
        "version": hashlib.sha256(TEXT.encode()).hexdigest(),
    }
    (spool / "1796800060000000000-handoff-m1.json").write_text(json.dumps(event))
    sys.stdout.write(f"# S {s}\n")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4, 5) or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:])
