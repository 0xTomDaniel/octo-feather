#!/usr/bin/env python3
"""`octo-feather-lane start`, the director's lane start, one command (issue-lifecycle spec
#acceptance-lane-start; the boundary-director-lanes seam). What it does, in order, and its output:
`octo-feather-lane --help`, start; this module holds its steps, each failure raising the caller's
error naming the step and what the start made so far.

No stalled-message retry: herdr-spawn returns only once the new Pi takes input (herdr-comms
SKILL.md, Spawn an agent), so a failed herdr-say is a failure. Standard library only (AGENTS.md:
the kit's scripts); how a command finds this module: scripts/correction_lanes.py's docstring.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn, cast

import lane_brake
import lane_promote
import merge_digest
from correction_lanes import DIRECTOR_LOG
from handoff_log import encode
from kit_env import ENV_CHECK, env_check
from lane_cli import Refuse, lanes_dir, live_install
from tracker_calls import gh, tracker

KIT = Path(__file__).resolve().parent.parent
START = KIT / "scripts" / "octo-feather-start"
SAY = KIT / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-say"
GOAL = (
    "/goal {outcome} for {key}, delivered through implement-spec; done when an owner gate is"
    " pending (review link or merge ask sent) or PR merged and lane torn down"
)
# A lane key names a branch, a worktree and a record file: one plain token (roles spec #lane-key).
KEY = re.compile(r"[a-z0-9][a-z0-9._-]*")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
# issue-view's fields (skills spec #tracker-script-issue-view), exactly.
VIEW_STR = ("key", "title", "body", "state", "url")
VIEW_LISTS = ("children", "blocked_by")
VIEW = {*VIEW_STR, *VIEW_LISTS, "parent"}


@dataclass(frozen=True)
class New:
    """A parent ticket to file (--new, --body-file): its title, one line, and its body's file,
    read before anything is made."""

    title: str
    body_file: Path


@dataclass(frozen=True)
class Ask:
    """What the director names: the ticket as its tracker writes it, or the one to file, the lane
    title, the outcome, and the brief's text."""

    ticket: str | New
    goal: str
    outcome: str
    brief: str
    seen: dict[str, str]  # step (goal, brief) to what the director saw in the pane: shown, absent
    specs: tuple[str, ...] = ()  # --spec: each spec the lane builds, as the director named it


@dataclass(frozen=True)
class Issue:
    """The ticket as issue-view prints it, validated at this edge (issue_view)."""

    key: str
    title: str
    url: str
    parent: str | None  # set: a sub-issue, refused (refuse_sub_issue)


@dataclass(frozen=True)
class Lane:
    """The lane's facts, read before anything is made."""

    key: str
    director: str
    checkout: Path
    issue: Issue
    repository: str
    ticket: str  # as the director named it, or the key of the one the start filed

    @property
    def worktree(self) -> Path:
        return self.checkout.with_name(f"{self.checkout.name}-{self.key}")


def parse(args: list[str], err: type[Exception]) -> Ask:
    """ARGS as an Ask (argparse); ERR naming argparse's usage error or the unreadable brief."""

    class Parser(argparse.ArgumentParser):
        def error(self, message: str) -> NoReturn:
            msg = f"{self.format_usage().strip()} ({message})"
            raise err(msg)

    p = Parser(prog="octo-feather-lane start", add_help=False)
    p.add_argument("ticket", metavar="TICKET", nargs="?")
    p.add_argument("--new", metavar="TITLE")
    p.add_argument("--body-file", metavar="FILE", type=Path)
    p.add_argument("--goal", required=True, metavar="TITLE")
    p.add_argument("--outcome", required=True, metavar="TEXT")
    p.add_argument("--brief-file", required=True, metavar="FILE", type=Path)
    for flag in ("--shown", "--absent"):
        p.add_argument(flag, action="append", choices=SENDS, default=[], metavar="STEP")
    p.add_argument("--spec", action="append", default=[], metavar="SPEC")
    ns = p.parse_args(args)
    shown, absent = cast("list[str]", ns.shown), cast("list[str]", ns.absent)
    if both := set(shown) & set(absent):
        p.error(
            f"--shown and --absent both name {', '.join(sorted(both))}: name what the pane shows"
        )
    goal, outcome = cast("str", ns.goal), cast("str", ns.outcome)
    brief_file = cast("Path", ns.brief_file)
    ticket = parent_ticket(p, cast("str | None", ns.ticket), ns.new, ns.body_file, err)
    named = ("TICKET", ticket) if isinstance(ticket, str) else ("--new", ticket.title)
    for name, v in (named, ("--goal", goal), ("--outcome", outcome)):
        if not v.strip():
            p.error(f"{name} is empty")
        try:
            v.encode("utf-8")
        except UnicodeEncodeError:
            p.error(f"{name} is not UTF-8 text")
    if "\n" in goal:
        p.error("--goal is the lane title, one line (comms spec #lane-record, goal)")
    try:
        brief = brief_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        msg = f"--brief-file {brief_file} unreadable ({e}): name the brief's file"
        raise err(msg) from e
    seen = dict.fromkeys(shown, "shown") | dict.fromkeys(absent, "absent")
    return Ask(ticket, goal, outcome, brief, seen, tuple(cast("list[str]", ns.spec)))


def parent_ticket(
    p: argparse.ArgumentParser,
    ticket: str | None,
    new: str | None,
    body_file: Path | None,
    err: type[Exception],
) -> str | New:
    """TICKET, or the New one --new and --body-file name (its body read here, before anything is
    made); P's usage error when neither or both are named."""
    if (ticket is None) == (new is None):
        p.error("name a TICKET, or file one with --new TITLE --body-file FILE, not both")
    if (new is None) != (body_file is None):
        p.error("--new and --body-file go together: the new parent's title and body")
    if new is None or body_file is None:
        return cast("str", ticket)
    if "\n" in new:
        p.error("--new is the new parent's title, one line")
    try:
        body_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        msg = f"--body-file {body_file} unreadable ({e}): name the new parent's body file"
        raise err(msg) from e
    return New(new, body_file)


