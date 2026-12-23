"""The scenarios of tests/gate/kit/test_lane_relay_qc_status.py (its items), this file their
command (testkit.main): the owner's answer merge at one head carries to a later head across a
clean merge of main and qc's status-only commit, proved by `octo-feather-lane merge` itself, its
proof naming each, and the merge goes ahead; it refuses a status-file-only commit whose message
is not qc's line, a qc-message commit that changes another path too, and a fix commit, naming
the commit, the PR left open, and raises the merge ask at the head given in the owner's inbox
only when its merge ask check passes there (spec issue-lifecycle #gates-merge-guard,
#gates-merge-guard-owner, #acceptance-merge-guard-qc-status; the rule: `octo-feather-lane --help`,
merge), offline: the testkit's gh answers only real gh's recorded answers, unmodified (TAPES, one
group per head).

The real case (#1466, again for #1790), on 0xTomDaniel/octo-feather-realcase (public, throwaway
content): base branch BASE (B: app.py, notes.txt and the status file STATUS; then B2, main's
change to notes.txt), PR #101 on LANE (the lane's code J, qc's status commit H (the head the owner
answered merge at), M a clean merge of B2, qc's status-only commit Q; then S after Q, a commit
changing only the status file under another message; X after Q instead, qc's message on a commit
changing app.py too; F after Q instead, a fix to app.py, then FQ, qc's status commit judging F,
on PR #110 into BASE-f at B2, its body BODY_F), its body a tier 3 merge ask (BODY: an
`Owner decision:` line), its lane's parent the realcase issue ISSUE. The scratch repo (build)
rebuilds those commits byte for byte (GIT_ENV), on BASE, its origin BUNDLE; the lane worktree is
on LANE at the head; the state dir holds the lane record and director.toml, the owner's answer
merge at H on record as input, its `answered` line as the inbox writes it, no forge call
(testkit/owner_answer.py answered: the carry, not the answer, is the subject).

Recorded (2026-12-17) by this file's own run (testkit/recorder.py): OCTO_FEATHER_RECORD set, and
OCTO_FEATHER_RECORD_AT a command run before each merge with the head's sha, the scratch repo, the
lane's branch and PR, which force-pushes that head to the branch and waits until the PR reads it.
Order: `qc_status` (groups s and x, refused; then q, merged for real: PR #101 merged at Q, ISSUE
closed by `done`), then `fix` (group fq: the merge at FQ, then `octo-feather-inbox list`). Then
`recorder.py <TAPES> <group> <log> <about>` per group, and BUNDLE, `git bundle create` of BASE
fetched from the realcase. Before it, by hand with gh: BASE and BASE-f pushed at B2, LANE at H, PR
#101 opened with BODY, ISSUE opened; for `fix`, LANE-f pushed at FQ, PR #110 opened, F's review
verdict posted on it with `octo-feather-lane verdict 110 <F> <report>`, its body set to BODY_F. (A
first try ran on PR #63, #1466's own, reopened: its merge at Q went, and its post-merge stopped on
a checkout with no origin; PR #101 replaced it.)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from herdr_messaging import ASSETS, agent
from testkit import Scratch, detached, kit, main, recorder, systemd_run, unroute
from testkit.owner_answer import answered

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
INBOX = kit("octo-feather-inbox")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "owner-qc-status-1466.json"
BUNDLE = TAPES.with_suffix(".bundle")
REPO = "0xTomDaniel/octo-feather-realcase"
BASE, LANE = "gh1458-1466-base", "gh1458-1466-lane"
PR, ISSUE = 101, 100
F_PR = 110  # the fix lane's PR: the merge ask at FQ passes in full (BODY_F)
NAME = "gh1466"  # the lane's record
SUP, DIRECTOR = "zs1:p1", "zd1:p1"
STATUS = "docs/specs/demo.status.json"
WHY = "Owner decision: the realcase's tier 3 ask (recorded for #1790)"
BODY = f"## Merge ask\n\nBuilt: none\nFailed: none\n{WHY}\n"
# PR #110's body, a merge ask passing in full at FQ (the review verdict #110's, on F, by
# `octo-feather-lane verdict`; the full gate pass recorded at FQ by World.at)
BODY_F = (
    "Closes #1458\n\n## Merge ask\n\nHead: 0719cc42d0324e3cc6a1e98e6f40cbed2d6d5410\n"
    "Checks: none reported on 0719cc42d032\nJudged: a0a39bc1da97 to 0719cc42d032: qc status "
    "commits 0719cc42d032 change only docs/specs/demo.status.json\n"
    "| criterion | qc verdict | judged | evidence |\n|---|---|---|---|\n"
    "| demo#acceptance-a | pass | judged a0a39bc | r |\nReview verdict: "
    f"https://github.com/{REPO}/pull/110#issuecomment-7800030856\nBuilt: demo#acceptance-a\n"
    f"Failed: none\n{WHY}\n"
)
TIER = f"Tier: 3; - {WHY}; Waits for: the owner"
DATE = "2026-12-04T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}


def spec_status(status: str) -> str:
    return (
        '{"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": {"acceptance-a": '
        f'{{"status": "{status}", "pr": null}}}}}}\n'
    )


def qc_line(judged: str) -> str:
    return f"qc: built acceptance-a (judged {judged[:12]})"


def build(s: Scratch, r: Path) -> dict[str, str]:
    """REPO's commits rebuilt byte for byte in a new repo R (the docstring): {name: sha}; R left
    detached at B2, so the lane worktree holds LANE."""

    def git(*args: str) -> str:
        return s.run(["git", "-C", str(r), *args], env=GIT_ENV).out

    def commit(msg: str, files: dict[str, str]) -> str:
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", msg)
        return git("rev-parse", "HEAD")

    def more(rel: str, text: str) -> str:
        return (r / rel).read_text() + text

    s.run(["git", "init", "-q", "-b", BASE, str(r)])
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git("config", k, v)
    h: dict[str, str] = {}
    app = "".join(f"{i}\n" for i in range(1, 21))
    h["b"] = commit("base", {"app.py": app, "notes.txt": "notes\n", STATUS: spec_status("planned")})
    h["b2"] = commit("main: notes", {"notes.txt": more("notes.txt", "main\n")})
    git("checkout", "-q", "-b", LANE, h["b"])
    h["j"] = commit("feat: x", {"app.py": "one\n" + app.split("\n", 1)[1]})
    h["h"] = commit(qc_line(h["j"]), {STATUS: spec_status("built")})
    git("merge", "-q", "--no-ff", "-m", f"Merge {BASE} into the lane", h["b2"])
    h["m"] = git("rev-parse", "HEAD")
    h["q"] = commit(qc_line(h["m"]), {STATUS: more(STATUS, "\n")})
    h["s"] = commit("chore: tidy status", {STATUS: more(STATUS, "\n")})
    git("checkout", "-q", "--detach", h["q"])
    h["x"] = commit(qc_line(h["q"]), {STATUS: more(STATUS, "\n"), "app.py": more("app.py", "x\n")})
    git("checkout", "-q", "--detach", h["q"])
    h["f"] = commit("fix: app's last line", {"app.py": more("app.py", "fixed\n")})
    h["fq"] = commit(qc_line(h["f"]), {STATUS: spec_status("built").replace("null", str(F_PR))})
    git("checkout", "-q", "--detach", h["b2"])
    return h


class World:
    """S's world for the lane's PR (on branch LANE, into BASE): the lane worktree (build) on that
    branch, origin's BASE at B2, the lane record, the director's and supervisor's panes (Herdr's
    stand-in), a scratch kit install, and the owner's answer merge at H on record."""

    def __init__(self, s: Scratch, pr: int = PR, lane: str = LANE, base: str = BASE) -> None:
        self.s, self.r, self.wt = s, s.root / "repo", s.root / "wt"
        self.pr, self.lane = pr, lane
        unroute(s)
        self.recording = recorder.use(s)
        st = s.root / "state"
        self.st = st / "octo-feather"
        (self.st / "lanes").mkdir(parents=True)
        (self.st / "lanes" / f"{NAME}.toml").write_text(
            f'supervisor = "{SUP}"\nrepository = "{REPO}"\nissue = "gh{ISSUE}"\npr = {pr}\n'
            'goal = "g"\nstarted_at = "2026-12-04T00:00:00Z"\n'
        )
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        herdr = s.root / "herdr"
        herdr.mkdir()
        (herdr / "agents.json").write_text(json.dumps({SUP: agent(SUP, NAME, "idle")}))
        ki = s.root / "kit"
        s.run(["git", "init", "-q", "-b", "main", str(ki)])
        s.git(ki, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather.git")
        for k, v in (("user.email", "t@example.com"), ("user.name", "t")):
            s.git(ki, "config", k, v)
        s.run(["git", "-C", str(ki), "commit", "-q", "--allow-empty", "-m", "kit"])
        s.env |= {
            "XDG_STATE_HOME": str(st),
            "OCTO_FEATHER_QC_DIR": str(s.root / "qc"),
            "OCTO_FEATHER_KIT_INSTALL": str(ki),
            "FAKE_HERDR": str(herdr),
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
        } | GIT_ENV
        self.h = build(s, self.r)
        systemd_run(s)  # merge's detached routine runs in a unit of the stand-in's
        origin = f"https://github.com/{REPO}.git" if self.recording else str(BUNDLE)
        s.git(self.r, "remote", "add", "origin", origin)
        if not self.recording:  # GitHub's merge commits, fetched after the recording
            s.git(self.r, "fetch", "-q", "origin")
            s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"  # every run list read now: one tape call each
        s.git(self.r, "update-ref", f"refs/heads/{base}", self.h["b2"])
        s.git(self.r, "update-ref", f"refs/remotes/origin/{base}", self.h["b2"])
        s.git(self.r, "checkout", "-q", base)
        s.git(self.r, "worktree", "add", "-q", "-B", lane, str(self.wt), self.h["h"])
        self.aid = answered(self.st, NAME, pr, ISSUE, self.h["h"], REPO, WHY)

    def at(self, name: str) -> str:
        """The lane worktree at head NAME, a full gate pass recorded there, gh's tape that head's
        group (recording: the head pushed, OCTO_FEATHER_RECORD_AT). Its sha."""
        head = self.h[name]
        self.s.git(self.wt, "checkout", "-q", "-B", self.lane, head)
        self.s.run(
            [kit("octo-feather-gate"), "record", "--reason", "lane final head", "--seconds", "1"],
            cwd=self.wt,
        )
        if self.recording:
            recorder.group(self.s, name)
            at = os.environ["OCTO_FEATHER_RECORD_AT"]
            subprocess.run([at, head, str(self.r), self.lane, str(self.pr)], check=True)
        else:
            tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
            self.s.gh.store("tape.json", tapes[name])
            (self.s.gh.dir / "log").write_text("")  # each tape's call count starts afresh
        return head

    def merge(self, want: int, name: str) -> Ran:
        args = ["merge", str(self.pr), self.at(name), "--repo", REPO]
        r = detached(
            self.s, args, self.s.run([L, *args], want=want, cwd=self.wt, env={"HERDR_PANE_ID": SUP})
        )
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r

    def merged(self) -> list[str]:
        return [x for x in self.s.gh.log() if x.startswith("pr merge")]


def refused(w: World, at: str, commit: str, subject: str, *, raised: bool) -> str:
    """The merge at head AT refused naming COMMIT (SUBJECT) after H, the PR open; the merge ask at
    AT raised in the owner's inbox when RAISED (its merge ask check passes there), else none
    raised, naming the check's gaps. The refusal."""
    h, bad, c, pr = w.h["h"][:12], w.h[at][:12], w.h[commit][:12], w.pr
    r = w.merge(1, at)
    allows = f"the owner's answer merge (ask {w.aid}) on record allows head {h}, the merge was given head {bad}"  # noqa: E501
    assert allows in r.err, r.err
    assert f"commit {c} {subject!r} after the approved head {h}" in r.err, r.err
    assert f"nothing merged, PR #{pr} stays open; its merge waits for the owner ({TIER})" in r.err
    if raised:
        assert f"inbox: merge ask {NAME}-2 (PR #{pr} at {bad}) is in the owner's inbox" in r.err
    else:
        none = f"inbox: no ask raised in the owner's inbox: the merge ask at {bad} fails ("
        assert none in r.err, r.err
        assert "inbox: merge ask " not in r.err, r.err
    if not w.recording:
        assert not w.merged(), w.s.gh.log()
    return r.err


def qc_status(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-qc-status: `merge 101 S` and `merge 101 X` each
    refused naming S or X (X: app.py), the PR open (no ask raised: PR #101's merge ask check fails
    there); `merge 101 Q` goes ahead on the owner's answer at H carried, its proof naming the merge
    M and qc's commit Q, PR #101 merged at Q."""
    w = World(s)
    refused(w, "s", "s", "chore: tidy status", raised=False)
    err = refused(w, "x", "x", qc_line(w.h["q"]), raised=False)
    assert "changes app.py, not only the status file" in err, err
    h, m, q = w.h["h"][:12], w.h["m"][:12], w.h["q"][:12]
    r = w.merge(0, "q")
    carried = (
        f"owner carried: the owner's answer merge (ask {w.aid}) of PR #{PR} at {h} carries to {q}: "
    )
    line = next((x for x in r.out.splitlines() if x.startswith(carried)), "")
    assert f"qc status commits {q} change only {STATUS}" in line, r.out
    assert f"clean merge of main {m}: lane hunks identical" in line, r.out
    assert f"merged: PR #{PR} at head {q} (lane {NAME})" in r.out.splitlines(), r.out
    if not w.recording:
        want = f"pr merge {PR} --merge --match-head-commit {w.h['q']} -R {REPO}"
        assert w.merged() == [want], w.s.gh.log()


def fix(s: Scratch) -> None:
    """The demo's refusal: `merge 110 FQ`, F a fix commit after Q, then qc's status commit FQ, its
    merge ask passing in full there (BODY_F): refused naming F, the PR open, the merge ask at FQ
    raised; then `octo-feather-inbox list` lists it, the owner's to answer."""
    w = World(s, F_PR, f"{LANE}-f", f"{BASE}-f")
    refused(w, "fq", "f", "fix: app's last line", raised=True)
    r = s.run([INBOX, "list"])
    sys.stdout.write(f"$ octo-feather-inbox list  # exit {r.rc}\n{r.out}{r.err}\n")
    rows = [x for x in r.out.splitlines() if f"{NAME}-2" in x]
    assert len(rows) == 1, r.out
    assert "head moved" not in r.out, r.out
    assert "head not checked" not in r.out, r.out
    # show reads the PR's head first (scripts/inbox.py, _holds): the list's recorded read once more
    tape = s.gh.dir / "tape.json"
    if tape.exists():  # replaying (recording, the real gh answers)
        got = cast("list[dict[str, object]]", json.loads(tape.read_text()))
        read = f"pr view {F_PR} --json headRefOid "
        again = next(x for x in got if str(x["request"]).startswith(read))
        tape.write_text(json.dumps([*got, again]))
    shown = s.run([INBOX, "show", f"{NAME}-2"]).out
    assert f"asked about: PR #{F_PR} at head {w.h['fq']} ({REPO})" in shown, shown


if __name__ == "__main__":
    main(qc_status, fix)
