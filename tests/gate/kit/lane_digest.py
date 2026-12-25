"""The scenarios of tests/gate/kit/test_lane_digest.py (its items), this file their command
(testkit.main): `octo-feather-lane merge` and `octo-feather-lane digest` (what each does:
`octo-feather-lane --help`, merge, digest; issue-lifecycle #gates-digest,
#acceptance-merge-digest; issue 1339), offline, gh answering only real gh's recorded answers.

The real case (testkit.realcase DIGEST, lane gh1337's recording, #1339): on
0xTomDaniel/octo-feather-realcase, on 2026-11-28, from a scratch world as RealCase builds, lane
gh49 (parent issue 49) merged PR #51 (one file, tier 1) and then lane gh50 (issue 50) merged PR
#52 (one file and one call of kind clarifies appended to docs/specs/gh1337-demo.calls.jsonl,
tier 2), each through `octo-feather-lane merge` as its own supervisor; then PR #53 was merged
with plain `gh pr merge`, outside the merge command; then `digest 2026-11-28 --repo <it>` ran.
Every gh call recorded, unmodified: lane-merge-digest-51.json, lane-merge-digest-52.json,
lane-digest-1339.json; the git objects realcase-gh1337.bundle. GitHub's main moved at each real
merge; the fake gh's merge moves no git, so origin.git's main is set where GitHub's stood (the
merge commit the tape's step 1 read names) before each merge, the director's checkout having
fetched it last before the first (its origin/main the first merge's parent), as in the run.

The due days (issue 1340): the same recordings replayed, a merge of 2026-11-28 now one of the past.
Time is the one thing moved: testkit.clock sets the commands' now, lane gh49's merge on
2026-11-28 at PR #51's real mergedAt, everything after it on the next day, 2026-11-29 08:00Z.
PR #52, merged by the merge command in the first scenario, is in the second one of the merges
made outside it (its tape replayed only for the last merge). A digest the scenario asks for
again replays the digest's recordings again, as GitHub answers the same reads the same.

  due_from_merge  lane gh49's merge (2026-11-28) tells the director no digest: today is never
           due. Lane gh50's merge the next day tells the director (w9:p99), once, `merge digest
           due for 2026-11-28: octo-feather-lane digest --repo <realcase>, send its text to the
           owner, then octo-feather-lane digest --repo <realcase> --sent <sha12>`, the merge
           printing `director told (w9:p99): <it>`; gh asked only the merges' recorded calls.
  due_until_sent  beside a real kit post-merge record of 2026-11-24 written before records held
           an ask (tests/fixtures/post-merge/gh1224.json, unmodified), lane gh49 merges on
           2026-11-28. Next day: `start` from the director's pane prints the due line for
           2026-11-28 alone, first (its usage refusal after it, no gh call); `digest --repo
           <realcase>` prints the digest of 2026-11-28 alone (2026-11-24 before the first ask,
           2026-11-29 today), then `sha256 <12 hex>`, the sha256 of the text above it, asking
           gh only the digest's reads (the day's, then the prior counts').
  sent_recorded  the same world and day: `digest --repo <realcase> --sent <sha12>` (the sha12
           due_until_sent's digest prints) from lane gh49's supervisor's pane: refused, `only the
           director records a digest sent`, nothing recorded, no gh call; from the director's pane
           with another sha: refused naming both, nothing recorded; with the printed sha: exit 0,
           the director log's last line {"at", "kind": "digest", "repo", "days": ["2026-11-28"],
           "prs": [51, 52, 53], "sha256", "sent": true}. Then `start` prints no due line and
           `digest` prints `No merge digest due`, neither with a gh call.
  sent_merge_quiet  the same world, lane gh49 merging on 2026-11-28; next day the director's
           `digest --repo <realcase> --sent <sha12>` (the sha12 due_until_sent's digest prints)
           records it sent, and lane gh50's merge of PR #52 then tells the director no digest
           (due_from_merge's same merge, nothing sent, tells it).
  due_until_sent, sent_recorded and sent_merge_quiet were one scenario, split so each item keeps
  to the CPU budget (issue 1523, quality #acceptance-test-cpu-budget): each pays lane gh49's merge.

The merge search missed (#1641, seen in #1629): the kit's own PR #1620 merged 2026-12-08T19:36:48Z
through `merge`, and GitHub's search index never got it. Its tape, lane-digest-search-missed-1641
(testkit/scenarios/ its scenario, captured read-only from 0xTomDaniel/octo-feather on 2026-12-09):
the day's search answer, which omits #1620, the read of #1620 by number, the prior reads. Its
post-merge record (tests/fixtures/post-merge/gh1585.json, the kit's real record, unmodified: step
1 ok on 2026-12-08, no ask, as gh errored on that merge) is the scratch state.

  search_missed  `digest 2026-12-08 --repo 0xTomDaniel/octo-feather` asks gh exactly the tape's
           calls, #1620 read by number after the search, and prints the day's four merges in
           merge order, #1620 among them with `tier not recorded: its merge record holds no ask`.
"""