def file_parent(new: New, err: type[Exception]) -> str:
    """File NEW with the target's tracker skill's issue-create, a top-level issue (never
    --parent: a lane's parent is no other issue's sub-issue); print its key at once, so a start
    that stops later is rerun naming it; the key."""
    out = tracker("issue-create", "--title", new.title, "--body-file", str(new.body_file), err=err)
    key = out.strip()
    if not key or len(key.split()) != 1:
        msg = f"step file: issue-create printed {out[:200]!r}, no issue key: check the tracker"
        raise err(msg)
    sys.stdout.write(f"filed={key}\n")
    sys.stdout.flush()
    return key


def refuse_sub_issue(issue: Issue, ticket: str, err: type[Exception]) -> None:
    """ERR naming ISSUE's parent when it has one: a lane never starts under another issue."""
    if issue.parent is not None:
        msg = (
            f"step read: ticket {ticket} is a sub-issue of {issue.parent} (issue-view's parent):"
            " a lane's parent ticket is a top-level issue; name one, or file one with"
            " --new TITLE --body-file FILE"
        )
        raise err(msg)


def toml_str(s: str) -> str:
    """S as a TOML basic string: written by hand, the stdlib has no TOML writer (tomli-w exists;
    kit scripts stay stdlib only, AGENTS.md). TOML escapes only the quote, the backslash and
    control characters; every other character, astral ones included, is written as itself."""
    out: list[str] = []
    for ch in s:
        if ch in ('"', "\\"):
            out.append("\\" + ch)
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:  # noqa: PLR2004 (TOML's control characters)
            out.append(f"\\u{ord(ch):04X}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def json_object(raw: str, what: str, err: type[Exception]) -> dict[str, object]:
    """RAW parsed as one JSON object; ERR naming WHAT when it is not."""
    try:
        got: object = json.loads(raw)
    except ValueError as e:
        msg = f"step read: {what} printed no JSON ({e}): {raw[:200]!r}"
        raise err(msg) from e
    if not isinstance(got, dict):
        msg = f"step read: {what} printed no JSON object: {raw[:200]!r}"
        raise err(msg)
    return cast("dict[str, object]", got)


def issue_view(raw: str, ticket: str, err: type[Exception]) -> Issue:
    """issue-view TICKET's RAW output as an Issue. A hand-written check, not a schema library:
    kit scripts stay standard-library-only (quality spec #edge-validation-kit). Exactly its
    fields, each typed; ERR naming the field it rejects."""
    what = f"issue-view {ticket}"
    d = json_object(raw, what, err)
    lists = {k: d.get(k) for k in VIEW_LISTS}
    bad = (
        f"fields {sorted(d)}, want exactly {sorted(VIEW)}"
        if set(d) != VIEW
        else next((f"{k} is no string" for k in VIEW_STR if not isinstance(d[k], str)), None)
        or next((f"{k} is empty" for k in ("key", "title", "url") if not d[k]), None)
        or (
            "parent is neither null nor a string"
            if d["parent"] is not None and not isinstance(d["parent"], str)
            else None
        )
        or next(
            (
                f"{k} is no list of strings"
                for k, v in lists.items()
                if not isinstance(v, list)
                or not all(isinstance(x, str) for x in cast("list[object]", v))
            ),
            None,
        )
    )
    if bad:
        msg = f"step read: {what} printed {bad}: check the tracker skill's issue-view, then rerun"
        raise err(msg)
    parent = d["parent"]
    return Issue(
        str(d["key"]), str(d["title"]), str(d["url"]), parent if isinstance(parent, str) else None
    )


def repository(err: type[Exception]) -> str:
    """owner/name of the checkout's repo, `gh repo view --json nameWithOwner` validated at this
    edge: exactly that field, an owner/name string (hand-written: #edge-validation-kit)."""
    out = gh(
        ["repo", "view", "--json", "nameWithOwner"],
        "check the checkout's origin and gh auth status",
        err=err,
    )
    d = json_object(out, "gh repo view", err)
    name = d.get("nameWithOwner")
    if set(d) != {"nameWithOwner"} or not isinstance(name, str) or not REPO.fullmatch(name):
        msg = (
            f"step read: gh repo view printed {json.dumps(d)[:200]}, want exactly nameWithOwner,"
            " an owner/name string: check the gh on PATH, then rerun"
        )
        raise err(msg)
    return name


def run(err: type[Exception], step: str, cmd: list[str], cwd: Path | None = None) -> str:
    """CMD's stdout, stripped; ERR naming STEP, CMD and its last line of error when it fails."""
    p = subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False
    )
    if p.returncode:
        said = (p.stderr or p.stdout).strip().splitlines()
        why = said[-1][:300] if said else "no output"
        msg = f"step {step}: {Path(cmd[0]).name} {cmd[1]} exit {p.returncode} ({why})"
        raise err(msg)
    return p.stdout.strip()


def current_kit(kit: Path, err: type[Exception]) -> None:
    """Step 0, the kit install KIT current with main on its origin and its environment holding
    what its lock requires, by uv's check (env_check; the rule: `octo-feather-lane --help`,
    start); ERR, nothing made, when either is behind. Seen 2026-11-14: lanes started from a
    stale checkout ran stale kit scripts; 2026-12-03 (#1457): from an install whose environment
    lacked a locked package, whose kit commands then failed on uv's download."""
    step = f"kit (kit install {kit}; nothing made)"
    if not (kit / ".git").exists():
        msg = (
            f"step {step}: {kit} is not a git clone: set OCTO_FEATHER_KIT_INSTALL to the kit"
            " install clone, then rerun"
        )
        raise err(msg)
    run(err, step, ["git", "-C", str(kit), "fetch", "--quiet", "origin"])
    main = run(err, step, ["git", "-C", str(kit), "rev-parse", "--verify", "origin/main^{commit}"])
    head = run(err, step, ["git", "-C", str(kit), "rev-parse", "--verify", "HEAD^{commit}"])
    behind = run(err, step, ["git", "-C", str(kit), "rev-list", "--count", f"{head}..{main}"])
    if behind != "0":
        msg = (
            f"step kit: kit install {kit} at {head} is behind main on its origin ({main}, {behind}"
            " commit(s) it lacks); nothing made: refresh it with octo-feather-lane kit-refresh,"
            " then rerun"
        )
        raise err(msg)
    try:
        said = env_check(kit)
    except OSError as e:
        msg = f"step {step}: {' '.join(ENV_CHECK)} not run ({e}): install uv, then rerun"
        raise err(msg) from e
    if said is not None:
        msg = (
            f"step kit: kit install {kit} at {head}: its environment is behind its lock"
            f" ({' '.join(ENV_CHECK)}: {said}); nothing made: refresh it with octo-feather-lane"
            " kit-refresh, then rerun"
        )
        raise err(msg)


