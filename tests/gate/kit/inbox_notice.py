"""The scenarios of tests/gate/kit/test_inbox_notice.py (its items), this file their command
(testkit.main): a lane's fourth spec call logged with `octo-feather-spec-status call` raises its
notice in the owner's inbox, and `octo-feather-inbox dismiss` takes one out (what each does: their
--help; spec inbox #kinds, #ask-life; issue-lifecycle #gates-call-loudness; issue 1678). Offline
and with no forge: neither command reads GitHub or a pane here, and the testkit's gh records any
call it gets. The day's merge digest made with `octo-feather-lane digest` is a notice too (inbox
#kinds; issue 1789): there gh answers only lane_digest.py's search_missed tape, real gh's recorded
answers (testkit/recordings/lane-digest-search-missed-1641.json), over the kit's real post-merge
record tests/fixtures/post-merge/gh1585.json, unmodified.

The world: testkit/inbox_world.py's World (its docstring). What the tests observe: the
commands' output only.
"""

from __future__ import annotations

import re
import shutil

from testkit import FIXTURES, Scratch, kit, main
from testkit.inbox_world import DIRECTOR, EMPTY, REPO, SPEC, World
from testkit.realcase import recordings

FOURTH = (
    "lane gh98 made more than three spec calls: its fourth, of kind clarifies, on criterion "
    "acceptance-a of x.spec.html: word a 4"
)

KIT_REPO, MISSED_TAPE = "0xTomDaniel/octo-feather", "lane-digest-search-missed-1641"
DIGEST = ["digest", "2026-12-08", "--repo", KIT_REPO]


def digest_listed(s: Scratch) -> None:
    """inbox#acceptance-notice-listed: `octo-feather-lane digest 2026-12-08 --repo <kit>` over the
    recorded day makes its digest (stdout the digest, then its sha256), and on stderr says its
    notice director-1 is in the owner's inbox; `list` then shows it as a notice of the kit's repo
    with nothing to answer, titled with the day, the count merged and the sha256 the digest
    printed, and `show` lists each merged PR's url the digest names as its evidence. The same
    digest made again is the one notice (`is already`), and the owner's dismiss takes it out."""
    w = World(s)
    records = s.root / "xdg" / "octo-feather" / "post-merge"
    records.mkdir()
    shutil.copy(FIXTURES / "post-merge" / "gh1585.json", records)
    s.gh.store("tape.json", recordings(MISSED_TAPE) * 2)
    s.env.pop("GH_REPO", None)
    r = w.show(f"octo-feather-lane {' '.join(DIGEST)}", s.run([kit("octo-feather-lane"), *DIGEST]))
    first, *_, sha = r.out.split("\n")
    assert first.startswith(f"Merge digest 2026-12-08 ({KIT_REPO}, "), r.out
    assert first.endswith("): 4 merged"), r.out
    assert sha.startswith("sha256 "), r.out
    title = f"merge digest of 2026-12-08 ({KIT_REPO}): 4 merged, {sha}"
    assert r.err == f"inbox: notice director-1 is in the owner's inbox: {title}", r.err
    (line,) = w.inbox("list").out.splitlines()
    assert line == f"director-1  notice  {KIT_REPO}  nothing to answer  <1m  {title}", line
    shown = w.inbox("show", "director-1").out.splitlines()
    urls = re.findall(r"https://github\.com/\S+/pull/[0-9]+", r.out)
    assert len(urls) == 4, r.out
    assert [x for x in shown if x.startswith("evidence: ")] == [f"evidence: {u}" for u in urls]
    assert shown[-1] == "nothing to answer; dismiss it: octo-feather-inbox dismiss director-1"
    again = s.run([kit("octo-feather-lane"), *DIGEST])
    assert again.out == r.out, again.out
    assert again.err == f"inbox: notice director-1 is already in the owner's inbox: {title}", (
        again.err
    )
    assert w.inbox("list").out.splitlines() == [line]
    assert w.inbox("dismiss", "director-1").out == "inbox: notice director-1 dismissed"
    assert w.inbox("list").out == EMPTY


def notice_listed(s: Scratch) -> None:
    """inbox#acceptance-notice-listed: a clarifying call raises nothing; a call for a lane with no
    open record is refused, nothing logged; lane gh98's fourth call is logged and the list shows
    one notice naming the lane, the call and the criterion, with nothing to answer
    (issue-lifecycle loudness)."""
    w = World(s)
    r = w.call("gh98", "clarifies", "acceptance-a", "word a 1")
    assert r.out == f"logged: {SPEC.replace('.spec.html', '.calls.jsonl')} (commit it)", r.out
    assert w.inbox("list").out == EMPTY
    for n in (2, 3):
        w.call("gh98", "clarifies", "acceptance-a", f"word a {n}")
    r = w.call("gh97", "weakens", "acceptance-b", "drop b", want=1)
    assert "no open lane gh97" in r.err, r.err
    assert "nothing written" in r.err, r.err
    assert "3 calls (0 weakens" in w.calls()
    assert w.inbox("list").out == EMPTY
    r = w.call("gh98", "clarifies", "acceptance-a", "word a 4")
    assert r.out.splitlines()[1] == f"inbox: notice gh98-1 is in the owner's inbox: {FOURTH}", r.out
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith(f"gh98-1  notice  {REPO}  nothing to answer  "), line
    assert line.endswith(f"  {FOURTH}"), line
    shown = w.inbox("show", "gh98-1").out
    assert shown.endswith("nothing to answer; dismiss it: octo-feather-inbox dismiss gh98-1"), shown
    assert "4 calls (0 weakens" in w.calls()
    assert s.gh.log() == [], s.gh.log()


def notice_dismissed(s: Scratch) -> None:
    """inbox#acceptance-notice-dismissed: with the director's question gh98-1 open and the
    fourth-call notice gh98-2, a dismiss from an agent's pane and a dismiss of the question are
    refused, both still listed; the owner's dismiss of the notice leaves the question alone in the
    list, and a second dismiss is refused."""
    w = World(s)
    w.inbox("raise", "question", "gh98", "Ship it?", env={"HERDR_PANE_ID": DIRECTOR})
    w.fourth()
    r = w.inbox("dismiss", "gh98-2", want=1, env={"OCTO_FEATHER_ROLE": "supervisor"})
    assert "only the owner dismisses a notice" in r.err, r.err
    assert "gh98-2 is still open" in r.err, r.err
    r = w.inbox("dismiss", "gh98-1", want=1)
    assert "not a notice" in r.err, r.err
    assert [x.split("  ")[0] for x in w.inbox("list").out.splitlines()] == ["gh98-1", "gh98-2"]
    assert w.inbox("dismiss", "gh98-2").out == "inbox: notice gh98-2 dismissed"
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-1  question  "), line
    assert line.endswith("  Ship it?"), line
    r = w.inbox("dismiss", "gh98-2", want=1)
    assert "notice gh98-2 is dismissed already" in r.err, r.err
    assert s.gh.log() == [], s.gh.log()


if __name__ == "__main__":
    main(digest_listed, notice_listed, notice_dismissed)
