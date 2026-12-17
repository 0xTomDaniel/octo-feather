"""The owner's answer merge on a lane's tier 3 merge ask, as a scenario sets it up (#1787, #1790):
the ask raised as merge-ask records it (scripts/inbox.py raise_merge), then answered with the real
`octo-feather-inbox answer` in the owner's terminal (no agent declared), the testkit's fake gh
answering from its store (the PR at the ask's head, the lane's issue the answer comments on); and
`show` on it as the owner opens it (shown). Shared by lane_merge_guard.py, lane_relay_carry.py and
lane_relay_qc_status.py."""

from __future__ import annotations

import json
import subprocess
import sys
from typing import TYPE_CHECKING

from testkit import kit
from testkit.recorder import fake_env

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Scratch

INBOX = kit("octo-feather-inbox")
# What an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
OWNER_UNSET = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")


def raised(  # noqa: PLR0913, PLR0917  the ask's facts
    st: Path, lane: str, pr: int, issue: int, head: str, repo: str, why: str
) -> str:
    """Lane LANE's tier 3 merge ask for PR at HEAD in REPO (parent ISSUE, its reason WHY), open
    in the owner's inbox under state dir ST: its `raised` line as merge-ask records it. Its id."""
    aid = f"{lane}-1"
    ask: dict[str, object] = {"at": "2026-11-24T00:00:00Z", "kind": "gate", "gate": "merge"}
    ask["ask"] = aid
    ask |= {"event": "raised", "answer": "", "by": "kit"}
    ask["fields"] = {
        "kind": "approval",
        "from": {"factory": repo, "waits": lane},
        "blocks": [lane],
        "valid_for": {"pr": pr, "head": head, "repo": repo},
        "title": f"merge PR #{pr}: g",
        "why": [why],
        "evidence": [f"https://github.com/{repo}/pull/{pr}"],
        "expected": {"choices": ["merge", "send back", "more info"]},
        "raised_at": "2026-11-24T00:00:00Z",
    }
    ask["effects"] = {"tracker": "github-issues", "issue": str(issue), "repo": repo}
    (st / "lanes" / f"{lane}.handoffs.jsonl").write_text(json.dumps(ask) + "\n")
    return aid


def answered(  # noqa: PLR0913, PLR0917  the ask's facts
    s: Scratch, st: Path, lane: str, pr: int, issue: int, head: str, repo: str, why: str
) -> str:
    """The ask (raised) answered merge by the owner with `octo-feather-inbox answer`, the fake
    gh's store answering (any tape set aside, then put back, its call count afresh). Its id."""
    aid, gh = raised(st, lane, pr, issue, head, repo, why), s.gh
    tape = gh.dir / "tape.json"
    kept = tape.read_text() if tape.exists() else None
    tape.unlink(missing_ok=True)
    gh.put(pr, {"headRefOid": head})
    gh.store(f"repos/{repo}/issue/{issue}.json", {"number": issue, "state": "OPEN"})
    owner = {k: v for k, v in fake_env(s).items() if k not in OWNER_UNSET}
    r = subprocess.run(
        [INBOX, "answer", aid, "merge"], capture_output=True, text=True, env=owner, check=False
    )
    sys.stdout.write(f"$ octo-feather-inbox answer {aid} merge  # exit {r.returncode}\n")
    sys.stdout.write(f"{r.stdout}\n{r.stderr}\n")
    assert r.stdout.startswith(f"inbox: answer to {aid} recorded: merge"), r
    if kept is not None:
        tape.write_text(kept)
    (gh.dir / "log").write_text("")
    return aid


def shown(s: Scratch, aid: str, pr: int, head: str) -> str:
    """`octo-feather-inbox show AID` in the owner's terminal, the fake gh's store answering PR at
    HEAD (show reads the ask's subject first: scripts/inbox.py, _holds; any tape set aside, then
    put back, the call log as it was): its output."""
    tape, log = s.gh.dir / "tape.json", s.gh.dir / "log"
    kept, calls = (tape.read_text() if tape.exists() else None), log.read_text()
    tape.unlink(missing_ok=True)
    s.gh.put(pr, {"headRefOid": head})
    owner = {k: v for k, v in fake_env(s).items() if k not in OWNER_UNSET}
    r = subprocess.run([INBOX, "show", aid], capture_output=True, text=True, env=owner, check=False)
    sys.stdout.write(f"$ octo-feather-inbox show {aid}  # exit {r.returncode}\n")
    sys.stdout.write(f"{r.stdout}\n{r.stderr}\n")
    if kept is not None:
        tape.write_text(kept)
    log.write_text(calls)
    return r.stdout
