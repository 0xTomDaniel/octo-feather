#!/usr/bin/env python3
"""ci_wait: how the kit waits for CI, its one owner (issue #1533, ticket #1536): post-merge's step 2
(scripts/post_merge.py) and `octo-feather-lane ci-wait`, the wait supervisors and the director run
for a PR's CI (herdr-comms, Send a message; the github-pr skill). Imported by post_merge and by
scripts/octo-feather-lane (`ci-wait`); how a command finds it: scripts/correction_lanes.py's
docstring. Standard library only (AGENTS.md Rules, kit scripts).

The route: one shared answer per repo for every waiter on the box (post-merge, supervisors, the
director): $XDG_STATE_HOME/octo-feather/ci-wait/<owner>__<name>.json, the repo's newest PAGE runs
on all branches (`gh run list --limit 100 --json SHARED -R O/R`), read under its flock (the
kit's lock pattern, scripts/slot_queue.py) and refreshed only when older than INTERVAL seconds,
by whichever waiter takes the lock; the others read the file. It is box-wide, not per Herdr
session ($(octo-feather-state)): every session on the box spends the one account's limit. A
rate-limited refresh records the reset GitHub names there once, and every waiter tells it and
sleeps until then. Never `gh run watch`, no daemon: the first waiter due refreshes.

Measured on #1533 (comment 7461498364, gh 2.102.0, GH_DEBUG=api, one 60 s watch of a live run):
`gh run watch` polls every 3 s with four REST core calls a poll and one more per completed job
(actions/runs/ID, actions/workflows/ID, runs/ID/jobs, check-runs/JOB/annotations), 67 core calls
a minute, about 4,000 an hour for one watcher, 80% of the 5,000 core limit alone. `gh run list` is
two core calls (actions/runs, actions/workflows for the names), no GraphQL. Shared, any number of
waiters on one repo for an hour: (3600 / 60) x 2 = 120 core calls, 2.4% of 5,000; seven lanes on
seven different repos 840, 16.8%; GraphQL 0 a poll (ci-wait's one `gh pr view`, and `gh repo
view` when no --repo, at start: 1 point each). Beaten: each waiter polling its own commit (7 x 60
x 2 = 840 on one repo, growing with waiters); `gh run watch --interval 60` (at least 4 calls a
poll a waiter, more per job: 1,680, 34%, for seven); one GraphQL statusCheckRollup query a poll
a waiter (420 points, 8.4% of GraphQL, a hand-written query, no run ids or workflow names, which
post-merge's rules key on); GitHub notifying the box (a webhook receiver: admin on every target
repo, a public endpoint, a long-running service, heavy where one shared poll is 2.4%); gh's own
event route, `gh event listen` (gh 2.105.0, 2026-11-18, preview: a pull request's check-suite
events by server-sent events, no polling), not in this box's gh 2.102.0, a preview, and PR-only:
post-merge waits on push runs of the base, which it does not cover.

Coverage: the busiest hour of 0xTomDaniel/octo-feather's last 1,000 runs (2026-11-06 to 12-06)
created 18 runs, the busiest 6 h 65, the busiest day 98 (#1536): a page of 100 holds every run
created in the last 6 h at that peak, and CI runs last minutes (15 min at the 95th percentile). A
waiter whose commit has no run in a full page reads its own commit's list
(`gh run list --commit`, 2 calls) for that poll: a waited run never falls off the page unseen. In
a page not full, no run is no run yet.

Interface:

    interval() -> int   seconds between polls: OCTO_FEATHER_CI_INTERVAL (whole seconds), else
        INTERVAL; a box sharing its account's limit with more waiters sets it longer
    gh(args, fix, *, err) -> str   tracker_calls.gh's answer; a rate-limited one (RATE) is told on
        stderr with the reset GitHub names (`gh api rate_limit`, which GitHub never counts) and
        waited out, then the call is made again; any other failure raises ERR as tracker_calls.gh
    shared(repo, fix, *, err) -> list[dict[str, str]]   the repo's shared answer (above)
    runs(sha, repo, event, fix, *, err) -> list[dict[str, str]]   the runs on commit SHA (of
        EVENT when given), each FIELDS field as text (a null as ""), from the shared answer
        (Coverage above); REPO None: this directory's repo
    settled(runs, read) -> list[dict[str, str]]   RUNS once every one reads completed, READ
        (a fresh list) called every interval() seconds until then
    cmd_ci_wait(args) -> int   octo-feather-lane ci-wait (HELP)
"""

import datetime as dt
import fcntl
import functools
import json
import os
import re
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

import lane_cli
import tracker_calls
from lane_cli import Refuse, pr_number, take_repo

