"""index#acceptance-index-links (#1736): the owner opens the spec index, docs/specs/index.spec.html,
in a headless browser and follows each spec link it shows; every spec in the collection opens,
and the index lists each one once.

The browser: the kit's pinned Playwright headless Chromium shell (qc.toml [browser] playwright),
reached as tests/qc-browser.sh and octo-feather-qc reach it: $PLAYWRIGHT_BROWSERS_PATH where the
qc sandbox binds it (a captured case, qc.toml [capture] browser), else the box's folder
${XDG_DATA_HOME:-~/.local/share}/octo-feather/ms-playwright/<pin> (`just install-check` names it).
The driver: agent-browser at the kit's pin (agent-browser-version), Chrome by path
(AGENT_BROWSER_EXECUTABLE_PATH), its state in the scratch. The page is never read as text: the
links are what the rendered page shows (visible anchors, URLs as the browser resolves them), each
followed by a click in the page; a spec page is one whose DOM, once loaded, holds a Spec Chat
`article.spec` with a heading. A spec link is a link to a spec page itself; a link to an anchor
inside one (the index's cited-anchor map, `x.spec.html#anchor`) cites a section, not the spec.
The collection: the names of docs/specs/*.spec.html, listed, never opened as files.
What agent-browser's eval prints, a JSON string holding the page script's JSON, is validated at
the edge (testkit/edge.py, valid) against the shape its script builds, before any assertion.

A runner with no pinned shell, or no agent-browser (a browser-less CI runner): skipped (77),
saying so; there the criterion is proved only by this item on a box holding the pin, whose full
gate captures it for qc (octo-feather-gate full, quality spec #qc-capture)."""

from __future__ import annotations

import collections
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict, cast

import tomllib
from testkit import ROOT, Scratch, main
from testkit.edge import valid

if TYPE_CHECKING:
    from collections.abc import Mapping

AB = shutil.which("agent-browser") or "agent-browser"  # the kit's pin (agent-browser-version)
SPECS = ROOT / "docs" / "specs"
STEP_S = 60  # how long one agent-browser command may take
# Every anchor the rendered page shows: its URL as the browser resolves it, whether it is visible.
ANCHORS = (
    'JSON.stringify([...document.querySelectorAll("a[href]")]'
    ".map(a => [a.href, a.checkVisibility()]))"
)
# Anchor N scrolled into view: the middle of its first line box, in viewport pixels.
POINT = (
    'JSON.stringify((a => { a.scrollIntoView({block: "center", behavior: "instant"});'
    " const r = a.getClientRects()[0];"
    " return [Math.round(r.x + r.width / 2), Math.round(r.y + r.height / 2)]; })"
    '(document.querySelectorAll("a[href]")[%d]))'
)
# What the loaded page is: its URL, whether it holds a Spec Chat spec with a heading.
PAGE = (
    "JSON.stringify({url: location.href,"
    ' spec: !!document.querySelector("article.spec[data-spec-version]")'
    ' && !!document.querySelector("article.spec h1")?.textContent.trim()})'
)
# The shapes those scripts build, each validated as agent-browser prints it (evaluated, below).
ANCHORED = {
    "type": "array",
    "items": {
        "type": "array",
        "minItems": 2,
        "prefixItems": [{"type": "string"}, {"type": "boolean"}],
        "items": False,
    },
}
POINTED = {
    "type": "array",
    "minItems": 2,
    "prefixItems": [{"type": "integer"}, {"type": "integer"}],
    "items": False,
}
PAGED = {
    "type": "object",
    "required": ["url", "spec"],
    "additionalProperties": False,
    "properties": {"url": {"type": "string"}, "spec": {"type": "boolean"}},
}


class Page(TypedDict):
    url: str
    spec: bool


def shell() -> Path | str:
    """The pinned headless shell's executable, or why there is none on this runner."""
    pin = tomllib.loads((ROOT / "qc.toml").read_text(encoding="utf-8"))["browser"]["playwright"]
    data = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    folder = Path(
        os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
        or Path(data, "octo-feather", "ms-playwright", pin)
    )
    for d in sorted(folder.glob("chromium_headless_shell-*")):
        exe = d / "chrome-headless-shell-linux64" / "chrome-headless-shell"
        if (d / "INSTALLATION_COMPLETE").is_file() and os.access(exe, os.X_OK):
            return exe
    return (
        f"no Playwright {pin} headless Chromium shell in {folder} (just install-check installs it)"
    )


