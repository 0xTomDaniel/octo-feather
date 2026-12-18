"""The scenarios of tests/gate/kit/test_lane_merge_interface.py (its items), this file their
command (testkit.main): `octo-feather-lane merge-ask` sorts a lane whose call log holds an
interface call (kind `interface`: a logged change to a screen of an accepted evolutionary
prototype) to tier 3, naming the call, waiting for the owner, however small, a ruling link never
lowering it (spec issue-lifecycle #gates-tiers, the interface call row; #gates-call-loudness;
prototyping #after-accept-rule; issue #1483; the reason's form: octo-feather-lane --help,
merge-ask), offline: the testkit's gh answers only real gh's recorded answers, unmodified
(testkit/recordings/merge-tier-1483.json, one group per scenario, recorded by testkit/capture.py
from testkit/scenarios/merge-tier-1483-*.json).

The real case (#1483), on 0xTomDaniel/octo-feather-realcase (public, throwaway content), the
fixture target tests/fixtures/prototype-target: per lane its own base branch
gh1478-1483-base-<lane> at B (A: the fixture, the accepted commit; B: its status file
docs/specs/screen.status.json initialized at A, acceptance-save planned), so no PR of these sets
another back. Each lane branch gh1478-1483-<lane> commits J1 (the screen's heading turns red,
app.py), J (docs/specs/screen.calls.jsonl: one interface call naming step
01-screen.mockup.html#shown and J1), then qc's status commit H building acceptance-save with its
PR; its clear review verdict on J posted by octo-feather-lane verdict, the PR body's complete
`## Merge ask` section. PRs: #74 interface (the call links no ruling), #75 ruled (the call links
the owner's ruling, realcase issue #20's comment, made before it, and the verdict carries `Ruling
covers:` it). With no call the head would read tier 1. The scratch repo (RealCase.build) rebuilds
those commits byte for byte (GIT_ENV), a full gate pass recorded at each J as the recording did.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import FIXTURES, Scratch, kit, main
from testkit.merge_tier import block

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
SPEC_STATUS = kit("octo-feather-spec-status")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "merge-tier-1483.json"
STATUS = "docs/specs/screen.status.json"
CALLS = "docs/specs/screen.calls.jsonl"
STEP = "01-screen.mockup.html#shown"
DATE = "2026-12-05T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}
AT = "2026-12-05T19:00:00Z"  # the lanes' calls, made after the ruling
RECORD = "20261205T190200Z-8c9d0e1f"  # qc's evidence record of acceptance-save at J
RULING = "https://github.com/0xTomDaniel/octo-feather-realcase/issues/20#issuecomment-7146417272"
# the realcase commits as pushed: per lane (J, H, its PR)
LANES: dict[str, tuple[str, str, int]] = {
    "interface": (
        "16ff1a20cb8ef36775edd1021a50f56dcc0f3067",
        "9b14982bfd0214ec60a6f1d0591cc54ab64a75c2",
        74,
    ),
    "ruled": (
        "05c621cc817e06b8859d7b5372d48a9de44556d5",
        "41922244c2d30de0c9e0b5d120f8f0b33b6884df",
        75,
    ),
}


def call(j1: str, **extra: object) -> str:
    """The lane's one interface call, naming J1, the commit that changed the screen."""
    c = {
        "at": AT,
        "lane": "gh1478",
        "role": "supervisor",
        "kind": "interface",
        "anchors": ["acceptance-save"],
        "criteria": ["acceptance-save"],
        "what": "the heading turns red, so the saved value reads as a warning",
        "why": "the realcase recording for #1483",
        "passes_as_written": False,
        "evidence": "a recorded case of the merge ask's tier (octo-feather #1483)",
        "steps": [STEP],
        "commit": j1,
        "before": "20261205T190000Z-0a1b2c3d",
        "after": "20261205T190100Z-4e5f6a7b",
        **extra,
    }
    return json.dumps(c) + "\n"