INTERVAL = 60  # seconds between polls: the arithmetic above
FIELDS = "databaseId,status,conclusion,workflowName,url"
SHARED = FIELDS + ",headSha,event"  # the shared answer's fields: a waiter finds its commit's runs
PAGE = 100  # runs in the shared answer: one REST page (gh run list --limit 100), coverage above
# gh's words when GitHub refuses for a limit: REST `API rate limit exceeded`, GraphQL `API rate
# limit already exceeded`, `You have exceeded a secondary rate limit`
RATE = re.compile(r"rate limit (already )?exceeded|exceeded a secondary rate limit", re.IGNORECASE)
GREEN = ("success", "skipped", "neutral")
# malformed gh data: a refusal naming the fix, never a traceback (as scripts/ci_start.py types it)
no_traceback = cast("Callable[[Any], Callable[[list[str]], int]]", lane_cli.no_traceback)


class _Failed(Exception):  # noqa: N818 (tracker_calls.gh's refusal, as post_merge.Refused)
    """tracker_calls.gh's refusal, read here before it becomes the caller's ERR."""


def interval() -> int:
    raw = os.environ.get("OCTO_FEATHER_CI_INTERVAL", "")
    return int(raw) if raw.isdigit() else INTERVAL


def gh(args: list[str], fix: str, *, err: type[Exception]) -> str:
    while True:
        try:
            return tracker_calls.gh(args, fix, err=_Failed)
        except _Failed as e:
            if not RATE.search(str(e)):
                raise err(str(e)) from e
        _hold(*_limit(), args)


def _limit() -> tuple[float, str]:
    """(when the limit GitHub refused for resets, as epoch seconds; why, as told), read from `gh
    api rate_limit`, which GitHub never counts; a secondary limit: interval() from now."""
    until = time.time() + interval()
    try:
        res = json.loads(tracker_calls.gh(["api", "rate_limit"], "", err=_Failed))["resources"]
        spent = {k: res[k] for k in ("core", "graphql") if res[k]["remaining"] == 0}
    except (_Failed, ValueError, KeyError, TypeError, AttributeError) as e:
        return until, f"gh api rate_limit unread ({e})"
    if not spent:
        return until, "no hourly limit at 0 (gh api rate_limit): a secondary limit"
    name, at = max(spent.items(), key=lambda kv: int(kv[1]["reset"]))
    reset = dt.datetime.fromtimestamp(int(at["reset"]), dt.timezone.utc)
    when = reset.strftime("%Y-%m-%dT%H:%M:%SZ")
    return reset.timestamp(), f"{name} 0 of {at['limit']} left until {when} (gh api rate_limit)"


def _hold(until: float, why: str, args: list[str]) -> None:
    """Tell the limit and its reset on stderr, then sleep until it."""
    wait = max(0.0, until - time.time())
    call = f"`gh {' '.join(args[:3])}`"
    told = f"gh rate-limited: {why}; waiting {wait:.0f}s, then {call} again"
    print(told, file=sys.stderr, flush=True)  # noqa: T201 (told as it happens, the wait long)
    time.sleep(wait)


def _rows(out: str, fields: str, *, err: type[Exception]) -> list[dict[str, str]]:
    """gh run list's JSON OUT, each of FIELDS as text (a null as ""); ERR when it is no list."""
    raw: object = json.loads(out)
    names = fields.split(",")
    listed: list[dict[str, str]] = []
    for x in cast("list[object]", raw) if isinstance(raw, list) else [None]:
        if not isinstance(x, dict) or any(f not in x for f in names):
            msg = (
                f"gh run list printed no run list ({out[:100]!r}): check the gh on PATH "
                "(gh --version)"
            )
            raise err(msg)
        r = cast("dict[str, object]", x)
        listed.append({f: "" if r[f] is None else str(r[f]) for f in names})
    return listed


@functools.cache
def _this_repo() -> str:
    """This directory's repo as gh resolves it (one GraphQL point a process)."""
    fix = "run in the target repo's checkout or pass --repo O/R, and check gh auth status"
    out = gh(["repo", "view", "--json", "nameWithOwner"], fix, err=_Failed)
    return str(json.loads(out)["nameWithOwner"])


def shared(repo: str, fix: str, *, err: type[Exception]) -> list[dict[str, str]]:
    """The repo's newest PAGE runs, all branches (SHARED fields), from the box's one shared
    answer (module docstring): read under its flock, refreshed by this caller only when older
    than interval(); a rate-limited refresh records the reset there for every waiter, each telling
    it and sleeping until then."""
    home = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")
    path = home / "octo-feather" / "ci-wait" / f"{repo.replace('/', '__')}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    args = ["run", "list", "--limit", str(PAGE), "--json", SHARED, "-R", repo]
    while True:
        with path.with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                d = cast("dict[str, Any]", json.loads(path.read_text(encoding="utf-8")))
            except (FileNotFoundError, ValueError):
                d = {}
            now = time.time()
            if float(d.get("limited_until") or 0) > now:
                held = float(d["limited_until"]), str(d["why"])
            elif now - float(d.get("at") or 0) < interval() and "runs" in d:
                return cast("list[dict[str, str]]", d["runs"])
            else:
                try:
                    rows = _rows(tracker_calls.gh(args, fix, err=_Failed), SHARED, err=err)
                except _Failed as e:
                    if not RATE.search(str(e)):
                        raise err(str(e)) from e
                    held = _limit()
                    d |= {"limited_until": held[0], "why": held[1]}
                    path.write_text(json.dumps(d), encoding="utf-8")
                else:
                    path.write_text(json.dumps({"at": now, "runs": rows}), encoding="utf-8")
                    return rows
        _hold(*held, args)


