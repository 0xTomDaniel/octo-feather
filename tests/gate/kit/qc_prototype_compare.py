"""The scenarios of tests/gate/kit/test_qc_prototype_compare.py (its items), this file their command
(testkit.main): `octo-feather-qc` (what `just qc` runs) comparing each walkthrough step of a
lane's built screen with its accepted evolutionary prototype by picture (prototyping spec
#to-main-harden, #to-main-compare; scripts/prototype_compare.py). The target: a scratch copy of the
fixture target tests/fixtures/prototype-target (its one step `shown`, illustrating
acceptance-save), with a qc.toml whose demo is acceptance-save's own proof. Its candidate made by
plain git as `octo-feather-prototype --help` lays one out (The candidate on disk: merge C, first
parent spec-only, second the prototype commit, trailers Prototype-Candidate and Prototype-Base),
the spec PR's removing
commit (`git revert -m 1 C`) merged to main with the status file accepted at C, then the lane
promoting it by reverting that removing commit, then hardening it. Pictures by the box's real
agent-browser and its Chrome (the caller's agent-browser browsers, found by qc through
`agent-browser doctor`, unless $AGENT_BROWSER_EXECUTABLE_PATH names one), in the real qc sandbox.

over: the hardening turns the heading red, with no call naming it: qc exits 1, fails acceptance-save
naming step 01-screen.mockup.html#shown and each width, and the record it names holds the built, the
accepted and the diff picture of that step at each width. The target then sets its own tolerance in
qc.toml [prototype] above that share: qc passes acceptance-save on its own proof.
prior_over: acceptance-save's row is prior (the spec PR's init: its text on main before tracking),
and the hardening turns the heading red: qc, naming no ID, judges it beside the claims, fails it by
picture comparison, a prior gap (exit 0), and names its proof's kind, its demo, as what failed,
never a record id (quality #qc-prior: what merge-ask's Prior gaps line reads); the record its own
proof gave stays in its `compare`.
within: the hardening changes no pixel (a comment): qc passes acceptance-save on its own proof (the
demo's record), every step and width differing in 0 pixels at threshold 0 (the fixture's measured
noise: a browser change that brings noise fails here), and `octo-feather-spec-status calls` lists no
call; a second hardening commit judged again reuses the accepted pictures: still one accepted
record at the accepted commit.
built_unreadable: agent-browser (stood in at its screenshot answer) writes a built picture with no
whole PNG header: qc gives acceptance-save insufficient evidence naming the step, the built side,
the width and the rejected field, and judges nothing from it.
built_unanswered: the hardening breaks the screen's server: qc gives acceptance-save insufficient
evidence naming the step, the built side, the width and the prototype command's exit.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any, cast

from testkit import FIXTURES, Scratch, kit, main, tool_homes
from testkit.qc import LIMIT_S, reports

STATUS = "docs/specs/screen.status.json"
STEP = "01-screen.mockup.html#shown"
QC_TOML = """format = 2
[entry]
command = "true"
[services]
[fixture]
[values]
[demo."screen#acceptance-save"]
command = "grep -q 'id=\\"value\\"' app.py"
covers = ["app.py"]
"""


def browsers(s: Scratch) -> None:
    """S's HOME given the caller's agent-browser browsers (~/.agent-browser/browsers, where
    `agent-browser install` puts Chrome and where agent-browser searches first), so qc finds the
    box's Chrome as a user's run does, through `agent-browser doctor`; unless the caller names one
    by $AGENT_BROWSER_EXECUTABLE_PATH, which S's env keeps."""
    if os.environ.get("AGENT_BROWSER_EXECUTABLE_PATH"):
        return
    mine = Path(os.environ["HOME"]) / ".agent-browser" / "browsers"
    assert mine.is_dir(), f"no agent-browser Chrome in {mine} (just install-check names the fix)"
    (s.home / ".agent-browser").mkdir()
    (s.home / ".agent-browser" / "browsers").symlink_to(mine)


