"""The scenarios of tests/gate/kit/test_spec_status_interface.py (its items), this file their
command (testkit.main): `octo-feather-spec-status check` reads an interface call (kind
`interface`: a logged change to a screen of an accepted evolutionary prototype; issue-lifecycle
#gates-tiers, #gates-spec-calls; prototyping #after-accept-rule; issue #1483), the line's form:
`octo-feather-spec-status` usage, the call log paragraph.

The world: a scratch git repo holding a copy of the fixture target tests/fixtures/prototype-target
(its spec screen.spec.html, its prototype mockup 01-screen.mockup.html with the one walkthrough
step `shown`), its status file initialized at that commit A (the accepted commit), then the
lane's change to app.py and a call log of one call, checked over docs/specs.

well_formed: an interface call naming step 01-screen.mockup.html#shown, a commit, and before and
after evidence record ids passes. malformed: the same call without steps, with an empty steps
list, naming a step the mockup lacks at A, without commit, without before, without after: each
fails, its error naming the field (and the step).
"""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING

from testkit import FIXTURES, kit, main

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Scratch

S = kit("octo-feather-spec-status")
STEP = "01-screen.mockup.html#shown"
LOG = "docs/specs/screen.calls.jsonl"


def call(**fields: object) -> dict[str, object]:
    """A well-formed interface call, FIELDS replacing (None: dropping) its own."""
    c: dict[str, object] = {
        "at": "2026-12-05T18:00:00Z",
        "lane": "gh1478",
        "role": "supervisor",
        "kind": "interface",
        "anchors": ["acceptance-save"],
        "criteria": ["acceptance-save"],
        "what": "the heading turns red, so the saved value reads as a warning",
        "why": "acceptance-save cannot pass with the accepted heading",
        "passes_as_written": False,
        "evidence": "qc fails acceptance-save at step 01-screen.mockup.html#shown",
        "steps": [STEP],
        "commit": "0123abc",
        "before": "20261205T180000Z-0a1b2c3d",
        "after": "20261205T180100Z-4e5f6a7b",
    }
    c |= fields
    return {k: v for k, v in c.items() if v is not None}


def target(s: Scratch) -> Path:
    """The scratch target: the fixture accepted at A, its status file, the lane's change."""
    r = s.root / "target"
    shutil.copytree(FIXTURES / "prototype-target", r)
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "accepted")
    a = s.git(r, "rev-parse", "HEAD")
    s.run([S, "init", "docs/specs/screen.spec.html", a], cwd=r)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "status: accepted")
    app = r / "app.py"
    app.write_text(app.read_text().replace("<h1>", '<h1 style="color:#c00">', 1))
    return r


def check(s: Scratch, r: Path, c: dict[str, object], want: int) -> str:
    (r / LOG).write_text(json.dumps(c) + "\n")
    got = s.run([S, "check", "docs/specs"], want=want, cwd=r)
    return got.out + got.err


def well_formed(s: Scratch) -> None:
    r = target(s)
    out = check(s, r, call(), 0)
    assert out == "spec-status: ok (1 status files)", out


def malformed(s: Scratch) -> None:
    r = target(s)
    where = f"{LOG}:1: call (lane gh1478; anchors acceptance-save): "
    cases: list[tuple[dict[str, object], str]] = [
        ({"steps": None}, "missing or empty field steps"),
        ({"steps": []}, "missing or empty field steps"),
        (
            {"steps": [STEP, "01-screen.mockup.html#gone"]},
            "step 01-screen.mockup.html#gone is not a walkthrough step",
        ),
        ({"steps": ["02-other.mockup.html#shown"]}, "step 02-other.mockup.html#shown is not"),
        ({"commit": None}, "missing or empty field commit"),
        ({"before": None}, "missing or empty field before"),
        ({"after": None}, "missing or empty field after"),
        ({"after": "r2"}, "after 'r2' is not an evidence record id"),
    ]
    for fields, said in cases:
        out = check(s, r, call(**fields), 1)
        assert f"{where}{said}" in out, (fields, out)
        assert len(out.splitlines()) == 1, (fields, out)


if __name__ == "__main__":
    main(well_formed, malformed)
