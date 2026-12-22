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
sleeps until then. No daemon: the first waiter due refreshes. What gh prints and the file holds is
validated once into Run records (`_rows`, `_answer`), a bad field refused naming it (quality
#edge-validation-kit: hand-written, kit scripts stay stdlib-only).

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
    Run   one workflow run as gh run list prints it with --json SHARED, validated
    rows(out, *, err) -> list[Run]   gh run list --json SHARED's OUT validated (ERR naming the
        field it rejects)
    shared(repo, fix, *, err) -> list[Run]   the repo's shared answer (above)
    runs(sha, repo, event, fix, *, err) -> list[Run]   the runs on commit SHA (of EVENT when
        given), from the shared answer (Coverage above); REPO None: this directory's repo
    settled(runs, read) -> list[Run]   RUNS once every one reads completed, READ (a fresh list)
        called every interval() seconds until then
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
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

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
HEX = re.compile(r"[0-9a-f]{40}")  # a full commit sha as gh prints it
REPO = re.compile(r"[\w.-]+/[\w.-]+")  # owner/name
# malformed gh data: a refusal naming the fix, never a traceback (as scripts/ci_start.py types it)
no_traceback = cast("Callable[[object], Callable[[list[str]], int]]", lane_cli.no_traceback)


class Run(TypedDict):
    """One run, gh run list --json SHARED's fields (conclusion "" while it runs)."""

    databaseId: int
    status: str
    conclusion: str
    workflowName: str
    url: str
    headSha: str
    event: str


def _run(x: object) -> Run:
    """X as a Run: exactly SHARED's fields, each typed (ValueError naming the one it rejects)."""
    if not isinstance(x, dict):
        msg = f"a run that is no object ({json.dumps(x)[:60]})"
        raise ValueError(msg)  # noqa: TRY004 (one refusal for every bad field)
    d = cast("dict[str, object]", x)
    if set(d) != set(SHARED.split(",")):
        msg = f"run fields {sorted(d)}, want exactly {SHARED}"
        raise ValueError(msg)
    i = d["databaseId"]
    if not isinstance(i, int) or isinstance(i, bool) or i <= 0:
        msg = f"databaseId {i!r}, want a positive whole number"
        raise ValueError(msg)
    text = {k: d[k] for k in ("status", "conclusion", "workflowName", "url", "event")}
    bad = next((k for k, v in text.items() if not isinstance(v, str)), None)
    if bad:
        msg = f"run {i}'s {bad} {text[bad]!r}, want a string"
        raise ValueError(msg)
    if not text["status"] or not text["workflowName"] or not text["url"] or not text["event"]:
        msg = f"run {i} with an empty status, workflowName, url or event"
        raise ValueError(msg)
    sha = d["headSha"]
    if not isinstance(sha, str) or not HEX.fullmatch(sha):
        msg = f"run {i}'s headSha {sha!r}, want a 40-hex commit"
        raise ValueError(msg)
    t = cast("dict[str, str]", text)
    return Run(
        databaseId=i,
        status=t["status"],
        conclusion=t["conclusion"],
        workflowName=t["workflowName"],
        url=t["url"],
        headSha=sha,
        event=t["event"],
    )


class _Failed(Exception):  # noqa: N818 (tracker_calls.gh's refusal, as post_merge.Refused)
    """tracker_calls.gh's refusal, read here before it becomes the caller's ERR."""


def _now() -> float:
    """Now, as epoch seconds (the wall clock a rate limit's reset is told in)."""
    return dt.datetime.now(dt.timezone.utc).timestamp()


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
        _hold(*_limit(err=err), args)


@dataclass(frozen=True)
class Window:
    """One hourly limit of `gh api rate_limit` (resources.NAME), validated."""

    name: str
    limit: int
    used: int
    remaining: int
    reset: int  # epoch seconds


WINDOW = ("limit", "used", "remaining", "reset")
READ = ("core", "graphql")  # the limits the kit's gh calls spend
EPOCH_MAX = 2**33  # past any reset (year 2242): a bigger one is no time a clock can wait for


