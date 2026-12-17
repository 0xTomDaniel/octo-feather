"""The scenarios of tests/gate/kit/test_lane_merge_guard.py (its items), this file their command
(testkit.main): `octo-feather-lane merge` and `octo-feather-lane relay` (their rules:
`octo-feather-lane --help`, merge and relay; issue #1266), offline: the testkit's gh answers only
real gh's recorded answers (testkit/recordings/merge-guard-1266.json, one tape per scenario),
never its store.

The realcase (0xTomDaniel/octo-feather-realcase, public, throwaway content): base branch
gh1255-1266-base (BASE: app.py, the demo status file, its CI also on a push to that branch);
PR #34 on gh1255-1266-order (app.py line 1 B; issue #31), #35 on gh1255-1266-other (app.py line
1 C: it conflicts with #34), PR #36 on gh1255-1266-owner (adds d.py, R; issue #32), its
section's `Failed:` listing demo#acceptance-c; PR #39 on gh1255-1266-self2 (adds e.py and a
clarifying spec call in docs/specs/demo.calls.jsonl: tier 2; issue #37), PR #40 on
gh1255-1266-order2 (app.py line 2 G and the same call: tier 2; issue #38), #41 on
gh1255-1266-other2 (app.py line 2 H: it conflicts with #40). Each section names its head,
`Built: none`. The scenario's world (World): the realcase's objects
(testkit/recordings/realcase-1266.bundle, fetched after the recordings, so GitHub's merge commits
too), the base checked out at the base as recorded, the lane worktree at the head, a scratch
state dir holding the lane's record and director.toml (the director's pane zd1:p1, the
supervisor's zs1:p1), a scratch kit install of the kit repo (step 3 leaves it, the PR being
another repo's), Herdr's stand-in. Each command runs in the lane worktree, with `--repo`.
Recorded in this order, each a real run from such a world (2026-11-24): owner and order (each
refused, nothing merged); #33 and #34 merged (B2); the fix F pushed to #36, head (refused); B2
merged into #36 as M2, carry (#36 merged, B3); #35 closed (it conflicts with B3), self_merge (#39
merged, B4), relayed (#40 refused, then merged on the relay). The relay's carry proof (#1416)
replays the same tapes: carried and on_record read PR #36 at M2 as carry's merge did, refused and
owner_approved at F as head's merge did. A tier 3 merge goes on the owner's answer merge (#1787):
owner_answer, head and carry first have the owner answer lane gh1255-1266-owner's merge ask with
`octo-feather-inbox answer` (World.answered: the ask raised as merge-ask records it, gh answering
that one answer from its store), then replay the tape a relay was recorded with: owner_answer
reads PR #36 at M2 as carry's merge did, the owner's answer naming M2 itself. Each kind of
commit the relay does not carry (left): lane_review_resolution.py's lane rebuilt byte for byte
(PR #946 on the kit repo), gh answering only one recorded PR view of its tape
(testkit/recordings/lane-review-resolution.json): at H2, before any resolution verdict, and at
F2, the fix commit after it, the merge's clear resolution verdict on the PR.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from herdr_messaging import ASSETS, agent
from lane_review_resolution import TAPE as RESOLUTION_TAPE
from lane_review_resolution import Lane, build
from testkit import Scratch, kit, main, unroute

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
INBOX = kit("octo-feather-inbox")
# What an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
OWNER_UNSET = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")
HERE = Path(__file__).parent / "testkit" / "recordings"
TAPES = HERE / "merge-guard-1266.json"
REPO = "0xTomDaniel/octo-feather-realcase"
BASE = "gh1255-1266-base"
SUP, DIRECTOR = "zs1:p1", "zd1:p1"
# the realcase commits as pushed (each PR's headRefOid on its tape)
B0 = "f0885dccda3fd182fdd221122e8659b0b8106d1c"  # the base before any merge
HB = "9bc1520502a9731ef9d417cceb64110c16e55893"  # PR #34's head
B2 = "a2bea8864634735a84ac298c75a3a500cc90fc17"  # the base once #34 merged too
F = "7f7e09c5147b71f4e26d7f18c9fd1a901ffcb208"  # PR #36's fix commit after R
M2 = "16dc9236b3d097aa39d0c67b437855adcb9c84cb"  # PR #36's clean merge of B2 after F
B3 = "d96a6756a9adfd27ebb6048f47bafa47ec4218d9"  # the base once #36 merged too
E = "7c8fd62a66adf15c5f0f074565989da29125a9a2"  # PR #39's head
B4 = "4808a098fb1c06a2aeb3e10528ad83ecec073add"  # the base once #39 merged
G = "bd4fccb637aa804ac5b053e27e23287519920efa"  # PR #40's head
R = "d44992873d6361b0a58179e352005b908edef91e"  # PR #36's head the relay names


class World:
    """S's world for lane LANE (gh1255-1266-<lane>), PR, parent ISSUE, the lane worktree at HEAD
    and the base at BASE_AT; gh answers SCENARIO's tape."""

    source = str(HERE / "realcase-1266.bundle")

    def __init__(  # noqa: PLR0913, PLR0917  the lane's facts
        self, s: Scratch, scenario: str, lane: str, pr: int, issue: int, head: str, base_at: str
    ) -> None:
        self.s, self.pr, self.head, self.issue = s, pr, head, issue
        self.lane = f"gh1255-1266-{lane}"
        unroute(s)
        st = s.root / "state"
        self.st = st / "octo-feather"
        lanes = self.st / "lanes"
        lanes.mkdir(parents=True)
        (lanes / f"{self.lane}.toml").write_text(
            f'supervisor = "{SUP}"\nrepository = "{REPO}"\nissue = "gh{issue}"\npr = {pr}\n'
            'goal = "g"\nstarted_at = "2026-11-24T00:00:00Z"\n'
        )
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        herdr = s.root / "herdr"
        herdr.mkdir()
        (herdr / "agents.json").write_text(json.dumps({SUP: agent(SUP, self.lane, "idle")}))
        ki = s.root / "kit"
        s.run(["git", "init", "-q", "-b", "main", str(ki)])
        s.git(ki, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather.git")
        for k, v in (("user.email", "t@example.com"), ("user.name", "t")):  # no global identity
            s.git(ki, "config", k, v)
        s.run(["git", "-C", str(ki), "commit", "-q", "--allow-empty", "-m", "kit"])
        s.env |= {
            "XDG_STATE_HOME": str(st),
            "OCTO_FEATHER_QC_DIR": str(s.root / "qc"),
            "OCTO_FEATHER_KIT_INSTALL": str(ki),
            "FAKE_HERDR": str(herdr),
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.com",
        }
        self.r, self.wt = s.root / "repo", s.root / "wt"
        s.run(["git", "clone", "-q", "--no-checkout", self.source, str(self.r)])
        s.git(self.r, "checkout", "-q", "-B", BASE, base_at)
        s.git(self.r, "update-ref", f"refs/remotes/origin/{BASE}", base_at)
        s.git(self.r, "worktree", "add", "-q", "-B", self.lane, str(self.wt), head)
        self.tape(scenario)

    def tape(self, scenario: str) -> None:
        """S's gh answering only SCENARIO's recordings."""
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        (self.s.gh.dir / "tape.json").write_text(json.dumps(tapes[scenario]))

    def run(self, want: int, *args: str, pane: str = SUP) -> Ran:
        """octo-feather-lane ARGS in the lane worktree from PANE, exit WANT, printed as said."""
        r = self.s.run([L, *args], want=want, cwd=self.wt, env={"HERDR_PANE_ID": pane})
        said = f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}"
        sys.stdout.write(said.rstrip() + "\n")  # each command and its output: the demo's
        return r

    def merge(self, want: int, head: str | None = None) -> Ran:
        return self.run(want, "merge", str(self.pr), head or self.head, "--repo", REPO)

    def relay(self, want: int, head: str | None = None, *more: str, pane: str = DIRECTOR) -> Ran:
        return self.run(want, "relay", str(self.pr), head or self.head, *more, pane=pane)

    def relays(self) -> list[dict[str, object]]:
        """The relay lines in the director's hand-off log."""
        log = self.st / "director.handoffs.jsonl"
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return [x for x in rows if x.get("kind") == "relay"]

    def merged(self) -> list[str]:
        """Each `pr merge` gh was asked."""
        return [x for x in self.s.gh.log() if x.startswith("pr merge")]

    def raised(self, head: str, repo: str = REPO) -> str:
        """The lane's tier 3 merge ask for its PR at HEAD in REPO, open in the owner's inbox: its
        `raised` line as merge-ask records it (scripts/inbox.py raise_merge). The ask's id."""
        aid = f"{self.lane}-1"
        ask: dict[str, object] = {"at": "2026-11-24T00:00:00Z", "kind": "gate", "gate": "merge"}
        ask["ask"] = aid
        ask |= {"event": "raised", "answer": "", "by": "kit"}
        ask["fields"] = {
            "kind": "approval",
            "from": {"factory": repo, "waits": self.lane},
            "blocks": [self.lane],
            "valid_for": {"pr": self.pr, "head": head, "repo": repo},
            "title": f"merge PR #{self.pr}: g",
            "why": [FAILED.removeprefix("- ")],
            "evidence": [f"https://github.com/{repo}/pull/{self.pr}"],
            "expected": {"choices": ["merge", "send back", "more info"]},
            "raised_at": "2026-11-24T00:00:00Z",
        }
        ask["effects"] = {"tracker": "github-issues", "issue": str(self.issue), "repo": repo}
        log = self.st / "lanes" / f"{self.lane}.handoffs.jsonl"
        log.write_text(json.dumps(ask) + "\n")
        return aid

    def shown(self, aid: str) -> str:
        """`octo-feather-inbox show AID`'s first line (the ask's kind and state), read from the
        record alone."""
        r = self.s.run([INBOX, "show", aid])
        return r.out.splitlines()[0]

    def answered(self, head: str, repo: str = REPO) -> str:
        """The lane's tier 3 merge ask for its PR at HEAD in REPO raised (raised), then answered
        merge by the owner with `octo-feather-inbox answer` in his terminal (no agent declared),
        the PR then at HEAD: gh answering from its store (the PR's head, the lane's issue the
        answer comments on), then the scenario's tape again, its call count afresh. The ask's
        id."""
        aid, gh = self.raised(head, repo), self.s.gh
        tape = (gh.dir / "tape.json").read_text()
        (gh.dir / "tape.json").unlink()
        gh.put(self.pr, {"headRefOid": head})
        gh.store(f"repos/{repo}/issue/{self.issue}.json", {"number": self.issue, "state": "OPEN"})
        owner = {k: v for k, v in self.s.env.items() if k not in OWNER_UNSET}
        r = subprocess.run(
            [INBOX, "answer", aid, "merge"], capture_output=True, text=True, env=owner, check=False
        )
        sys.stdout.write(f"$ octo-feather-inbox answer {aid} merge  # exit {r.returncode}\n")
        sys.stdout.write(f"{r.stdout}\n{r.stderr}\n")
        assert r.stdout.startswith(f"inbox: answer to {aid} recorded: merge"), r
        (gh.dir / "tape.json").write_text(tape)
        (gh.dir / "log").write_text("")
        return aid


