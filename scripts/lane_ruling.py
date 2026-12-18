#!/usr/bin/env python3
"""lane_ruling: `octo-feather-lane ruling PR HEAD --words TEXT|-` (its HELP below): the director's
written record of a ruling the owner gave in chat, a comment on the lane's issue (spec
issue-lifecycle #gates-tier-ruling; ticket #1619). gh reads the PR and whether HEAD is on it; the
target's tracker skill posts (issue-comment), so any target's tracker takes it, under the inbox's
lock: it answers the lane's open merge ask in the owner's inbox, that ask's subject checked first
(inbox.answer_ruling; issue 1677)."""

from __future__ import annotations

import datetime as dt
import re
import sys
from typing import TYPE_CHECKING

import tracker_calls
from lane_cli import Refuse, director_only, gh, pr_number, pr_view, take_repo
from post_merge import merge_lane, spec_only, take_opt

if TYPE_CHECKING:
    import inbox

SHA = tracker_calls.SHA
NOTHING = "no comment posted"


def words_of(said: str | None) -> str:
    """The owner's words: --words TEXT, or standard input for `-`; none or blank refuses."""
    text = sys.stdin.read() if said == "-" else said
    if text is None or not text.strip():
        msg = (
            "the owner's words are needed: --words TEXT, or --words - with them on standard input; "
            f"{NOTHING}"
        )
        raise Refuse(msg)
    return text.strip("\n")


def on_pr(pr: int, head: str, repo: str | None) -> tuple[str, str]:
    """HEAD's full sha and PR's URL when HEAD is on PR (the PR's head or a commit it is
    reached from: GitHub's compare of HEAD with the PR's head, identical or ahead); refuses naming
    HEAD and PR otherwise, nothing posted."""
    d = pr_view(pr, "headRefOid,url", repo)
    oid, url = str(d["headRefOid"]), str(d["url"])
    where = repo or "{owner}/{repo}"
    out = gh(
        [
            "api",
            f"repos/{where}/compare/{head}...{oid}",
            "--jq",
            '.status + " " + .base_commit.sha',
        ],
        f"head {head} is not shown on PR #{pr} ({url}): GitHub's compare read no commit {head} "
        f"reached from the PR's head {oid[:12]}; check the head and gh auth status; {NOTHING}",
    ).split()
    ok = len(out) == 2 and out[0] in ("identical", "ahead")  # noqa: PLR2004 (status, sha)
    if not ok or not SHA.fullmatch(out[1]):
        said = " ".join(out) or "nothing"
        msg = (
            f"head {head} is not on PR #{pr} ({url}): the PR's head {oid[:12]} is not it and does "
            f"not reach it (GitHub's compare: {said}); {NOTHING}; name a head the owner approved "
            "on this PR"
        )
        raise Refuse(msg)
    return out[1].lower(), url


def cmd_ruling(args: list[str]) -> int:
    """`ruling` (--help): the owner's chat ruling on lane PR at HEAD posted on the lane's issue."""
    at = dt.datetime.now(dt.timezone.utc)  # first: the time the director records it
    args, said = take_opt(args, "--words")
    args, repo = take_repo(args)
    if len(args) != 2 or not SHA.fullmatch(args[1]):  # noqa: PLR2004
        msg = (
            "usage: octo-feather-lane ruling PR HEAD --words TEXT|- [--repo O/R] (the lane's PR, "
            f"the head the owner approved, 7 to 40 hex; got {' '.join(args) or 'nothing'})"
        )
        raise Refuse(msg)
    pr, head = pr_number(args[0]), args[1].lower()
    words = words_of(said)
    director_only("records an owner's ruling", NOTHING)
    lane, rec, spec = merge_lane(pr, NOTHING)
    if spec is not None:  # a spec PR (#1614) has no lane issue: refused as no lane record
        raise Refuse(spec_only(pr, spec, NOTHING))
    own = rec.get("repository")
    if repo and isinstance(own, str) and own and own.lower() != repo.lower():
        msg = (  # its asks carry the record's repository (inbox raise_merge): bound to it
            f"lane {lane}'s record and its asks are in {own}, the ruling names {repo}: rerun with "
            f"--repo {own} or none; {NOTHING}"
        )
        raise Refuse(msg)
    where = repo or (str(own) if isinstance(own, str) else None)
    full, url = on_pr(pr, head, where)
    key = tracker_calls.parent_key(str(rec["issue"]), err=Refuse)
    quoted = "\n".join(f"> {ln}".rstrip() for ln in words.splitlines())
    text = (  # the comment: the PR, the head and the UTC time, then the owner's words quoted
        f"Owner ruling ({at:%Y-%m-%d %H:%M} UTC, to the director), on PR #{pr} ({url}) at head "
        f"{full} (lane {lane}):\n\n{quoted}\n\n"
        "Recorded by the director with `octo-feather-lane ruling`.\n"
    )
    env = {"GH_REPO": where} if where else None
    posted: list[str] = []

    def post() -> str:
        out = tracker_calls.tracker(
            "issue-comment", key, "--body-file", "-", err=Refuse, env=env, stdin=text
        )
        link = out.strip()
        if not re.fullmatch(r"https?://\S+", link):
            msg = f"issue-comment printed {out[:200]!r}, no link: check issue {key} on the tracker"
            raise Refuse(msg)
        posted.append(link)
        done = f"ruling: PR #{pr} at {full[:12]} (lane {lane}) posted on issue {key}"
        print(done, file=sys.stderr)  # noqa: T201
        print(link)  # noqa: T201
        return link

    import inbox  # noqa: PLC0415 (only a ruling that passed its checks answers)

    try:
        r = inbox.answer_ruling(lane, inbox.Valid(pr, full, where or ""), words, post)
    except OSError as e:  # the record unwritable: a ruling posted stands posted
        if not posted:
            msg = f"the inbox record unwritable ({e}); {NOTHING}"
            raise Refuse(msg) from e
        r = inbox.Ruled(posted[0], None, None, str(e))
    answered(r)
    return 0


