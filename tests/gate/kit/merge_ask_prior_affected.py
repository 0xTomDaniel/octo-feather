"""The scenarios of tests/gate/kit/test_merge_ask_prior_affected.py (its items), this file their
command (testkit.main): `octo-feather-lane merge-ask` reads the review verdict's `Prior affected:`
line (quality spec #qc-prior, #acceptance-prior-affected-line, #acceptance-prior-affected; #1490),
offline: the testkit's gh answers only real gh's recorded answers (testkit/recordings/
merge-ask-prior-1490-missing.json and -named.json, recorded by testkit/capture.py from
testkit/scenarios/ of the same names), never its store.

The realcase PR: #79 on 0xTomDaniel/octo-feather-realcase, base branch gh1460-1490-base (B: app.py
and demo's status file, criteria a and b planned, c prior), lane gh1460-1490-prior (J changes
app.py's line 1, qc's status commit H builds a and b with PR #79), its section complete for H,
its clear review verdict on J posted by `octo-feather-lane verdict`: first from a report with no
`Prior affected:` line (tape -missing), then naming `docs/specs/demo.spec.html#acceptance-c`, a
spec path (tape -named). The scratch repo rebuilds those commits byte for byte (GIT_ENV), the
full gate pass recorded at J as the recording did.

- prior_line_missing: a prior row at the merge base and the judged head, the clear verdict with
  no line: fails naming the line, and only it.
- prior_line_not_needed: lane_merge_tier.py's realcase PR #1, no prior row at either end, its
  clear verdict with no line: passes.
- prior_no_result: the verdict names demo#acceptance-c (by its spec path, read as its slug), no qc
  result at J: fails naming it, and only it; a qc pass for it at J: passes.
- prior_built_on_main: the same verdict, c's row at B, J and H read as main built it before the
  lane forked (#1691, PR #1604's case): built by PR #77 with its evidence, the ask passes showing
  it named and built on main by #77; planned there (neither prior nor built), it fails as before.
  git replace gives those commits that row and keeps the shas the tape names.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from testkit import Scratch, kit, main
from testkit.merge_tier import GIT_ENV as TIER_ENV
from testkit.merge_tier import RealCase, block

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPES = Path(__file__).parent / "testkit" / "recordings"
DATE = "2026-12-06T00:00:00Z"
GIT_ENV = TIER_ENV | {"GIT_AUTHOR_DATE": DATE, "GIT_COMMITTER_DATE": DATE}
BASE = "gh1460-1490-base"
LANE = "gh1460-1490-prior"
STATUS = "docs/specs/demo.status.json"
PR = 79
# the realcase commits as pushed (PR #79's headRefOid on its tapes)
B = "6264e61555f72f75359fac157d591f66e00e6654"
J = "ece08f17c3e09f9ab39bcbc7712499ca8ea588e3"
H = "cec62a802fc67e32344f3a163aa7524149797722"
APP = "".join(f"{i}\n" for i in range(1, 21))
PRIOR = "demo#acceptance-c"
LINE = "Review verdict: no `Prior affected:` line"
NO_RESULT = (
    f"Prior affected: {PRIOR} (named by the review verdict): no qc result at the judged head"
)


def status(pr: int | None, c: dict[str, object] | None = None) -> str:
    """The demo status file: a and b built with PR (planned with none), c's row C (prior with
    none)."""
    ab = {"status": "built", "pr": pr} if pr else {"status": "planned", "pr": None}
    c = c or {"status": "prior", "pr": None}
    crit = {"acceptance-a": ab, "acceptance-b": ab, "acceptance-c": c}
    spec = {"spec": "demo.spec.html", "accepted_commit": "0123abc", "prior_at": "0123abc"}
    return json.dumps({**spec, "criteria": crit}) + "\n"


def lane(s: Scratch) -> Path:
    """The scratch repo: B, J, H rebuilt, J's full pass recorded, checked out at H; S's state and
    qc dirs its own."""
    s.env.pop("HERDR_SESSION", None)
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
    (s.root / "qc").mkdir()
    r = s.root / "repo"
    s.git(s.root, "init", "-q", "-b", BASE, "repo")
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)
    s.git(r, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather-realcase.git")

    def commit(msg: str, files: dict[str, str]) -> str:
        for name, text in files.items():
            (r / name).parent.mkdir(parents=True, exist_ok=True)
            (r / name).write_text(text)
        s.git(r, "add", "-A")
        s.run(["git", "-C", str(r), "commit", "-q", "-m", msg], env=GIT_ENV)
        return s.git(r, "rev-parse", "HEAD")

    assert commit("base", {"app.py": APP, STATUS: status(None)}) == B, "B rebuilt"
    s.git(r, "checkout", "-q", "-b", LANE)
    assert commit("feat: x", {"app.py": "one\n" + APP.split("\n", 1)[1]}) == J, "J rebuilt"
    qc = f"qc: built acceptance-a acceptance-b (judged {J[:12]})"
    assert commit(qc, {STATUS: status(PR)}) == H, "H rebuilt"
    s.git(r, "checkout", "-q", "--detach", J)
    s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=r)
    s.git(r, "checkout", "-q", LANE)
    s.git(r, "update-ref", f"refs/remotes/origin/{BASE}", B)
    return r


def on_tape(s: Scratch, tape: str, runs: int = 1) -> None:
    """S's gh answering only TAPE's recordings, once for each of RUNS merge-ask runs (a call
    replays the next recording of its request)."""
    recorded = json.loads((TAPES / f"merge-ask-prior-1490-{tape}.json").read_text())
    (s.gh.dir / "tape.json").write_text(json.dumps(recorded * runs))


def ask(s: Scratch, r: Path, want: int) -> Ran:
    """The demo: `octo-feather-lane merge-ask 79 --status docs/specs/demo.status.json`, exit
    WANT, the command and its items printed."""
    ran = s.run([L, "merge-ask", str(PR), "--status", STATUS], want=want, cwd=r)
    print(f"$ octo-feather-lane merge-ask {PR} --status {STATUS}  # exit {ran.rc}")  # noqa: T201
    print("\n".join(x for x in ran.err.splitlines() if x.startswith("  - ")))  # noqa: T201
    return ran


def items(ran: Ran) -> list[str]:
    """A failing ask's items, each line `  - <item>`."""
    return [x[4:] for x in ran.err.splitlines() if x.startswith("  - ")]


