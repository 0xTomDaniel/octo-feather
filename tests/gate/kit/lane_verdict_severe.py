"""The scenarios of tests/gate/kit/test_lane_verdict_severe.py (its items), this file their
command (testkit.main): a severe review block whose starting state was set by hand
(issue-lifecycle #lanes-review-findings, #acceptance-finding-severe,
#acceptance-finding-follow-up; the owner's rule on #1586: told, not asked; #1589).
`octo-feather-lane verdict` keeps it a block, never a would-be note, refuses it unless it asks
`fix: refuse`, and carries one `Severe unreachable:` line for it in the comment's header, kept by
later rounds; `octo-feather-lane follow-up` files its follow-up issue through the tracker skill
and names it on that line; `merge-ask` prints the line in its tier block, its tier and whom it
waits for unchanged; `digest` prints it beside the merged PR.

The world is tests/gate/kit/lane_review_resolution.py's, PR #946 (its docstring): main B, the
lane's code J, qc's status commit, main's conflicting change, the lane's resolved merge M and the
PR head H2. Its tape is built from real gh's recorded answers (testkit/recordings/
lane-review-resolution.json, the scratch PR's verdict comment posted, viewed and edited, and the
resolution verdict; lane-veto-1341.json's `issue create`), rewritten where this scenario sends
other text, as #1220 and #1588 rewrote that recording: the verdict comments' request bodies, the
PR views echoing them, and the issue's title and body; every other byte, the answers' URLs among
them, as recorded. The issue create's answer is realcase issue 54's URL as recorded, so the
follow-up names issue 54. The robustness block is the resolution scenario's (app.py edited by
hand, a refusal asked), marked `severe: data-loss`.

  finding_severe     verdict refuses the severe hand-set block asking `fix: recover`, naming the
           finding and that only a refusal closes it, before any gh call; posted with `fix:
           refuse` the comment says blocking, labels no would-be note (`Shadow: 0 of 1`) and
           carries one `Severe unreachable:` line, closed by a refusal; the review's clear rerun
           of the same range keeps the line; with the resolution verdict, merge-ask passes, its
           tier block `Tier: 1`, then `Waits for:` as without the line (the director's order:
           the recording holds no open PR list, so the merge order is not read), then the line.
  follow_up          the blocking verdict posted, `follow-up 946` files one issue (the tracker
           skill's issue-create: title, the Finding line, the report under it) and edits the
           comment so the line ends `closes: follow-up issue 54`; again: nothing filed; the
           clear rerun keeps that line; merge-ask passes printing it, tier 1, its wait as in
           finding_severe.
  digest_told        lane gh49's tier 1 merge of realcase PR #51 (tests/gate/kit/lane_digest.py's
           world and tapes), its post-merge record's tier block holding follow_up's line as
           merge-ask printed it: `digest 2026-11-28` prints it under #51, once.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, cast

from lane_ci_start import BASE
from lane_digest import DAY, DIGEST, TAPE_DAY, TAPE_PRIOR, merge_a, merged_at, world
from lane_review_resolution import PR, ST, TAPE, Lane, build
from testkit import clock, main
from testkit.realcase import REALCASE, recordings

if TYPE_CHECKING:
    from testkit import Scratch

FROM = "a checkout whose app.py was edited after the merge"
SEVERE = (
    "Finding: block | class: lost-edit | kind: robustness | at: app.py | from: "
    f"{FROM} | planted: app.py edited by hand | fix: refuse | severe: data-loss"
)
BLOCKING = f"Findings: a resume overwrites the edit.\n{SEVERE}\nChecks: none\nVerdict: blocking\n"
CLEAR = "Findings: none blocking.\nChecks: none\nVerdict: clear\n"
LINE = f"Severe unreachable: lost-edit | at: app.py | from: {FROM} | severe: data-loss | closes: "
BY_REFUSAL = LINE + "refusal of its starting state, with its test"
FILED = LINE + "follow-up issue 54"
ISSUE = "https://github.com/0xTomDaniel/octo-feather-realcase/issues/54\n"  # lane-veto-1341.json
VERDICT = 1  # the recording's verdict comment POST; 15 its PATCH, 3 a view holding it, 4 and 6
PATCH, VIEW, RESOLUTION, ASK = 15, 3, 4, 6  # the resolution's POST, the passing merge-ask's view


class Tape:
    """The world's tape (the module docstring), built call by call."""

    def __init__(self, lane: Lane) -> None:
        self.lane, self.h = lane, lane.h
        self.rec = cast("list[dict[str, object]]", json.loads(TAPE.read_text()))
        self.out: list[dict[str, object]] = []

    def add(self, n: int, request: str | None = None, out: str | None = None) -> None:
        r = dict(self.rec[n])
        self.out.append(r | {"request": request or r["request"], "out": out or r["out"]})

    def view(self, n: int, body: str | None) -> str:
        """Recording N's PR view, its verdict comment's body BODY (none: no comment)."""
        d = json.loads(str(self.rec[n]["out"]))
        d["comments"] = [d["comments"][0] | {"body": body}, *d["comments"][1:]] if body else []
        return json.dumps(d, separators=(",", ":")) + "\n"

    def verdict(self, body: str, before: str | None) -> None:
        """`verdict` posting BODY over the comment BEFORE (none: a new one)."""
        self.add(0 if before is None else VIEW, out=self.view(VIEW, before))
        if before is not None:
            self.patch(body)
            return
        call = f"-X POST repos/{{owner}}/{{repo}}/issues/{PR}/comments"
        self.add(VERDICT, f"api {call} --input {json.dumps({'body': body})} --jq .html_url")

    def patch(self, body: str) -> None:
        """The verdict comment edited to BODY."""
        call = "-X PATCH repos/{owner}/{repo}/issues/comments/6937138620"
        self.add(PATCH, f"api {call} --input {json.dumps({'body': body})} --jq .html_url")

    def resolution(self, comment: str) -> None:
        self.add(VIEW, out=self.view(VIEW, comment))
        self.add(RESOLUTION)

    def ask(self, comment: str) -> None:
        self.add(ASK, out=self.view(ASK, comment))

    def play(self) -> None:
        self.lane.s.gh.store("tape.json", self.out)

    def comment(self, verdict: str, report: str, line: str, shadow: str = "") -> str:
        """The verdict comment on J, round 1 (B..J) its VERDICT, its header holding LINE; a blocking
        round keeps its robustness block's class (#1590)."""
        h = self.h
        robust = "  - Robustness blocks: lost-edit\n" if verdict == "blocking" else ""
        return (
            f"<!-- octo-feather-review-verdict -->\n## Code review verdict\n\nHead: {h['j']}\n"
            f"PR head: {h['h2']}\nVerdict: {verdict}\nChecks: none\n{line}\n{shadow}\n### Rounds"
            f"\n\n- Round 1: {h['b']}..{h['j']}, full, verdict {verdict}\n  - Checks: none\n"
            f"{robust}\n"
            f"### Findings\n\n{report}Range: {h['b']}..{h['j']}\n"
        )


