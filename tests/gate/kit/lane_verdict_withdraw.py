"""The scenarios of tests/gate/kit/test_lane_verdict_withdraw.py (its items), this file their
command (testkit.main): a review report withdrawing what a posted round named, as
`octo-feather-lane verdict` records it and `merge-ask` reads it (the rule: issue-lifecycle
#lanes-review-record; #acceptance-verdict-withdrawn, #acceptance-verdict-withdraw-refused,
#acceptance-verdict-withdrawn-tier; #1899), offline: the testkit's gh answers only real gh's
recorded answers, unmodified (testkit/recordings/lane-verdict-withdraw.json, one group per
scenario); each scenario observes only through the commands.

The real case, on 0xTomDaniel/octo-feather-realcase: PR #129 (https://github.com/0xTomDaniel/
octo-feather-realcase/pull/129), base branch gh98-1899-base at B, lane branch gh98-1899-lane at
C4: PR #127's commits (tests/gate/kit/lane_verdict_record.py, whose scratch repo this file
rebuilds); its lane key names realcase issue #98 (read only), so its body carries `Closes #98`;
never merged, closed once recorded, both branches kept. The reports: one full round B..C4, clear,
naming a prior criterion (PRIOR) or an owner decision (DECISION), then the report superseding it
(the same range); or round 1 (B..C1, blocking) classing a check proxy at app.py:1, then round 2
(C1..C2, clear, `Checks: none`).

Recorded (2026-12-25) by this file's own run, OCTO_FEATHER_RECORD set (testkit/recorder.py), in
this order, each scenario's group its own calls, uv's own dir first on PATH; then
`testkit/recorder.py lane-verdict-withdraw.json <group> <log> <about>` per group, in the kit's
environment. Recording only, as group `setup` (not on the tape): before each scenario, the
earlier one's verdict comment retired (edited off the verdict marker), and the PR body's merge
ask set to link the comment posted.
  withdrawn        PRIOR posted, then withdrawn by the superseding report; merge-ask
  withdraw_refused PRIOR posted; a superseding report leaving it unanswered, then one withdrawing
                   a criterion no round named, each refused
  withdrawn_tier   DECISION posted, then withdrawn by the superseding report; merge-ask
  proxy_withdrawn  round 1 posted; round 2 leaving the proxy standing refused, then round 2
                   withdrawing it; the comment read
  posted_before    the kit before #1899 (git archive of OLD_KIT) posted PRIOR as group
                   `posted_before_old` (on the tape, never replayed); a superseding report leaving
                   it unanswered refused, then one withdrawing it; merge-ask
  earlier_withdrawn  (recorded once #1900 joined gh1820) round 1 of the earlier form (its result
                   kept as lane_verdict_form.py keeps one) naming PRIOR, superseded by a report of
                   that form withdrawing it, again by a current-form one, then round 2; the
                   comment read after each pair
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, cast

from lane_verdict_record import FINDING, MARKER, PROXY, B, C, build
from testkit import ROOT, Scratch, kit, main, recorder

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-verdict-withdraw.json"
BASE, LANE, PR, ISSUE = "gh98-1899-base", "gh98-1899-lane", 129, 98
OLD_KIT = "029f61cd2569"  # gh1820 before #1899: the verdict that posted posted_before's comment
PRIOR = "tally#acceptance-add"
DECISION = "Owner decision: app.py renames its first line, a change to what the owner is shown"
WHY = "named by mistake: the diff changes no tally behaviour"
WITHDRAWN = f"Withdrawn: {PRIOR} | reason: {WHY}"
FULL = f"Range: {B[:12]}..{C[3][:12]}\n"
SUBJECT = "app.py: names are unique (ADR 0008)"  # PROXY's file and rule
ROUNDS = "Review rounds (from the verdict comment, issue-lifecycle #lanes-one-head):"


def clear(*lines: str, rng: str = FULL) -> str:
    """A clear report holding LINES, its Range RNG."""
    return "Verdict: clear\n" + "".join(f"{x}\n" for x in lines) + f"Owners: none\n{rng}"


def build_here(s: Scratch) -> None:
    """lane_verdict_record's scratch repo, origin's branches this PR's."""
    build(s)
    r = s.root / "repo"
    s.git(r, "update-ref", f"refs/remotes/origin/{BASE}", B)
    s.git(r, "update-ref", f"refs/remotes/origin/{LANE}", C[3])