def index_links(s: Scratch) -> None:
    exe = shell()
    why = exe if isinstance(exe, str) else None
    if not why and not shutil.which(AB):
        why = "no agent-browser on PATH (just install-check names its pin)"
    if why:
        sys.stdout.write(
            f"index-links: skipped, {why}: index#acceptance-index-links is proved only by this "
            "item on a box holding the qc.toml [browser] pin, its full gate's capture the record "
            "qc judges\n"
        )
        sys.exit(77)
    run = s.root / "run"
    run.mkdir(mode=0o700)
    env = s.env | {
        "XDG_RUNTIME_DIR": str(run),
        "AGENT_BROWSER_EXECUTABLE_PATH": str(exe),
        "AGENT_BROWSER_SESSION": f"index-links-{os.getpid()}",
    }

    def ab(*a: str) -> str:
        p = subprocess.run(
            [AB, *a],
            env=env,
            capture_output=True,
            text=True,
            timeout=STEP_S,
            check=False,
        )
        assert p.returncode == 0, (
            f"agent-browser {' '.join(a)}: exit {p.returncode}\n{p.stdout}\n{p.stderr}"
        )
        return p.stdout.strip()

    def evaluated(js: str, schema: Mapping[str, object], what: str) -> object:
        """JS's result: agent-browser eval prints it as a JSON string, holding JSON SCHEMA holds
        for; else fails naming WHAT and the field."""
        printed = cast("str", valid(ab("eval", js), {"type": "string"}, what))
        return valid(printed, schema, what)

    def page() -> Page:
        return cast("Page", evaluated(PAGE, PAGED, "the page"))

    index = SPECS.joinpath("index.spec.html").as_uri()
    collection = sorted(p.name for p in SPECS.glob("*.spec.html"))
    try:
        # Clause: a headless browser opens docs/specs/index.spec.html.
        ab("open", index)
        assert page() == {"url": index, "spec": True}, (
            f"the index did not open as a spec page: {page()}"
        )
        anchors = cast("list[tuple[str, bool]]", evaluated(ANCHORS, ANCHORED, "the anchors"))
        # Spec links it shows: visible, to a page in docs/specs named *.spec.html, no fragment.
        shown = [
            (n, url)
            for n, (url, visible) in enumerate(anchors)
            if visible
            and "#" not in url
            and url.startswith(SPECS.as_uri() + "/")
            and url.endswith(".spec.html")
        ]
        linked = collections.Counter(url.rsplit("/", 1)[1] for _, url in shown)
        # Clause: the set of linked specs equals the set of *.spec.html in the collection.
        assert sorted(linked) == collection, (
            f"linked specs {sorted(linked)} != collection {collection}: "
            f"unlinked {sorted(set(collection) - set(linked))}, "
            f"not in it {sorted(set(linked) - set(collection))}"
        )
        # Clause: each is linked once.
        twice = {k: v for k, v in linked.items() if v != 1}
        assert not twice, f"specs the index links more than once: {twice}"
        # Clauses: follows each spec link it shows; each opens a spec page.
        for n, url in shown:
            ab("open", index)
            # The index's document marked, so the wait ends only once the click left it: a new
            # document (the link's page, or the browser's error page), loaded.
            ab("eval", "window.indexLinksLeft = false")
            # A mouse click on the link's text: the middle of its first line box (a link wrapped
            # over two lines has whitespace at its bounding box's centre, where a click misses it).
            x, y = cast("list[int]", evaluated(POINT % n, POINTED, f"anchor {n}'s point"))
            ab("mouse", "move", str(x), str(y))
            ab("mouse", "down")
            ab("mouse", "up")
            ab(
                "wait",
                "--fn",
                'window.indexLinksLeft === undefined && document.readyState === "complete"',
            )
            got = page()
            assert got == {"url": url, "spec": True}, (
                f"link {n} to {url} did not open a spec page: {got}"
            )
            sys.stdout.write(f"followed {url.rsplit('/', 1)[1]}: spec page opened\n")
    finally:
        subprocess.run([AB, "close"], env=env, capture_output=True, timeout=STEP_S, check=False)
    sys.stdout.write(
        f"index-links: {len(shown)} spec links followed in {exe}, each a spec page; "
        f"the collection's {len(collection)} linked once each\n"
    )


if __name__ == "__main__":
    main(index_links)
