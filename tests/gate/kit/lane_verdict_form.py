"""The scenarios of tests/gate/kit/test_lane_verdict_form.py (its items), this file their command
(testkit.main): a blocking review report kept under an earlier form of the report, posted by
`octo-feather-lane verdict` as a round of that form, the fix's review after it, and the same text
kept under the current form refused (the rule: issue-lifecycle #lanes-review-record;
#acceptance-verdict-earlier-form; #1900), offline: the testkit's gh answers only real gh's
recorded answers, unmodified (testkit/recordings/lane-verdict-form.json, one group per scenario);
each scenario observes only through the commands.

The real case, on 0xTomDaniel/octo-feather-realcase: PR #128 (https://github.com/0xTomDaniel/
octo-feather-realcase/pull/128), base branch gh98-1900-base at B, lane branch gh98-1900-lane at
C4, the same commits as PR #127's (lane_verdict_record.py, its docstring, which rebuilds them
byte for byte); its lane key names realcase issue #98 (read only), its body `Closes #98`; never
merged, closed once recorded, both branches kept.

The lane's state, scratch only: lane gh98's record naming the caller's pane (SUP) its supervisor,
so verdict reads lanes/gh98.results/. The earlier form's result file is as the kit before #1900
kept every report: a heading, then the report, no form recorded (RESULT_BEFORE); a current-form
result is kept by `octo-feather-handoff report` itself, the reviewer's spawn line recorded by
`octo-feather-handoff spawn --caller SUP`. The reports: round 1 (B..C1, full) blocking with no
`Finding:` line (BLOCKING, the form before #1604, as lane gh1612's PR #1622 met it); round 2
(C1..C2, delta) the fix's review, clear.

Recorded (2026-12-25) by this file's own run, OCTO_FEATHER_RECORD set (testkit/recorder.py), as
lane_verdict_record.py records (its docstring: the setup group, the earlier scenario's verdict
comment retired); then `testkit/recorder.py lane-verdict-form.json <group> <log> <about>` per group.
  earlier_form  round 1 posted from its result kept before forms were recorded, passed as the
                report cut from it; round 2 posted after it; the comment read
  current_form  round 1 posted from that result file passed whole; the same text kept by
                `octo-feather-handoff report` after a first report of the same reviewer, and
                passed as its entry cut from that file, refused, nothing written
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from lane_verdict_record import APP, GIT_ENV, MARKER, REALCASE, B, C
from testkit import Scratch, kit, main, recorder

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
H = kit("octo-feather-handoff")
TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-verdict-form.json"
BASE, LANE, PR = "gh98-1900-base", "gh98-1900-lane", 128
SUP = "w9:p1"  # the lane's supervisor's pane, the caller of verdict
BLOCKING = f"Verdict: blocking\nChecks: none\nOwners: none\nRange: {B[:12]}..{C[0][:12]}\n"
FIX = f"Verdict: clear\nChecks: none\nOwners: none\nRange: {C[0][:12]}..{C[1][:12]}\n"
RESULT_BEFORE = f"## 2026-12-24T09:00:00Z code-reviewer-98 (code-reviewer)\n\n{BLOCKING}\n"
ROUND_1 = f"- Round 1: {B}..{C[0]}, full (earlier form), verdict blocking\n  - Checks: none\n"
ROUND_2 = f"- Round 2: {C[0]}..{C[1]}, delta, verdict clear\n  - Checks: none\n"
NO_FINDING = "report says `Verdict: blocking` with no `Finding: block` line"


def build(s: Scratch) -> None:
    """The scratch repo: B on BASE, C1..C4 on LANE, rebuilt byte for byte; the full gate pass
    recorded at C4; origin's branches at B and C4."""
    r = s.root / "repo"
    s.git(s.root, "init", "-q", "-b", BASE, "repo")
    s.git(r, "remote", "add", "origin", REALCASE)

    def commit(msg: str, app: str) -> str:
        (r / "app.py").write_text(app)
        s.git(r, "add", "-A")
        s.run(["git", "-C", str(r), "commit", "-q", "-m", msg], env=GIT_ENV)
        return s.git(r, "rev-parse", "HEAD")

    rest = APP.split("\n", 1)[1]
    assert commit("base", APP) == B, "B rebuilt"
    s.git(r, "checkout", "-q", "-b", LANE)
    for n, sha in enumerate(C, 1):
        assert commit(f"feat: round {n}", f"names {n}\n{rest}") == sha, f"C{n} rebuilt"
    s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=r)
    s.git(r, "update-ref", f"refs/remotes/origin/{BASE}", B)
    s.git(r, "update-ref", f"refs/remotes/origin/{LANE}", C[3])