def world_946(s: Scratch) -> tuple[Lane, Tape]:
    lane = Lane(s)
    build(lane)
    lane.h["url"] = "https://github.com/0xTomDaniel/octo-feather/pull/946#issuecomment-6937138620"
    (s.root / "severe").write_text(f"{BLOCKING}Range: {lane.h['b']}..{lane.h['j']}\n")
    (s.root / "clear-j").write_text(f"{CLEAR}Range: {lane.h['b']}..{lane.h['j']}\n")
    return lane, Tape(lane)


def blocking(t: Tape, line: str) -> str:
    return t.comment("blocking", BLOCKING, line, "Shadow: 0 of 1 blocks would be notes\n")


def passes(lane: Lane, line: str) -> None:
    """The clear rerun, the resolution verdict, and merge-ask passing with LINE in its tier."""
    h, s = lane.h, lane.s
    lane.lane(0, "verdict", str(PR), h["j"], str(s.root / "clear-j"))
    lane.lane(0, "verdict", str(PR), h["m"][:12], str(s.root / "clear"), "--resolution")
    r = lane.lane(0, "merge-ask", str(PR), *ST)
    out = r.out.split("\n")
    i = out.index("Tier: 1")
    waits = "Waits for: the director's order (not read: open pull requests on "  # no list taped
    assert out[i + 1].startswith(waits), r.out
    assert "Severe" not in out[i + 1], r.out
    assert out[i + 2] == line, r.out
    assert sum(x.startswith("Severe unreachable:") for x in out) == 1, r.out


