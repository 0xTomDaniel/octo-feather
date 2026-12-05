"""The scenarios of tests/gate/kit/test_prototype_call.py (its items), this file their command
(testkit.main): a supervisor's interface call on a walkthrough step of an accepted evolutionary
prototype (prototyping spec #after-accept; issue #1482), through `octo-feather-prototype call`,
`octo-feather-spec-status calls` and `octo-feather-qc`. The target: the scratch fixture lane of
tests/gate/kit/qc_prototype_compare.py (its docstring: the candidate by plain git, promoted by
revert), on branch gh12 (a lane key's branch). The call's page served by the real Spec Chat at its
pin on loopback (`check-vendored --extract spec-chat`, never the box's clone), its state in the
scratch's XDG_STATE_HOME. Pictures by the box's real agent-browser and its Chrome.

logged: the supervisor turns step `shown`'s heading red and logs the call: the call log holds one
interface call naming the step, at the hardened commit, `before` the accepted record at the
candidate, `after` a record at that commit; `spec-status calls` lists it in its own group naming
the step with its page link; the page, fetched from the review host, shows the accepted picture
(before) and the built one (after) at each width, byte for byte the records'. qc on the head with
the call committed passes the step against the call's picture; with the call denied, qc fails it
again, naming the step.
Run from a named Herdr session, the page's review row is owned by that session and pane
(comms #session-wake-owner), as the session's review service records it.
refused: a step not in the accepted mockup, a spec with no accepted prototype, and a qc.toml whose
[prototype] tolerance octo-feather-contract refuses (naming each field): exit 2, and nothing
written (no call log, no evidence record, no call page, a clean worktree).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import tomllib
from qc_prototype_compare import STEP, harden, lane, qc, records
from testkit import Scratch, kit, main

P = kit("octo-feather-prototype")
PAGES = (
    "interface-calls"  # the call pages' repo in the store folder (octo-feather-prototype --help)
)
LOG = "docs/specs/screen.calls.jsonl"
WHY = "The heading reads as a warning: the owner's saved value must stand out"
EVIDENCE = "screen#acceptance-save: the saved value is missed on the phone width"
RED = '<h1 style="color:#c00">{TITLE}</h1>'
SESSION = "lanes"
BAD_TOLERANCE = "[prototype]\nthreshold = true\nmax_mismatch_percent = 101\n"


def served(s: Scratch) -> None:
    """S's Spec Chat: the pinned clone, its state in the scratch, the caller a supervisor's pane."""
    caller_cache = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    sc = s.root / "sc"
    for entry in ("spec-chat", "spec-chat-installer"):  # review-serve loads design-set-sync
        s.run(
            [kit("check-vendored"), "--extract", entry, str(sc)],
            env={"XDG_CACHE_HOME": caller_cache},
        )
    for k in [k for k in s.env if k.startswith("HERDR_")]:
        del s.env[k]
    s.env |= {
        "SPEC_CHAT_CLONE": str(sc),
        "SPEC_CHAT_APPROVED_INGRESS_PORTS": "",  # loopback, any free port
        "HERDR_PANE_ID": "w1:p2",
        "HERDR_SESSION": SESSION,  # a named Herdr session: the row's owner names it
    }


class _Images(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.src: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "img":
            self.src += [v or "" for k, v in attrs if k == "src"]


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=30) as r:  # noqa: S310 (the scratch's loopback host)
        return r.read()


def both_shown(page: str, accepted: Path, after: Path) -> None:
    """The PAGE, fetched from the review host, shows at each width the ACCEPTED record's picture
    (before) and the AFTER record's built one, byte for byte."""
    images = _Images()
    images.feed(fetch(page).decode())
    shown = [fetch(urljoin(page, src)) for src in images.src]
    for w in (1440, 390):
        before = (accepted / f"accepted/01-screen/shown/{w}.png").read_bytes()
        built = (after / f"prototype/01-screen/shown/{w}/built.png").read_bytes()
        assert before != built, w
        assert before in shown, f"the page shows no accepted picture at {w}: {images.src}"
        assert built in shown, f"the page shows no built picture at {w}: {images.src}"


def row_owner(s: Scratch, slug: str) -> set[str]:
    """The owners of the review rows under SLUG in the caller's session's review service, as Spec
    Chat's registry records them (review-service #service-location: hosting/<session>)."""
    reg = s.root / "state" / "spec-chat" / "hosting" / SESSION / "registry.toml"
    rows = tomllib.loads(reg.read_text())["resource"]
    return {str(x["owner"]) for x in rows if x["slug"] == slug}


def call_lines(r: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in (r / LOG).read_text().splitlines() if x.strip()]