def lane(s: Scratch) -> tuple[Path, str]:
    """S's target on its lane branch, the accepted prototype promoted: (the repo, the candidate)."""
    s.env |= tool_homes() | {"XDG_STATE_HOME": str(s.root / "state")}
    browsers(s)
    r = s.root / "target"
    shutil.copytree(FIXTURES / "prototype-target", r)
    (r / "qc.toml").write_text(QC_TOML)
    s.git(r, "init", "-q", "-b", "main")
    # The repo's own identity, as testkit.qc's target sets one: qc's status commit runs plain git,
    # and a runner may have no global identity (CI).
    for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "main")
    base = s.git(r, "rev-parse", "HEAD")
    s.git(r, "checkout", "-qb", "prototype/screen")
    app = r / "app.py"
    app.write_text(
        app.read_text().replace('TITLE = "Saved value"', 'TITLE = "Saved value, prototyped"')
    )
    s.git(r, "commit", "-qam", "prototype: the title")
    s.git(r, "checkout", "-qb", "spec/screen", base)
    spec = r / "docs/specs/screen.spec.html"
    spec.write_text(spec.read_text().replace("Saved value</h1>", "Saved value, shaped</h1>"))
    s.git(r, "commit", "-qam", "spec: shaped")
    tree = s.git(
        r, "merge-tree", "--write-tree", "--merge-base", base, "spec/screen", "prototype/screen"
    )
    msg = f"prototype candidate\n\nPrototype-Candidate: screen\nPrototype-Base: {base}"
    cand = s.git(r, "commit-tree", tree, "-p", "spec/screen", "-p", "prototype/screen", "-m", msg)
    s.git(r, "reset", "-q", "--hard", cand)
    s.git(r, "revert", "--no-edit", "-m", "1", cand)  # the spec PR's removing commit
    s.run([kit("octo-feather-spec-status"), "init", "docs/specs/screen.spec.html", cand], cwd=r)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "status: accepted at the candidate")
    s.git(r, "checkout", "-q", "main")
    s.git(r, "merge", "-q", "--no-ff", "-m", "spec PR", "spec/screen")
    s.git(r, "checkout", "-qb", "lane")
    s.git(r, "revert", "--no-edit", "spec/screen~1")  # promote: undo the removing commit
    assert "Saved value, prototyped" in app.read_text(), "the prototype was not promoted"
    return r, cand


def harden(s: Scratch, r: Path, old: str, new: str) -> str:
    app = r / "app.py"
    assert old in app.read_text(), old
    app.write_text(app.read_text().replace(old, new, 1))
    s.git(r, "commit", "-qam", "harden the screen")
    return s.git(r, "rev-parse", "HEAD")


def qc(s: Scratch, r: Path, want: int) -> tuple[str, dict[str, Any]]:
    """qc on the lane's head judging acceptance-save: its stdout, its result in the run's report."""
    head = s.git(r, "rev-parse", "HEAD")
    q = s.run(
        ["timeout", "-k", "5", LIMIT_S, kit("octo-feather-qc"), STATUS, "1", "acceptance-save"],
        want=want,
        cwd=r,
    )
    results = cast("list[dict[str, Any]]", reports(s, head)[-1]["results"])
    return q.out + "\n" + q.err, next(x for x in results if x["id"] == "acceptance-save")


def records(s: Scratch, r: Path, *args: str) -> list[dict[str, Any]]:
    out = s.run([kit("octo-feather-evidence"), "read", "--repo", str(r), "--json", *args]).out
    return cast("list[dict[str, Any]]", json.loads(out))


def over(s: Scratch) -> None:
    r, _ = lane(s)
    head = harden(s, r, "<h1>{TITLE}</h1>", '<h1 style="color:#c00">{TITLE}</h1>')
    out, res = qc(s, r, want=1)
    assert re.search(r"^FAIL acceptance-save: ", out, re.MULTILINE), out
    for w in (1440, 390):
        assert f"step {STEP} at {w}: " in res["why"], res
        assert f"step {STEP} at {w}: " in out, out
    assert res["decision"] == "picture comparison", res
    rid = res["record"]
    got = [
        x
        for x in records(s, r, "--criterion", "screen#acceptance-save", "--commit", head)
        if x["record"]["id"] == rid
    ]
    assert got, f"record {rid} not in the store at the head"
    outputs = set(got[0]["record"]["outputs"])
    for w in (1440, 390):
        for pic in ("built", "accepted", "diff"):
            assert f"prototype/01-screen/shown/{w}/{pic}.png" in outputs, outputs
    folder = Path(str(got[0]["dir"])) / "outputs" / "prototype/01-screen/shown/1440"
    assert (folder / "built.png").read_bytes() != (folder / "accepted.png").read_bytes()
    rows = json.loads((folder.parents[3] / "prototype.compare.json").read_text())["steps"]
    assert all(x["mismatch_percent"] > 0 and not x["within"] for x in rows), rows
    # The target's own tolerance above the red heading's share at both widths: its own proof's.
    top = max(x["mismatch_percent"] for x in rows)
    with (r / "qc.toml").open("a") as f:
        f.write(f"[prototype]\nmax_mismatch_percent = {top + 1:.2f}\nthreshold = 0.1\n")
    s.git(r, "commit", "-qam", "qc.toml: the screen's tolerance")
    out, res = qc(s, r, want=0)
    assert re.search(r"^PASS acceptance-save: ", out, re.MULTILINE), out
    assert res["decision"] == "demo checks", res