def status(r: Path, pr: int, j: str) -> str:
    """R's status file with acceptance-save built in PR, judged at J, as `octo-feather-spec-status
    built` writes it."""
    data = json.loads((r / STATUS).read_text())
    link: dict[str, object] = {"record": RECORD, "commit": j, "tests": []}
    data["criteria"]["acceptance-save"] = {"status": "built", "pr": pr, **link}
    return json.dumps(data, indent=2) + "\n"


def build(s: Scratch, r: Path, lanes: dict[str, int]) -> dict[str, tuple[str, str]]:
    """R: the fixture accepted at A, B its status file, then per lane of LANES (its PR) its
    branch: J1, J, H. Returns each lane's (J, H)."""
    shutil.copytree(FIXTURES / "prototype-target", r)
    s.git(r, "init", "-q", "-b", "gh1478-1483-base")
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)

    def commit(msg: str, files: dict[str, str]) -> str:
        for name, text in files.items():
            (r / name).parent.mkdir(parents=True, exist_ok=True)
            (r / name).write_text(text)
        s.git(r, "add", "-A")
        s.run(["git", "-C", str(r), "commit", "-q", "-m", msg], env=GIT_ENV)
        return s.git(r, "rev-parse", "HEAD")

    a = commit("accepted: the screen spec and its prototype mockup", {})
    s.run([SPEC_STATUS, "init", "docs/specs/screen.spec.html", a], cwd=r)
    b = commit("status: accepted", {})
    red = (r / "app.py").read_text().replace("<h1>", '<h1 style="color:#c00">', 1)
    out: dict[str, tuple[str, str]] = {}
    for lane, pr in lanes.items():
        s.git(r, "checkout", "-q", "-b", f"gh1478-1483-{lane}", b)
        j1 = commit("feat: the heading turns red", {"app.py": red})
        extra = {"ruling": RULING} if lane == "ruled" else {}
        j = commit("call: the red heading, an interface call", {CALLS: call(j1, **extra)})
        h = commit(f"qc: built acceptance-save (judged {j[:12]})", {STATUS: status(r, pr, j)})
        out[lane] = (j, h)
    return out


class RealCase:
    """The scratch repo R, the realcase commits rebuilt, each lane on its branch."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        s.prepare("merge-interface-realcase", RealCase.build)

    @staticmethod
    def build(s: Scratch) -> None:
        r = s.root / "repo"
        got = build(s, r, {lane: pr for lane, (_, _, pr) in LANES.items()})
        for lane, (j, h, _) in LANES.items():
            assert got[lane] == (j, h), f"{lane} rebuilt: {got[lane]}"
            s.git(r, "update-ref", f"refs/remotes/origin/gh1478-1483-base-{lane}", f"{j}~2")
            s.git(r, "checkout", "-q", "--detach", j)
            s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=r)

    def ask(self, lane: str) -> Ran:
        """merge-ask on LANE's PR, S's gh answering only LANE's recordings."""
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        (self.s.gh.dir / "tape.json").write_text(json.dumps(tapes[lane]))
        self.s.git(self.r, "checkout", "-q", f"gh1478-1483-{lane}")
        return self.s.run([L, "merge-ask", str(LANES[lane][2]), "--status", STATUS], cwd=self.r)


def reason() -> str:
    return f"- spec call screen {AT} interface acceptance-save: interface call, steps {STEP}"


def tier_interface(s: Scratch) -> None:
    """Realcase PR #74, one interface call on a head otherwise tier 1:
    issue-lifecycle#acceptance-tier-interface-call."""
    out = RealCase(s).ask("interface").out
    assert block(out) == ["Tier: 3", reason(), "Waits for: the owner"], out


def tier_interface_ruled(s: Scratch) -> None:
    """Realcase PR #75, the interface call linking the owner's ruling made before it, the verdict
    carrying `Ruling covers:` it: still tier 3 (issue-lifecycle#acceptance-tier-interface-call;
    a ruling link never lowers it, #gates-tiers)."""
    out = RealCase(s).ask("ruled").out
    assert block(out) == ["Tier: 3", reason(), "Waits for: the owner"], out


if __name__ == "__main__":
    main(tier_interface, tier_interface_ruled)