def finding_severe(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-severe (the module docstring)."""
    lane, t = world_946(s)
    h = lane.h
    clear = t.comment("clear", CLEAR, BY_REFUSAL)
    t.verdict(blocking(t, BY_REFUSAL), None)
    t.verdict(clear, blocking(t, BY_REFUSAL))
    t.resolution(clear)
    t.ask(clear)
    t.play()
    recover = s.root / "recover"
    asks = BLOCKING.replace("fix: refuse", "fix: recover")
    recover.write_text(f"{asks}Range: {h['b']}..{h['j']}\n")
    r = lane.lane(1, "verdict", str(PR), h["j"], str(recover))
    want = (
        "finding `lost-edit` at app.py is severe (data-loss) and not shown reachable (state set "
        "by hand: app.py edited by hand; no public command produces its starting state) but asks "
        "`fix: recover`: only a refusal of its starting state, with its test, closes it in this "
        "round"
    )
    assert want in r.err, r.err
    assert s.gh.log() == [], s.gh.log()
    lane.lane(0, "verdict", str(PR), h["j"], str(s.root / "severe"))
    passes(lane, BY_REFUSAL)
    taped = [x for x in s.gh.log() if not x.startswith("pr list ")]  # the merge order's, untaped
    assert taped == [r["request"] for r in t.out], s.gh.log()


def follow_up(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-follow-up (the module docstring)."""
    lane, t = world_946(s)
    h = lane.h
    t.verdict(blocking(t, BY_REFUSAL), None)
    t.add(
        0,
        f"pr view {PR} --json headRefOid,baseRefName,comments",
        t.view(VIEW, blocking(t, BY_REFUSAL)),
    )
    report = f"{BLOCKING}Range: {h['b']}..{h['j']}"
    title = f"Severe unreachable: lost-edit at app.py (PR #{PR})"
    body = (
        f"Follow-up of a severe unreachable review block of PR #{PR} (issue-lifecycle "
        "#lanes-review-findings): a refusal of its starting state cannot close it in the lane, so "
        "this issue holds its reproduction; the owner is told, not asked. Verdict comment: "
        f"{h['url']} (PR head {h['h2']} onto {BASE})\n\n{SEVERE}\n\n"
        f"## The review report\n\n{report}\n"
    )
    veto = recordings("lane-veto-1341")[3]
    t.out.append(
        veto
        | {"request": f"issue create --title {title} --body-file {json.dumps(body)}", "out": ISSUE}
    )
    t.patch(blocking(t, FILED))
    t.add(0, None, t.view(VIEW, blocking(t, FILED)))
    clear = t.comment("clear", CLEAR, FILED)
    t.verdict(clear, blocking(t, FILED))
    t.resolution(clear)
    t.ask(clear)
    t.play()
    lane.lane(0, "verdict", str(PR), h["j"], str(s.root / "severe"))
    r = lane.lane(0, "follow-up", str(PR))
    assert r.out == FILED, r.out
    assert "filed issue 54" in r.err, r.err
    r = lane.lane(0, "follow-up", str(PR))
    assert r.out == "", r.out
    assert "nothing to file" in r.err, r.err
    assert sum(x.startswith("issue create") for x in s.gh.log()) == 1, s.gh.log()
    passes(lane, FILED)
    taped = [x for x in s.gh.log() if not x.startswith("pr list ")]  # the merge order's, untaped
    assert taped == [r["request"] for r in t.out], s.gh.log()


def digest_told(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-follow-up, the digest (the module docstring)."""
    w = world(s, DIGEST.tape, TAPE_DAY, TAPE_PRIOR)
    clock(s, merged_at(DIGEST.pr))
    merge_a(s, w)
    rec = next((w.top / "post-merge").glob(f"{DIGEST.lane}.json"))
    d = json.loads(rec.read_text())
    assert d["ask"]["tier"] == ["Tier: 1", "Waits for: nobody"], d["ask"]
    d["ask"]["tier"].append(FILED)  # as follow_up's merge-ask printed its tier block
    rec.write_text(json.dumps(d))
    r = w.lane("digest", DAY, "--repo", REALCASE)
    out = r.out.split("\n")
    i = next(n for n, x in enumerate(out) if x.startswith(f"#{DIGEST.pr} "))
    assert "(tier 1, merged" in out[i], out[i]
    assert out[i + 1] == f"  {FILED}", r.out
    assert sum("Severe unreachable:" in x for x in out) == 1, r.out


if __name__ == "__main__":
    main(finding_severe, follow_up, digest_told)