def stays_open(w: World, r: Ran) -> None:
    """Refused before any merge: no `pr merge` asked, the refusal says the PR stays open."""
    assert not w.merged(), w.s.gh.log()
    assert f"nothing merged, PR #{w.pr} stays open" in r.err, r.err


def went(w: World, r: Ran, head: str) -> None:
    """Merged at HEAD: gh asked to merge pinned to it, and step 1 read it merged there."""
    assert w.merged() == [f"pr merge {w.pr} --merge --match-head-commit {head} -R {REPO}"], (
        w.merged()
    )
    out = r.out.splitlines()
    assert f"merged: PR #{w.pr} at head {head[:12]} (lane {w.lane})" in out, r.out
    assert any(x.startswith("step 1 merged: ok: ") for x in out), r.out


CALL = "- spec call demo 2026-11-24T03:00:00Z clarifies acceptance-a"
FAILED = "- failed criterion demo#acceptance-c: repair ticket #99 (recorded case)"


NO_ANSWER = "its merge waits for the owner, and no answer merge of the owner's is on record for it"


def owner(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-owner: `merge 36 R`, PR #36 tier 3 (its Failed list),
    its merge ask at R raised in the owner's inbox and unanswered, the director's relay of R on
    record: refused, waiting for the owner, the PR open, the ask still open."""
    w = World(s, "owner", "owner", 36, 32, R, B0)
    aid = w.raised(R)
    w.relay(0, R)
    assert [x["head"] for x in w.relays()] == [R], w.relays()
    r = w.merge(1)
    assert NO_ANSWER in r.err, r.err
    assert f"(Tier: 3; {FAILED}; Waits for: the owner)" in r.err, r.err
    stays_open(w, r)
    assert w.shown(aid) == f"ask {aid}: approval, open", w.shown(aid)


OTHER = "0xTomDaniel/octo-feather-realcase-fork"  # a repo with its own PR #36, never read here


def other_repo(s: Scratch) -> None:
    """The owner's answer binds its repo (--help, merge, allowed): `merge 36 M2 --repo <realcase>`,
    PR #36 tier 3, the owner's answer merge on record for PR #36 at M2 of another repo: refused,
    waiting for the owner, the PR open."""
    w = World(s, "carry", "owner", 36, 32, M2, B2)
    w.answered(M2, OTHER)
    r = w.merge(1)
    assert f"{NO_ANSWER} in {REPO}" in r.err, r.err
    stays_open(w, r)


def ruling_other_repo(s: Scratch) -> None:
    """A ruling binds the ask's repo (--help, ruling): PR #36 tier 3, its merge ask at R in the
    realcase open, the director's `ruling 36 R --repo <another repo>`: refused before any read,
    nothing posted, the ask still open; then `merge 36 R`: refused, waiting for the owner, the PR
    open."""
    w = World(s, "owner", "owner", 36, 32, R, B0)
    aid = w.raised(R)
    words = ["--words", "merge 36", "--repo", OTHER]
    r = w.run(1, "ruling", "36", R[:12], *words, pane=DIRECTOR)
    assert f"lane {w.lane}'s record and its asks are in {REPO}, the ruling names {OTHER}" in (
        r.err
    ), r.err
    assert "no comment posted" in r.err, r.err
    assert not s.gh.log(), s.gh.log()
    assert w.shown(aid) == f"ask {aid}: approval, open", w.shown(aid)
    r = w.merge(1)
    assert NO_ANSWER in r.err, r.err
    stays_open(w, r)


def owner_answer(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-owner-answer: `merge 36 M2`, PR #36 tier 3, the
    owner's answer merge to its merge ask at M2 on record (`octo-feather-inbox answer`), no relay:
    merged at M2, saying it went on that answer."""
    w = World(s, "carry", "owner", 36, 32, M2, B2)
    aid = w.answered(M2)
    r = w.merge(0)
    allowed = f"allowed: PR #36 at {M2[:12]} on the owner's answer merge (ask {aid}) of that head"
    assert any(x.startswith(allowed) for x in r.err.splitlines()), r.err
    went(w, r, M2)
    assert w.relays() == [], w.relays()


def order(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-order: `merge 34 HB`, PR #34 tier 1, #35 open with its
    head conflicting, no relay on record."""
    w = World(s, "order", "order", 34, 31, HB, B0)
    r = w.merge(1)
    why = "the director's order (PR #35: its head conflicts with this head in app.py)"
    assert f"its merge waits for {why}, and no relay of its merge is on record" in r.err, r.err
    assert "(Tier: 1; Waits for: " in r.err, r.err
    stays_open(w, r)


def relay_director_only(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-relay-director-only: `relay 36 R` from the supervisor's
    pane, PR #36 tier 3; then `merge 36 R`."""
    w = World(s, "owner", "owner", 36, 32, R, B0)
    r = w.relay(1, pane=SUP)
    assert "only the director relays a merge" in r.err, r.err
    assert "nothing recorded" in r.err, r.err
    assert w.relays() == [], w.relays()
    assert not s.gh.log(), s.gh.log()
    r = w.merge(1)
    assert NO_ANSWER in r.err, r.err
    stays_open(w, r)


def self_merge(s: Scratch) -> None:
    """issue-lifecycle#acceptance-tier-self-merge: `merge 39 E`, PR #39 tier 2 (a clarifying spec
    call), no open PR set back, no relay; its parent #37."""
    w = World(s, "self", "self2", 39, 37, E, B3)
    r = w.merge(0)
    allowed = f"allowed: PR #39 at {E[:12]}, its merge ask (Tier: 2; {CALL}; Waits for: nobody)"
    assert allowed in r.err.splitlines(), r.err
    went(w, r, E)
    assert "37: done" in r.out.splitlines(), r.out
    assert w.relays() == [], w.relays()


def relayed(s: Scratch) -> None:
    """issue-lifecycle#acceptance-tier-relayed: `merge 40 G`, PR #40 tier 2 (a clarifying spec
    call), #41 open with its head conflicting; then `relay 40 G` from the director's pane, `merge
    40 G` again."""
    w = World(s, "relayed", "order2", 40, 38, G, B4)
    why = "the director's order (PR #41: its head conflicts with this head in app.py)"
    r = w.merge(1)
    assert f"its merge waits for {why}, and no relay of its merge is on record" in r.err, r.err
    assert f"(Tier: 2; {CALL}; Waits for: {why})" in r.err, r.err
    stays_open(w, r)
    r = w.relay(0)
    assert r.out.startswith(f"relayed: PR #40 at head {G[:12]} (lane {w.lane}); recorded in "), (
        r.out
    )
    got = [(x["lane"], x["pr"], x["head"]) for x in w.relays()]
    assert got == [(w.lane, 40, G)], w.relays()
    r = w.merge(0)
    allowed = f"allowed: PR #40 at {G[:12]} on the director's relay of that head, its merge ask"
    assert f"{allowed} (Tier: 2; {CALL}; Waits for: {why})" in r.err.splitlines(), r.err
    went(w, r, G)


def head(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-head: `merge 36 F`, PR #36 tier 3, the owner's answer
    merge on record for R, the fix commit F after it: refused naming both heads, the PR open."""
    w = World(s, "head", "owner", 36, 32, F, B2)
    aid = w.answered(R)
    r = w.merge(1)
    both = (
        f"the owner's answer merge (ask {aid}) on record allows head {R[:12]}, the merge was given "
        f"head {F[:12]}"
    )
    assert both in r.err, r.err
    assert f"commit {F[:12]} " in r.err, r.err
    stays_open(w, r)


def carry(s: Scratch) -> None:
    """An approval carried (--help, merge, allowed): `merge 36 M2`, PR #36 tier 3, the owner's
    answer merge on record for F, M2 a clean merge of the base after it."""
    w = World(s, "carry", "owner", 36, 32, M2, B2)
    aid = w.answered(F)
    r = w.merge(0)
    carried = (
        f"owner carried: the owner's answer merge (ask {aid}) of PR #36 at {F[:12]} carries to "
        f"{M2[:12]}: "
    )
    line = next((x for x in r.out.splitlines() if x.startswith(carried)), "")
    assert f"clean merge of main {M2[:12]}: lane hunks identical" in line, r.out
    went(w, r, M2)


LINK = "https://github.com/0xTomDaniel/octo-feather-realcase/pull/36#issuecomment-1"
FROM_R = f"the director's relay of PR #36 at {R[:12]}"


def carried(s: Scratch) -> None:
    """The relay's carry proof (#1416): `relay 36 M2 --approved F`, M2 a clean merge of the base
    after F: the proof printed and in the relay line."""
    w = World(s, "carry", "owner", 36, 32, M2, B2)
    r = w.relay(0, M2, "--approved", F, "--repo", REPO)
    out = r.out.splitlines()
    assert out[0].startswith(f"relayed: PR #36 at head {M2[:12]} (lane {w.lane}); recorded in "), (
        r.out
    )
    proof = f"clean merge of main {M2[:12]}: lane hunks identical"
    assert out[1].startswith(
        f"approved head: {F[:12]} (--approved), carried: {F[:12]} to {M2[:12]}: "
    ), r.out
    assert proof in out[1], r.out
    (x,) = w.relays()
    assert (x["head"], x["approved"], x["from"]) == (M2, F, "--approved"), x
    assert proof in str(x["proof"]), x
    assert "owner" not in x, x


def on_record(s: Scratch) -> None:
    """With no --approved the approved head is the last relay of the PR on record: `relay 36 F`,
    then `relay 36 M2`, carried from F."""
    w = World(s, "carry", "owner", 36, 32, M2, B2)
    r = w.relay(0, F)
    assert r.out.splitlines()[1] == (
        f"approved head: {F[:12]} (HEAD itself: no --approved, no relay of PR #36 on record)"
    ), r.out
    assert not s.gh.log(), s.gh.log()
    r = w.relay(0, M2, "--repo", REPO)
    last = f"approved head: {F[:12]} (the director's relay of PR #36 at {F[:12]}, "
    assert r.out.splitlines()[1].startswith(last), r.out
    assert f"carried: {F[:12]} to {M2[:12]}: " in r.out, r.out
    assert [x["head"] for x in w.relays()] == [F, M2], w.relays()


def refused(s: Scratch) -> None:
    """`relay 36 F` on the relay of R, F a fix commit after it: refused, nothing recorded, F named
    with its file; an owner flag with no link refused too."""
    w = World(s, "head", "owner", 36, 32, F, B2)
    w.relay(0, R)
    r = w.relay(1, F, "--repo", REPO)
    assert f"PR #36 at {F[:12]}: the approval of {R[:12]} ({FROM_R}, " in r.err, r.err
    assert "does not carry, nothing recorded" in r.err, r.err
    assert f"  {F[:12]} commit '[gh1255] fix: d (#1266)': d.py" in r.err.splitlines(), r.err
    assert "--owner-approved <link" in r.err, r.err
    assert [x["head"] for x in w.relays()] == [R], w.relays()
    r = w.relay(1, F, "--approved", R, "--owner-approved")
    assert "--owner-approved needs a value" in r.err, r.err
    r = w.relay(1, F, "--approved", R, "--owner-approved", "yes")
    assert "--owner-approved needs the link" in r.err, r.err
    assert [x["head"] for x in w.relays()] == [R], w.relays()


def owner_approved(s: Scratch) -> None:
    """`relay 36 F --approved R --owner-approved LINK`, F not carried: recorded with the link."""
    w = World(s, "head", "owner", 36, 32, F, B2)
    r = w.relay(0, F, "--approved", R, "--owner-approved", LINK, "--repo", REPO)
    out = r.out.splitlines()
    assert out[0].startswith(f"relayed: PR #36 at head {F[:12]} (lane {w.lane}); recorded in "), (
        r.out
    )
    assert out[1] == (
        f"approved head: {R[:12]} (--approved), not carried; the owner approved the commits after "
        f"it: {LINK}"
    ), r.out
    assert f"  {F[:12]} commit '[gh1255] fix: d (#1266)': d.py" in out, r.out
    (x,) = w.relays()
    assert (x["head"], x["approved"], x["owner"]) == (F, R, LINK), x
    assert "proof" not in x, x


RURL = "https://github.com/0xTomDaniel/octo-feather/pull/946#issuecomment-6937141301"


def left_relay(s: Scratch, lane: Lane, view: int, head: str) -> Ran:
    """`relay 946 HEAD --approved J` from the director's pane in LANE's repo, gh answering only the
    tape's recording VIEW (a PR view at HEAD); refused, nothing recorded."""
    tape = cast("list[dict[str, object]]", json.loads(RESOLUTION_TAPE.read_text()))
    assert json.loads(str(tape[view]["out"]))["headRefOid"] == head, "fixture: the view's head"
    s.gh.store("tape.json", [tape[view]])
    (s.gh.dir / "log").write_text("")  # the tape's call count starts afresh
    st = s.root / "xdg" / "octo-feather"
    (st / "lanes").mkdir(parents=True, exist_ok=True)
    (st / "lanes" / "gh930.toml").write_text(
        f'supervisor = "{SUP}"\nissue = "gh930"\npr = 946\ngoal = "g"\n'
        'started_at = "2026-11-17T00:00:00Z"\n'
    )
    (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
    j = lane.h["j"]
    r = s.run(
        [L, "relay", "946", head, "--approved", j],
        want=1,
        cwd=lane.repo,
        env={"HERDR_PANE_ID": DIRECTOR},
    )
    sys.stdout.write(f"$ octo-feather-lane relay 946 {head} --approved {j}  # exit 1\n{r.err}\n")
    assert f"commits after {j[:12]} that do not carry, for the owner:" in r.err, r.err
    assert not (st / "director.handoffs.jsonl").exists(), "a refused relay recorded"
    return r


def left(s: Scratch) -> None:
    """Each commit after the approved head J that does not carry, named as what it is: the fix F
    with its files, the resolved main merge M with its resolution files, its clear resolution
    verdict's URL and the condition it fails (the gate's full pass at M does not reach F2), then
    (at H2, before that verdict) none on the PR. The clean main merge kind
    (carried, above) and qc's status-only commits H, H2 and F2 (they carry:
    lane_relay_qc_status.py) are not listed."""
    lane = Lane(s)
    build(lane)
    h = lane.h

    def fix() -> None:  # lane_review_resolution.py fix_commit's commits, as recorded
        with (lane.repo / "app.py").open("a") as f:
            f.write("fix\n")
        lane.git("commit", "-qam", "fix: after merge")

    f = lane.on(h["h2"], fix)
    f2 = lane.on(f, lambda: lane.qc(f))
    merge = f"{h['m'][:12]} resolved main merge 'Merge main, conflict resolved': app.py"
    r = left_relay(s, lane, 12, f2)
    got = r.err.split("for the owner:\n", 1)[1].splitlines()[:3]
    assert got[0].startswith(f"  {merge}; resolution verdict: {RURL}; condition 3 fails: gate "), (
        r.err
    )
    assert got[1] == f"  {f[:12]} commit 'fix: after merge': app.py", r.err
    assert got[2].startswith("once the owner approves them: "), r.err
    r = left_relay(s, lane, 2, h["h2"])
    said = f"  {merge}; resolution verdict: none on the PR; condition 2 fails: "
    assert any(ln.startswith(said) for ln in r.err.splitlines()), r.err


if __name__ == "__main__":
    main(
        owner,
        other_repo,
        ruling_other_repo,
        owner_answer,
        order,
        relay_director_only,
        self_merge,
        relayed,
        head,
        carry,
        carried,
        on_record,
        refused,
        owner_approved,
        left,
    )
