"""The scenario of tests/gate/kit/test_lane_merge_prior.py (its item), this file its command
(testkit.main): `octo-feather-lane merge-ask` on a lane that gives an existing status file its
prior set (the set-once path, issue-lifecycle #spec-status-prior) reads tier 3, an `Owner
decision:` reason listing each row that set makes prior, and gives a status file new in the lane
(a first init) no such reason (issue #1488; the block's form: octo-feather-lane --help,
merge-ask), offline: the testkit's gh answers only real gh's recorded answers, unmodified
(testkit/recordings/merge-prior-1488.json, recorded by testkit/capture.py from
testkit/scenarios/merge-prior-1488.json).

The real case (#1488), on 0xTomDaniel/octo-feather-realcase (throwaway content): base branch
BASE at B (app.py and STATUS, the demo status file with no prior_at, its criteria a, b, c planned
with no PR); PR #77 on LANE (open, the demo's PR): one commit P giving
STATUS its prior set (prior_at B, a and b prior, c planned) and adding FRESH, a new status file
with its own (x prior); its clear review verdict on P posted by octo-feather-lane verdict, its
body the complete section. The scratch repo (build) rebuilds those commits byte for byte
(GIT_ENV) and is the lane's checkout at P, its full gate pass recorded as the recording did.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import Scratch, kit, main
from testkit.merge_tier import block

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "merge-prior-1488.json"
BASE = "gh1460-1488-base"
LANE = "gh1460-1488-prior"
PR = 77
STATUS = "docs/specs/demo.status.json"
FRESH = "docs/specs/fresh.status.json"
DATE = "2026-12-05T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}


def status(spec: str, crit: dict[str, str], prior_at: str | None = None) -> str:
    """SPEC's status file as octo-feather-spec-status writes it: CRIT each id's status."""
    data: dict[str, object] = {"spec": spec, "accepted_commit": "0123abc"}
    if prior_at:
        data["prior_at"] = prior_at
    data["criteria"] = {k: {"status": v, "pr": None} for k, v in crit.items()}
    return json.dumps(data, indent=2) + "\n"


def build(s: Scratch, r: Path) -> dict[str, str]:
    """The realcase commits rebuilt byte for byte in a new repo R, at LANE: {name: sha}."""

    def git(*args: str) -> str:
        return s.run(["git", "-C", str(r), *args], env=GIT_ENV).out

    def commit(msg: str, files: dict[str, str]) -> str:
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", msg)
        return git("rev-parse", "HEAD")

    s.run(["git", "init", "-q", "-b", BASE, str(r)])
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git("config", k, v)
    app = "".join(f"{i}\n" for i in range(1, 21))
    planned = {"acceptance-a": "planned", "acceptance-b": "planned", "acceptance-c": "planned"}
    b = commit("base", {"app.py": app, STATUS: status("demo.spec.html", planned)})
    git("checkout", "-q", "-b", LANE)
    prior = planned | {"acceptance-a": "prior", "acceptance-b": "prior"}
    files = {
        STATUS: status("demo.spec.html", prior, b),
        FRESH: status("fresh.spec.html", {"acceptance-x": "prior"}, b),
    }
    return {"b": b, "p": commit("chore: prior sets", files)}


class World:
    """S's lane checkout at P (build), origin's BASE at B, P's full gate pass recorded."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        self.h = build(s, self.r)
        s.git(self.r, "update-ref", f"refs/remotes/origin/{BASE}", self.h["b"])
        s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=self.r)

    def ask(self) -> Ran:
        """merge-ask on PR with --status for both files, gh answering only the tape."""
        tape = cast("list[dict[str, object]]", json.loads(TAPES.read_text()))
        self.s.gh.store("tape.json", tape)
        return self.s.run(
            [L, "merge-ask", str(PR), "--status", STATUS, "--status", FRESH], cwd=self.r
        )


def prior_set_owner(s: Scratch) -> None:
    """issue-lifecycle#acceptance-prior-set-owner: tier 3, one Owner decision reason naming
    STATUS and both rows it makes prior; none for FRESH, new in the lane (a first init)."""
    w = World(s)
    out = w.ask().out
    why = (
        f"- Owner decision: {STATUS} gains its prior set at {w.h['b'][:12]}, the set-once path "
        "(issue-lifecycle #spec-status-prior): 2 rows made prior: demo#acceptance-a "
        "demo#acceptance-b"
    )
    assert block(out) == ["Tier: 3", why, "Waits for: the owner"], out


if __name__ == "__main__":
    main(prior_set_owner)
