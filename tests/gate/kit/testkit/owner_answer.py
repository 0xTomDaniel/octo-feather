"""The owner's answer merge on a lane's tier 3 merge ask, as a scenario sets it up (#1787, #1790):
the ask raised as merge-ask records it (scripts/inbox.py raise_merge), then answered merge one of
two ways, picked per world:
  replayed  the real `octo-feather-inbox answer <ask> merge` in the owner's terminal (no agent
            declared), the testkit's gh answering only real gh's recordings of that answer (the
            PR's head read, the comment on the lane's issue), the clock at their minute: a world
            whose subject is the answer as the inbox gives it;
  answered  its `answered` line as the inbox writes it, the scenario's input, no forge call: a
            world whose subject is what merge makes of an answer on record (a head it carries
            to, another repository's), at a head the PR no longer has, so no real answer there
            can be recorded (the inbox withdraws an ask whose head moved).
Shared by lane_merge_guard.py, lane_relay_carry.py and lane_relay_qc_status.py."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from typing import TYPE_CHECKING, NamedTuple

from testkit import CLOCK, kit, recorder

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Scratch

INBOX = kit("octo-feather-inbox")
# What an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
OWNER_UNSET = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")
ANSWERED_AT = "2026-11-24T00:01:00Z"  # an input answer's time, after the raise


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
    st: Path, lane: str, pr: int, issue: int, head: str, repo: str, why: str
) -> str:
    """The ask (raised) answered merge, its `answered` line as `octo-feather-inbox answer` writes
    it (scripts/inbox.py _record) given as input: no forge call; its comment link the issue's
    (merge reads no link). Its id."""
    aid = raised(st, lane, pr, issue, head, repo, why)
    line: dict[str, object] = {"at": ANSWERED_AT, "kind": "gate", "gate": "merge", "ask": aid}
    line |= {"event": "answered", "answer": "merge", "by": "owner", "via": "terminal"}
    line |= {"how": "picked", "pr": pr, "head": head}
    line["comment"] = f"https://github.com/{repo}/issues/{issue}"
    with (st / "lanes" / f"{lane}.handoffs.jsonl").open("a") as f:
        f.write(json.dumps(line) + "\n")
    return aid


class Answer(NamedTuple):
    """The real answer's recordings: GROUP of the tape file TAPES, recorded at AT (its minute the
    comment's)."""

    tapes: Path
    group: str
    at: str


def replayed(  # noqa: PLR0913, PLR0917  the ask's facts
    s: Scratch, st: Path, lane: str, pr: int, issue: int, head: str, repo: str, why: str, a: Answer
) -> str:
    """The ask (raised) answered merge by the owner with the real `octo-feather-inbox answer`, gh
    answering only A's recordings, the clock at A's time (TESTKIT_NOW, frozen), the scenario's
    tape put back after it, its call count afresh. Recording (testkit/recorder.py), real gh
    answers that one command, logged as A's group. Its id."""
    aid = raised(st, lane, pr, issue, head, repo, why)
    tape = s.gh.dir / "tape.json"
    kept = tape.read_text() if tape.exists() else None
    env = recorder.real(s, a.group)
    if env is None:
        tapes = json.loads(a.tapes.read_text())
        s.gh.store("tape.json", tapes[a.group])
        (s.gh.dir / "log").write_text("")
        env = dict(s.env)
    owner = {k: v for k, v in env.items() if k not in OWNER_UNSET}
    path = [p for p in owner.get("PYTHONPATH", "").split(os.pathsep) if p]
    owner |= {"PYTHONPATH": os.pathsep.join([str(CLOCK), *path]), "TESTKIT_NOW": a.at}
    owner["TESTKIT_NOW_FROZEN"] = "1"
    r = subprocess.run(
        [INBOX, "answer", aid, "merge"], capture_output=True, text=True, env=owner, check=False
    )
    sys.stdout.write(f"$ octo-feather-inbox answer {aid} merge  # exit {r.returncode}\n")
    sys.stdout.write(f"{r.stdout}\n{r.stderr}\n")
    assert r.stdout.startswith(f"inbox: answer to {aid} recorded: merge"), r
    if kept is None:
        tape.unlink(missing_ok=True)
    else:
        tape.write_text(kept)
    (s.gh.dir / "log").write_text("")
    return aid