def prior_line_missing(s: Scratch) -> None:
    """quality#acceptance-prior-affected-line: a prior row exists, the clear verdict has no line."""
    r = lane(s)
    on_tape(s, "missing")
    ran = ask(s, r, want=1)
    got = items(ran)
    assert len(got) == 1, got
    assert got[0].startswith(LINE), got
    assert not ran.out, ran.out


def prior_line_not_needed(s: Scratch) -> None:
    """No prior row at the merge base nor the judged head: realcase PR #1's clear verdict with no
    line passes (lane_merge_tier.py tier_one's tape)."""
    rc = RealCase(s)
    assert "prior" not in (rc.r / "docs/specs/demo.status.json").read_text()
    out = rc.ask("tier_one", 1).out
    assert block(out) == ["Tier: 1", "Waits for: nobody"], out


def prior_no_result(s: Scratch) -> None:
    """quality#acceptance-prior-affected: the verdict names a prior criterion with no qc result at
    the judged head; with a qc pass for it there, the ask passes."""
    r = lane(s)
    on_tape(s, "named", runs=2)
    ran = ask(s, r, want=1)
    got = items(ran)
    assert len(got) == 1, got
    assert got[0].startswith(NO_RESULT), got
    res = {"id": "acceptance-c", "verdict": "pass", "evidence": "complete", "decision": "a test"}
    res |= {"prior": True, "proof": "tagged test"}  # as qc marks a prior criterion it judged
    rep = {"head": J, "ids": ["acceptance-c"], "spec": "demo", "results": [res]}
    (s.root / "qc" / f"{J}-20261206T000000Z-r1.json").write_text(json.dumps(rep))
    ask(s, r, want=0)


def c_row(s: Scratch, r: Path, c: dict[str, object]) -> None:
    """B, J and H read with c's row C in their status file (git replace, their shas kept), the
    worktree reset to H."""
    for sha, parent, pr in ((B, None, None), (J, B, None), (H, J, PR)):
        (s.root / "status.json").write_text(status(pr, c))
        blob = s.git(r, "hash-object", "-w", str(s.root / "status.json"))
        s.git(r, "read-tree", f"{sha}^{{tree}}")
        s.git(r, "update-index", "--cacheinfo", f"100644,{blob},{STATUS}")
        tree = s.git(r, "write-tree")
        msg = s.git(r, "--no-replace-objects", "log", "-1", "--format=%B", sha)
        new = s.git(r, "commit-tree", tree, *(["-p", parent] if parent else []), "-m", msg)
        s.git(r, "replace", "-f", sha, new)
    s.git(r, "reset", "-q", "--hard", H)


def prior_built_on_main(s: Scratch) -> None:
    """quality#acceptance-prior-affected-built: the verdict names a criterion main built in PR #77
    before the lane forked: the ask passes, showing it; one planned there still fails."""
    r = lane(s)
    on_tape(s, "named", runs=2)
    evidence = {"record": "20261206T000000Z-0123abcd", "commit": B, "tests": ["tests/test_c.py"]}
    c_row(s, r, {"status": "built", "pr": 77, **evidence})
    out = ask(s, r, want=0).out
    shown = f"- {PRIOR}: named prior-affected by the review; built on main by PR #77"
    assert shown in out.splitlines(), out
    c_row(s, r, {"status": "planned", "pr": None})
    got = items(ask(s, r, want=1))
    assert len(got) == 1, got
    assert got[0].startswith(f"Prior affected: {PRIOR} is no prior row at the merge base"), got


if __name__ == "__main__":
    main(prior_line_missing, prior_line_not_needed, prior_no_result, prior_built_on_main)