def _window(name: str, x: object) -> Window:
    """resources.NAME as a Window: exactly WINDOW's fields, each a whole number >= 0 (ValueError
    naming the one it rejects)."""
    if not isinstance(x, dict) or set(cast("dict[str, object]", x)) != set(WINDOW):
        msg = f"resources.{name} {json.dumps(x)[:80]}, want exactly {', '.join(WINDOW)}"
        raise ValueError(msg)
    d = cast("dict[str, object]", x)
    for k in WINDOW:
        v = d[k]
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v < EPOCH_MAX:
            msg = f"resources.{name}.{k} {v!r}, want a whole number >= 0"
            raise ValueError(msg)
    i = cast("dict[str, int]", d)
    return Window(name, i["limit"], i["used"], i["remaining"], i["reset"])


def _windows(out: str) -> list[Window]:
    """`gh api rate_limit`'s OUT as the READ Windows (ValueError naming what it rejects). Its
    other resources (GitHub adds some over time) and its `rate` (core's copy) are not read."""
    raw: object = json.loads(out)
    if not isinstance(raw, dict) or not set(cast("dict[str, object]", raw)) <= {
        "resources",
        "rate",
    }:
        msg = f"{out[:80]!r}, want an object of resources (and rate)"
        raise ValueError(msg)
    res = cast("dict[str, object]", raw).get("resources")
    if not isinstance(res, dict):
        msg = f"resources {json.dumps(res)[:80]}, want an object"
        raise ValueError(msg)  # noqa: TRY004 (one refusal for every bad field)
    return [_window(k, cast("dict[str, object]", res).get(k)) for k in READ]


def _limit(*, err: type[Exception]) -> tuple[float, str]:
    """(when the limit GitHub refused for resets, as epoch seconds; why, as told), read from `gh
    api rate_limit`, which GitHub never counts: unread (gh failing), interval() from now; no READ
    limit spent (0 left of a limit above 0; a limit of 0 grants none, so none is spent), a
    secondary limit, interval() from now. An answer it rejects: ERR naming the field."""
    until = _now() + interval()
    try:
        out = tracker_calls.gh(["api", "rate_limit"], "", err=_Failed)
    except _Failed as e:
        return until, f"gh api rate_limit unread ({e})"
    try:
        spent = [w for w in _windows(out) if w.remaining == 0 and w.limit > 0]
    except ValueError as e:
        msg = f"gh api rate_limit printed {e}: check the gh on PATH (gh --version)"
        raise err(msg) from e
    if not spent:
        return until, "no hourly limit at 0 (gh api rate_limit): a secondary limit"
    at = max(spent, key=lambda w: w.reset)
    reset = dt.datetime.fromtimestamp(at.reset, dt.timezone.utc)
    when = reset.strftime("%Y-%m-%dT%H:%M:%SZ")
    return reset.timestamp(), f"{at.name} 0 of {at.limit} left until {when} (gh api rate_limit)"


def _hold(until: float, why: str, args: list[str]) -> None:
    """Tell the limit and its reset on stderr, then sleep until it."""
    wait = max(0.0, until - _now())
    call = f"`gh {' '.join(args[:3])}`"
    told = f"gh rate-limited: {why}; waiting {wait:.0f}s, then {call} again"
    print(told, file=sys.stderr, flush=True)  # noqa: T201 (told as it happens, the wait long)
    time.sleep(wait)


def _listed(raw: object) -> list[Run]:
    """RAW, parsed JSON, as a list of Runs (ValueError naming what it rejects)."""
    if not isinstance(raw, list):
        msg = f"no list ({json.dumps(raw)[:60]})"
        raise ValueError(msg)  # noqa: TRY004 (one refusal for every bad field)
    return [_run(x) for x in cast("list[object]", raw)]