from __future__ import annotations

import json
import shutil
import sys
from typing import TYPE_CHECKING, cast

from testkit import (
    FIXTURES,
    Scratch,
    clock,
    detached,
    fixture,
    kit,
    kit_locked,
    main,
    reflector,
    routine,
    systemd_run,
)
from testkit.realcase import REALCASE, Case, RealCase, merged_view, recorded, recordings

if TYPE_CHECKING:
    from testkit import Ran

DIGEST = Case("realcase-gh1337", "lane-merge-digest-51", 51, "gh49", "gh50")
TAPE_B, TAPE_DAY, PR_B = "lane-merge-digest-52", "lane-digest-1339", 52
# The digest's prior reads (issue 1491): the realcase default branch's docs/specs listing and each
# status file, recorded apart (testkit/scenarios/realcase-prior-1491.json), read after the
# day's reads.
TAPE_PRIOR = "realcase-prior-1491"
DAY = "2026-11-28"
CALLS = "docs/specs/gh1337-demo.calls.jsonl"
LIST = (
    f"pr list --state merged --base main --search merged:2026-11-27..2026-11-29 --limit 1000 "
    f"--json number,title,url,mergedAt,mergeCommit,headRefOid -R {REALCASE}"
)


def merge_commit(tape: str, pr: int) -> str:
    """The merge commit step 1's recorded read of merged PR names."""
    return json.loads(recorded(tape, merged_view(pr)))["mergeCommit"]["oid"]


def head(tape: str, pr: int) -> str:
    """The head the merge guard's recorded first read of PR names."""
    return json.loads(recorded(tape, f"pr view {pr} --json state,headRefOid -R {REALCASE}"))[
        "headRefOid"
    ]


# The worked examples (tests/fixtures/merge-digest/README.md): the due digest's text, and its
# sha256 as sha256sum gave it for that file.
DUE_SHA = "454a381b46abc5c02d6a84c571dbc48e88e1dc138d7eb240b68d6719a41185ad"


def worked(name: str) -> str:
    """The worked example digest text tests/fixtures/merge-digest/2026-11-28-NAME.txt."""
    return fixture(f"merge-digest/2026-11-28-{name}.txt").removesuffix("\n")


NEXT_DAY = "2026-11-29T08:00:00Z"
DIRECTOR = {"HERDR_PANE_ID": "w9:p99", "HERDR_WORKSPACE_ID": "w9"}
B = {"HERDR_PANE_ID": "zt2:p1", "HERDR_WORKSPACE_ID": "zt2"}  # lane gh50's supervisor
DUE = (
    f"merge digest due for {DAY}: octo-feather-lane digest --repo {REALCASE}, send its text to "
    f"the owner, then octo-feather-lane digest --repo {REALCASE} --sent <sha12>"
)


def world(s: Scratch, *tapes: str) -> RealCase:
    """The real case's world (the module docstring), gh answering from TAPES."""
    w = RealCase(s, *tapes, case=DIGEST)
    systemd_run(s)  # each merge's detached routine runs in a unit of the stand-in's
    # each merge's CI wait reads GitHub afresh (its recorded run list), never the shared answer
    # the first merge left: the call log is the tapes' (scripts/ci_wait.py, the poll interval)
    s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"
    with (w.lanes / f"{DIGEST.other}.toml").open("a") as f:
        f.write(f"pr = {PR_B}\n")  # lane gh50's PR, as its supervisor recorded it
    return w


