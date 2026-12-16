"""The scenario of tests/gate/kit/test_inbox_review.py (its item), this file its command
(testkit.main): `octo-feather-inbox raise review` and `show` (what each does: `octo-feather-inbox
--help`; spec inbox #kinds, #who-raises, #answering; issue 1679), in inbox_question.py's world:
lane gh98's record naming supervisor zs1:p1, the director at zd1:p1, the testkit's Herdr and gh.
Raising and opening a review ask reads no forge, so no recording is needed.
"""

from __future__ import annotations

from inbox_question import DIRECTOR, REPO, SUPERVISOR, World
from testkit import Scratch, main

LINK = "https://review.example.test/r/inbox-spec"
TITLE = "Review the inbox spec"


def review_link(s: Scratch) -> None:
    """inbox#acceptance-review-link: the review link lane gh98 sends up, raised from a pane other
    than its supervisor's, is refused, nothing raised; raised by its supervisor, it is an approval
    in the owner's inbox that lane gh98 waits on. Opened, it shows the review page's link as the
    place to answer, offers more info, and offers no Accept."""
    w = World(s)
    raise_ = ("raise", "review", "gh98", LINK, TITLE, "--why", "only the owner signs off a spec")
    r = w.inbox(*raise_, want=1, env={"HERDR_PANE_ID": DIRECTOR})
    assert "only lane gh98's supervisor raises its review link" in r.err, r.err
    assert "no review raised" in r.err, r.err
    assert w.inbox("list").out == "inbox: nothing needs the owner"
    r = w.inbox(*raise_, env={"HERDR_PANE_ID": SUPERVISOR})
    want = "inbox: review gh98-1 is in the owner's inbox; who waits: lane gh98's supervisor"
    assert r.out == f"{want} ({SUPERVISOR})", r.out
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith(f"gh98-1  approval  {REPO}  waits: lane gh98's supervisor"), line
    out = w.inbox("show", "gh98-1").out
    lines = out.splitlines()
    assert lines[0] == "ask gh98-1: approval, open", out
    assert f"title: {TITLE}" in lines, out
    assert "why: only the owner signs off a spec" in lines, out
    assert lines[-2:] == [
        f"answer: on the page the link opens, {LINK}",
        "or: more info, octo-feather-inbox answer gh98-1 more-info",
    ], out
    assert "accept" not in out.lower(), out
    assert s.gh.log() == [], s.gh.log()
    assert w.prompts() == [], w.prompts()


if __name__ == "__main__":
    main(review_link)