def logged(s: Scratch) -> None:
    r, cand = lane(s)
    served(s)
    s.git(r, "branch", "-m", "gh12")
    head = harden(s, r, "<h1>{TITLE}</h1>", RED)
    try:
        out = s.run([P, "call", "screen", STEP, "--why", WHY, "--evidence", EVIDENCE], cwd=r).out
        (c,) = call_lines(r)
        assert c["kind"] == "interface", c
        assert c["steps"] == [STEP], c
        assert c["commit"] == head, c
        said = (c["lane"], c["role"], c["why"], c["evidence"])
        assert said == ("gh12", "supervisor", WHY, EVIDENCE), c
        assert c["criteria"] == ["acceptance-save"], c
        (accepted,) = records(s, r, "--commit", cand)
        assert c["before"] == accepted["record"]["id"], (c, accepted)
        (after,) = [x for x in records(s, r, "--commit", head) if x["record"]["id"] == c["after"]]
        calls = s.run(
            [kit("octo-feather-spec-status"), "calls", "--since", "main", "docs/specs"], cwd=r
        ).out
        group = calls.split("Changes a screen of an accepted evolutionary prototype", 1)[1]
        first = r": 1\n1\. interface: docs/specs/screen\.spec\.html, lane gh12"
        assert re.search(first, group), calls
        assert f"steps: {STEP}" in group, calls
        assert f"before: {c['before']}" in group, calls
        assert f"after: {c['after']}" in group, calls
        page = re.search(
            r"^   page: (http://127\.0\.0\.1:\d+/\S+\.spec\.html)$", group, re.MULTILINE
        )
        assert page, calls
        assert f"page: {page[1]}" in out, out
        assert row_owner(s, "screen-calls") == {f"{SESSION}/w1:p2"}, (
            "the row's owner names no session"
        )
        both_shown(page[1], Path(accepted["dir"]) / "outputs", Path(after["dir"]) / "outputs")
        # The call committed: qc on that head passes the step against the call's picture.
        s.git(r, "add", LOG)
        s.git(r, "commit", "-qm", "log the interface call")
        out, res = qc(s, r, want=0)
        assert re.search(r"^PASS acceptance-save: ", out, re.MULTILINE), out
        rows = res["compare"]["steps"]
        assert {x["accepted_record"] for x in rows} == {c["after"]}, rows
        assert all(x["within"] and x["different_pixels"] == 0 for x in rows), rows
        # Denied, the call drops out: the step is compared with the accepted picture again.
        denied = c | {"denied": {"at": "2026-12-05T20:00:00Z", "note": "keep the plain heading"}}
        (r / LOG).write_text(json.dumps(denied) + "\n")
        s.git(r, "commit", "-qam", "the owner denies the call")
        out, res = qc(s, r, want=1)
        assert re.search(r"^FAIL acceptance-save: ", out, re.MULTILINE), out
        for w in (1440, 390):
            assert f"step {STEP} at {w}: " in res["why"], res
    finally:
        subprocess.run([kit("review-host"), "stop"], env=s.env, capture_output=True, check=False)


def refused(s: Scratch) -> None:
    r, _ = lane(s)
    served(s)
    s.git(r, "branch", "-m", "gh12")
    other = r / "docs/specs/other.spec.html"
    other.write_text((r / "docs/specs/screen.spec.html").read_text())
    base = s.git(r, "rev-parse", "main~1")  # main before the spec PR: no candidate
    s.run([kit("octo-feather-spec-status"), "init", "docs/specs/other.spec.html", base], cwd=r)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "another spec, accepted with no prototype")
    harden(s, r, "<h1>{TITLE}</h1>", RED)
    stored = len(records(s, r))
    pages = Path(s.run([kit("octo-feather-evidence"), "where", "--repo", str(r)]).out) / PAGES
    for slug, step, why in (
        ("screen", "01-screen.mockup.html#nowhere", ["not a step of the accepted mockup"]),
        ("other", STEP, ["no accepted evolutionary prototype"]),
        (
            "screen",
            STEP,
            [  # the target's tolerance malformed: refused before any picture
                "prototype.threshold must be a number",
                "prototype.max_mismatch_percent: 101 is greater than the maximum of 100",
            ],
        ),
    ):
        if why[0].startswith("prototype."):
            with (r / "qc.toml").open("a") as f:
                f.write(BAD_TOLERANCE)
            s.git(r, "commit", "-qam", "qc.toml: a malformed tolerance")
        ran = s.run([P, "call", slug, step, "--why", WHY, "--evidence", EVIDENCE], cwd=r, want=2)
        assert all(w in ran.err for w in why), ran.err
        assert not list((r / "docs/specs").glob("*.calls.jsonl")), "a call log was written"
        assert not s.git(r, "status", "--porcelain"), "the worktree changed"
        assert len(records(s, r)) == stored, "an evidence record was appended"
        assert not pages.exists(), "a call page was written"


if __name__ == "__main__":
    main(logged, refused)
