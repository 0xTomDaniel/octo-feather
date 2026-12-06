"""The scenario of tests/gate/kit/test_lane_skipped_duplicate.py, this file its command
(testkit.main): `octo-feather-lane merge-ask` reads a head's runs of a check through
merge_ask.current_runs (scripts/merge_ask.py: the rule, and its other readers, ci-start's among
them) (#1493).

The real case: scratch PR #1504 (lane gh1492, never merged) at its head 753332f0, where run
47553855913 completed success, then the PR, closed and reopened as a draft, left skipped run
47554993751 after it (and skipped run 47553846046 before it, opened as a draft). A newest-run
reader read the skipped one. GitHub's answers on that PR are real gh's, unmodified
(testkit/recordings/skipped-duplicate-1504.json, recorded by testkit/capture.py from
testkit/scenarios/skipped-duplicate-1504.json), replayed as the fake gh's tape. The lane repo
borrows the kit's objects (git alternates) for origin/main at 753332f0's first parent 657f2e09 (on
main, so in every clone), and gets 753332f0, reachable only from refs/pull/1504/head, from
testkit/recordings/skipped-duplicate-1504.bundle (`git bundle create` of 657f2e09..753332f0, the
real commit, offline); a full gate pass recorded there.

- merge_ask: `merge-ask 1504 --status docs/specs/quality.status.json` reads run 47553855913's
  check (success), never skipped.

ci-start has no case here: on a draft PR it marks it ready (gh pr ready, a write) before it reads
any run, and no real answer to that write exists without changing the PR's runs.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, cast

from testkit import ROOT, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPE = ROOT / "tests" / "gate" / "kit" / "testkit" / "recordings" / "skipped-duplicate-1504.json"
PR = 1504
HEAD = "753332f05ef3ce6f32632eec51bbd25c8699fff1"
H = HEAD[:12]
BASE = "657f2e09ebfcc816c64d6c25bc7bc2898aa4132d"  # HEAD's first parent
BUNDLE = TAPE.with_suffix(".bundle")  # HEAD's objects, basis BASE
STATUS = "docs/specs/quality.status.json"


def replay(s: Scratch) -> Path:
    """A scratch repo borrowing the kit's objects for BASE, HEAD from BUNDLE, origin/main at
    BASE, a full pass recorded there; S's gh on the captured tape, unmodified."""
    s.env.pop("HERDR_SESSION", None)
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
    (s.root / "qc").mkdir()
    r = s.root / "repo"
    common = s.run(
        ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"]
    )
    s.run(["git", "init", "-q", "-b", "gh1492-scratch2", str(r)])
    (r / ".git" / "objects" / "info" / "alternates").write_text(common.out + "/objects\n")
    s.git(r, "fetch", "-q", str(BUNDLE), "refs/heads/pr-1504-head")
    got = s.git(r, "rev-parse", "FETCH_HEAD^{commit}").strip()
    assert got == HEAD, f"{BUNDLE.name} holds {got}, not PR #{PR}'s head {H}"
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)
    s.git(r, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather.git")
    s.git(r, "update-ref", "refs/remotes/origin/main", BASE)
    s.git(r, "reset", "-q", "--hard", HEAD)
    s.run([G, "record", "--reason", "replay", "--seconds", "1"], cwd=r)
    s.gh.store("tape.json", cast("list[dict[str, object]]", json.loads(TAPE.read_text())))
    return r


def merge_ask(s: Scratch) -> None:
    """The demo: `merge-ask 1504 --status STATUS` on head 753332f0 reads run 47553855913's
    check, success, not skipped run 47554993751's: its one Checks line asks for the body's line
    (the PR body has none), none names a check skipped, failing or pending."""
    r = replay(s)
    ran = s.run([L, "merge-ask", str(PR), "--status", STATUS], cwd=r, want=1)
    said = (ran.out + ran.err).splitlines()
    print(f"$ octo-feather-lane merge-ask {PR} --status {STATUS}  # exit {ran.rc}")  # noqa: T201
    print("\n".join(said))  # noqa: T201
    checks = [x for x in said if "Checks:" in x]
    assert checks == ["  - Checks: missing; add `Checks: <the head's checks, all passing>`"], checks


if __name__ == "__main__":
    main(merge_ask)