def read(ask: Ask, lanes: Path, err: type[Exception]) -> Lane:
    """Step 1: the lane's facts, each validated, nothing made; first the brake (lane_brake), its
    line printed, unless a stopped start of the ticket is kept in LANES (a rerun, no new lane)."""
    director = os.environ.get("HERDR_PANE_ID", "")
    if not director:
        msg = "step read: no HERDR_PANE_ID: run the lane start from the director's pane"
        raise err(msg)
    checkout = Path(run(err, "read", ["git", "rev-parse", "--show-toplevel"]))
    repo = repository(err)
    rerun = (
        isinstance(ask.ticket, str)
        and (lanes / f"{tracker('lane-key', ask.ticket, err=err).strip()}.start.json").exists()
    )
    if not rerun:
        verdict = lane_brake.brake(os.environ)
        if isinstance(verdict, lane_brake.Refused):
            raise err(verdict.line)
        sys.stdout.write(verdict.line + "\n")
        sys.stdout.flush()
    ticket = ask.ticket if isinstance(ask.ticket, str) else file_parent(ask.ticket, err)
    key = tracker("lane-key", ticket, err=err).strip()
    if not KEY.fullmatch(key):
        msg = f"step read: lane-key {ticket} printed {key[:100]!r}, no lane key (roles #lane-key)"
        raise err(msg)
    issue = issue_view(tracker("issue-view", ticket, err=err), ticket, err)
    refuse_sub_issue(issue, ticket, err)
    return Lane(key, director, checkout, issue, repo, ticket)


def workspaces(err: type[Exception]) -> dict[str, str]:
    """Herdr's workspaces, label to id: `herdr workspace list` validated at this edge (each a
    workspace_id and a label string, hand-written: #edge-validation-kit), as octo-feather-start
    reads it for its own one-workspace-per-name refusal."""
    d = json_object(run(err, "exists", ["herdr", "workspace", "list"]), "herdr workspace list", err)
    result = d.get("result")
    got = cast("dict[str, object]", result).get("workspaces") if isinstance(result, dict) else None
    spaces = cast("list[object]", got) if isinstance(got, list) else None
    if spaces is None or not all(
        isinstance(w, dict)
        and isinstance(cast("dict[str, object]", w).get("workspace_id"), str)
        and isinstance(cast("dict[str, object]", w).get("label"), str)
        for w in spaces
    ):
        msg = (
            f"step exists: herdr workspace list printed {json.dumps(d)[:200]}, want"
            " result.workspaces, each a workspace_id and a label string: check the herdr on PATH"
        )
        raise err(msg)
    each = [cast("dict[str, str]", w) for w in spaces]
    return {w["label"]: w["workspace_id"] for w in reversed(each)}


def agents_in(space: str, err: type[Exception]) -> list[str]:
    """The agents Herdr runs in workspace SPACE, each its name or pane: `herdr agent list`
    validated at this edge (each a pane_id and workspace_id string, its name and agent each a
    string or null when there; hand-written, kit scripts stay stdlib-only: #edge-validation-kit),
    so a malformed answer is refused before any workspace is closed. An entry is an agent when
    Herdr names it (name) or the agent it detected (agent); one with neither is a bare pane."""
    d = json_object(run(err, "exists", ["herdr", "agent", "list"]), "herdr agent list", err)
    result = d.get("result")
    got = cast("dict[str, object]", result).get("agents") if isinstance(result, dict) else None
    listed = cast("list[object]", got) if isinstance(got, list) else None
    each = [cast("dict[str, object]", a) for a in listed or [] if isinstance(a, dict)]
    if (
        listed is None
        or len(each) != len(listed)
        or not all(
            isinstance(a.get("pane_id"), str)
            and isinstance(a.get("workspace_id"), str)
            and all(a.get(k) is None or isinstance(a.get(k), str) for k in ("name", "agent"))
            for a in each
        )
    ):
        msg = (
            f"step exists: herdr agent list printed {json.dumps(d)[:200]}, want result.agents,"
            " each a pane_id and workspace_id string, its name and agent each a string or null:"
            " check the herdr on PATH; nothing changed"
        )
        raise err(msg)
    return [
        str(a.get("name") or a["pane_id"])
        for a in each
        if a["workspace_id"] == space and (a.get("name") or a.get("agent"))
    ]


# What a stopped start keeps, in lanes/<key>.start.json (`octo-feather-lane --help`, start): its
# ask, then each step's fact once that step is done. Gone once the start finishes.
ASKED = ("ticket", "goal", "outcome", "brief_sha256", "specs")
SENDS = ("goal", "brief")
KEPT = {*ASKED, "main", "supervisor_begun", "pane", "name", "workspace", "started_at"} | {
    f"{s}_{k}" for s in SENDS for k in ("sent", "unknown")
}
# herdr-say exits that prove nothing was typed (herdr-comms SKILL.md, Send a message): a send that
# ended so is rejected and sent again on a rerun; any other failure leaves it unknown (send).
REJECTED = {64, 69, 75, 77}