def merge_a(s: Scratch, w: RealCase) -> None:
    """Lane gh49's `merge 51` from the director's checkout as its supervisor, main where it
    stood."""
    m1 = merge_commit(DIGEST.tape, DIGEST.pr)
    s.git(w.checkout, "update-ref", "refs/remotes/origin/main", f"{m1}^1")
    s.git(w.origin, "update-ref", "refs/heads/main", m1)
    routine(
        s,
        w.lane("merge", str(DIGEST.pr), head(DIGEST.tape, DIGEST.pr)[:12], "--repo", REALCASE).out,
    )


def merge_b(s: Scratch, w: RealCase) -> Ran:
    """Lane gh50's `merge 52` from the director's checkout as its supervisor."""
    s.git(w.origin, "update-ref", "refs/heads/main", merge_commit(TAPE_B, PR_B))
    lane_b = ["merge", str(PR_B), head(TAPE_B, PR_B)[:12], "--repo", REALCASE]
    r = s.run([kit("octo-feather-lane"), *lane_b], cwd=w.checkout, env=B)
    return shown(detached(s, lane_b, r), lane_b)


def digest_told(w: RealCase) -> list[str]:
    return [x for x in w.told() if "merge digest due" in x]


def merged_at(pr: int) -> str:
    """PR's real mergedAt, as the recorded digest's list of merged PRs names it."""
    return next(p["mergedAt"] for p in json.loads(recorded(TAPE_DAY, LIST)) if p["number"] == pr)


