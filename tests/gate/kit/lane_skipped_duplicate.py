"""The scenarios of tests/gate/kit/test_lane_skipped_duplicate.py, this file their command
(testkit.main): `octo-feather-lane merge-ask` and `ci-start` read a head's runs of a check through
one reader, in which a skipped run never hides one that is not, whatever their order (#1493; the
rule: docs/adr/0008, the machine does the step).

The real case: kit PR #1432 (lane gh1410) at its head c9c3d0ea, where the push while the PR was
a draft left skipped run 47243699435 after run 47243697001 (green then; rerun since, its attempt 2
cancelled by the next push, so GitHub now reads its check cancelled). The newest-run reader read
the skipped one. GitHub's answers on that head are real gh's, unmodified
(testkit/recordings/skipped-duplicate-1432.json, recorded by testkit/capture.py from
testkit/scenarios/skipped-duplicate-1432.json), replayed as the fake gh's tape. PR #1432 has
merged since, so its view at that head is the one composed recording, `pr view` alone, built from
those answers (COMPOSED names each field's source), appended to the tape. The
lane repo borrows the kit's objects (git alternates) at c9c3d0ea, origin/main at its first parent,
a full gate pass recorded there.

- merge_ask: `merge-ask 1432 --status docs/specs/quality.status.json` reads run 47243697001's
  check (cancelled), never skipped.
- ci_start: `ci-start 1432 --wait 0` reads run 47243697001's jobs as CI's started run, never the
  skipped 47243699435's.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, cast

from testkit import ROOT, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPE = ROOT / "tests" / "gate" / "kit" / "testkit" / "recordings" / "skipped-duplicate-1432.json"
PR = 1432
HEAD = "c9c3d0eaa9a3cb592707b7951f4a0e01cf04672a"
H = HEAD[:12]
BASE = "3c84158b99d51bfa22030734f7c2aadc70a43edf"  # HEAD's first parent
RUN, SKIPPED = 47243697001, 47243699435
JOB = "https://github.com/0xTomDaniel/octo-feather/actions/runs"
ASK = "body,baseRefName,headRefName,headRefOid,statusCheckRollup,comments"  # merge-ask's view
STATUS = "docs/specs/quality.status.json"  # a status file lane gh1410 changed
START = "isDraft,headRefOid,baseRefName,headRefName"  # ci-start's view
COMPOSED = (
    "composed by tests/gate/kit/lane_skipped_duplicate.py, not captured: PR #1432 has merged since "
    "(its view now answers head 87946a19), so its view at head c9c3d0ea is built from the captured "
    "answers of skipped-duplicate-1432.json alone: headRefOid and headRefName from run 47243697001 "
    "of its actions/runs answer (head_sha, head_branch); statusCheckRollup from its GraphQL answer "
    "(the commit's statusCheckRollup contexts, each CheckRun's "
    "checkSuite.workflowRun.workflow.name "
    "as workflowName, as gh pr view flattens it); baseRefName main, isDraft false (ready: the runs "
    "ran on pull_request), body empty and comments none are stated, no answer holds them"
)


def rollup(tape: list[dict[str, object]]) -> list[dict[str, object]]:
    """The head's recorded GraphQL rollup, as gh pr view's statusCheckRollup flattens it."""
    out = next(str(r["out"]) for r in tape if str(r["request"]).startswith("api graphql"))
    node = json.loads(out)["data"]["repository"]["object"]["statusCheckRollup"]
    flat: list[dict[str, object]] = []
    for c in cast("list[dict[str, object]]", node["contexts"]["nodes"]):
        suite = cast("dict[str, dict[str, dict[str, object]]]", c.pop("checkSuite", None) or {})
        if suite:
            c["workflowName"] = suite["workflowRun"]["workflow"]["name"]
        flat.append(c)
    return flat


def view(fields: str, captured: list[dict[str, object]]) -> dict[str, object]:
    """The one composed recording: `gh pr view 1432 --json FIELDS` at HEAD, from the captured
    answers alone (COMPOSED says which)."""
    runs = json.loads(next(str(r["out"]) for r in captured if "actions/runs?" in str(r["request"])))
    run = next(w for w in runs["workflow_runs"] if w["id"] == RUN)
    facts: dict[str, object] = {
        "headRefOid": run["head_sha"],
        "headRefName": run["head_branch"],
        "baseRefName": "main",
        "isDraft": False,
        "statusCheckRollup": rollup(captured),
        "body": "",
        "comments": [],
    }
    out = {f: facts[f] for f in fields.split(",")}
    return {
        "request": f"pr view {PR} --json {fields}",
        "out": json.dumps(out) + "\n",
        "err": "",
        "exit": 0,
        "source": COMPOSED,
    }


def tape() -> list[dict[str, object]]:
    """The captured recordings, unmodified, then the composed PR views merge-ask and ci-start
    ask."""
    captured = cast("list[dict[str, object]]", json.loads(TAPE.read_text()))
    return [*captured, *(view(f, captured) for f in (ASK, START))]


def replay(s: Scratch) -> Path:
    """A scratch repo borrowing the kit's objects at HEAD, origin/main at BASE, a full pass
    recorded there; S's gh on tape(): the captured answers and the composed PR views."""
    s.env.pop("HERDR_SESSION", None)
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
    (s.root / "qc").mkdir()
    r = s.root / "repo"
    common = s.run(
        ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"]
    )
    s.run(["git", "init", "-q", "-b", "gh1410", str(r)])
    (r / ".git" / "objects" / "info" / "alternates").write_text(common.out + "/objects\n")
    has = subprocess.run(  # git from PATH
        ["git", "-C", str(r), "cat-file", "-e", f"{HEAD}^{{commit}}"],  # noqa: S607
        check=False,
    )
    assert has.returncode == 0, f"the kit repo lacks PR #{PR}'s head {H}: git fetch origin"
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)
    s.git(r, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather.git")
    s.git(r, "update-ref", "refs/remotes/origin/main", BASE)
    s.git(r, "reset", "-q", "--hard", HEAD)
    s.run([G, "record", "--reason", "replay", "--seconds", "1"], cwd=r)
    s.gh.store("tape.json", tape())
    return r


def shown(cmd: str, ran: Ran, lines: list[str]) -> None:
    print(f"$ octo-feather-lane {cmd}  # exit {ran.rc}")  # noqa: T201
    print("\n".join(lines))  # noqa: T201


def merge_ask(s: Scratch) -> None:
    """The demo: `merge-ask 1432 --status STATUS` on head c9c3d0ea reads run RUN's check, not
    skipped run SKIPPED's: its Checks line names check cancelled (its real latest attempt), no
    skipped check."""
    r = replay(s)
    ran = s.run([L, "merge-ask", str(PR), "--status", STATUS], cwd=r, want=1)
    said = [x for x in (ran.out + ran.err).splitlines() if "Checks:" in x] or [ran.out + ran.err]
    shown(f"merge-ask {PR} --status {STATUS}", ran, said)
    assert any(f"Checks: failing on head {H}: check cancelled" in x for x in said), said
    assert not [x for x in said if "skipped" in x], said


def ci_start(s: Scratch) -> None:
    """`ci-start 1432 --wait 0` on head c9c3d0ea reads run RUN's jobs as CI's started run, not
    skipped run SKIPPED's: started, its jobs printed."""
    r = replay(s)
    ran = s.run([L, "ci-start", str(PR), "--wait", "0"], cwd=r, want=0)
    shown(f"ci-start {PR} --wait 0", ran, (ran.out + ran.err).splitlines())
    jobs = [x for x in ran.out.splitlines() if x.startswith("- ")]
    assert jobs == [
        f"- scope success on {H}: {JOB}/{RUN}/job/144750512992",
        f"- check cancelled on {H}: {JOB}/{RUN}/job/144750557100",
    ], ran.out
    assert str(SKIPPED) not in ran.out + ran.err, ran.out + ran.err


if __name__ == "__main__":
    main(merge_ask, ci_start)
