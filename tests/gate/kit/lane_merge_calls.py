"""The scenarios of tests/gate/kit/test_lane_merge_calls.py (its items), this file their command
(testkit.main): `octo-feather-lane merge-ask` sorts the spec calls the lane diff adds into the
tier (spec issue-lifecycle #gates-tiers; issue #1258; the block's form: octo-feather-lane --help,
merge-ask), offline: the testkit's gh answers only real gh's recorded answers
(testkit/recordings/merge-tier-1258.json, one tape per scenario), never its store.

The realcase PRs (RealCase): on 0xTomDaniel/octo-feather-realcase, each lane its own base branch
gh1255-1258-base-<lane> at B (app.py, the demo status file, criteria a, b, c planned, and a call
log holding an earlier lane's adds call: never the lane's), so no PR of these sets another back.
Each lane branch gh1255-1258-<lane> commits J (app.py's line 1, one call appended to
docs/specs/demo.calls.jsonl), then qc's status commit H building a and b with its PR; its clear
review verdict on J posted by octo-feather-lane verdict. PRs: #21 clarify (a clarifies call), #22
adds, #23 weakens (no ruling), #24 ruled (an adds call linking the owner's ruling, issue #20's
comment, made before the call; the verdict's report carried `Ruling covers: <it>`), #25
unconfirmed (the same J as #24, its verdict silent), #26 denied (an adds call the owner denied).
Each tape is one real merge-ask run on its PR with a complete section; tier_highest is #21's with
`Failed:` listing demo#acceptance-c with its triage, its fail row added. The scratch repo rebuilds
those commits byte for byte (GIT_ENV), a full gate pass recorded at each J as the recording did.

ruling_other_form: `octo-feather-lane verdict` refuses a ruling named in another form than
`Ruling covers: <url>` (#1495), on kit PR #1472's real report.

The approval case (Approval; #1791, issue-lifecycle #gates-tier-ruling): the owner's approve on a
call's own ask is its ruling, no reviewer's word needed. Each case's scratch repo R: A (the demo
spec of a and b, app.py), B (its status file accepted at A), on the realcase as base branch
gh98-1791-base-<case>; lane gh98 (its issue realcase #98) adds acceptance-c and logs that adds call
with `octo-feather-spec-status call` at A_AT (the clock), raising ask gh98-1; the owner's
`octo-feather-inbox answer gh98-1 approve` posts the comment on #98 and links it from the call as
its ruling; J commits it (app.py's line 1, the spec, the status file, the call log), a full gate
pass recorded there, H qc's status commit building a and b with the PR. approved: the call unchanged
(PR #112); changed: its `what` edited after the approval, its ruling kept (PR #113). Each PR's clear
verdict on J names no ruling. Recorded (2026-12-17) by this file's own run, OCTO_FEATHER_RECORD set
(testkit/recorder.py) and OCTO_FEATHER_RECORD_AT a command that, given `pr` and the scratch repo,
the base and head branch, B and J, pushes B and J and opens the PR (its number on stdout), and given
`ask`, the repo, the branch, the PR, B, J and H, pushes H, posts the clear verdict on J
(`octo-feather-lane verdict`) and sets the PR body's complete merge ask section; then
`testkit/recorder.py inbox-call-98.json <group> <log> <about>` for groups approve_<case> and
tier_<case>. Replayed, the scratch repo rebuilds J and H byte for byte (GIT_ENV, the clock, the
recorded comment's link). The twins case (twin_calls, PR #114; #1792, review round 4) is an Approval
world whose J commits two calls of one name by hand, none asked; its merge ask, list and the
supervisor's read of the owner's words read gh only from groups tier_twins, listed_twins and
read_twins, recorded (2026-12-17) the same way; the owner's words on the open merge ask read the
PR's head first, as the list does (scripts/inbox.py, _holds): listed_twins' request again, the PR
still at its head.
The shared case (call_approval_other_spec, PR #115; review round 5, finding unbound-approval) is
an Approval world whose J also commits other.spec.html, a copy of the demo spec, and its call log
holding the approved call's line as is; approve_shared and tier_shared recorded (2026-12-17) the
same way (the hook: the round's brief's, beside it in the scratch dir).
The unread case (call_approval_unread, PR #117; review round 7, finding duplicated-code) is an
Approval world whose J removes the demo spec, the approved call's line kept; approve_unread and
tier_unread recorded (2026-12-17) the same way.

The takeover case (into; #1792, issue-lifecycle #gates-call-decision; review round 6 of gh1780):
an Approval world whose call ask stays open, PR #116: lane gh98 logs its adds call (ask gh98-1),
its head carrying that call and its spec text as asked, and the merge ask of #116 raises gh98-2,
taking gh98-1 over on equal subject keys; logged on another text or another why (the spec and log
then set back as the head holds them, so J and H rebuild), the merge ask is refused, nothing
raised. Groups tier_into, listed_into, read_into, denied_into and merged_into of inbox-call-98.json
recorded (2026-12-17) by this file's own run as the Approval cases were (the hook: the round's
brief's, beside it in the scratch dir, one PR and one verdict per head), the owner's words on
gh98-2 reading the PR's head first (listed_into's request again).

The PR #22 case (Taken): RealCase's PR #22 (its adds call, tier 3) is lane gh1255's (its record
names PR #22 and issue realcase #98); its supervisor logged that call, field for field, with
`octo-feather-spec-status call` in a spec repo of its own at the call's AT, acceptance-d reading
`D holds.` there, raising ask gh1255-1; #22's head holds no demo spec, so the text there is
unread and its merge ask (tier_adds) is refused. The owner's approve on gh1255-1 before the merge
ask (call_approved_text) and the list after it read gh only from groups taken_approved and
taken_listed of inbox-call-98.json, recorded (2026-12-17) by this file's own run, the clock at
T_AT.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from herdr_messaging import ASSETS, agent
from testkit import Scratch, clock, fixture, kit, main, recorder
from testkit.merge_tier import GIT_ENV, block
from testkit.realcase import repo_view

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "merge-tier-1258.json"
STATUS = "docs/specs/demo.status.json"
CALLS = "docs/specs/demo.calls.jsonl"
APP = "".join(f"{i}\n" for i in range(1, 21))
AT = "2026-11-24T22:35:47Z"  # the lanes' calls, made after the ruling
RULING = "https://github.com/0xTomDaniel/octo-feather-realcase/issues/20#issuecomment-7146417272"
RULED_AT = "2026-11-24T22:35:41Z"  # GitHub's created_at of RULING
# the realcase commits as pushed: B, then per lane (J, H, its PR)
B = "c062ef8d1b9625e5b34b5aa443a8929b5a5c8798"
LANES = {
    "clarify": (
        "fc7089e7b532889b078f801deacfec4394bb5963",
        "b3700d45b503c5c63906c10814fbc11ed0288158",
        21,
    ),
    "adds": (
        "2672059cb1f2bd8a3d04719480a4d4ffa9c16348",
        "382aee818332718417cdb62b3f856e7a8be3c0c2",
        22,
    ),
    "weakens": (
        "a4a1e560d42a4b4f45cc2bfc262b0a7983389d24",
        "ffabe3fe98326876e84bdd608979358913af8ac2",
        23,
    ),
    "ruled": (
        "dd7c79c40a3a31468b053b91e821882be34bc6f9",
        "a818206696e85f0b22a54e214936997772ec1d62",
        24,
    ),
    "unconfirmed": (
        "dd7c79c40a3a31468b053b91e821882be34bc6f9",
        "13ba0786a8c956eb8af79bdf33e51afb8e372204",
        25,
    ),
    "denied": (
        "25df3ae49ffe18411eb99ec4d3abb8a2a9b4aa61",
        "70b65937352665199b0768cb17a7da7e2e578683",
        26,
    ),
}
FAILED = "- failed criterion demo#acceptance-c: repair ticket #99"


def call(at: str, kind: str, anchors: list[str], what: str, **extra: object) -> str:
    """One call log line as the recording wrote it."""
    c = {
        "at": at,
        "lane": "gh1255",
        "role": "supervisor",
        "kind": kind,
        "anchors": anchors,
        "criteria": [a for a in anchors if a.startswith("acceptance-")],
        "what": what,
        "why": "the realcase recording for #1258",
        "passes_as_written": False,
        "evidence": "a recorded case of the merge ask's tier (octo-feather #1258)",
        **extra,
    }
    return json.dumps(c) + "\n"


PRIOR = call("2026-11-01T00:00:00Z", "adds", ["acceptance-c"], "an earlier lane added acceptance-c")
ADDS_D = "adds acceptance-d"
CALL = {
    "clarify": call(AT, "clarifies", ["acceptance-a"], "acceptance-a's wording made exact"),
    "adds": call(AT, "adds", ["acceptance-d"], ADDS_D),
    "weakens": call(
        AT, "weakens", ["acceptance-c"], "acceptance-c no longer asks for the second case"
    ),
    "ruled": call(AT, "adds", ["acceptance-d"], f"{ADDS_D}, as the owner ruled", ruling=RULING),
    "denied": call(
        AT,
        "adds",
        ["acceptance-e"],
        "adds acceptance-e",
        denied={"at": "2026-11-24T22:36:42Z", "note": "the owner denied it: not in this spec"},
    ),
}


def status(pr: int | None) -> str:
    """The demo status file: a and b built with PR (planned with none), c planned."""
    ab = {"status": "built", "pr": pr} if pr else {"status": "planned", "pr": None}
    crit = {
        "acceptance-a": ab,
        "acceptance-b": ab,
        "acceptance-c": {"status": "planned", "pr": None},
    }
    spec = {"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": crit}
    return json.dumps(spec) + "\n"


class RealCase:
    """The scratch repo R, the realcase commits rebuilt, each lane on its branch."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        s.prepare("merge-calls-realcase", RealCase.build)

    @staticmethod
    def build(s: Scratch) -> None:
        r = s.root / "repo"
        s.git(s.root, "init", "-q", "-b", "gh1255-1258-base", "repo")
        for k, v in (
            ("user.email", "t@example.com"),
            ("user.name", "t"),
            ("commit.gpgsign", "false"),
        ):
            s.git(r, "config", k, v)

        def commit(msg: str, files: dict[str, str]) -> str:
            for name, text in files.items():
                (r / name).parent.mkdir(parents=True, exist_ok=True)
                (r / name).write_text(text)
            s.git(r, "add", "-A")
            s.run(["git", "-C", str(r), "commit", "-q", "-m", msg], env=GIT_ENV)
            return s.git(r, "rev-parse", "HEAD")

        assert commit("base", {"app.py": APP, STATUS: status(None), CALLS: PRIOR}) == B
        line1 = APP.split("\n", 1)[1]
        for lane, (j, h, pr) in LANES.items():
            s.git(r, "update-ref", f"refs/remotes/origin/gh1255-1258-base-{lane}", B)
            if lane == "unconfirmed":  # #24's J, its own qc commit
                s.git(r, "checkout", "-q", "-b", f"gh1255-1258-{lane}", j)
            else:
                s.git(r, "checkout", "-q", "-b", f"gh1255-1258-{lane}", B)
                got = commit(
                    f"feat: {lane}", {"app.py": f"{lane}\n{line1}", CALLS: PRIOR + CALL[lane]}
                )
                assert got == j, f"J of {lane} rebuilt"
            msg = f"qc: built acceptance-a acceptance-b (judged {j[:12]})"
            assert commit(msg, {STATUS: status(pr)}) == h, f"H of {lane} rebuilt"
        for j in sorted({j for j, _, _ in LANES.values()}):
            s.git(r, "checkout", "-q", "--detach", j)
            s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=r)

    def ask(self, scenario: str, lane: str) -> Ran:
        """merge-ask on LANE's PR, S's gh answering only SCENARIO's recordings."""
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        (self.s.gh.dir / "tape.json").write_text(json.dumps(tapes[scenario]))
        self.s.git(self.r, "checkout", "-q", f"gh1255-1258-{lane}")
        pr = str(LANES[lane][2])
        return self.s.run([L, "merge-ask", pr, "--status", STATUS], cwd=self.r)