class Lane:
    """The scratch repo at C4 on LANE, lane gh98's state naming SUP its supervisor; gh answering
    only GROUP's recordings, or, recording (OCTO_FEATHER_RECORD set), the real gh logging each call
    as GROUP."""

    def __init__(self, s: Scratch, group: str) -> None:
        self.s, self.r, self.group = s, s.root / "repo", group
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        s.prepare("lane-verdict-form", build)
        self.lanes = s.root / "xdg" / "octo-feather" / "lanes"
        self.lanes.mkdir(parents=True)
        (self.lanes / "gh98.toml").write_text(f'issue = "98"\nsupervisor = "{SUP}"\n')
        self.recording = recorder.use(s)
        if self.recording:
            self.retire()
            recorder.group(s, group)
        else:
            tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPE.read_text()))
            s.gh.store("tape.json", tapes[group])

    def kept_before(self) -> Path:
        """Round 1's report kept as the kit before #1900 kept it: its result file."""
        f = self.lanes / "gh98.results" / "S-review-1.md"
        f.parent.mkdir(exist_ok=True)
        f.write_text(RESULT_BEFORE)
        return f

    def kept_now(self, text: str) -> Path:
        """TEXT reported by the lane's reviewer through `octo-feather-handoff report`, as
        `herdr-say --parent` keeps it: the result file its notice names."""
        line = f"name=code-reviewer-98 role=code-reviewer tab=w9:2 pane=w9:p2 cwd={self.r} "
        line += "contract=c provider_session_id=S-review-2"
        self.s.run([H, "spawn", "--caller", SUP], stdin=line)
        env = {"OCTO_FEATHER_ROLE": "code-reviewer", "OCTO_FEATHER_SESSION_ID": "S-review-2"}
        said = self.s.run([H, "report"], env=env, stdin=text).out
        return Path(said.split("; read ", 1)[1].split(". First line:", 1)[0])

    def verdict(self, head: str, text: str, want: int = 0) -> str:
        """`octo-feather-lane verdict PR HEAD <report TEXT>` from SUP; its stdout, or its stderr
        when it is refused."""
        p = self.s.root / f"report-{head[:8]}-{want}.md"
        p.write_text(text)
        return self.file(head, p, want)

    def file(self, head: str, report: Path, want: int = 0) -> str:
        """`octo-feather-lane verdict PR HEAD REPORT` from SUP (verdict's)."""
        argv = [L, "verdict", str(PR), head[:12], str(report)]
        r = self.s.run(argv, want=want, cwd=self.r, env={"HERDR_PANE_ID": SUP})
        return r.err if want else r.out

    def comment(self) -> str:
        """The PR's verdict comment's header, as gh shows the PR's comments."""
        r = self.s.run(["gh", "pr", "view", str(PR), "--json", "comments"], cwd=self.r)
        mine = [c["body"] for c in json.loads(r.out)["comments"] if c["body"].startswith(MARKER)]
        assert len(mine) == 1, f"not one verdict comment: {r.out}"
        return str(mine[0]).split("\n### Findings", 1)[0]

    def writes(self) -> int:
        """The gh writes made (replaying: the tape's log; recording: none counted)."""
        return 0 if self.recording else sum(" -X " in f" {x} " for x in self.s.gh.log())

    def setup(self, *argv: str) -> str:
        """Recording only: real gh ARGV, logged as group setup (not on the tape)."""
        recorder.group(self.s, "setup")
        r = self.s.run(["gh", *argv], cwd=self.r)
        recorder.group(self.s, self.group)
        return r.out

    def retire(self) -> None:
        """Recording only: the PR's verdict comment, if any, edited off the marker."""
        got = self.setup("pr", "view", str(PR), "--json", "comments")
        for c in json.loads(got)["comments"]:
            if c["body"].startswith(MARKER):
                cid = c["url"].rsplit("-", 1)[1]
                note = "(retired verdict comment of a recorded scenario, octo-feather #1900)"
                f = self.s.root / "retired.json"
                f.write_text(json.dumps({"body": f"{note}\n\n{c['body']}".replace(MARKER, "", 1)}))
                path = f"repos/{{owner}}/{{repo}}/issues/comments/{cid}"
                self.setup("api", "-X", "PATCH", path, "--input", str(f), "--jq", ".html_url")


def earlier_form(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-earlier-form: round 1's blocking report, kept before
    forms were recorded and naming no `Finding:` line, passed as the report cut from its result
    file, posts as a full round labelled of the earlier form; the fix's review, a delta from its
    head, posts after it; the comment holds both rounds."""
    ln = Lane(s, "earlier_form")
    ln.kept_before()
    ln.verdict(C[0], BLOCKING)
    ln.verdict(C[1], FIX)
    hdr = ln.comment()
    assert f"\nVerdict: clear\nChecks: none\n\n### Rounds\n\n{ROUND_1}{ROUND_2}" in hdr, hdr


def current_form(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-earlier-form: round 1 posted from its result file kept
    before forms were recorded, passed whole; the same text then kept by `octo-feather-handoff
    report`, under the current form, and passed as its entry cut from that file (heading on), is
    refused for its missing `Finding: block` line, nothing written."""
    ln = Lane(s, "current_form")
    ln.file(C[0], ln.kept_before())
    ln.kept_now("Reviewing PR #128 from B..C1.")
    kept = ln.kept_now(BLOCKING).read_text()
    cut = kept[kept.rindex("\n## ") + 1 :]
    err = ln.verdict(C[0], cut, want=1)
    assert NO_FINDING in err, err
    assert ln.recording or ln.writes() == 1, "a refused verdict wrote"
    hdr = ln.comment()
    assert f"\nVerdict: blocking\nChecks: none\n\n### Rounds\n\n{ROUND_1}" in hdr, hdr


if __name__ == "__main__":
    main(earlier_form, current_form)
