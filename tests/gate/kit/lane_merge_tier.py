"""The scenarios of tests/gate/kit/test_lane_merge_tier.py (its items), this file their command
(testkit.main): `octo-feather-lane merge-ask` sorts the ask into a tier and prints its block (its
form: octo-feather-lane --help, merge-ask; spec issue-lifecycle #gates-tiers, #gates-tier-relay;
issue #1257), offline: the testkit's gh answers only real gh's recorded answers
(testkit/recordings/merge-tier-1257.json, one tape per scenario), never its store.

The realcase PRs (RealCase, testkit/merge_tier.py): on 0xTomDaniel/octo-feather-realcase (the
standing private test repo), base branch gh1255-1257-base (B: app.py and a status file, criteria a,
b, c planned); PR #1 a lane on gh1255-1257-tier (J changes app.py's line 1, qc's status commit H
builds a and b with PR #1), its clear review verdict on J posted by octo-feather-lane verdict; PR #2
a spec PR on gh1255-1257-spec (S adds the accepted spec and its status file, no criterion claimed),
its clear verdict on S; PR #3 on gh1255-1257-other (X sets app.py's line 1 otherwise: it conflicts
with H). Each tape is one real merge-ask run, the PR body as the scenario names it: tier_one (PR #1,
a complete section, #2 open), spec_pr (PR #2, #1 open), tier_failed (PR #1, `Failed:` listing
demo#acceptance-c with its triage, its fail row added), failing_ask (that body, its Head naming J:
stale), order_waits (PR #1's complete section, #2 and #3 open). The scratch repo rebuilds those
commits byte for byte (GIT_ENV), the full gate pass recorded at J and S as the recording did.

The history cases (History): merged kit PRs replayed at their merged head from a scratch repo
borrowing the kit's objects (git alternates), the base their merge commit's first parent, a full
pass recorded there: #1184, whose section carries two `Owner decision N (...):` lines, and #1248,
the spec PR merged with no `## Merge ask` section (a failing ask). Their merge order reads today's
open PRs on main (the tape) against what this repo's objects hold, so only the tier lines it does
not move are asserted.
"""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main
from testkit.merge_tier import (
    FAILED,
    INCOMPLETE,
    G,
    L,
    RealCase,
    block,
    on_tape,
)

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Ran


def history(s: Scratch, pr: int, head: str, base: str) -> Path:
    """A scratch repo borrowing the kit's objects at merged PR's HEAD, origin/main at BASE (its
    merge commit's first parent), a full pass recorded there; S's gh on PR's tape."""
    s.env.pop("HERDR_SESSION", None)
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
    r = s.root / "repo"
    common = s.run(
        ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"]
    )
    s.run(["git", "init", "-q", "-b", "lane", str(r)])
    (r / ".git" / "objects" / "info" / "alternates").write_text(common.out + "/objects\n")
    has = subprocess.run(  # git from PATH
        ["git", "-C", str(r), "cat-file", "-e", f"{head}^{{commit}}"],  # noqa: S607
        check=False,
    )
    assert has.returncode == 0, f"the kit repo lacks PR #{pr}'s head: git fetch origin main"
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        s.git(r, "config", k, v)
    s.git(r, "update-ref", "refs/remotes/origin/main", base)
    s.git(r, "reset", "-q", "--hard", head)
    s.run([G, "record", "--reason", "replay", "--seconds", "1"], cwd=r)
    on_tape(s, f"history_{pr}")
    return r


def history_ask(s: Scratch, r: Path, pr: int, want: int) -> Ran:
    st = [
        x
        for p in sorted((r / "docs" / "specs").glob("*.status.json"))
        for x in ("--status", str(p.relative_to(r)))
    ]
    return s.run([L, "merge-ask", str(pr), *st], want=want, cwd=r)


def tier_one(s: Scratch) -> None:
    """Realcase PR #1, a complete section, #2 open and setting nothing back:
    issue-lifecycle#acceptance-tier-one (the block: octo-feather-lane --help, merge-ask)."""
    out = RealCase(s).ask("tier_one", 1).out
    assert block(out) == ["Tier: 1", "Waits for: nobody"], out
    lines = out.splitlines()
    assert lines.index("Tier: 1") > lines.index("Failed: none"), out