class Lane:
    """The scratch repo R at C4 on LANE; gh answering only GROUP's recordings, or, recording
    (OCTO_FEATHER_RECORD set), the real gh logging each call as GROUP."""

    def __init__(self, s: Scratch, group: str) -> None:
        self.s, self.r, self.group = s, s.root / "repo", group
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        s.prepare("lane-verdict-withdraw", build_here)
        self.recording = recorder.use(s)
        if self.recording:
            self.retire()
            recorder.group(s, group)
        else:
            tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPE.read_text()))
            s.gh.store("tape.json", tapes[group])

    def verdict(self, head: str, text: str, want: int = 0, lane: str = L, pane: str = "") -> Ran:
        """`octo-feather-lane verdict PR HEAD <report TEXT>` (LANE the command), from PANE when
        given."""
        p = self.s.root / f"report-{len(list(self.s.root.glob('report-*')))}.md"
        p.write_text(text)
        env = {"HERDR_PANE_ID": pane} if pane else None
        return self.s.run(
            [lane, "verdict", str(PR), head[:12], str(p)], want=want, cwd=self.r, env=env
        )

    def kept_before(self, name: str, text: str) -> None:
        """TEXT kept as lane gh98's reviewer result NAME, as the kit before #1900 kept a report (no
        form recorded; tests/gate/kit/lane_verdict_form.py), the lane's record naming SUP its
        supervisor."""
        lanes = self.s.root / "xdg" / "octo-feather" / "lanes"
        (lanes / "gh98.results").mkdir(parents=True, exist_ok=True)
        (lanes / "gh98.toml").write_text(f'issue = "98"\nsupervisor = "{SUP}"\n')
        heading = "## 2026-12-24T09:00:00Z code-reviewer-98 (code-reviewer)"
        (lanes / "gh98.results" / f"{name}.md").write_text(f"{heading}\n\n{text}\n")

    def comment(self) -> str:
        """The PR's verdict comment's header, as gh shows the PR's comments."""
        r = self.s.run(["gh", "pr", "view", str(PR), "--json", "comments"], cwd=self.r)
        mine = [c["body"] for c in json.loads(r.out)["comments"] if c["body"].startswith(MARKER)]
        assert len(mine) == 1, f"not one verdict comment: {r.out}"
        return str(mine[0]).split("\n### Findings", 1)[0]

    def ask(self, url: str) -> list[str]:
        """merge-ask's stdout lines, the PR body's merge ask linking URL (set, recording)."""
        if self.recording:
            h = C[3][:12]
            body = (
                f"Closes #{ISSUE}\n\n## Merge ask\n\nHead: {h}\nChecks: none reported on {h}\n"
                f"Review verdict: {url}\nBuilt: none\nFailed: none\n"
            )
            self.setup("pr", "edit", str(PR), "--body-file", "-", stdin=body)
        r = self.s.run([L, "merge-ask", str(PR), "--base", f"origin/{BASE}"], cwd=self.r)
        return r.out.split("\n")

    def writes(self) -> int:
        """The gh writes made (replaying: the tape's log; recording: none counted)."""
        return 0 if self.recording else sum(" -X " in f" {x} " for x in self.s.gh.log())

    def setup(self, *argv: str, stdin: str | None = None) -> str:
        """Recording only: real gh ARGV, logged as group setup (not on the tape)."""
        recorder.group(self.s, "setup")
        r = self.s.run(["gh", *argv], cwd=self.r, stdin=stdin)
        recorder.group(self.s, self.group)
        return r.out

    def retire(self) -> None:
        """Recording only: the PR's verdict comment, if any, edited off the marker."""
        got = self.setup("pr", "view", str(PR), "--json", "comments")
        for c in json.loads(got)["comments"]:
            if c["body"].startswith(MARKER):
                cid = c["url"].rsplit("-", 1)[1]
                note = "(retired verdict comment of a recorded scenario, octo-feather #1899)"
                f = self.s.root / "retired.json"
                f.write_text(json.dumps({"body": f"{note}\n\n{c['body']}".replace(MARKER, "", 1)}))
                path = f"repos/{{owner}}/{{repo}}/issues/comments/{cid}"
                self.setup("api", "-X", "PATCH", path, "--input", str(f), "--jq", ".html_url")


def rounds(out: list[str]) -> list[str]:
    """merge-ask's lines under its review rounds, up to the blank line ending them."""
    i = out.index(ROUNDS) + 1
    return out[i : out.index("", i)]