def rows(out: str, *, err: type[Exception]) -> list[Run]:
    try:
        return _listed(json.loads(out))
    except ValueError as e:
        msg = f"gh run list printed {e} ({out[:100]!r}): check the gh on PATH (gh --version)"
        raise err(msg) from e


def _field(out: str, name: str, form: re.Pattern[str], what: str, *, err: type[Exception]) -> str:
    """gh's JSON OUT holding exactly the string field NAME of FORM (ERR naming it, from WHAT)."""
    try:
        d: object = json.loads(out)
    except ValueError:
        d = None
    v = cast("dict[str, object]", d).get(name) if isinstance(d, dict) else None
    if (
        not isinstance(d, dict)
        or set(cast("dict[str, object]", d)) != {name}
        or not (isinstance(v, str) and form.fullmatch(v))
    ):
        msg = (
            f"{what} printed {out[:100]!r}, want exactly {name}, a {form.pattern}: check the gh "
            "on PATH (gh --version)"
        )
        raise err(msg)
    return v


@functools.cache
def _this_repo() -> str:
    """This directory's repo as gh resolves it (one GraphQL point a process)."""
    fix = "run in the target repo's checkout or pass --repo O/R, and check gh auth status"
    out = gh(["repo", "view", "--json", "nameWithOwner"], fix, err=_Failed)
    return _field(out, "nameWithOwner", REPO, "gh repo view", err=_Failed)


class _Answer(TypedDict, total=False):
    """The shared answer's file: a refresh's time and runs, or a limit's reset and why."""

    at: float
    runs: list[Run]
    limited_until: float
    why: str