def runs(
    sha: str, repo: str | None, event: str | None, fix: str, *, err: type[Exception]
) -> list[dict[str, str]]:
    """The runs on commit SHA (of EVENT when given), FIELDS each, from the shared answer; none
    there while it holds a full page (older runs may lie past it): this commit's own list."""
    try:
        name = repo or _this_repo()
    except _Failed as e:
        raise err(str(e)) from e
    page = shared(name, fix, err=err)
    mine = [x for x in page if x["headSha"] == sha and event in (None, x["event"])]
    if not mine and len(page) >= PAGE:
        own = ["run", "list", "--commit", sha, *(["--event", event] if event else [])]
        return _rows(gh([*own, "--json", FIELDS, "-R", name], fix, err=err), FIELDS, err=err)
    keep = FIELDS.split(",")
    return [{f: x[f] for f in keep} for x in sorted(mine, key=lambda x: int(x["databaseId"]))]


def settled(
    runs: list[dict[str, str]], read: Callable[[], list[dict[str, str]]]
) -> list[dict[str, str]]:
    while any(x["status"] != "completed" for x in runs):
        time.sleep(interval())
        runs = read()
    return runs


@no_traceback
def cmd_ci_wait(args: list[str]) -> int:
    """octo-feather-lane ci-wait PR [--wait SECONDS] [--repo O/R] (HELP)."""
    args, repo = take_repo(args)
    wait = 300
    if "--wait" in args:
        i = args.index("--wait")
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            msg = "--wait needs whole seconds"
            raise Refuse(msg)
        wait, args = int(args[i + 1]), args[:i] + args[i + 2 :]
    if len(args) != 1:
        msg = (
            "usage: octo-feather-lane ci-wait PR [--wait SECONDS] [--repo O/R] "
            f"(got {' '.join(args) or 'nothing'})"
        )
        raise Refuse(msg)
    pr, r = pr_number(args[0]), ["-R", repo] if repo else []
    fix = f"check PR #{pr} exists in {repo or 'this repo'}, and gh auth status, then rerun"
    out = gh(["pr", "view", str(pr), "--json", "headRefOid", *r], fix, err=Refuse)
    head = str(json.loads(out)["headRefOid"])
    h, deadline = head[:12], time.monotonic() + wait

    def latest() -> list[dict[str, str]]:
        """The newest run of each workflow on the head (a rerun or a later event replaces one)."""
        by: dict[str, dict[str, str]] = {}
        for x in runs(head, repo, None, fix, err=Refuse):
            if x["workflowName"] not in by or int(x["databaseId"]) > int(
                by[x["workflowName"]]["databaseId"]
            ):
                by[x["workflowName"]] = x
        return list(by.values())

    now = latest()
    while not now:
        left = deadline - time.monotonic()
        if left <= 0:
            msg = (
                f"no workflow run on PR #{pr}'s head {h} within {wait}s: check its workflows run "
                f"on it (gh run list --commit {head}), then rerun"
            )
            raise Refuse(msg)
        time.sleep(min(interval(), left))
        now = latest()
    done = settled(now, latest)
    lines = [f"- {x['workflowName']} {x['conclusion']} {x['url']}" for x in done]
    print(f"CI on PR #{pr}'s head {h}:", *lines, sep="\n")  # noqa: T201 (the command's output)
    red = [x for x in done if x["conclusion"] not in GREEN]
    if red:
        names = ", ".join(f"{x['workflowName']} {x['conclusion'] or 'no conclusion'}" for x in red)
        msg = f"CI red on {h}: {names}: read its log (gh run view ID --log-failed)"
        raise Refuse(msg)
    return 0


# This module's chunk of octo-feather-lane --help, joined in lane_cli.HELP_ORDER by
# lane_cli.help_doc.
HELP = {
    "ci-wait-usage": """\
  octo-feather-lane ci-wait PR [--wait SECONDS] [--repo O/R]
                                   the kit's one wait for CI (supervisors, the director;
                                   post-merge's step 2 waits the same way): reads PR's head, then
                                   the newest run of each workflow on it, from the box's one shared
                                   run list of the repo, refreshed every 60 s
                                   (OCTO_FEATHER_CI_INTERVAL seconds) by whichever waiter is due,
                                   never gh run watch, until every one completed; no run within
                                   --wait (default 300) refuses. Prints each run's conclusion and
                                   URL; exit 0 when each is success, skipped or neutral, else 1
                                   naming the red ones. A rate-limited gh answer is told on stderr
                                   with the reset GitHub names (gh api rate_limit) and waited out,
                                   then the wait goes on. Why that route and interval:
                                   scripts/ci_wait.py's docstring. Run it in the background with a
                                   wake, as herdr-comms says
""",
}