def name(kind: str, anchor: str) -> str:
    return f"- spec call demo {AT} {kind} {anchor}"


def tier_clarify(s: Scratch) -> None:
    """Realcase PR #21, one clarifying call and nothing else, the base holding an earlier lane's
    call: issue-lifecycle#acceptance-tier-clarify (the reason's form: octo-feather-lane --help,
    merge-ask)."""
    out = RealCase(s).ask("tier_clarify", "clarify").out
    assert block(out) == ["Tier: 2", name("clarifies", "acceptance-a"), "Waits for: nobody"], out


LISTED = "Clarifies or adds detail, criteria unchanged (listed)"
ADDED = (
    "Adds scope or a criterion (flagged: added scope; an ask in the owner's inbox at once, unless "
    "it links the owner's ruling)"
)
WHY = "the realcase recording for #1258"
EVIDENCE = "a recorded case of the merge ask's tier (octo-feather #1258)"


def calls_listed(out: str) -> list[str]:
    """OUT's spec calls listing, its header to its count line."""
    lines = out.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("Spec calls since "))
    j = next(k for k in range(i, len(lines)) if lines[k].endswith(" denied)."))
    return lines[i : j + 1]


def call_listed(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-listed: realcase PR #21's clarifying call: the merge ask
    lists it with what changed, why, the criterion, the role that made it and its evidence, for
    the owner to approve or deny, and asks no new spec review: tier 2, waiting for nobody,
    nothing raised in the owner's inbox."""
    r = RealCase(s).ask("tier_clarify", "clarify")
    got = calls_listed(r.out)
    assert got[0] == (
        "Spec calls since the merge base (issue-lifecycle #gates-spec-calls); approve or deny "
        "each, merging approves every call not denied."
    ), got
    at = got.index(f"{LISTED}: 1")
    assert got[at + 1 : at + 7] == [
        f"1. clarifies: docs/specs/demo.spec.html, lane gh1255, role supervisor, at {AT}",
        "   anchors: acceptance-a",
        "   criteria: acceptance-a",
        "   what: acceptance-a's wording made exact",
        f"   why: {WHY}",
        f"   evidence: {EVIDENCE}",
    ], got
    assert f"{ADDED}: 0" in got, got
    assert block(r.out)[-1] == "Waits for: nobody", r.out
    assert "inbox:" not in r.err, r.err


def call_added(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-added: realcase PR #22's adds call: the merge ask flags it
    as added scope, under its own heading, apart from the calls it only lists (none here)."""
    got = calls_listed(RealCase(s).ask("tier_adds", "adds").out)
    at = got.index(f"{ADDED}: 1")
    assert got[at + 1] == (
        f"1. adds: docs/specs/demo.spec.html, lane gh1255, role supervisor, at {AT}"
    ), got
    assert got[at + 4] == f"   what: {ADDS_D}", got
    assert f"{LISTED}: 0" in got, got


def tier_adds(s: Scratch) -> None:
    """Realcase PR #22, an adds call linking no ruling: issue-lifecycle#acceptance-tier-adds
    (the reason's form: octo-feather-lane --help, merge-ask)."""
    out = RealCase(s).ask("tier_adds", "adds").out
    want = f"{name('adds', 'acceptance-d')}: no ruling linked"
    assert block(out) == ["Tier: 3", want, "Waits for: the owner"], out


def tier_weakens(s: Scratch) -> None:
    """Realcase PR #23, a weakens call linking no ruling: issue-lifecycle#acceptance-tier-weakens
    (the reason's form: octo-feather-lane --help, merge-ask)."""
    out = RealCase(s).ask("tier_weakens", "weakens").out
    want = f"{name('weakens', 'acceptance-c')}: no ruling linked"
    assert block(out) == ["Tier: 3", want, "Waits for: the owner"], out


def tier_ruled(s: Scratch) -> None:
    """Realcase PR #24, an adds call linking the owner's ruling made before it, the verdict carrying
    `Ruling covers:` it: issue-lifecycle#acceptance-tier-ruled (the reason's form: octo-feather-lane
    --help, merge-ask)."""
    out = RealCase(s).ask("tier_ruled", "ruled").out
    want = (
        f"{name('adds', 'acceptance-d')}: ruled by {RULING} ({RULED_AT}), the review verdict "
        "covers it"
    )
    assert block(out) == ["Tier: 2", want, "Waits for: nobody"], out


def tier_ruling_unconfirmed(s: Scratch) -> None:
    """Realcase PR #25, the same call, the verdict silent on the ruling:
    issue-lifecycle#acceptance-tier-ruling-unconfirmed (the reason's form: octo-feather-lane --help,
    merge-ask)."""
    out = RealCase(s).ask("tier_ruling_unconfirmed", "unconfirmed").out
    got = block(out)
    assert got[0] == "Tier: 3", out
    assert got[-1] == "Waits for: the owner", out
    assert len(got) == 3, got
    assert got[1].startswith(f"{name('adds', 'acceptance-d')}: ruling {RULING} "), got
    assert got[1].endswith(f"the review verdict carries no `Ruling covers: {RULING}`"), got


def tier_denied(s: Scratch) -> None:
    """Realcase PR #26, an adds call the owner denied (the reason's form: octo-feather-lane --help,
    merge-ask)."""
    out = RealCase(s).ask("tier_denied", "denied").out
    want = f"{name('adds', 'acceptance-e')}: denied 2026-11-24T22:36:42Z"
    assert block(out) == ["Tier: 2", want, "Waits for: nobody"], out


def tier_highest(s: Scratch) -> None:
    """Realcase PR #21's clarifying call with `Failed:` listing demo#acceptance-c:
    issue-lifecycle#acceptance-tier-highest (the reason's form: octo-feather-lane --help,
    merge-ask)."""
    out = RealCase(s).ask("tier_highest", "clarify").out
    want = ["Tier: 3", FAILED, name("clarifies", "acceptance-a"), "Waits for: the owner"]
    assert block(out) == want, out


def ruling_other_form(s: Scratch) -> None:
    """verdict on PR #1472's review report as posted (the report of its verdict comment 7424492347,
    unmodified: tests/fixtures/verdict-ruling/pr1472-report.md), naming its calls' rulings on a
    `Rulings:` line in prose: refused, naming the form merge-ask reads, nothing written."""
    report = s.root / "report.md"
    report.write_text(fixture("verdict-ruling/pr1472-report.md"))
    r = s.run([L, "verdict", "1472", "a5d91906", str(report)], want=1)
    want = (
        "`Rulings:` names a ruling in another form: name each ruling the review covers on its "
        "own line `Ruling covers: <url>`"
    )
    assert want in r.err, r.err
    assert s.gh.writes() == 0, "a refused verdict wrote"


# The owner's approval of a call on its own ask (#1791; issue-lifecycle #gates-tier-ruling): its
# own world, the realcase PRs APPROVED's (the docstring, The approval case).
A_TAPES = TAPES.with_name("inbox-call-98.json")
A_AT = "2026-12-17T09:00:00Z"  # the clock: the call logged, the owner's answer
A_REPO = "0xTomDaniel/octo-feather-realcase"
SUP, DIRECTOR = "zs1:p1", "zd1:p1"
A_SPEC = "docs/specs/demo.spec.html"
A_CALLS = "docs/specs/demo.calls.jsonl"
C_WHY = "c is due"  # the why of lane gh98's adds call as every case's head logs it
# each case: its base and head branch, its PR (what the recording's `gh pr create` gave)
APPROVED = {
    "approved": ("gh98-1791-base-approved", "gh98-1791-approved", 112),
    "changed": ("gh98-1791-base-changed", "gh98-1791-changed", 113),
    "twins": ("gh98-1780-base-twins", "gh98-1780-twins", 114),
    "shared": ("gh98-1780-base-shared", "gh98-1780-shared", 115),
    "into": ("gh98-1780-base-into", "gh98-1780-into", 116),
    "unread": ("gh98-1780-base-unread", "gh98-1780-unread", 117),
}
AGENT = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")


def demo_spec(*criteria: str) -> str:
    rows = "".join(
        f'<p data-acceptance-criterion data-anchor="acceptance-{c}">{c.upper()} holds.</p>\n'
        for c in criteria
    )
    return f"<!doctype html><html><body><article>\n{rows}</article></body></html>\n"


def demo_status(accepted: str, pr: int | None, *planned: str) -> str:
    """The demo status file accepted at ACCEPTED: a and b built with PR (planned with none), each of
    PLANNED planned."""
    ab = {"status": "built", "pr": pr} if pr else {"status": "planned", "pr": None}
    crit = {"acceptance-a": ab, "acceptance-b": ab}
    crit |= {f"acceptance-{c}": {"status": "planned", "pr": None} for c in planned}
    return (
        json.dumps({"spec": "demo.spec.html", "accepted_commit": accepted, "criteria": crit}) + "\n"
    )


class Approval:
    """S's world for CASE (APPROVED): the scratch repo R on its base B (A: the demo spec of a and b
    and app.py; B: its status file accepted at A), lane gh98's record (its issue realcase #98),
    Herdr's supervisor and director panes, the clock at A_AT; gh answers only the case's recorded
    groups (A_TAPES), or, recording (testkit/recorder.py), the real gh logs them."""

    def __init__(self, s: Scratch, case: str) -> None:
        self.s, self.r, self.case = s, s.root / "repo", case
        for k in (*AGENT, "HERDR_SESSION"):
            s.env.pop(k, None)
        self.recording = recorder.use(s)
        self.st = s.root / "xdg" / "octo-feather"
        (self.st / "lanes").mkdir(parents=True)
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        herdr = s.root / "herdr"
        herdr.mkdir()
        panes = {SUP: agent(SUP, "gh98", "idle"), DIRECTOR: agent(DIRECTOR, "director", "idle")}
        (herdr / "agents.json").write_text(json.dumps(panes))
        s.env |= {
            "XDG_STATE_HOME": str(self.st.parent),
            "OCTO_FEATHER_QC_DIR": str(s.root / "qc"),
            "FAKE_HERDR": str(herdr),
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
        }
        self.lane_record(None)
        self.cwd = s.root / "cwd"  # the owner's terminal: outside any git repo
        self.cwd.mkdir()
        clock(s, A_AT)
        s.git(s.root, "init", "-q", "-b", "main", "repo")
        for k, v in (("user.email", "t@example.com"), ("user.name", "t")):
            s.git(self.r, "config", k, v)
        s.git(self.r, "config", "commit.gpgsign", "false")
        a = self.commit("demo spec", {A_SPEC: demo_spec("a", "b"), "app.py": APP})
        self.b = self.commit("accepted", {STATUS: demo_status(a, None)})
        base, branch, _ = APPROVED[case]
        s.git(self.r, "update-ref", f"refs/remotes/origin/{base}", self.b)
        s.git(self.r, "checkout", "-q", "-b", branch)
        self.tapes: list[dict[str, object]] = []

    def lane_record(self, pr: int | None) -> None:
        (self.st / "lanes" / "gh98.toml").write_text(
            f'supervisor = "{SUP}"\nrepository = "{A_REPO}"\nissue = "gh98"\n'
            + (f"pr = {pr}\n" if pr else "")
            + 'goal = "the approval case"\nstarted_at = "2026-12-17T00:00:00Z"\n'
        )

    def commit(self, msg: str, files: dict[str, str]) -> str:
        for name, text in files.items():
            (self.r / name).parent.mkdir(parents=True, exist_ok=True)
            (self.r / name).write_text(text)
        self.s.git(self.r, "add", "-A")
        self.s.run(["git", "-C", str(self.r), "commit", "-q", "-m", msg], env=GIT_ENV)
        return self.s.git(self.r, "rev-parse", "HEAD")

    def group(self, name: str) -> None:
        """gh from now on: the recording's group NAME of this case (`<name>_<case>`)."""
        g = f"{name}_{self.case}"
        if self.recording:
            recorder.group(self.s, g)
            return
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(A_TAPES.read_text()))
        self.tapes += tapes[g]
        self.s.gh.store("tape.json", self.tapes)

    def run(self, cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> str:
        r = self.s.run(cmd, cwd=cwd, env=env)
        sys.stdout.write(f"$ {' '.join(cmd[1:])}  # exit {r.rc}\n{r.out}\n{r.err}\n")
        return r.out

    def log_call(self, spec: str = "", why: str = C_WHY) -> None:
        """Lane gh98's supervisor adds acceptance-c to the spec (SPEC its text, else
        demo_spec's) and logs that adds call with WHY: its ask gh98-1 raised. The spec and call
        log then read as every case's head holds them (demo_spec, C_WHY): an ask logged on
        another SPEC or WHY is on another version of the call than its head's."""
        (self.r / A_SPEC).write_text(spec or demo_spec("a", "b", "c"))
        a = self.s.git(self.r, "rev-parse", "HEAD~1")
        (self.r / STATUS).write_text(demo_status(a, None, "c"))
        args = [A_SPEC, "--lane", "gh98", "--kind", "adds", "--anchor", "acceptance-c"]
        args += ["--criterion", "acceptance-c", "--what", "adds acceptance-c", "--why", why]
        args += ["--evidence", "a failing command for c"]
        said = self.run([SPEC_STATUS, "call", *args], self.r)
        assert "inbox: ask gh98-1 is in the owner's inbox: " in said, said
        (self.r / A_SPEC).write_text(demo_spec("a", "b", "c"))
        log = self.r / A_CALLS
        log.write_text(log.read_text().replace(json.dumps(why), json.dumps(C_WHY)))

    def approve(self) -> str:
        """Lane gh98's call logged (log_call: its ask gh98-1); the owner answers it approve in the
        terminal: its output."""
        self.log_call()
        self.group("approve")
        return self.run([INBOX, "answer", "gh98-1", "approve"], self.cwd)

    def merge_ask(self) -> str:
        """The supervisor's merge ask (asked): its output."""
        return self.asked().out

    def asked(self, want: int = 0) -> Ran:
        """The lane's code and its call committed (J), a full gate pass recorded there, qc's
        status commit H building a and b with the case's PR; then the supervisor's merge ask of
        that PR, exiting WANT (recording: J's PR opened, H pushed, its verdict on J posted and the
        PR body set, by OCTO_FEATHER_RECORD_AT)."""
        line1 = APP.split("\n", 1)[1]
        j = self.commit(f"feat: {self.case}", {"app.py": f"{self.case}\n{line1}"})
        self.s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=self.r)
        base, branch, pr = APPROVED[self.case]
        hook = os.environ.get("OCTO_FEATHER_RECORD_AT", "")
        if self.recording:
            got = subprocess.run(
                [hook, "pr", str(self.r), base, branch, self.b, j],
                check=True,
                capture_output=True,
                text=True,
            )
            pr = int(got.stdout.strip())
        msg = f"qc: built acceptance-a acceptance-b (judged {j[:12]})"
        a = self.s.git(self.r, "rev-parse", "HEAD~2")
        h = self.commit(msg, {STATUS: demo_status(a, pr, "c")})
        if self.recording:
            subprocess.run([hook, "ask", str(self.r), branch, str(pr), self.b, j, h], check=True)
        self.lane_record(pr)
        self.group("tier")
        self.pr = pr
        args = [L, "merge-ask", str(pr), "--status", STATUS, "--repo", A_REPO]
        env = {"HERDR_PANE_ID": SUP, "OCTO_FEATHER_ROLE": "supervisor"}
        r = self.s.run(args, cwd=self.r, env=env, want=want)
        sys.stdout.write(f"$ merge-ask {pr}  # exit {r.rc}\n{r.out}\n{r.err}\n")
        return r


INBOX = kit("octo-feather-inbox")
SPEC_STATUS = kit("octo-feather-spec-status")


def prompts(s: Scratch, pane: str) -> list[str]:
    """What the testkit's Herdr typed into PANE, in order."""
    p = s.root / "herdr" / "prompts"
    got = p.read_text().splitlines() if p.exists() else []
    return [x.split("\t", 1)[1] for x in got if x.startswith(f"{pane}\t")]


def inbox(s: Scratch, *args: str, want: int = 0) -> Ran:
    """The owner's `octo-feather-inbox ARGS` in his terminal (S.root/cwd: outside any repo)."""
    r = s.run([INBOX, *args], cwd=s.root / "cwd", want=want)
    sys.stdout.write(f"$ octo-feather-inbox {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}\n")
    return r


def posted(s: Scratch) -> str:
    """The one comment posted, its body."""
    (post,) = [x for x in s.gh.log() if " issue comment " in f" {x}"]
    return cast("str", json.loads(post.partition(" --body-file ")[2]))


def call_approved_tier(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-approved-tier: the owner's approve on the adds call's ask
    says recorded and the comment on the lane's issue (realcase #98), the call's line now linking
    it as its ruling; the call unchanged, the merge ask of its PR reads tier 2, naming the call and
    the owner's approval on its ask, no reviewer's word asked (the verdict names no ruling)."""
    w = Approval(s, "approved")
    out = w.approve().splitlines()
    assert out[0] == "inbox: answer to gh98-1 recorded: approve", out
    link = out[1].removeprefix("comment: ")
    assert link.startswith(f"https://github.com/{A_REPO}/issues/98#issuecomment-"), out
    (line,) = (w.r / A_CALLS).read_text().splitlines()
    assert json.loads(line)["ruling"] == link, line
    want = f"- spec call demo {A_AT} adds acceptance-c: approved by the owner on its ask, {link}"
    assert block(w.merge_ask()) == ["Tier: 2", want, "Waits for: nobody"]


def call_approval_comment_alone(s: Scratch) -> None:
    """A comment's `Approves call:` line alone is no approval (issue-lifecycle #gates-tier-ruling):
    the owner's approve as call_approved_tier's, the call linking its comment, the comment holding
    the call's `Approves call:` line, but the inbox holding no record of that answer (lane gh98's
    log gone, as on a box that never recorded it): the merge ask reads the call tier 3, its ruling
    made after the call."""
    w = Approval(s, "approved")
    link = w.approve().splitlines()[1].removeprefix("comment: ")
    (w.st / "lanes" / "gh98.handoffs.jsonl").unlink()
    got = block(w.merge_ask())
    assert got[0] == "Tier: 3", got
    assert got[1].startswith(f"- spec call demo {A_AT} adds acceptance-c: ruling {link} made "), got
    assert got[1].endswith(", not before the call"), got


def call_approved_changed(s: Scratch) -> None:
    """A call changed after the owner's approval is a new call (issue-lifecycle
    #gates-tier-ruling): approved as logged, then its `what` edited, its ruling kept: the owner's
    approval is of another subject key, so the merge ask reads the call by its ruling alone, made
    after it: tier 3."""
    w = Approval(s, "changed")
    link = w.approve().splitlines()[1].removeprefix("comment: ")
    log = w.r / A_CALLS
    c = json.loads(log.read_text()) | {"what": "adds acceptance-c, now for two cases"}
    log.write_text(json.dumps(c) + "\n")
    got = block(w.merge_ask())
    assert got[0] == "Tier: 3", got
    assert got[1].startswith(f"- spec call demo {A_AT} adds acceptance-c: ruling {link} made "), got
    assert got[1].endswith(", not before the call"), got
    assert got[2:] == ["Waits for: the owner"], got


def call_approval_other_spec(s: Scratch) -> None:
    """One spec's approval lowers only its own call (issue-lifecycle #gates-tier-ruling; review
    round 5 of gh1780, finding unbound-approval): the owner approves lane gh98's adds call in
    demo.spec.html on its ask gh98-1, the call's line linking his approval as its ruling; the
    lane's head also carries other.spec.html, a copy of it, whose call log holds that line field
    for field, ruling included, never asked. The merge ask reads the demo call approved by the
    owner on its ask, and the other spec's identical call by its ruling alone, made after it: tier
    3, waiting for the owner."""
    w = Approval(s, "shared")
    link = w.approve().splitlines()[1].removeprefix("comment: ")
    specs = w.r / "docs" / "specs"
    (specs / "other.spec.html").write_text((w.r / A_SPEC).read_text())
    (specs / "other.calls.jsonl").write_text((w.r / A_CALLS).read_text())
    got = block(w.merge_ask())
    approved = f"- spec call demo {A_AT} adds acceptance-c: approved by the owner on its ask, "
    approved += link
    assert got[0] == "Tier: 3", got
    assert got[-1] == "Waits for: the owner", got
    assert approved in got, got
    (other,) = [x for x in got if x.startswith(f"- spec call other {A_AT} adds acceptance-c: ")]
    assert other.startswith(f"- spec call other {A_AT} adds acceptance-c: ruling {link} made "), got
    assert other.endswith(", not before the call"), got


def call_approval_unread(s: Scratch) -> None:
    """An approval whose call's spec the PR's head cannot give is unread (issue-lifecycle
    #gates-tier-ruling; review round 7 of gh1780, finding duplicated-code: one head version reader):
    the owner approves lane gh98's adds call on its ask gh98-1, the call's line linking his
    approval as its ruling; the lane's head carries that call but no demo spec. The merge ask reads
    the approval unread, the spec not there (never an empty anchor's text): tier 3."""
    w = Approval(s, "unread")
    link = w.approve().splitlines()[1].removeprefix("comment: ")
    (w.r / A_SPEC).unlink()
    got = block(w.merge_ask())
    assert got[0] == "Tier: 3", got
    assert got[1] == (
        f"- spec call demo {A_AT} adds acceptance-c: ruling {link}: its approval not read "
        f"({A_SPEC} not there)"
    ), got


def twin(what: str) -> dict[str, object]:
    """An adds call on acceptance-c of lane gh98 at A_AT, its what WHAT."""
    return {
        "at": A_AT,
        "lane": "gh98",
        "role": "supervisor",
        "kind": "adds",
        "anchors": ["acceptance-c"],
        "criteria": ["acceptance-c"],
        "what": what,
        "why": f"why {what}",
        "passes_as_written": False,
        "evidence": f"a failing command for {what}",
    }


TWINS = (twin("adds c, one case"), twin("adds c, two cases"))
TWIN = f"deny spec call demo {A_AT} adds acceptance-c"


def twin_calls(s: Scratch) -> None:
    """Two calls of one name in a merge ask (inbox #kind-merge: deny for each spec call in it;
    issue-lifecycle #gates-call-decision): lane gh98's head adds the TWINS, two adds calls on
    acceptance-c in one second, their what apart, so each is `spec call demo <at> adds
    acceptance-c`; its merge ask (tier 3: no ruling linked) lists them 1. and 2. (the first's what
    sorting first) and raises ask gh98-1, which the list shows offering a deny for each, told apart
    by that number. The owner's answer by the name both share is refused as not offered, nothing
    recorded; his words then read by lane gh98's supervisor as `<name> (call 2)` record that deny,
    the comment on the lane's issue (realcase #98) quoting his words and naming the second call as
    logged, not the first."""
    w = Approval(s, "twins")
    (w.r / A_CALLS).write_text("".join(f"{json.dumps(c)}\n" for c in TWINS))
    out = w.merge_ask()
    assert block(out)[0] == "Tier: 3", out
    calls = out[out.index("Spec calls since ") :].splitlines()
    assert [x[:9] for x in calls if x[:3] in ("1. ", "2. ")] == ["1. adds: ", "2. adds: "], out
    assert [x for x in calls if x.startswith("   what: ")] == [
        f"   what: {c['what']}" for c in TWINS
    ], out
    w.group("listed")
    (line,) = w.run([INBOX, "list"], w.cwd).splitlines()
    each = f"{TWIN} (call 1), {TWIN} (call 2)"
    assert line.endswith(f"  answers: merge, send back, more info, {each}"), line
    r = s.run([INBOX, "answer", "gh98-1", *TWIN.split()], cwd=w.cwd, want=1)
    assert f"not '{TWIN}'; nothing recorded" in r.err, r.err
    w.group("listed")  # the owner's words check the PR's head first (scripts/inbox.py, _holds)
    w.run([INBOX, "answer", "gh98-1", "--words", "not the second case"], w.cwd)
    w.group("read")
    said = w.run(
        [INBOX, "read", "gh98-1", *f"{TWIN} (call 2)".split()], w.cwd, {"HERDR_PANE_ID": SUP}
    )
    assert said.startswith(f"inbox: the owner's words on gh98-1 read as {TWIN} (call 2); "), said
    (posted,) = [x for x in s.gh.log() if " issue comment " in f" {x}"]
    body = cast("str", json.loads(posted.partition(" --body-file ")[2]))
    logged = [json.dumps(c, sort_keys=True) for c in TWINS]
    assert "\n\n> not the second case\n\n" in body, body
    assert f"\nDenies call: {logged[1]}\n" in body, body
    assert logged[0] not in body, body


# A call ask taken over by the tier 3 merge ask (#1792; issue-lifecycle #gates-call-decision):
# the Approval world's case `into` (the docstring's The takeover case), its head carrying the
# call and its spec as asked.
I_DENY = f"deny spec call demo {A_AT} adds acceptance-c"
I_ANSWERS = f"answers: merge, send back, more info, {I_DENY}"
I_GOAL = "the approval case"
C_TEXT = '<p data-acceptance-criterion data-anchor="acceptance-c">{}</p>'  # its anchor's content


def into(s: Scratch) -> Approval:
    """The takeover case up to the merge ask: lane gh98's call logged as its head holds it (ask
    gh98-1), then the tier 3 merge ask of its PR, raising gh98-2."""
    w = Approval(s, "into")
    w.log_call()
    r = w.asked()
    assert block(r.out)[0] == "Tier: 3", r.out
    assert f"inbox: merge ask gh98-2 (PR #{w.pr} at " in r.err, r.err
    return w


def logged(w: Approval) -> str:
    """Lane gh98's call as its log holds it, as logged (the JSON comments and refusals name)."""
    return json.dumps(json.loads((w.r / A_CALLS).read_text()), sort_keys=True)


def version(call: str, text: str) -> str:
    """A version of the call as a refusal names it: CALL as logged, acceptance-c reading TEXT."""
    return f"{call} with text {json.dumps({'acceptance-c': C_TEXT.format(text)})}"


def call_ask_into_merge(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-ask-into-merge: the adds call's ask gh98-1 still open when
    the lane's tier 3 merge ask is raised, the PR's head carrying that call and its spec text as
    asked (equal subject keys): the list shows the merge ask gh98-2 offering deny for that call,
    and no separate ask for the call (gh98-1 withdrawn, taken over)."""
    w = into(s)
    w.group("listed")
    (line,) = inbox(s, "list").out.splitlines()
    want = f"gh98-2  approval  {A_REPO}  waits: lane gh98's supervisor  blocks: gh98  "
    assert line.startswith(want), line
    assert line.endswith(f"  merge PR #{w.pr}: {I_GOAL}  {I_ANSWERS}"), line
    old = inbox(s, "show", "gh98-1").out
    assert old.startswith("ask gh98-1: approval, withdrawn\n"), old
    assert old.rstrip().endswith("> taken over by the merge ask gh98-2"), old


def refused(w: Approval, mine: str, theirs: str) -> None:
    """The merge ask of W's PR refused, exit 1: it names the open call ask gh98-1 on MINE, the
    head's version THEIRS and how to settle it; nothing raised (no merge ask; the director told of
    gh98-1 alone) and nothing posted."""
    r = w.asked(want=1)
    h = w.s.git(w.r, "rev-parse", "HEAD")[:12]
    said = r.err.splitlines()[-1]
    assert said.startswith(f"octo-feather-lane merge-ask: merge ask of PR #{w.pr} refused: "), said
    assert f"call ask gh98-1 is open on {mine}; PR #{w.pr}'s head {h} has {theirs}. " in said, said
    assert said.endswith(
        "Settle it first: recheck with octo-feather-inbox list (its one subject check withdraws "
        "an ask its call's worktree no longer holds as asked), that worktree holding the call "
        "meant, and push the matching call log and spec so the PR's head carries them; then "
        f"rerun octo-feather-lane merge-ask {w.pr}; nothing raised or withdrawn"
    ), said
    assert "inbox: merge ask" not in r.err, r.err
    (told,) = prompts(w.s, DIRECTOR)
    assert told.startswith("inbox: ask gh98-1 raised in the owner's inbox for lane gh98 "), told
    assert [x for x in w.s.gh.log() if " issue comment " in f" {x}"] == [], w.s.gh.log()


def call_ask_text_other(s: Scratch) -> None:
    """A call ask on another version of the call refuses the merge ask (inbox #kind-merge; owner
    ruling 2026-12-07, #1586): lane gh98 logs its adds call with acceptance-c reading `C holds for
    two cases.` (ask gh98-1), its PR's head carrying the same call with `C holds.`:
    `octo-feather-lane merge-ask` refuses, naming gh98-1, both versions and how to settle it,
    nothing raised; with that spec edit still the lane's, unpushed, the owner's list shows gh98-1
    alone, open with its answers."""
    w = Approval(s, "into")
    other = demo_spec("a", "b", "c").replace("C holds.", "C holds for two cases.")
    w.log_call(spec=other)
    call = logged(w)
    refused(w, version(call, "C holds for two cases."), version(call, "C holds."))
    (w.r / A_SPEC).write_text(other)
    (line,) = inbox(s, "list").out.splitlines()
    assert line.startswith(f"gh98-1  approval  {A_REPO}  waits: lane gh98's supervisor  "), line
    assert line.endswith("  answers: approve, deny, more info"), line


def call_ask_other_call(s: Scratch) -> None:
    """A call ask on another call refuses the merge ask too (inbox #kind-merge: the complete call
    is its identity): lane gh98 logs its adds call of acceptance-c with another why (ask gh98-1)
    than its PR's head carries: `octo-feather-lane merge-ask` refuses, naming gh98-1, both calls
    and how to settle it, nothing raised."""
    w = Approval(s, "into")
    w.log_call(why="c is due, for one case")
    call = logged(w)
    mine = call.replace(json.dumps(C_WHY), json.dumps("c is due, for one case"))
    refused(w, version(mine, "C holds."), version(call, "C holds."))


def merge_ask_told(s: Scratch) -> None:
    """inbox #raise-director-told: the director gets one fixed line for the call's ask gh98-1 when
    logged and one for the merge ask gh98-2 that took it over, and nothing from the supervisor
    (nobody carries an ask)."""
    w = into(s)
    told = prompts(s, DIRECTOR)
    assert len(told) == 2, told
    assert told[0].startswith("inbox: ask gh98-1 raised in the owner's inbox for lane gh98 "), told
    assert told[1] == (
        f"inbox: ask gh98-2 raised in the owner's inbox for lane gh98 (merge approval): merge "
        f"PR #{w.pr}: {I_GOAL}; the owner answers it, nothing to relay"
    ), told


def merge_ask_words_deny(s: Scratch) -> None:
    """The owner's words on the merge ask read by lane gh98's supervisor as the deny of its call
    (inbox #answer-words; issue-lifecycle #gates-call-decision): his read says the words read as
    that deny, the comment on the lane's issue (realcase #98) quoting the words and naming the call
    as logged, the notice of the reading raised, and the rework to do; no merge answer on record,
    so the merge does not go: the list shows only the notice."""
    w = into(s)
    w.group("listed")  # the owner's words check the PR's head first (scripts/inbox.py, _holds)
    inbox(s, "answer", "gh98-2", "--words", "not c, not in this lane")
    w.group("read")
    r = s.run([INBOX, "read", "gh98-2", *I_DENY.split()], cwd=w.cwd, env={"HERDR_PANE_ID": SUP})
    lines = r.out.splitlines()
    assert lines[0] == f"inbox: the owner's words on gh98-2 read as {I_DENY}; ask answered", lines
    assert lines[2].startswith("notice gh98-3 raised: the owner's words on ask gh98-2, "), lines
    assert lines[3].startswith("do: send the call back as rework: revert its spec edit"), lines
    body = posted(s)
    assert "\n\n> not c, not in this lane\n\nRead as " in body, body
    assert f"\nDenies call: {logged(w)}\n" in body, body
    (listed,) = inbox(s, "list").out.splitlines()
    assert listed.startswith("gh98-3  notice  "), listed


def merge_ask_deny(s: Scratch) -> None:
    """The owner's deny of the call on the merge ask (issue-lifecycle #gates-call-decision): his
    answer recorded, its comment on the lane's issue (realcase #98) naming the call as logged,
    as a deny on the call's own ask does, the supervisor woken to send it back as rework; no
    merge answer on record, so the merge does not go."""
    w = into(s)
    w.group("denied")
    lines = inbox(s, "answer", "gh98-2", *I_DENY.split()).out.splitlines()
    assert lines[0] == f"inbox: answer to gh98-2 recorded: {I_DENY}", lines
    assert lines[2] == f"lane gh98's supervisor woken ({SUP})", lines
    assert f"\nDenies call: {logged(w)}\n" in posted(s), posted(s)
    (wake,) = prompts(s, SUP)
    assert f": {I_DENY}; send the call back as rework: revert its spec edit" in wake, wake
    assert f" in {A_CALLS} (issue-lifecycle #gates-call-decision)" in wake, wake
    assert inbox(s, "list").out == "inbox: nothing needs the owner"


def merge_ask_merge(s: Scratch) -> None:
    """The owner's merge on the merge ask approves every call not denied (issue-lifecycle
    #gates-call-decision): its comment carries the call's `Approves call:` line as logged."""
    w = into(s)
    w.group("merged")
    lines = inbox(s, "answer", "gh98-2", "merge").out.splitlines()
    assert lines[0] == "inbox: answer to gh98-2 recorded: merge", lines
    assert f"\nApproves call: {logged(w)}\n" in posted(s), posted(s)


# The other repository, the owner's approval of another version and the head's text unread: PR
# #22's adds call (the docstring's The PR #22 case), its head holding no spec.
T_LANE, T_GOAL = "gh1255", "the takeover case"
T_AT = "2026-12-17T12:00:00Z"  # the clock after the call: the merge ask, the owner's answers
T_DENY = f"deny spec call demo {AT} adds acceptance-d"
T_ANSWERS = f"answers: merge, send back, more info, {T_DENY}"


class Taken:
    """S's world for PR #22: RealCase (PR #22's adds call), lane gh1255's record naming PR #22
    (its issue realcase #98), Herdr's supervisor and director panes, and the spec repo SPECS where
    the supervisor logged that call; gh answers PR #22's merge ask from its tape (tier_adds), then
    only the case's recorded groups (A_TAPES), or, recording (testkit/recorder.py), the real gh
    logs them."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.case = s, RealCase(s)
        for k in (*AGENT, "HERDR_SESSION"):
            s.env.pop(k, None)
        self.recording = recorder.use(s)
        st = s.root / "xdg" / "octo-feather"
        (st / "lanes").mkdir(parents=True, exist_ok=True)
        (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        (st / "lanes" / f"{T_LANE}.toml").write_text(
            f'supervisor = "{SUP}"\nrepository = "{A_REPO}"\nissue = "gh98"\npr = 22\n'
            f'goal = "{T_GOAL}"\nstarted_at = "2026-11-24T00:00:00Z"\n'
        )
        herdr = s.root / "herdr"
        herdr.mkdir()
        panes = {SUP: agent(SUP, T_LANE, "idle"), DIRECTOR: agent(DIRECTOR, "director", "idle")}
        (herdr / "agents.json").write_text(json.dumps(panes))
        s.env |= {"FAKE_HERDR": str(herdr), "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}"}
        (s.root / "cwd").mkdir()  # the owner's terminal: outside any git repo
        self.specs = s.root / "specs"
        self.tapes: list[dict[str, object]] = []

    def call(self) -> None:
        """Lane gh1255's supervisor adds acceptance-d to the demo spec, reading `D holds.`, and
        logs that adds call at AT, PR #22's call as its log holds it at the head: its ask gh1255-1
        raised."""
        s = self.s
        s.git(s.root, "init", "-q", "-b", "main", "specs")
        for k, v in (("user.email", "t@example.com"), ("user.name", "t")):
            s.git(self.specs, "config", k, v)
        s.git(self.specs, "config", "commit.gpgsign", "false")
        (self.specs / A_SPEC).parent.mkdir(parents=True)
        (self.specs / A_SPEC).write_text(demo_spec("a", "b", "c"))
        s.git(self.specs, "add", "-A")
        s.run(["git", "-C", str(self.specs), "commit", "-q", "-m", "spec"], env=GIT_ENV)
        a = s.git(self.specs, "rev-parse", "HEAD")
        (self.specs / STATUS).write_text(demo_status(a, None, "c", "d"))
        (self.specs / A_SPEC).write_text(demo_spec("a", "b", "c", "d"))
        args = [A_SPEC, "--lane", T_LANE, "--kind", "adds", "--anchor", "acceptance-d"]
        args += ["--criterion", "acceptance-d", "--what", ADDS_D, "--why", WHY]
        args += ["--evidence", EVIDENCE]
        clock(s, AT)
        r = s.run([SPEC_STATUS, "call", *args], cwd=self.specs, env={"TESTKIT_NOW_FROZEN": "1"})
        assert r.out.splitlines()[1].startswith("inbox: ask gh1255-1 is in the owner's inbox"), (
            r.out
        )
        clock(s, T_AT)

    def merge_ask(
        self, *, raised: str = "gh1255-2", where: str = "lane-start-realcase", want: int = 0
    ) -> Ran:
        """The supervisor's merge ask of PR #22: tier 3, exiting WANT, its ask RAISED raised (""
        none), gh answering the directory's repository with WHERE's recording (repo_view)."""
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        self.tapes += [*tapes["tier_adds"], repo_view(where)]  # its raise reads it
        self.s.gh.store("tape.json", self.tapes)
        self.s.git(self.case.r, "checkout", "-q", "gh1255-1258-adds")
        r = self.s.run(
            [L, "merge-ask", "22", "--status", STATUS],
            cwd=self.case.r,
            env=recorder.fake_env(self.s) | {"HERDR_PANE_ID": SUP},
            want=want,
        )
        sys.stdout.write(f"$ octo-feather-lane merge-ask 22  # exit {r.rc}\n{r.err}\n")
        if raised:
            assert f"inbox: merge ask {raised} (PR #22 at 382aee818332) is in" in r.err, r.err
        return r

    def group(self, name: str) -> None:
        """gh from now on: the recording's group `taken_<name>`."""
        g = f"taken_{name}"
        if self.recording:
            recorder.group(self.s, g)
            return
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(A_TAPES.read_text()))
        self.tapes += tapes[g]
        self.s.gh.store("tape.json", self.tapes)


def call_ask_unread(s: Scratch) -> None:
    """A call ask whose text the PR's head cannot give refuses the merge ask (inbox #kind-merge;
    owner ruling 2026-12-07, #1586): lane gh1255's ask gh1255-1 on PR #22's adds call, its
    acceptance-d reading `D holds.` where it was logged, while PR #22's head holds no demo spec:
    `octo-feather-lane merge-ask 22` refuses, naming gh1255-1, its version, the head's call
    unreadable there and how to settle it, nothing raised; the list still shows gh1255-1 alone,
    open with its answers."""
    w = Taken(s)
    w.call()
    r = w.merge_ask(raised="", want=1)
    call = json.dumps(json.loads(CALL["adds"]), sort_keys=True)
    text = '<p data-acceptance-criterion data-anchor="acceptance-d">D holds.</p>'
    mine = f"{call} with text {json.dumps({'acceptance-d': text})}"
    theirs = (
        f"spec call demo {AT} adds acceptance-d, unreadable at 382aee818332 "
        "(docs/specs/demo.spec.html not there)"
    )
    said = r.err.splitlines()[-1]
    assert said.startswith("octo-feather-lane merge-ask: merge ask of PR #22 refused: "), said
    assert f"call ask gh1255-1 is open on {mine}; PR #22's head 382aee818332 has {theirs}. " in said
    assert said.endswith("rerun octo-feather-lane merge-ask 22; nothing raised or withdrawn"), said
    (line,) = inbox(s, "list").out.splitlines()
    assert line.startswith(f"gh1255-1  approval  {A_REPO}  waits: lane gh1255's supervisor  "), line
    assert line.endswith("  answers: approve, deny, more info"), line
    (told,) = prompts(s, DIRECTOR)
    assert told.startswith("inbox: ask gh1255-1 raised in the owner's inbox for lane gh1255 "), told


KIT_REPO = "0xTomDaniel/octo-feather"


def call_ask_other_repo(s: Scratch) -> None:
    """A merge ask binds the lane's repository (the subject key's; issue-lifecycle
    #gates-merge-guard): lane gh1255's call ask gh1255-1 open, its record in the realcase, PR #22's
    merge ask read in another repository raises and takes over nothing. `merge-ask 22 --repo
    <the kit>` is refused before any read, naming both repositories; run where the directory's
    repository is the kit (real gh's answer in a clone of it), the ask reads tier 3 and says no ask
    was raised, naming both. The list then shows the call ask gh1255-1 alone, still open with its
    answers, and the director was told of it alone."""
    w = Taken(s)
    w.call()
    here = recorder.fake_env(s) | {"HERDR_PANE_ID": SUP}
    args = [L, "merge-ask", "22", "--status", STATUS, "--repo", KIT_REPO]
    r = s.run(args, cwd=w.case.r, env=here, want=1)
    sys.stdout.write(f"$ octo-feather-lane merge-ask 22 --repo {KIT_REPO}  # exit 1\n{r.err}\n")
    both = f"lane gh1255's record and its asks are in {A_REPO}, this merge ask reads PR #22 in "
    assert f"{both}{KIT_REPO}: " in r.err, r.err
    assert r.err.rstrip().endswith("nothing read, no ask raised"), r.err
    assert s.gh.log() == [], s.gh.log()
    r = w.merge_ask(raised="", where="lane-kit-refresh")
    assert block(r.out)[0] == "Tier: 3", r.out
    assert f"inbox: no ask raised in the owner's inbox: {both}{KIT_REPO}: " in r.err, r.err
    (line,) = inbox(s, "list").out.splitlines()
    assert line.startswith(f"gh1255-1  approval  {A_REPO}  waits: lane gh1255's supervisor  "), line
    assert line.endswith("  answers: approve, deny, more info"), line
    (told,) = prompts(s, DIRECTOR)
    assert told.startswith("inbox: ask gh1255-1 raised in the owner's inbox for lane gh1255 "), told


def call_approved_text(s: Scratch) -> None:
    """The owner's approve holds for the call as it read (inbox #kind-merge; issue-lifecycle
    #gates-tier-ruling: a call changed is a new call; the subject key: the call and its anchors'
    text): lane gh1255's call ask gh1255-1 answered approve by the owner (its comment on realcase
    #98), acceptance-d reading `D holds.` in the spec it was logged in, while at PR #22's head the
    call is the same, field for field, and acceptance-d's text another (that head holds no spec
    text for it); then the merge ask gh1255-2 of #22: the list shows it offering deny for that
    call, the owner's approval not standing for it."""
    w = Taken(s)
    w.call()
    w.group("approved")
    lines = inbox(s, "answer", "gh1255-1", "approve").out.splitlines()
    assert lines[0] == "inbox: answer to gh1255-1 recorded: approve", lines
    w.merge_ask()
    w.group("listed")
    (line,) = inbox(s, "list").out.splitlines()
    assert line.startswith("gh1255-2  approval  "), line
    assert line.endswith(f"  merge PR #22: {T_GOAL}  {T_ANSWERS}"), line


if __name__ == "__main__":
    main(
        call_ask_into_merge,
        call_ask_text_other,
        call_ask_other_call,
        call_ask_unread,
        call_ask_other_repo,
        call_approved_text,
        twin_calls,
        merge_ask_told,
        merge_ask_words_deny,
        merge_ask_deny,
        merge_ask_merge,
        ruling_other_form,
        tier_clarify,
        call_listed,
        call_added,
        tier_adds,
        tier_weakens,
        tier_ruled,
        tier_ruling_unconfirmed,
        tier_denied,
        tier_highest,
        call_approved_tier,
        call_approval_comment_alone,
        call_approved_changed,
        call_approval_other_spec,
        call_approval_unread,
    )