def answered(r: inbox.Ruled) -> None:
    """The ruling posted: the ask it answered as the owner's words read by the director as merge
    (inbox.answer_ruling: when, and what it records), or why no ask was answered, on stderr; the
    ruling stands posted either way."""
    if r.ask is None or r.notice is None:
        print(f"ruling: no ask answered: {r.none}", file=sys.stderr)  # noqa: T201
        return
    said = (
        f"ruling: ask {r.ask.id} answered: the owner's words, read by the director as merge; "
        f"notice {r.notice.id} raised\nruling: lane {r.ask.lane}'s supervisor "
    )
    said += f"woken ({r.woken})" if r.woken else f"not reached: {r.not_reached}"
    print(said, file=sys.stderr)  # noqa: T201


# This module's chunk of octo-feather-lane --help, joined in lane_cli.HELP_ORDER by help_doc.
HELP = {
    "ruling": """\
  octo-feather-lane ruling PR HEAD --words TEXT|- [--repo O/R]
                                   the director's written record of a ruling the owner
                                   gave in chat on lane PR at HEAD: a comment on the
                                   lane's issue, answering its open tier 3 merge ask;
                                   prints its link

`ruling` (issue 1619; issue-lifecycle #gates-tier-ruling) runs only in the director's pane, as relay
(above): else it refuses, `only the director records an owner's ruling`, no comment posted. The
owner's words: --words TEXT, or --words - and the words on standard input; none or blank refuses.
The open lane record whose `pr` is PR names the lane and its `issue` (merge's rule above); a PR
only a spec PR record matches is refused as no open lane record, `(PR #<n> is spec PR <slug>)`
added, before any gh call; a --repo other than its `repository` (its asks' repository) refuses,
nothing posted. HEAD (7
to 40 hex) must be on PR: `gh pr view PR` reads its head, and GitHub's compare of HEAD with it (`gh
api repos/<repo>/compare/HEAD...<PR head>`, --repo, else the lane record's `repository`, else this
checkout's) reads identical or ahead (HEAD is the PR's head or reached from it); else it refuses
naming HEAD and PR, no comment posted. Then the target's tracker skill's issue-comment posts, on the
tracker key of the record's `issue` (as merge's done step maps it), GH_REPO that repository: `Owner
ruling (<YYYY-MM-DD HH:MM> UTC, to the director), on PR #<n> (<url>) at head <full sha> (lane
<name>):`, the words quoted line by line (`> `), and a line naming this command. It prints the
comment's link alone on stdout (for github-issues,
https://github.com/<owner>/<repo>/issues/<n>#issuecomment-<id>), the link `relay --owner-approved`
and a spec call's `ruling` take, and `ruling: PR #<n> at <sha12> (lane <name>) posted on issue
<key>` on stderr. It posts under the inbox's lock and answers the lane's open tier 3 merge ask for
PR at that head in that repository, as the owner's words read by the director as merge, with this
comment as the answer's (when, and what is recorded: scripts/inbox.py, answer_ruling; inbox
#answering); that ask's subject is checked first, as every answer's (scripts/inbox.py, _holds): the
PR's head moved since the ask, the ask is withdrawn and the ruling refused naming both heads and
the merge-ask rerun, nothing posted; the head unread, refused, the ask still open. Answered: stderr
`ruling: ask <id> answered: the owner's words, read by the director as merge; notice <id>
raised` and `ruling: lane <name>'s supervisor woken (<pane>)` or `not reached: <why>`; else
`ruling: no ask answered: <why>`, the ruling posted the same. Exit 0 posted; 1 refused or bad
arguments, nothing posted.

""",
}
