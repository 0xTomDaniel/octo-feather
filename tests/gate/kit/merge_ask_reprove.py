"""The scenarios of tests/gate/kit/test_merge_ask_reprove.py, this file their command
(testkit.main): `octo-feather-lane merge-ask` fails while a built criterion the lane's own
commits made stale has no result at the judged head, naming it and the changed path, and lists
each that has one as proved again (quality spec #qc-reprove, #acceptance-reprove-missing; #1422).

The real case: kit PR #1372 (gh1370), a lane that builds no criterion, replayed at its merged
head f9fe4bca from a scratch repo borrowing the kit's objects (git alternates), origin/main at
its merge commit's first parent 67fc426d, a full gate pass recorded there. Its one own commit
changed scripts/octo-feather-spec-status, and its PR body names the 7 built criteria that made
stale (STALE below) and says no `just qc` ran. GitHub answers only real gh's recorded answers,
unmodified (testkit/recordings/merge-ask-reprove-1372.json, recorded by testkit/capture.py from
testkit/scenarios/merge-ask-reprove-1372.json).

- stale_no_result: no qc report at the judged head; the demo, `merge-ask 1372 --status
  docs/specs/quality.status.json`, fails naming each of the 7 and the changed path.
- proved_again: a qc report at the judged head passing each of the 7; the ask passes and lists
  them under `Proved again`.
"""

from __future__ import annotations

import json
import re
import subprocess
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPE = ROOT / "tests" / "gate" / "kit" / "testkit" / "recordings" / "merge-ask-reprove-1372.json"
PR = 1372
HEAD = "f9fe4bca56243a63784cc92186104e9205c37540"
BASE = "67fc426d41cda8b2a4b45fe1b91f265a91fdf624"
CHANGED = "scripts/octo-feather-spec-status"
# the 7 the PR body names as made stale by its change to CHANGED
STALE = {
    "issue-lifecycle": [
        "revision-preserve",
        "revision-remove",
        "revision-repeat",
        "revision-invalid",
    ],
    "quality": ["qc-carry", "built-links", "evidence-stale"],
}
NAMED = sorted(f"{spec}#acceptance-{a}" for spec, ids in STALE.items() for a in ids)
GAP = re.compile(
    r"^  - made stale: (\S+) \(changed by this lane: ([^)]*)\): no qc result", re.MULTILINE
)


def replay(s: Scratch) -> Path:
    """A scratch repo borrowing the kit's objects at PR #1372's merged HEAD, origin/main at BASE,
    a full pass recorded there; S's gh on its tape; the qc dir empty."""
    s.env.pop("HERDR_SESSION", None)
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
    (s.root / "qc").mkdir()
    r = s.root / "repo"
    common = s.run(
        ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"]
    )
    s.run(["git", "init", "-q", "-b", "lane", str(r)])
    (r / ".git" / "objects" / "info" / "alternates").write_text(common.out + "/objects\n")
    has = subprocess.run(  # git from PATH
        ["git", "-C", str(r), "cat-file", "-e", f"{HEAD}^{{commit}}"],  # noqa: S607
        check=False,
    )
    assert has.returncode == 0, f"the kit repo lacks PR #{PR}'s head: git fetch origin main"
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)
    s.git(r, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather.git")
    s.git(r, "update-ref", "refs/remotes/origin/main", BASE)
    s.git(r, "reset", "-q", "--hard", HEAD)
    s.run([G, "record", "--reason", "replay", "--seconds", "1"], cwd=r)
    s.gh.store("tape.json", json.loads(TAPE.read_text()))
    return r


def ask(s: Scratch, r: Path, want: int) -> Ran:
    """The demo: `octo-feather-lane merge-ask 1372 --status docs/specs/quality.status.json`, exit
    WANT, the command and its made-stale lines printed."""
    st = "docs/specs/quality.status.json"
    ran = s.run([L, "merge-ask", str(PR), "--status", st], want=want, cwd=r)
    print(f"$ octo-feather-lane merge-ask {PR} --status {st}  # exit {ran.rc}")  # noqa: T201
    shown = [x for x in (ran.out + ran.err).splitlines() if "made stale" in x or x.startswith("- ")]
    print("\n".join(shown)[:4000])  # noqa: T201
    return ran


def stale_no_result(s: Scratch) -> None:
    """PR #1372 with no qc result at its judged head: quality#acceptance-reprove-missing."""
    ran = ask(s, replay(s), want=1)
    assert GAP.findall(ran.err) == [(c, CHANGED) for c in NAMED], ran.err
    assert not ran.out, ran.out


def proved_again(s: Scratch) -> None:
    """PR #1372 with a qc pass at its judged head for each criterion it made stale: passes,
    listing each as proved again."""
    r = replay(s)
    for n, (spec, ids) in enumerate(sorted(STALE.items())):
        results = [
            {
                "id": f"acceptance-{a}",
                "verdict": "pass",
                "evidence": "complete",
                "decision": "the demo's checks",
                "record": f"rec-{a}",
                "head": HEAD,
            }
            for a in ids
        ]
        report = {"head": HEAD, "ids": [x["id"] for x in results], "spec": spec, "results": results}
        (s.root / "qc" / f"{HEAD}-20261203T00000{n}Z-r{n}.json").write_text(json.dumps(report))
    out = ask(s, r, want=0).out.splitlines()
    i = next((k for k, x in enumerate(out) if x.startswith("Proved again")), None)
    assert i is not None, out
    listed: list[str] = []
    for x in out[i + 1 :]:
        if not x.startswith("- "):
            break
        listed.append(x[2:].split(":", 1)[0])
        assert f"changed by this lane: {CHANGED}" in x, x
    assert listed == NAMED, out


if __name__ == "__main__":
    main(stale_no_result, proved_again)