def _answer(path: Path) -> _Answer:
    """PATH's shared answer validated (none yet: empty). One it rejects (a crash, a kit version
    that wrote another form) is told on stderr naming the field and read as none: this waiter's
    refresh replaces it, so no waiter stays stuck on it."""
    try:
        return _parsed(json.loads(path.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return _Answer()
    except ValueError as e:
        told = f"ci-wait: the shared CI answer {path} holds {e}: read as none, refreshed"
        print(told, file=sys.stderr, flush=True)  # noqa: T201 (told, the wait goes on)
        return _Answer()


def _parsed(raw: object) -> _Answer:
    """RAW, the shared answer's parsed JSON, as an _Answer (ValueError naming what it rejects)."""
    if not isinstance(raw, dict):
        msg = f"no JSON object ({json.dumps(raw)[:60]})"
        raise ValueError(msg)  # noqa: TRY004 (one refusal for every bad field)
    d = cast("dict[str, object]", raw)
    if not set(d) <= set(_Answer.__annotations__):
        msg = f"fields {sorted(d)}, want some of {sorted(_Answer.__annotations__)}"
        raise ValueError(msg)

    def seconds(k: str) -> float:
        v = d.get(k, 0.0)
        if not isinstance(v, int | float) or isinstance(v, bool):
            msg = f"{k} {v!r}, want seconds"
            raise ValueError(msg)  # noqa: TRY004 (one refusal for every bad field)
        return float(v)

    a = _Answer()
    if "at" in d:
        a["at"] = seconds("at")
    if "limited_until" in d:
        a["limited_until"] = seconds("limited_until")
    if "why" in d:
        why = d["why"]
        if not isinstance(why, str):
            msg = f"why {why!r}, want a string"
            raise ValueError(msg)
        a["why"] = why
    if "runs" in d:
        a["runs"] = _listed(d["runs"])
    return a


def _write(path: Path, a: _Answer) -> None:
    """A whole into PATH (a crash never leaves half a file for the next reader)."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(a), encoding="utf-8")
    tmp.replace(path)


def shared(repo: str, fix: str, *, err: type[Exception]) -> list[Run]:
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
            d = _answer(path)
            now = _now()
            if d.get("limited_until", 0) > now:
                held = d.get("limited_until", 0), d.get("why", "")
            # fresh: refreshed within interval(), never later than now (a clock set back)
            elif 0 <= now - d.get("at", 0) < interval() and "runs" in d:
                return d["runs"]
            else:
                try:
                    fresh = rows(tracker_calls.gh(args, fix, err=_Failed), err=err)
                except _Failed as e:
                    if not RATE.search(str(e)):
                        raise err(str(e)) from e
                    held = _limit(err=err)
                    d |= {"limited_until": held[0], "why": held[1]}
                    _write(path, d)
                else:
                    _write(path, {"at": now, "runs": fresh})
                    return fresh
        _hold(*held, args)


def runs(
    sha: str, repo: str | None, event: str | None, fix: str, *, err: type[Exception]
) -> list[Run]:
    """The runs on commit SHA (of EVENT when given) from the shared answer; none there while it
    holds a full page (older runs may lie past it): this commit's own list."""
    try:
        name = repo or _this_repo()
    except _Failed as e:
        raise err(str(e)) from e
    page = shared(name, fix, err=err)
    mine = [x for x in page if x["headSha"] == sha and event in (None, x["event"])]
    if not mine and len(page) >= PAGE:
        own = ["run", "list", "--commit", sha, *(["--event", event] if event else [])]
        return rows(gh([*own, "--json", SHARED, "-R", name], fix, err=err), err=err)
    return sorted(mine, key=lambda x: x["databaseId"])


def settled(runs: list[Run], read: Callable[[], list[Run]]) -> list[Run]:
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
    head = _field(out, "headRefOid", HEX, f"gh pr view {pr}", err=Refuse)
    h, deadline = head[:12], time.monotonic() + wait

    skips: list[Run] = []  # the head's runs when every one skipped: no CI (#1844)

    def latest() -> list[Run]:
        """The newest run of each workflow on the head (a rerun or a later event replaces one),
        save that a skipped run never stands for a workflow with a run not skipped, running or
        concluded (a draft's run beside the one marking it ready fires: check.yml's draft guard,
        #1844); none when every run skipped (skips holds them)."""
        by: dict[str, Run] = {}
        for x in runs(head, repo, None, fix, err=Refuse):
            k = x["workflowName"]
            if k not in by or (x["conclusion"] != "skipped", x["databaseId"]) > (
                by[k]["conclusion"] != "skipped",
                by[k]["databaseId"],
            ):
                by[k] = x
        skips[:] = [x for x in by.values() if x["conclusion"] == "skipped"]
        return [] if len(skips) == len(by) else list(by.values())

    done = settled(latest(), latest)
    while not done:
        left = deadline - time.monotonic()
        if left <= 0:
            names = ", ".join(f"{x['workflowName']} skipped {x['url']}" for x in skips)
            msg = (
                f"no CI on PR #{pr}'s head {h} within {wait}s: its only runs skipped ({names}), "
                "and a skipped run is no CI (a draft's: octo-feather-lane ci-start marks it "
                "ready), then rerun"
                if skips
                else f"no workflow run on PR #{pr}'s head {h} within {wait}s: check its workflows "
                f"run on it (gh run list --commit {head}), then rerun"
            )
            raise Refuse(msg)
        time.sleep(min(interval(), left))
        done = settled(latest(), latest)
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
                                   the newest run of each workflow on it, a skipped run never
                                   standing for one with a run not skipped (a draft's run beside
                                   the one marking it ready fires), from the box's one shared
                                   run list of the repo, refreshed every 60 s
                                   (OCTO_FEATHER_CI_INTERVAL seconds) by whichever waiter is due,
                                   until every one completed; no run within --wait (default 300),
                                   or only skipped ones (no CI, named), refuses. Prints each run's
                                   conclusion and URL; exit 0 when each is success, skipped or
                                   neutral, else 1
                                   naming the red ones. A rate-limited gh answer is told on stderr
                                   with the reset GitHub names (gh api rate_limit) and waited out,
                                   then the wait goes on. Why that route and interval:
                                   scripts/ci_wait.py's docstring. Run it in the background with a
                                   wake, as herdr-comms says
""",
}