@dataclass
class Kept:
    """A start's facts so far (KEPT's keys), kept in PATH after each done step."""

    path: Path
    facts: dict[str, str]
    err: type[Exception]
    # The Herdr workspace its supervisor step began and left with no agent (stopped): closed
    # before that step runs again.
    left: str | None = None

    def done(self, step: str, made: str, **facts: str) -> None:
        """STEP done with FACTS, written whole (a rename); ERR naming it and MADE when not."""
        self.facts |= facts
        tmp = self.path.with_name(self.path.name + ".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(json.dumps(self.facts, ensure_ascii=False) + "\n", encoding="utf-8")
            tmp.replace(self.path)
        except OSError as e:
            msg = f"step {step}: {self.path} not written ({e}), a rerun cannot continue; {made}"
            raise self.err(msg) from e

    def seen(self, seen: dict[str, str]) -> None:
        """ERR when SEEN, what the director saw in the pane, names a step with no unknown send."""
        if bad := [f"--{v} {k}" for k, v in seen.items() if f"{k}_unknown" not in self.facts]:
            msg = f"step goal: {', '.join(bad)}, but no unknown send of it is kept: drop it"
            raise self.err(msg)

    def send(self, step: str, pane: str, text: str, seen: str | None, made: str) -> None:
        """TEXT sent to PANE with herdr-say as STEP once: skipped when sent; an unknown send kept
        (comms spec #delivery-unknown) never sent again blind: ERR naming what to look at, until
        SEEN, the director's look at the pane, says shown (counted sent) or absent (sent again)."""
        sent, unknown = f"{step}_sent", f"{step}_unknown"
        if sent in self.facts:
            return
        at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        look = (
            f"look at supervisor pane {pane} (herdr pane read {pane}): when it shows the {step},"
            f" rerun this start with --shown {step}; when it does not and is not compacting,"
            f" with --absent {step} (sent once more)"
        )
        if unknown in self.facts and seen is None:
            msg = (
                f"step {step}: the {step} send to {pane} is unknown ({self.facts[unknown]}), so it"
                f" is not sent again blind (comms spec #delivery-unknown): {look}; {made}"
            )
            raise self.err(msg)
        if seen == "shown":
            del self.facts[unknown]
            self.done(step, made, **{sent: at})
            return
        self.done(step, made, **{unknown: "sent, no result kept"})
        p = subprocess.run(
            [str(SAY), pane, text],
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            check=False,
        )
        said = (p.stderr or p.stdout).strip().splitlines()
        why = f"herdr-say {pane} exit {p.returncode} ({said[-1][:300] if said else 'no output'})"
        if p.returncode == 0:
            del self.facts[unknown]
            self.done(step, made, **{sent: at})
            return
        if p.returncode in REJECTED:
            del self.facts[unknown]
            self.done(step, made)
            msg = f"step {step} ({made}): {why}: not delivered; rerun once the cause is fixed"
            raise self.err(msg)
        self.done(step, made, **{unknown: why})
        msg = f"step {step} ({made}): {why}: delivery unknown, not sent again blind: {look}"
        raise self.err(msg)


def stopped(lane: Lane, ask: Ask, lanes: Path, err: type[Exception]) -> Kept:
    """What a stopped start of LANE kept in lanes/<key>.start.json (its ask alone when none did).
    ERR when it was another ask, or when a record, worktree, branch or workspace of the lane exists
    that no stopped start left, naming each; nothing changed (#acceptance-lane-start-exists). The
    stopped start's own workspace (which one: `octo-feather-lane --help`, start) is Kept.left."""
    kept = lanes / f"{lane.key}.start.json"
    sha = hashlib.sha256(ask.brief.encode("utf-8")).hexdigest()
    p = {"ticket": lane.ticket, "goal": ask.goal, "outcome": ask.outcome, "brief_sha256": sha}
    if ask.specs:
        p["specs"] = "\n".join(ask.specs)
    if kept.exists():
        try:
            got: object = json.loads(kept.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            msg = f"step exists: stopped start's {kept} unreadable ({e}): read it, remove it, rerun"
            raise err(msg) from e
        d = cast("dict[str, object]", got) if isinstance(got, dict) else {}
        if not d or set(d) - KEPT or not all(isinstance(v, str) for v in d.values()):
            msg = f"step exists: stopped start's {kept} is no object of {sorted(KEPT)} strings"
            raise err(msg)
        if diff := [k for k in ASKED if d.get(k) != p.get(k)]:
            msg = (
                f"step exists: {kept} is a stopped start of {lane.key} with another"
                f" {', '.join(diff)}: rerun that start as it was"
            )
            raise err(msg)
        p = cast("dict[str, str]", d)
    record = lanes / f"{lane.key}.toml"
    branch = run(err, "exists", ["git", "branch", "--list", lane.key], lane.checkout)
    space = workspaces(err).get(lane.key)
    left = None
    if space is not None and "supervisor_begun" in p and "pane" not in p:
        left = None if agents_in(space, err) else space
    found = [
        ("started_at", record.exists(), f"lane record {record}"),
        ("main", lane.worktree.exists(), f"worktree {lane.worktree}"),
        ("main", bool(branch), f"branch {lane.key}"),
        ("pane", space is not None and not left, f"Herdr workspace {lane.key} ({space})"),
    ]
    if there := [what for step, exists, what in found if exists and step not in p]:
        msg = (
            f"step exists: lane {lane.key} exists: {', '.join(there)}; nothing changed, no"
            " supervisor started (a finished start, or another lane of this key)"
        )
        raise err(msg)
    return Kept(kept, p, err, left)


def write(path: Path, text: str, mode: str, made: str, err: type[Exception]) -> None:
    """TEXT written to PATH (MODE "x" a new file, "a" appended); ERR naming MADE, its step first."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open(mode, encoding="utf-8") as f:
            f.write(text)
    except OSError as e:
        step, _, made = made.partition("; ")
        msg = f"{step}: {path} not written ({e}); {made}"
        raise err(msg) from e


def start(args: list[str], lanes: Path, err: type[Exception]) -> str:  # noqa: PLR0915  one group per step, in order
    """Start the lane ARGS name, its record in LANES (the session's lanes dir); the line to print.
    Every failure raises ERR naming its step and what the start made so far; a rerun continues
    from that step, each done one skipped (stopped, Kept). First, the merge digest's due line when
    any day is due (merge_digest.due, every record's), printed whatever the start does after; a
    check that fails is named on stderr and the start goes on."""
    try:
        due = merge_digest.due(lanes.parent, None, err)
    except err as e:
        sys.stderr.write(f"octo-feather-lane start: digest due check: {e}\n")
        due = None
    if due:
        sys.stdout.write(f"{due.line}\n")
        sys.stdout.flush()
    ask = parse(args, err)
    lane = read(ask, lanes, err)
    wt, top = lane.worktree, lane.checkout
    kept = stopped(lane, ask, lanes, err)
    facts = kept.facts
    made = f"made so far: worktree {wt} on branch {lane.key}"
    if "main" not in facts:
        run(err, "worktree", ["git", "fetch", "--quiet", "origin"], top)
        main = run(err, "worktree", ["git", "rev-parse", "--verify", "origin/main^{commit}"], top)
    else:
        main = facts["main"]
    built = "".join(spec_facts(top, main, spec, err) for spec in ask.specs)
    if "main" not in facts:
        run(
            err,
            "worktree",
            ["git", "worktree", "add", "--quiet", "-b", lane.key, str(wt), main],
            top,
        )
        kept.done("worktree", made, main=main)
    main = facts["main"]
    if "pane" not in facts:
        if kept.left:
            run(err, "supervisor", ["herdr", "workspace", "close", kept.left])
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        kept.done("supervisor", made, supervisor_begun=now)
        kept.done("supervisor", f"{made}, a supervisor", **supervisor(lane.ticket, wt, made, err))
    pane, name = facts["pane"], facts["name"]
    made += f", supervisor {pane} in workspace {facts['workspace']}"

    at = facts.get("started_at") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = lanes / f"{name}.toml"
    keys = {"supervisor": pane, "repository": lane.repository, "issue": lane.key}
    keys |= {"goal": ask.goal, "started_at": at, "waiting_on": ""}
    if "started_at" not in facts:
        text = "".join(f"{k} = {toml_str(v)}\n" for k, v in keys.items())
        write(record, text, "x", f"step record; {made}", err)
        kept.done("record", f"{made}, record {record}", started_at=at)
    made += f", record {record}"

    goal = GOAL.format(outcome=ask.outcome, key=lane.key)
    kept.seen(ask.seen)
    kept.send("goal", pane, goal, ask.seen.get("goal"), made)
    header = (
        f"Lane facts (octo-feather-lane start):\nLane key: {lane.key}\n"
        f"Parent issue: {lane.issue.key} {lane.issue.title} ({lane.issue.url})\n"
        f"Director pane: {lane.director}\nWorktree: {wt}\n"
        f"Branch: {lane.key}\nMain commit: {main}\n{built}\n"
    )
    made += ", goal sent"
    kept.send("brief", pane, header + ask.brief, ask.seen.get("brief"), made)

    log = lanes.parent / DIRECTOR_LOG
    note = f"lane start: {lane.key} supervisor {pane}, worktree {wt} on {lane.key}"
    note += f" from main {main[:12]}; goal and brief sent"
    line = encode({"at": at, "kind": "prod", "issue": lane.key, "note": note}) + "\n"
    write(log, line, "a", f"step log; {made}, brief sent", err)
    try:
        kept.path.unlink()
    except OSError as e:
        msg = f"step log: {kept.path} not removed ({e}): the start finished; remove it"
        raise err(msg) from e
    return f"key={lane.key} pane={pane} issue={lane.ticket}"


def git_read(top: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """git ARGS in TOP, its exit and output as they came (a missing object is an answer here)."""
    cmd = ["git", *args]
    return subprocess.run(cmd, cwd=top, capture_output=True, text=True, check=False)


def accepted_at(top: Path, main: str, spec: str, err: type[Exception]) -> tuple[str, str, str]:
    """SPEC's path in the checkout TOP, its status file's and the accepted commit that status file
    on MAIN names; ERR, nothing made, naming what main lacks."""
    step = "step spec"
    where = Path(spec) if Path(spec).is_absolute() else Path.cwd() / spec
    try:
        rel = where.resolve().relative_to(top.resolve()).as_posix()
    except ValueError:
        msg = f"{step}: {spec} is not in the checkout {top}; nothing made: name the spec's path"
        raise err(msg) from None
    status = rel.removesuffix(".spec.html") + ".status.json"
    if (
        not rel.endswith(".spec.html")
        or git_read(top, "cat-file", "-e", f"{main}:{rel}").returncode
    ):
        msg = (
            f"{step}: {rel} is not on main ({main[:12]}), no <slug>.spec.html there; nothing made:"
            " name an accepted spec main holds (its spec PR merged), then rerun"
        )
        raise err(msg)
    raw = git_read(top, "show", f"{main}:{status}")
    try:
        got: object = json.loads(raw.stdout) if raw.returncode == 0 else None
    except ValueError:
        got = None
    a = cast("dict[str, object]", got).get("accepted_commit") if isinstance(got, dict) else None
    if not isinstance(a, str) or not re.fullmatch(r"[0-9a-f]{40}", a):
        msg = (
            f"{step}: {status} on main ({main[:12]}) holds no accepted_commit (a 40-hex sha);"
            f" nothing made: {rel} is accepted once its spec PR adds its status file, then rerun"
        )
        raise err(msg)
    return rel, status, a


def spec_facts(top: Path, main: str, spec: str, err: type[Exception]) -> str:
    """The Lane facts lines of SPEC, a spec the lane builds, read from MAIN (a commit of the
    checkout TOP) alone, never a shaper's session, spool or notes (prototyping
    #acceptance-build-context): the spec, its accepted commit from its status file there, and
    the prototype (`octo-feather-lane --help`, start). ERR, nothing made, naming what is not so."""
    rel, status, accepted = accepted_at(top, main, spec, err)
    lines = f"Spec: {rel}\nAccepted commit: {accepted} ({status} on main)\n"
    # A candidate reaches main only in its spec PR's merge commit (prototyping #to-main-merge).
    if git_read(top, "merge-base", "--is-ancestor", accepted, main).returncode:
        return lines + "Prototype: none (the accepted commit is not in main's history)\n"
    try:
        slug = lane_promote.candidate_slug(accepted)
        if slug is None:
            return lines + "Prototype: none\n"
        removing, candidate = lane_promote.found(main, slug)
    except Refuse as e:
        msg = f"step spec: {rel} accepted at {accepted[:12]}: {e}; nothing made"
        raise err(msg) from e
    if candidate != accepted:
        msg = (
            f"step spec: {rel} was accepted at prototype candidate {accepted[:12]}, but main's"
            f" newest removing commit of {slug}, {removing[:12]}, removes {candidate[:12]};"
            " nothing made: merge the accepted candidate's spec PR, then rerun"
        )
        raise err(msg)
    return lines + (
        f"Prototype: candidate {accepted}, removed on main by {removing}; the lane's first ticket"
        f" promotes it: octo-feather-lane promote {slug}\n"
    )


def supervisor(ticket: str, wt: Path, made: str, err: type[Exception]) -> dict[str, str]:
    """The supervisor octo-feather-start started at WT for TICKET: its pane, name and workspace."""
    p = subprocess.run(  # its stderr shown as it comes
        [str(START), "--issue", ticket, "--cwd", str(wt)],
        stdout=subprocess.PIPE,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    spawned = dict(w.split("=", 1) for w in p.stdout.split() if "=" in w)
    pane, name = spawned.get("pane", ""), spawned.get("name", "")
    if p.returncode or not pane or not name:
        msg = (
            f"step supervisor: octo-feather-start --issue {ticket} exit {p.returncode}"
            f" (stdout {p.stdout.strip()[:300]!r}, stderr above); {made}"
        )
        raise err(msg)
    return {"pane": pane, "name": name, "workspace": spawned.get("workspace", "?")}


# --- moved from scripts/octo-feather-lane (ticket #1333, evidence/gh1274-split/split.py): start; help: octo-feather-lane --help ---  # noqa: E501


def cmd_start(args: list[str]) -> int:
    """`start` (--help): the logic in scripts/start_lane.py. -h or --help prints its --help entry
    alone, before anything is read (issue 1159: agents/director.md points to it for the steps)."""
    if "-h" in args or "--help" in args:
        doc = HELP["start"]
        print(doc.rstrip())  # noqa: T201
        return 0

    current_kit(live_install(Refuse), Refuse)
    print(start(args, lanes_dir(), Refuse), flush=True)  # noqa: T201
    return 0


# This module's chunks of octo-feather-lane --help, joined in lane_cli.HELP_ORDER by lane_cli.help_doc.  # noqa: E501
HELP = {
    "start": """\
  octo-feather-lane start TICKET|--new TITLE --body-file FILE --goal TITLE --outcome TEXT --brief-file FILE
                          [--spec SPEC]...
                                   the director's lane start, one command, in its checkout of a target
  octo-feather-lane start ... [--shown goal|brief] [--absent goal|brief]
                                   its rerun after an unknown send, naming what the supervisor's pane shows
  octo-feather-lane start -h|--help this entry alone, nothing read or made

`start` (spec issue-lifecycle #acceptance-lane-start) first fetches the kit install's origin (the kit dir this command
runs from, or OCTO_FEATHER_KIT_INSTALL: the install post-merge's step 3 refreshes, by its rule, never a lane's
worktree) and refuses, exit 1 with nothing
made, when main there has a commit the install lacks, naming the install, its commit, main's and the
one fix, `octo-feather-lane kit-refresh` (its entry in octo-feather-lane --help; never a bare fast-forward, which
leaves the install's environment behind its lock; #acceptance-lane-start-current-kit). An install at main is then
refused the same way, exit 1 with nothing made, when its environment is behind its lock, by uv's own check (`uv sync
--project <install> --locked --offline --check`, scripts/kit_env.py env_check; about 0.1 s), naming the install, its
commit, that its environment is behind its lock with what uv said, and the same one fix, `octo-feather-lane kit-refresh`
(#acceptance-lane-start-kit-env). Then, when a merge digest is due, it
prints `merge digest due for ...` (`digest`, below; issue 1340), whatever it does after. Then it reads the lane key (the target's tracker skill's lane-key, as
octo-feather-start resolves it), the ticket (issue-view), the repository (gh repo view) and the caller's
$HERDR_PANE_ID (the director pane), each answer validated and refused naming its field before anything is made
(arguments by argparse). The lane's parent ticket: TICKET, or with --new TITLE --body-file FILE instead (spec
issue-lifecycle #acceptance-lane-start-files) one filed once the director pane, checkout and repository are read: the
tracker skill's issue-create with that title and FILE, a top-level issue, never --parent; it prints `filed=<key>` at
once, so a start that stops later is rerun naming that key as TICKET. A ticket issue-view shows with a parent (a
sub-issue of another issue) is refused naming that parent, before anything is made (#acceptance-lane-start-sub-issue).
It refuses a lane that exists (spec #acceptance-lane-start-exists): when any of lanes/<key>.toml,
the worktree, the branch `<key>` or a Herdr workspace labelled <key> (herdr workspace list) is there and no stopped
start left it, exit 1 naming each, nothing changed, no supervisor started; fetches origin and adds the worktree `<checkout>-<key>` beside the checkout on a
new branch `<key>` from origin's main (each --spec read from that main first, below); starts the supervisor with the octo-feather-start beside this command
(`--issue TICKET --cwd WORKTREE`); writes lanes/<supervisor name>.toml (comms spec #lane-record: supervisor,
repository, issue, goal TITLE, started_at, waiting_on ""); sends the supervisor with herdr-say `/goal TEXT for <key>,
delivered through implement-spec; done when ...`, then the brief: a header (lane key, parent issue, director pane,
worktree, branch, main commit, then each --spec's lines, below), then FILE's text; appends one director log line (comms spec
#handoff-director-prod: issue, note); prints `key=<key> pane=<pane> issue=<TICKET>` (with --new, the filed key). Each step that fails stops it,
exit 1, naming the step and what it made so far; a failed herdr-say is never retried within a run. A stopped start keeps
lanes/<key>.start.json beside the record (its ticket, title, outcome and brief's sha256, then each done step's fact:
main commit, supervisor_begun, supervisor pane, name and workspace, started_at, goal_sent, brief_sent, and goal_unknown or
brief_unknown: a send begun, or one herdr-say ended neither delivered nor rejected); the same start run again
(spec #acceptance-lane-start-rerun) continues from the step that stopped, skipping each done one, so the lane gets one
worktree, one supervisor, one record, the goal and the brief once each and one director log line; a rerun with
another title, outcome or brief is refused naming that file. A send herdr-say rejected (exit 64, 69, 75 or 77: nothing
typed) is sent on the rerun. A send left unknown (any other failure, a timeout 124 or a stall among them; comms spec
#delivery-unknown) is never sent again blind: the rerun refuses, exit 1, naming the step, the supervisor's pane and
what to look at there; look, then rerun the same start with --shown STEP when the pane shows the message (counted
sent), or --absent STEP when it does not and the pane is not compacting (sent once more). Naming either for a step
with no unknown send is refused. The supervisor step is kept begun (supervisor_begun) before octo-feather-start makes
the lane's workspace, so a start stopped in its supervisor's spawn before the agent started (killed while the spawn
waits at memory admission: #1813) is continued by the same start run again: the Herdr workspace labelled <key> it
left, holding no agent (herdr agent list), is the stopped start's own, closed (herdr workspace close), and the
supervisor started anew. A workspace labelled <key> holding an agent, or there while the stopped start kept no
supervisor step begun, is none it made: refused as above. Once the start finishes the file is gone, and a rerun
is refused as any existing lane.

--spec SPEC (prototyping #story-build-context, #acceptance-build-context; issue-lifecycle #lanes-promotion), once per
spec the lane builds: the spec's path in the checkout (docs/specs/<slug>.spec.html). Each is read from origin's main
(the commit the worktree starts from) and its status file there (<slug>.status.json, its accepted_commit) alone, never
from a shaper's session, a review spool (<spec>.review/) or notes; each adds to the brief's Lane facts header, after
the main commit:
  Spec: <path>
  Accepted commit: <sha> (<status file> on main)
  Prototype: candidate <sha>, removed on main by <sha>; the lane's first ticket promotes it: octo-feather-lane promote <slug>
the prototype line when the accepted commit is a prototype candidate in main's history (a merge commit with the
trailer `Prototype-Candidate: <slug>`; octo-feather-prototype --help, The candidate on disk), the removing commit
the newest in main's history carrying `Prototype-Removed: <that candidate>` (octo-feather-spec-pr --help, strip;
`octo-feather-lane --help`, promote, finds the same); else `Prototype: none` (with `(the accepted commit is not in main's history)` when
it is not there). Refused, step spec, exit 1 before the worktree is made: a path outside the checkout or not a
.spec.html main holds; a status file on main with no 40-hex accepted_commit; a candidate main holds no removing commit
of, or whose newest removing commit removes another candidate. A rerun with other --spec values is refused as one with
another brief (its kept `specs`).

The box's settings (spec issue-lifecycle #lanes-start), usage_reserve, usage_head_start, lane_limit and
usage_brake_off_until, are read
by the brake from the box file ${XDG_CONFIG_HOME:-~/.config}/octo-feather/box.toml (one per box, outside the kit's
tracked source, so the owner's edit takes effect on the next start with no commit), else the kit install's
gate-budget.toml (the kit's defaults), else the spec's (usage_reserve 0.1, lane_limit 10, usage_head_start 0.1,
usage_brake_off_until unset); no environment variable or flag sets them. The kit's template, <install>/box.template.toml, lists each with
its default and meaning, commented out, so a copy changes nothing; its header says how to put it in place. Each line
below names each value's source: `box file <path>`, `kit default <install>/gate-budget.toml`, or `kit default
(#lanes-start; <why>)` when gate-budget.toml has none, is no TOML or holds no such value. A box file (validated by the
kit's locked jsonschema against schemas/box-settings.schema.json) that cannot be read or is no TOML, or holds a setting not among those four or one of the wrong kind or range (usage_reserve and
usage_head_start a share from 0 to below 1, lane_limit a whole number 0 or more, usage_brake_off_until an ISO 8601 string or a TOML date-time
in UTC's range), refuses the start before the room, exit 1, nothing made, in one line: `refused (settings): <box
file>: <setting> '<value>' is no <what>; nothing made: set it as <example>, or remove it for the kit default, then
rerun (the settings, their defaults and meanings: <install>/box.template.toml)`; a setting it does not know,
`refused (settings): <box file>: unknown setting '<key>'; nothing made: remove it or correct its name (...)`; a file
that is no TOML, `refused (settings): <box file> is no TOML settings file (<error>); nothing made: fix it or remove
it ...`. No box file is the defaults. A box file value that differs from the last one the director log
(director.handoffs.jsonl in ${XDG_STATE_HOME:-~/.local/state}/octo-feather) holds for its setting (none there: the
kit's default) appends one line to it, {"at", "kind": "setting", "key", "value", "previous", "file"} (a time as its
UTC stamp), and the start says `setting changed: <key> <previous> -> <value> (box file <path>), logged in <log>`,
first, or at the end of a refusal; the same value again logs nothing.

The brake (spec issue-lifecycle #lanes-start, #boundary-lane-start-brake) runs once the kit, the director pane and
the repository are read, before the ticket is read or filed, on every start but the rerun of a stopped one (its
lanes/<key>.start.json there). First the room, before any read: the open lanes, each lane record not archived
(lanes/*.toml in ${XDG_STATE_HOME:-~/.local/state}/octo-feather and in each of its sessions/*/lanes/), each working or
parked. Parked: the latest parked line for its supervisor in its hand-off log beside it (<key>.handoffs.jsonl; a line
of role supervisor, or with no name or the key as its name, as octo-feather-handoff parked reads it) names the pane the
record holds as `supervisor`; octo-feather-start --resume repoints the record, so a resumed lane is working. Every
other open lane is working, one whose supervisor ended unparked (or whose record or log cannot be read) included; no
Herdr call. The working lanes are set against lane_limit (the box's settings, above; 10 when unset), parked
ones taking no place; at or over it the start is refused, exit 1, in one line, `refused (room): <n> of <limit> lanes
working (lane_limit <limit> from <source>): <each working lane's key, a session's named>; <p> parked,
not counted; nothing made: archive a lane (octo-feather-lane archive NAME) or raise lane_limit in
<box file>, then rerun`. Else
it prints `room: <n> of <limit> lanes working, <p> parked (lane_limit from <source>)`, then reads the Claude account's weekly use from the box's model route:
Pi's config ($PI_CODING_AGENT_DIR, else ~/.pi/agent), models.json providers.anthropic baseUrl and apiKey, the key resolved as Pi
resolves it (a leading `!` runs the rest in the shell, its stdout trimmed; else a literal with $NAME and ${NAME} from
the environment), never printed, logged or stored; then GET <baseUrl>/v1/models and one POST <baseUrl>/v1/messages,
max_tokens 1, on the newest listed model whose id holds haiku (else the newest listed), 20 s each. The reading is that
answer's anthropic-ratelimit-unified-7d*-utilization and -reset headers, one weekly window each (7d; 7d_opus or
7d_sonnet when sent), and its Date header is now. Each reading is appended to
${XDG_STATE_HOME:-~/.local/state}/octo-feather/usage-readings.jsonl, one line holding that time and each window's
utilization and reset. Each window is set against its pace line (spec issue-lifecycle #lanes-start-pace,
#lanes-start-pace-formula): head start + (1 - usage_reserve - head start) x the share of the week elapsed, from
the reset less 7 days to the Date, within 0 to 1; the head start usage_head_start (the share allowed at the weekly
reset) and usage_reserve (the box's settings, above; each 0.1 when unset), the two together under 1 or the start is
refused as settings out of range (`refused (settings): usage_head_start <value> from <source> and usage_reserve
<value> from <source> leave no pace line, the two together under 1; nothing made: set usage_head_start under <share>
or usage_reserve under <share> in <box file>, then rerun (...)`). The window with the least room under its line decides; the rate of use takes no part. Under it,
printed before `key=...`: `usage: <window> [<bar>] (= used, | time, ^ pace line) <share> used, <share> of the week
elapsed, pace line <share> (head start <share>, reserve <share>, usage_head_start from <source>, usage_reserve from
<source>), <points> points of
room under it, reset <time>, read at <Date> (<route host>)`, each share in percent to one place. The bar is the
week, reset to reset, in 50 cells of 2%: filled (=) to the share used, a mark at the time through the week (|) and
one at the line (^); two marks in one cell are set side by side, in their order. At or over the line, in any
window, the start is refused, exit 1 before the ticket is read or filed, nothing made, no supervisor (the reading
still stored), in one line: `refused (usage): <the same bar and figures, `<points> points over it` (or `the use at
it`) for the room>; the pace line reaches the use at <time>; no lane started, nothing made: wait until then, or
change usage_reserve in <box file>`, the latest time a line of the windows over it reaches its use; a use over
1 less usage_reserve, which no line reaches before the reset: `...; the use is over <share> (1 less the reserve),
which no pace line reaches before the reset; no lane started, nothing made: wait for the reset at <time>, or
change usage_reserve in <box file>`, `wait until <time>` instead when another window's line reaches its use later. When the usage cannot be read (no providers.anthropic route or key, a key that is no
printable ASCII, a baseUrl no request can be built on, a refused connection or a timeout, a non-2xx answer, an answer
cut short, no model listed, no Date, a utilization that is no finite share from 0 to 2 or a reset not a whole epoch
second after the Date and within a week and an hour of it (the header named), no unified weekly limit headers: an
API-key route, or a route to another provider; any other failure of the read or the brake alike, named by its type
alone) nothing is stored, and each window of this week stored (its reset still ahead of now) is
carried forward from its last reading to now at the burn measured then (from the readings stored before it): the
higher of the week's average (the share over the time since the week began, the reset less 7 days, taken over
no less than its first 6 hours) and the last hours' (from the oldest stored reading of the same window and reset
at least 1 and at most 6 hours old; none, not counted). That carried use is set against the line now, as above. Over it, refused the same
way: `refused (usage, carried): usage not read now (<why>); last reading <window> <share> at <time>, carried to
now at its burn <rate>/h (week average <rate>/h, last 6h <rate>/h or none): <window> [<bar>] ... <carried share>
used, ... reset <time>; the pace line reaches the use at <time>; ...`; under it, it prints `usage: not read
(<why>); last reading ...: <window> [<bar>] ...: the brake did not stop this start`; with no reading this week,
`usage: not read (<why>); no reading this week: the brake did not stop this start`. Now, with no answer had, is the box's clock, or OCTO_FEATHER_NOW (an ISO time, UTC
unless it says so) when set, and said: the line begins with `clock overridden: OCTO_FEATHER_NOW=<value>`. With an
answer had, its Date is now: the override is ignored, the line begins with `clock overridden: OCTO_FEATHER_NOW=<value>
ignored, the answer's Date is now` and the stored line also records that, as its clock.
The owner's dated switch-off (owner ruling 2026-12-04, #1450): usage_brake_off_until (the box's settings, above), a
time (an ISO 8601 string or a TOML date-time, UTC unless it says so). Before it (now as above), a
use at or over the line refuses nothing: the usage line says `<points> points over it` and the start goes on, the reading still taken and stored; every start's usage line, over the line or
under it, ends `; usage brake off until <time> (usage_brake_off_until from <source>)`. From that time on the brake
applies again with no edit, the line (or the refusal) ending `; usage brake off until <time> passed
(usage_brake_off_until from <source>): the brake applies`; a kit default that is no ISO 8601 time (a box file's
refuses the start, above) leaves it applying, ending `; usage_brake_off_until '<value>' in <install>/gate-budget.toml is no ISO 8601 time (...): the brake
applies`, and one that is no time in UTC's range (an offset past year 1 or 9999), `... is no time in UTC's range: the
brake applies`; a gate-budget.toml that is no TOML, `; <install>/gate-budget.toml unreadable (<error>): usage_brake_off_until
not read, the brake applies`. No environment variable or flag switches it; the room refusal stays. Whatever the brake
cannot read, the start is refused only on the room or a use at or over the line, and otherwise the start goes on.

""",  # noqa: E501
}
