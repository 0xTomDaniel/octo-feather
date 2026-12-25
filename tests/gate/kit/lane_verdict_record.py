"""The scenarios of tests/gate/kit/test_lane_verdict_record.py (its items), this file their command
(testkit.main): the review record `octo-feather-lane verdict` writes and `merge-ask` reads (the
rule: issue-lifecycle #lanes-review-record; #acceptance-verdict-check-replaced,
#acceptance-verdict-proxy-standing; #1898), offline: the testkit's gh answers only real gh's
recorded answers, unmodified (testkit/recordings/lane-verdict-record.json, one group per
scenario); each scenario observes only through the commands.

The real case, on 0xTomDaniel/octo-feather-realcase: PR #127 (https://github.com/0xTomDaniel/
octo-feather-realcase/pull/127), base branch gh98-1898-base at B (app.py), lane branch
gh98-1898-lane with C1..C4 (each rewrites app.py's line 1); its lane key names realcase issue #98
(a throwaway recording issue, no correction lane by its title, read only), so its body carries
`Closes #98` as the merge ask's parent line; never merged, closed once recorded, both branches
kept so a later ticket (#1899, #1900) reopens it and records its own groups in the same tape.
The scratch repo rebuilds those commits byte for byte (GIT_ENV), the full gate pass recorded at C4,
origin's branches set to them. The reports: round 1 (B..C1, a full round, blocking) classes the
check proxy at app.py:1 (PROXY); round 2 (C1..C2) clear, the same rule in app.py exact (EXACT), or
`Checks: none`; rounds 3 and 4 (C2..C3, C3..C4) clear, `Checks: none`.

Recorded (2026-12-25) by this file's own run, OCTO_FEATHER_RECORD set (testkit/recorder.py), in
this order, each scenario's group its own calls, uv's own dir first on PATH (a mise shim finds no
uv under the scratch HOME); then `testkit/recorder.py lane-verdict-record.json <group> <log>
<about>` per group, in the kit's environment. Recording only, as group `setup` (not on the tape):
before each scenario, the earlier one's verdict comment retired (its body edited off the verdict
marker, so the next verdict posts a fresh comment), and the PR body's merge ask set to link the
comment posted.
  proxy_standing   round 1 posted, then a clear round 2 with `Checks: none`, refused
  check_replaced   rounds 1 to 4 posted (round 2 classing the rule exact), the comment read,
                   merge-ask
  posted_before    the kit before #1898 (git archive of 52d68e509, main then) posted rounds 1 to
                   4 as group `posted_before_old` (on the tape, never replayed); the comment read,
                   merge-ask
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import ROOT, Scratch, kit, main, recorder

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-verdict-record.json"
REALCASE = "https://github.com/0xTomDaniel/octo-feather-realcase.git"
BASE, LANE, PR, ISSUE = "gh98-1898-base", "gh98-1898-lane", 127, 98
OLD_KIT = (
    "52d68e509081"  # main before #1898: the verdict that posted the comment posted_before reads
)
DATE = "2026-12-25T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}
APP = "".join(f"{i}\n" for i in range(1, 11))
# the realcase commits as pushed: B, then C1..C4
B = "6dbd9b2046cc6360e301b14f81caeca0e3630812"
C = (
    "37816f7a99f84c96f76af4479daeed1590884e28",
    "08f00ac1ad134bd27f92f6e5288d39f18aedf15b",
    "b2be9825095df7ad76f1fe380d52b697df7be7fc",
    "cca06183726e36d97eeace662d708c75f4b84e71",
)
PROXY = "Check: app.py:1: names are unique (ADR 0008) | reads: names | class: proxy"
EXACT = "Check: app.py: names are unique (ADR 0008) | reads: names | class: exact"
FINDING = "Finding: block | class: proxy-check | kind: rule | at: app.py:1 | breaks: ADR 0008"
CLASSES = "Review check classes (from the verdict comment, docs/adr/0008):"
MARKER = "<!-- octo-feather-review-verdict -->"


def report(n: int, checks: str = "") -> str:
    """Round N's report (the docstring), CHECKS its check field when given."""
    if n == 1:
        return (
            f"Verdict: blocking\n{PROXY}\n{FINDING}\nOwners: none\nRange: {B[:12]}..{C[0][:12]}\n"
        )
    field = checks or (EXACT if n == 2 else "Checks: none")
    return f"Verdict: clear\n{field}\nOwners: none\nRange: {C[n - 2][:12]}..{C[n - 1][:12]}\n"


ROUNDS = (
    f"- Round 1: {B}..{C[0]}, full, verdict blocking\n  - {PROXY}\n"
    f"- Round 2: {C[0]}..{C[1]}, delta, verdict clear\n  - {EXACT}\n"
    f"- Round 3: {C[1]}..{C[2]}, delta, verdict clear\n  - Checks: none\n"
    f"- Round 4: {C[2]}..{C[3]}, delta, verdict clear\n  - Checks: none\n"
)