def prior_over(s: Scratch) -> None:
    r, _ = lane(s)
    assert json.loads((r / STATUS).read_text())["criteria"]["acceptance-save"]["status"] == "prior"
    harden(s, r, "<h1>{TITLE}</h1>", '<h1 style="color:#c00">{TITLE}</h1>')
    head = s.git(r, "rev-parse", "HEAD")
    q = s.run(["timeout", "-k", "5", LIMIT_S, kit("octo-feather-qc"), STATUS, "1"], want=0, cwd=r)
    results = cast("list[dict[str, Any]]", reports(s, head)[-1]["results"])
    res = next(x for x in results if x["id"] == "acceptance-save")
    assert (res["verdict"], res["decision"], res.get("prior")) == (
        "fail",
        "picture comparison",
        True,
    ), res
    assert res.get("proof") == "demo", res
    assert res["compare"].get("proof"), res  # the record its own proof gave, kept apart
    assert re.search(r"^  prior criterion: a gap, its demo failed", q.out, re.MULTILINE), q.out


def within(s: Scratch) -> None:
    r, cand = lane(s)
    harden(s, r, "def page() -> bytes:", "# Hardened: no pixel changes.\ndef page() -> bytes:")
    out, res = qc(s, r, want=0)
    assert re.search(r"^PASS acceptance-save: ", out, re.MULTILINE), out
    assert res["decision"] == "demo checks", res  # its own proof's result
    rows = res["compare"]["steps"]
    assert sorted((x["step"], x["width"]) for x in rows) == [(STEP, 390), (STEP, 1440)], rows
    # The fixture's figures: 0 pixels differ at threshold 0, run to run and side to side.
    assert all(x["within"] and x["different_pixels"] == 0 for x in rows), rows
    calls = s.run(
        [kit("octo-feather-spec-status"), "calls", "--since", "main", "docs/specs"], cwd=r
    ).out
    assert calls.splitlines()[-1].startswith("0 calls"), calls
    assert "interface" not in calls, calls
    harden(s, r, "# Hardened: no pixel changes.", "# Hardened again: still no pixel changes.")
    _, again = qc(s, r, want=0)
    accepted = records(s, r, "--commit", cand)
    assert len(accepted) == 1, f"accepted pictures taken again: {len(accepted)} records at {cand}"
    ids = {x["accepted_record"] for x in again["compare"]["steps"]}
    assert ids == {accepted[0]["record"]["id"]}, ids


def built_unanswered(s: Scratch) -> None:
    r, _ = lane(s)
    harden(
        s,
        r,
        'if __name__ == "__main__":',
        'if __name__ == "__main__":\n    raise SystemExit("broken")',
    )
    out, res = qc(s, r, want=2)
    assert re.search(r"^INSUFFICIENT EVIDENCE acceptance-save: ", out, re.MULTILINE), out
    for w in (1440, 390):
        want = f"picture of step {STEP}, built side, at {w}: the prototype command `python3 app.py`"
        want += " exited 1"
        assert want in res["why"], res


BROKEN_SHOT = """#!/usr/bin/env python3
# agent-browser, stood in at one answer (the tool the kit does not own): every call is the real
# one's, but a built picture it writes is cut to 20 bytes, a PNG with no whole header.
import os, sys
ran = os.spawnv(os.P_WAIT, {real!r}, [{real!r}, *sys.argv[1:]])
if sys.argv[1:2] == ["screenshot"] and "/built/" in sys.argv[-1] and ran == 0:
    with open(sys.argv[-1], "r+b") as f:
        f.truncate(20)
sys.exit(ran)
"""


def built_unreadable(s: Scratch) -> None:
    r, _ = lane(s)
    real = shutil.which("agent-browser")
    assert real, "agent-browser not on PATH (just install-check)"
    stand_in = s.root / "ab-bin"
    stand_in.mkdir()
    (stand_in / "agent-browser").write_text(BROKEN_SHOT.format(real=str(Path(real).resolve())))
    (stand_in / "agent-browser").chmod(0o755)
    s.env["OCTO_FEATHER_QC_PATH"] = str(stand_in)
    harden(s, r, "def page() -> bytes:", "# Hardened: no pixel changes.\ndef page() -> bytes:")
    out, res = qc(s, r, want=2)
    assert re.search(r"^INSUFFICIENT EVIDENCE acceptance-save: ", out, re.MULTILINE), out
    for w in (1440, 390):
        want = f"picture of step {STEP}, built side, at {w}: agent-browser screenshot {w}.png "
        want += "rejected: file: 20 bytes, too short for a PNG signature and IHDR chunk"
        assert want in res["why"], res


if __name__ == "__main__":
    main(over, prior_over, within, built_unanswered, built_unreadable)