def tier_failed(s: Scratch) -> None:
    """Realcase PR #1 passing with `Failed:` listing demo#acceptance-c and its triage:
    issue-lifecycle#acceptance-tier-failed (the block: octo-feather-lane --help, merge-ask)."""
    out = RealCase(s).ask("tier_failed", 1).out
    assert block(out) == ["Tier: 3", FAILED, "Waits for: the owner"], out


def order_waits(s: Scratch) -> None:
    """Realcase PR #1's complete section with #3 open, its head conflicting with #1's in app.py:
    issue-lifecycle#acceptance-tier-order-waits (the block: octo-feather-lane --help, merge-ask)."""
    out = RealCase(s).ask("order_waits", 1).out
    why = "PR #3: its head conflicts with this head in app.py"
    assert block(out) == ["Tier: 1", f"Waits for: the director's order ({why})"], out


def spec_pr(s: Scratch) -> None:
    """Realcase PR #2, the accepted spec plus its status file, Built and Failed none, no criterion
    row (the block: octo-feather-lane --help, merge-ask): tier 1. A spec PR has no merge ask now
    (issue-lifecycle #gates-merge, #1826); this is merge-ask's tier on such a PR's files alone.
    """
    out = RealCase(s).ask("spec_pr", 2).out
    assert block(out) == ["Tier: 1", "Waits for: nobody"], out


def failing_ask(s: Scratch) -> None:
    """Realcase PR #1 with Failed listing a criterion and its Head stale: a failing ask and its
    tier block (where a failing ask prints it: octo-feather-lane --help, merge-ask)."""
    r: Ran = RealCase(s).ask("failing_ask", 1, want=1)
    assert not r.out, f"a failing merge ask printed to stdout: {r.out}"
    err = r.err.splitlines()
    i = err.index(INCOMPLETE)
    assert err[i + 1 : i + 4] == ["Tier: 3", FAILED, "Waits for: the owner"], r.err
    assert i < next(k for k, x in enumerate(err) if "merge ask incomplete" in x), r.err


def failing_history(s: Scratch) -> None:
    """Kit PR #1248, the spec PR merged with no `## Merge ask` section: a failing ask, its merge
    order unread (open PR #1246's pinned runs; where a failing ask prints its tier block and whom
    an unread merge order waits for: octo-feather-lane --help, merge-ask)."""
    head, base = (
        "08548de59a78ea1644fab491706bbdef7250de49",
        "7b39556a6f17b02665bf92194b302842a9fe5219",
    )
    r = history_ask(s, history(s, 1248, head, base), 1248, 1)
    assert not r.out, f"a failing merge ask printed to stdout: {r.out}"
    err = r.err.splitlines()
    i = err.index(INCOMPLETE)
    assert err[i + 1] == "Tier: 1", r.err
    # the tape's open PR #1246 pins runs no qa store here holds: a merge-order read that failed
    # (whom an unread merge order waits for: octo-feather-lane --help, merge-ask)
    assert err[i + 2].startswith("Waits for: the director's order ("), r.err
    # read here (its pins), or its head not in this repo's objects (the PR not read): unread both
    assert "PR #1246: its pinned run " in err[i + 2] or "not read: PR #1246 " in err[i + 2], r.err
    assert "`## Merge ask` section: none in the PR body" in r.err, r.err


def owner_decision(s: Scratch) -> None:
    """Kit PR #1184, its section carrying `Owner decision 1 (...): ...` and `Owner decision 2
    (optional): ...` at column 0: issue-lifecycle#acceptance-tier-owner-decision (the block:
    octo-feather-lane --help, merge-ask)."""
    head, base = (
        "e43afc656d1117c7cce58b57f259f42566e9a707",
        "6adc851386f7a846346c37f28c87264e30a3dd3a",
    )
    # it fails since #1422: its own commits made built criteria stale and no qc judged them again
    # (quality spec #qc-reprove); a failing ask prints the same block on stderr
    out = history_ask(s, history(s, 1184, head, base), 1184, 1).err
    assert "made stale: " in out, out
    got = block(out)
    assert got[0] == "Tier: 3", out
    assert got[-1] == "Waits for: the owner", out
    assert len(got) == 4, got
    assert got[1].startswith(
        "- Owner decision 1 (the pre-commit hook, not built; moved from #1183 "
    ), got
    assert got[2].startswith("- Owner decision 2 (optional): #1178 reverted"), got


if __name__ == "__main__":
    main(tier_one, tier_failed, order_waits, spec_pr, failing_ask, failing_history, owner_decision)