def due_from_merge(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-digest, the merge edge (the module docstring)."""
    w = world(s, DIGEST.tape, TAPE_B)
    clock(s, merged_at(51))
    merge_a(s, w)
    assert digest_told(w) == [], w.told()
    clock(s, NEXT_DAY)
    r = merge_b(s, w)
    assert digest_told(w) == [f"w9:p99\t{DUE}"], w.told()
    assert f"director told (w9:p99): {DUE}" in r.out.split("\n"), r.out
    merges = [str(x["request"]) for t in (DIGEST.tape, TAPE_B) for x in recordings(t)]
    assert s.gh.log() == merges, f"gh calls, want the recorded merges': {s.gh.log()}"


def day_after(s: Scratch, *tapes: str) -> tuple[RealCase, dict[str, str]]:
    """The world (gh answering from TAPES) beside the 2026-11-24 post-merge record, lane gh49
    merged on 2026-11-28, now the next day; a scratch kit install at its origin's main with its
    lock; the world and the director's start environment."""
    w = world(s, *tapes)
    (w.top / "post-merge").mkdir()
    shutil.copy(FIXTURES / "post-merge" / "gh1224.json", w.top / "post-merge")
    clock(s, merged_at(51))
    merge_a(s, w)
    clock(s, NEXT_DAY)
    kit_origin, kit_clone = s.root / "kit-origin.git", s.root / "kit-install"
    s.run(["git", "init", "-q", "--bare", str(kit_origin)])
    s.run(["git", "clone", "-q", str(kit_origin), str(kit_clone)])
    kit_locked(s, kit_clone)
    s.git(kit_clone, "commit", "-q", "-m", "kit")
    s.git(kit_clone, "push", "-q", "origin", "HEAD:main")
    s.git(kit_clone, "fetch", "-q", "origin")
    return w, {**DIRECTOR, "OCTO_FEATHER_KIT_INSTALL": str(kit_clone)}


def due_until_sent(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-digest, the start edge and `digest` with no DAY (the
    module docstring)."""
    w, start = day_after(s, DIGEST.tape, TAPE_DAY, TAPE_PRIOR)
    calls = len(s.gh.log())
    r = shown(s.run([kit("octo-feather-lane"), "start"], want=1, env=start), ["start"])
    due = DUE.replace(f" --repo {REALCASE}", "")
    assert r.out == due, r.out
    assert "usage: octo-feather-lane start" in r.err, r.err
    assert len(s.gh.log()) == calls, s.gh.log()[calls:]

    r = w.lane("digest", "--repo", REALCASE)
    sha = DUE_SHA[:12]
    assert r.out == f"{worked('due')}\n\nsha256 {sha}", r.out
    reads = [str(x["request"]) for t in (TAPE_DAY, TAPE_PRIOR) for x in recordings(t)]
    assert s.gh.log()[calls:] == reads, s.gh.log()


def sent_recorded(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-digest, `digest --sent` and the start edge once sent
    (the module docstring)."""
    w, start = day_after(s, DIGEST.tape, *[TAPE_DAY, TAPE_PRIOR] * 2)
    log = w.top / "director.handoffs.jsonl"
    sha = DUE_SHA[:12]  # what due_until_sent's digest prints
    before = log.read_text()

    sent = ["digest", "--repo", REALCASE, "--sent", sha]
    no = w.lane(*sent, want=1)
    assert "only the director records a digest sent" in no.err, no.err
    other = "0" * 12 if sha != "0" * 12 else "1" * 12
    off = shown(s.run([kit("octo-feather-lane"), *sent[:-1], other], want=1, env=DIRECTOR), sent)
    assert f"--sent {other} is not the digest of {DAY}" in off.err, off.err
    assert f"(sha256 {sha})" in off.err, off.err
    assert log.read_text() == before, log.read_text()[len(before) :]
    ok = shown(s.run([kit("octo-feather-lane"), *sent], env=DIRECTOR), sent)
    assert ok.out.startswith(f"recorded sent: merge digest of {DAY}, sha256 {sha}"), ok.out
    line = json.loads(log.read_text().splitlines()[-1])
    assert line.pop("at").startswith("2026-11-29T"), line
    want = {"kind": "digest", "repo": REALCASE, "days": [DAY], "prs": [51, 52, 53]}
    assert line == want | {"sha256": DUE_SHA, "sent": True}, line

    calls = len(s.gh.log())
    r = shown(s.run([kit("octo-feather-lane"), "start"], want=1, env=start), ["start"])
    assert r.out == "", r.out
    r = w.lane("digest", "--repo", REALCASE)
    assert r.out.startswith("No merge digest due"), r.out
    assert len(s.gh.log()) == calls, s.gh.log()[calls:]


def sent_merge_quiet(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-digest, the merge edge once sent (the module docstring)."""
    w = world(s, DIGEST.tape, TAPE_DAY, TAPE_PRIOR, TAPE_B)
    (w.top / "post-merge").mkdir()
    shutil.copy(FIXTURES / "post-merge" / "gh1224.json", w.top / "post-merge")
    clock(s, merged_at(51))
    merge_a(s, w)
    clock(s, NEXT_DAY)
    sent = ["digest", "--repo", REALCASE, "--sent", DUE_SHA[:12]]
    ok = shown(s.run([kit("octo-feather-lane"), *sent], env=DIRECTOR), sent)
    assert ok.out.startswith(f"recorded sent: merge digest of {DAY}, sha256 {DUE_SHA[:12]}"), ok.out
    merge_b(s, w)
    assert digest_told(w) == [], w.told()


def digest_lists_the_day(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-digest on the real case (the module docstring; the
    ticket's demo, its commands and output printed): lane gh49's `merge 51` and lane gh50's
    `merge 52`, each from the director's checkout as its own supervisor, ask gh exactly the
    recorded runs' calls (the merge adds no gh call to record its ask) and exit 0. Then
    `digest 2026-11-28 --repo <realcase>` asks gh only the recorded digest's two reads (the
    default branch, the merged PRs of the search window), no merge ask check rerun for any PR,
    and prints #51 (tier 1), #52 (tier 2, its one clarifying call as the bundle's merged main
    holds it) and #53 (merged outside the merge command, no recorded ask) in merge order, each
    in the form `octo-feather-lane --help`, digest, gives. Exit 0."""
    w = world(s, DIGEST.tape, TAPE_B, TAPE_DAY, TAPE_PRIOR)
    m2 = merge_commit(TAPE_B, PR_B)
    merge_a(s, w)
    merge_b(s, w)
    merges = [str(x["request"]) for t in (DIGEST.tape, TAPE_B) for x in recordings(t)]
    assert s.gh.log() == merges, f"gh calls, want the recorded merges': {s.gh.log()}"

    r = w.lane("digest", DAY, "--repo", REALCASE)
    day = [str(x["request"]) for t in (TAPE_DAY, TAPE_PRIOR) for x in recordings(t)]
    assert s.gh.log() == merges + day, f"the digest's gh calls: {s.gh.log()[len(merges) :]}"
    prs = {p["number"]: p for p in json.loads(recorded(TAPE_DAY, LIST))}
    assert sorted(prs) == [51, 52, 53], sorted(prs)

    def one(n: int, what: str) -> str:
        p = prs[n]
        return f"#{n} {p['title']} ({what}, merged {p['mergedAt'][11:16]}Z) {p['url']}"

    call = json.loads(s.git(w.checkout, "show", f"{m2}:{CALLS}"))
    p53 = prs[53]
    want = [
        f"Merge digest {DAY} ({REALCASE}, merged in [{DAY} 00:00Z, 2026-11-29 00:00Z)): 3 merged",
        "",
        one(51, "tier 1"),
        "",
        one(52, "tier 2"),
        f"  merged {prs[52]['mergedAt']}, head {head(TAPE_B, PR_B)}, merge {m2}",
        "  Tier: 2",
        f"  - spec call gh1337-demo {call['at']} clarifies {', '.join(call['anchors'])}",
        "  Waits for: nobody",
        "  allowed: by its tier, waiting for nobody",
        f"  spec call gh1337-demo clarifies at {call['at']} (lane {call['lane']})",
        f"    anchors: {', '.join(call['anchors'])}",
        f"    criteria: {', '.join(call['criteria'])}",
        f"    what: {call['what']}",
        f"    why: {call['why']}",
        f"    evidence: {call['evidence']}",
        f"    role: {call['role']}",
        "    ruling: none",
        "",
        (
            f"#53 {p53['title']} (tier not recorded: no merge record) {p53['url']}, merge "
            f"{p53['mergeCommit']['oid']}"
        ),
        "",
        (
            f"Prior criteria on the default branch ({REALCASE}, docs/specs/*.status.json; neither "
            "owed nor proven):"
        ),
        "  gh1491-prior-a: 2 prior",  # the recording: realcase PR #78's two specs with prior rows
        "  gh1491-prior-b: 1 prior",
        "  total: 3 prior in 2 of 6 specs",  # its 6 status files
        "",
        (f"Criteria stale by model on the default branch ({REALCASE}, docs/specs/*.status.json):"),
        "  none",  # no row of those 6 is stale by model
    ]
    text = "\n".join(want)
    assert text == worked("day"), r.out
    assert r.out == f"{text}\n\nsha256 7e59e8749075", r.out


KIT_REPO, TAPE_MISSED, MISSED = "0xTomDaniel/octo-feather", "lane-digest-search-missed-1641", 1620


def search_missed(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-digest, a merge the search missed (the module docstring)."""
    top = reflector(s)
    (top / "post-merge").mkdir()
    shutil.copy(FIXTURES / "post-merge" / "gh1585.json", top / "post-merge")
    tape = recordings(TAPE_MISSED)
    s.gh.store("tape.json", tape)
    s.env.pop("GH_REPO", None)
    args = ["digest", "2026-12-08", "--repo", KIT_REPO]
    r = shown(s.run([kit("octo-feather-lane"), *args]), args)
    assert s.gh.log() == [str(x["request"]) for x in tape], s.gh.log()
    listed = json.loads(str(tape[1]["out"]))
    assert MISSED not in [p["number"] for p in listed], "the search answer lists #1620"
    one = json.loads(str(tape[2]["out"]))
    day = [p for p in [*listed, one] if p["mergedAt"].startswith("2026-12-08")]
    day.sort(key=lambda p: p["mergedAt"])
    assert [p["number"] for p in day] == [1475, 1606, 1575, MISSED], day

    def line(p: dict[str, object]) -> str:
        why = "its merge record holds no ask" if p["number"] == MISSED else "no merge record"
        merge = cast("dict[str, str]", p["mergeCommit"])["oid"]
        return f"#{p['number']} {p['title']} (tier not recorded: {why}) {p['url']}, merge {merge}"

    span = "merged in [2026-12-08 00:00Z, 2026-12-09 00:00Z)"
    want = [f"Merge digest 2026-12-08 ({KIT_REPO}, {span}): 4 merged"]
    for p in day:
        want += ["", line(p)]
    got = r.out.split("\n")
    assert got[: len(want)] == want, r.out
    assert got[len(want) + 1].startswith("Prior criteria on the default branch"), r.out


def shown(r: Ran, args: list[str]) -> Ran:
    """R printed as RealCase.lane prints its command (the demo's)."""
    sys.stdout.write(
        f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}".rstrip() + "\n"
    )
    return r


if __name__ == "__main__":
    main(
        digest_lists_the_day,
        due_from_merge,
        due_until_sent,
        sent_recorded,
        sent_merge_quiet,
        search_missed,
    )