def tier(out: list[str]) -> list[str]:
    """merge-ask's tier block, `Tier:` to `Waits for:`."""
    i = next(k for k, x in enumerate(out) if x.startswith("Tier: "))
    j = next(k for k, x in enumerate(out) if x.startswith("Waits for: "))
    return out[i : j + 1]


SUP = "w9:p1"  # lane gh98's supervisor's pane, the caller of verdict (earlier_withdrawn)
ROUND1 = f"- Round 1: {B[:12]}..{C[3][:12]} full, verdict clear"


def withdrawn(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-withdrawn: the round naming PRIOR superseded by a report
    withdrawing it: merge-ask passes asking nothing for it, its review rounds holding it withdrawn
    with the reason and the round that named it."""
    ln = Lane(s, "withdrawn")
    ln.verdict(C[3], clear("Checks: none", f"Prior affected: {PRIOR}"))
    url = ln.verdict(C[3], clear("Checks: none", "Prior affected: none", WITHDRAWN)).out
    out = ln.ask(url)
    assert not [x for x in out if PRIOR in x and not x.startswith("  - Withdrawn: ")], out
    gone = f"  - Withdrawn: Prior affected: {PRIOR} | named by round 1 | reason: {WHY}"
    assert rounds(out) == [ROUND1, "  - Checks: none", gone], out


def withdraw_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-withdraw-refused: the round naming PRIOR posted; the
    report superseding it that neither names nor withdraws it is refused naming it, and one that
    withdraws a criterion no round named is refused naming the entries the record holds, each with
    the line to write; nothing written."""
    ln = Lane(s, "withdraw_refused")
    ln.verdict(C[3], clear("Checks: none", f"Prior affected: {PRIOR}"))
    err = ln.verdict(C[3], clear("Checks: none", "Prior affected: none"), want=1).err
    for want in (
        f"leaves unanswered: round 1's `Prior affected: {PRIOR}`",
        f"`Withdrawn: {PRIOR} | reason: <why>`",
        "nothing posted",
    ):
        assert want in err, f"want {want!r}: {err}"
    other = "tally#acceptance-other"
    text = clear("Checks: none", f"Prior affected: {PRIOR}", f"Withdrawn: {other} | reason: {WHY}")
    err = ln.verdict(C[3], text, want=1).err
    for want in (
        f"`Withdrawn: {other}` names nothing the review record holds",
        f"it holds: round 1's `Prior affected: {PRIOR}` (`Withdrawn: {PRIOR} | reason: <why>`)",
        "nothing posted",
    ):
        assert want in err, f"want {want!r}: {err}"
    assert ln.recording or ln.writes() == 1, "a refused verdict wrote"


def withdrawn_tier(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-withdrawn-tier: the round raising DECISION superseded by
    a report withdrawing it: merge-ask still waits for the owner, its reason the decision shown
    withdrawn."""
    ln = Lane(s, "withdrawn_tier")
    ln.verdict(C[3], clear("Checks: none", DECISION))
    why = "no owner decision: the names are internal"
    url = ln.verdict(C[3], clear("Checks: none", f"Withdrawn: {DECISION} | reason: {why}")).out
    out = ln.ask(url)
    gone = f"{DECISION} (withdrawn: {why}; named by round 1)"
    assert tier(out) == ["Tier: 3", f"- {gone}", "Waits for: the owner"], out


def proxy_withdrawn(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-proxy-standing, its refusal naming withdrawal as a way
    out: round 1 classing PROXY; a clear round 2 (its range changing app.py) leaving it standing is
    refused with the `Withdrawn:` line to write; round 2 withdrawing it is posted, its round
    holding the withdrawal."""
    ln = Lane(s, "proxy_withdrawn")
    one = f"Verdict: blocking\n{PROXY}\n{FINDING}\nOwners: none\nRange: {B[:12]}..{C[0][:12]}\n"
    ln.verdict(C[0], one)
    rng = f"Range: {C[0][:12]}..{C[1][:12]}\n"
    err = ln.verdict(C[1], clear("Checks: none", rng=rng), want=1).err
    assert f"`Withdrawn: {SUBJECT} | reason: <why>`" in err, err
    why = "the rule is the spec's check now"
    ln.verdict(C[1], clear("Checks: none", f"Withdrawn: {SUBJECT} | reason: {why}", rng=rng))
    hdr = ln.comment()
    two = (
        f"- Round 2: {C[0]}..{C[1]}, delta, verdict clear\n  - Checks: none\n"
        f"  - Withdrawn: {PROXY} | named by round 1 | reason: {why}\n"
    )
    assert "\nVerdict: clear\nChecks: none\n" in hdr, hdr
    assert hdr.endswith(two), hdr


def posted_before(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-withdrawn, a verdict comment the kit before #1899 posted
    naming PRIOR in its header only: PRIOR counts as named by its last round, so the report
    superseding that round is refused leaving it unanswered, and posted withdrawing it; merge-ask
    then asks nothing for it."""
    ln = Lane(s, "posted_before")
    if ln.recording:
        old = s.root / "old-kit"
        old.mkdir()
        tar = subprocess.run(
            ["git", "-C", str(ROOT), "archive", OLD_KIT],  # noqa: S607
            check=True,
            capture_output=True,
        ).stdout
        subprocess.run(["tar", "-x", "-C", str(old)], input=tar, check=True)  # noqa: S607
        recorder.group(s, "posted_before_old")
        lane = str(old / "scripts" / "octo-feather-lane")
        ln.verdict(C[3], clear("Checks: none", f"Prior affected: {PRIOR}"), lane=lane)
        recorder.group(s, "posted_before")
    hdr = ln.comment()
    assert f"\nPrior affected: {PRIOR}\n" in hdr, hdr
    assert "  - Prior affected" not in hdr, hdr
    err = ln.verdict(C[3], clear("Checks: none", "Prior affected: none"), want=1).err
    assert f"leaves unanswered: round 1's `Prior affected: {PRIOR}`" in err, err
    url = ln.verdict(C[3], clear("Checks: none", "Prior affected: none", WITHDRAWN)).out
    out = ln.ask(url)
    gone = f"  - Withdrawn: Prior affected: {PRIOR} | named by round 1 | reason: {WHY}"
    assert rounds(out) == [ROUND1, "  - Checks: none", gone], out


def earlier_withdrawn(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-withdrawn, with a round of the earlier form (#1900): round
    1 (B..C1), blocking with no `Finding:` line, kept before forms were recorded, names PRIOR; the
    report superseding it, kept so too, withdraws PRIOR: round 1 keeps its label, the withdrawal
    under it. A current-form report superseding it again (its `Finding:` line, PRIOR neither named
    nor withdrawn) takes that form, the withdrawal kept; round 2 (C1..C2, clear) follows, and the
    header follows it, each read back from the one posted comment."""
    ln = Lane(s, "earlier_withdrawn")
    rng = f"Range: {B[:12]}..{C[0][:12]}\n"
    named = f"Verdict: blocking\nChecks: none\nPrior affected: {PRIOR}\nOwners: none\n{rng}"
    took = (
        f"Verdict: blocking\nChecks: none\nPrior affected: none\n{WITHDRAWN}\nOwners: none\n{rng}"
    )
    ln.kept_before("S-review-1", named)
    ln.kept_before("S-review-3", took)
    ln.verdict(C[0], named, pane=SUP)
    ln.verdict(C[0], took, pane=SUP)
    gone = f"  - Withdrawn: Prior affected: {PRIOR} | named by round 1 | reason: {WHY}\n"
    one = f"- Round 1: {B}..{C[0]}, full"
    hdr = ln.comment()
    want = f"\n### Rounds\n\n{one} (earlier form), verdict blocking\n  - Checks: none\n"
    assert f"{want}  - Prior affected: none\n{gone}" in hdr, hdr
    now = f"Verdict: blocking\nChecks: none\nPrior affected: none\n{FINDING}\nOwners: none\n{rng}"
    ln.verdict(C[0], now, pane=SUP)
    two = f"Range: {C[0][:12]}..{C[1][:12]}\n"
    ln.verdict(C[1], clear("Checks: none", "Prior affected: none", rng=two), pane=SUP)
    hdr = ln.comment()
    rounds = (
        f"{one}, verdict blocking\n  - Checks: none\n  - Prior affected: none\n{gone}"
        f"- Round 2: {C[0]}..{C[1]}, delta, verdict clear\n  - Checks: none\n"
        "  - Prior affected: none\n"
    )
    head = f"Head: {C[1]}\nPR head: {C[3]}\nVerdict: clear\nChecks: none\nPrior affected: none\n"
    assert head in hdr, hdr
    assert hdr.endswith(f"### Rounds\n\n{rounds}"), hdr


if __name__ == "__main__":
    main(
        withdrawn,
        withdraw_refused,
        withdrawn_tier,
        proxy_withdrawn,
        posted_before,
        earlier_withdrawn,
    )