def build(s: Scratch) -> None:
    """The scratch repo: B on BASE, C1..C4 on LANE, rebuilt byte for byte; the full gate pass
    recorded at C4; origin's branches at B and C4."""
    r = s.root / "repo"
    s.git(s.root, "init", "-q", "-b", BASE, "repo")
    s.git(r, "remote", "add", "origin", REALCASE)
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)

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
    """The scratch repo R at C4 on LANE; gh answering only GROUP's recordings, or, recording
    (OCTO_FEATHER_RECORD set), the real gh logging each call as GROUP."""

    def __init__(self, s: Scratch, group: str) -> None:
        self.s, self.r, self.group = s, s.root / "repo", group
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        s.prepare("lane-verdict-record", build)
        self.recording = recorder.use(s)
        if self.recording:
            self.retire()
            recorder.group(s, group)
        else:
            tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPE.read_text()))
            s.gh.store("tape.json", tapes[group])

    def verdict(self, head: str, text: str, want: int = 0, lane: str = L) -> Ran:
        """`octo-feather-lane verdict PR HEAD <report TEXT>` (LANE the command)."""
        p = self.s.root / f"report-{head[:8]}-{want}.md"
        p.write_text(text)
        return self.s.run([lane, "verdict", str(PR), head[:12], str(p)], want=want, cwd=self.r)

    def comment(self) -> str:
        """The PR's verdict comment's header, as gh shows the PR's comments."""
        r = self.s.run(["gh", "pr", "view", str(PR), "--json", "comments"], cwd=self.r)
        mine = [c["body"] for c in json.loads(r.out)["comments"] if c["body"].startswith(MARKER)]
        assert len(mine) == 1, f"not one verdict comment: {r.out}"
        return str(mine[0]).split("\n### Findings", 1)[0]

    def classes(self) -> list[str]:
        """merge-ask's lines under its review check classes, up to the blank line ending them."""
        r = self.s.run([L, "merge-ask", str(PR), "--base", f"origin/{BASE}"], cwd=self.r)
        out = r.out.split("\n")
        i = out.index(CLASSES) + 1
        return out[i : out.index("", i)]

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
                note = "(retired verdict comment of a recorded scenario, octo-feather #1898)"
                body = f"{note}\n\n{c['body']}"
                f = self.s.root / "retired.json"
                f.write_text(json.dumps({"body": body.replace(MARKER, "", 1)}))
                self.setup(
                    "api",
                    "-X",
                    "PATCH",
                    f"repos/{{owner}}/{{repo}}/issues/comments/{cid}",
                    "--input",
                    str(f),
                    "--jq",
                    ".html_url",
                )

    def merge_ask_body(self, url: str) -> None:
        """Recording only: the PR body's merge ask linking verdict comment URL."""
        h = C[3][:12]
        body = (
            f"Closes #{ISSUE}\n\n## Merge ask\n\nHead: {h}\nChecks: none reported on {h}\n"
            f"Review verdict: {url}\nBuilt: none\nFailed: none\n"
        )
        self.setup("pr", "edit", str(PR), "--body-file", "-", stdin=body)


def proxy_standing(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-proxy-standing: round 1 posted, a clear round 2 that
    neither classes app.py's rule again nor withdraws it (`Checks: none`) is refused, nothing
    written, naming the check as round 1 recorded it, its round and the way out."""
    ln = Lane(s, "proxy_standing")
    ln.verdict(C[0], report(1))
    err = ln.verdict(C[1], report(2, "Checks: none"), want=1).err
    for want in (
        f"round 1's `{PROXY}`",
        "class it again in this report under that file and rule",
        "nothing posted",
    ):
        assert want in err, f"want {want!r}: {err}"
    assert ln.recording or ln.writes() == 1, "a refused verdict wrote"


def check_replaced(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-check-replaced: rounds 1 to 4 posted, round 2 classing
    round 1's proxy check exact in its file with no line: the comment's header holds the check
    once, exact, its rounds keep each line as written; merge-ask passes, its check classes the
    exact line alone."""
    ln = Lane(s, "check_replaced")
    url = ln.verdict(C[0], report(1)).out
    for n in (2, 3, 4):
        ln.verdict(C[n - 1], report(n))
    hdr = ln.comment()
    assert f"\nVerdict: clear\n{EXACT}\n\n### Rounds\n\n{ROUNDS}" in hdr, hdr
    if ln.recording:
        ln.merge_ask_body(url)
    assert ln.classes() == [f"- {EXACT}"]


def posted_before(s: Scratch) -> None:
    """issue-lifecycle#acceptance-verdict-check-replaced, a verdict comment the kit before #1898
    posted for those four rounds, its header holding both lines: merge-ask reads it by the same
    rule, the check once, exact, and passes."""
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
        url = ln.verdict(C[0], report(1), lane=str(old / "scripts" / "octo-feather-lane")).out
        for n in (2, 3, 4):
            ln.verdict(C[n - 1], report(n), lane=str(old / "scripts" / "octo-feather-lane"))
        recorder.group(s, "posted_before")
        ln.merge_ask_body(url)
    hdr = ln.comment()
    assert f"\nVerdict: clear\n{PROXY}\n{EXACT}\n\n### Rounds\n\n{ROUNDS}" in hdr, hdr
    assert ln.classes() == [f"- {EXACT}"]


if __name__ == "__main__":
    main(proxy_standing, check_replaced, posted_before)
