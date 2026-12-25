#!/usr/bin/env python3
"""lane_review: octo-feather-lane's verdict, fields, resolution and judge. Moved from scripts/octo-feather-lane, the dispatcher (ticket #1333)."""

import dataclasses
import datetime as dt
import functools
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypedDict, cast

import lane_cli
import merge_ask
from eval_grading import DEFAULT_TIMEOUT
from handoff_log import (
    MalformedLineError,
    encode,
    entries,
    lane_log,
    lane_logs,
    read_log,
    results_dir,
)
from kit_env import kit_python
from lane_cli import KIT, Refuse, gh, pr_number, pr_view, take_repo
from merge_ask import (
    AT_LINE,
    CHECK_SHAPE,
    COMMENT_URL,
    HEAD_LINE,
    MARKER,
    OWNED,
    check_lines,
    outside,
    verdicts,
    where_key,
)
from tracker_calls import SHA, head_matches, utc

if TYPE_CHECKING:
    from collections.abc import Callable


no_traceback = cast("Callable[[Any], Callable[[list[str]], int]]", lane_cli.no_traceback)


git = functools.partial(merge_ask.git, err=Refuse)   # the lane's git calls raise its own Refuse (merge_ask.git)
resolution_files = functools.partial(merge_ask.resolution_files, err=Refuse)   # verdict, resolution (merge_ask)
# --- verdict and merge-ask (issue #48, spec issue-lifecycle #acceptance-merge-ask-evidence) ---

# One comment per reviewed resolution of a main merge, naming the merge (the rule: issue-lifecycle #lanes-one-head).
RESOLUTION_MARKER = "<!-- octo-feather-review-resolution: {} -->"
OWNER_LINE = re.compile(r"^Owner:[ \t]*(.*?)\s*$")
OWNER_SHAPE = re.compile(r"`?([^`\s|]+?)`?:\s+(\S[^|]*?)\s*\|\s*restated:\s*(\S[^|]*?)")
OWNERS_LINE = re.compile(r"^Owners:[ \t]*(.*?)\s*$")
FIELD_LINE = re.compile(r"^([A-Z][A-Za-z-]*(?: [A-Za-z-]+)*):[ \t]*(.*?)\s*$")
RULING_WORD = re.compile(r"\brulings?\b", re.IGNORECASE)   # a field naming a ruling (verdict, Ruling covers)


def owner_lines(text: str) -> tuple[list[dict], bool, list[str]]:
    """(Owner lines as {path, rule, restated}, `Owners: none` given, why unusable) (code-review skill, Verdict step)."""
    owners, nones, why = [], [], []
    for l in outside(text):
        if m := OWNERS_LINE.match(l):
            nones.append(m.group(1))
        elif m := OWNER_LINE.match(l):
            s = OWNER_SHAPE.fullmatch(m.group(1))
            rest = [AT_LINE.sub("", x.strip().strip("`")) for x in s.group(3).split(",")] if s else []
            if not s or not all(rest):
                why.append(f"owner line `{l.strip()}` is not `Owner: <path>: <rule> | restated: none|<path>:<line>[, <path>:<line>...]`"); continue
            owners.append({"path": AT_LINE.sub("", s.group(1)), "rule": s.group(2),
                           "restated": [] if rest == ["none"] else list(dict.fromkeys(rest))})
    bad_none = [v for v in nones if v.strip("`").lower() != "none"]
    if bad_none:
        why.append(f"`Owners: {bad_none[0]}`; `Owners:` takes only `none`; name each owned rule on its own `Owner:` line")
    if not owners and not nones and not why:
        why.append("report names no owned rule: add `Owners: none`, or one `Owner:` line per owned rule the diff writes or changes")
    if owners and nones:
        why.append("report has `Owners: none` and `Owner:` lines; keep the `Owner:` lines")
    return owners, bool(nones) and not bad_none and not owners, why


# One line per finding (form: .agents/skills/code-review/SKILL.md, Verdict step; rule: issue-lifecycle #lanes-review-findings).
FINDING_LINE = re.compile(r"^Finding:[ \t]*(.*?)\s*$")
FINDING_FORM = ("`Finding: block|note | class: <tag> | kind: rule|criterion|test|robustness | at: <path[:line] or public "
                "command>`, then `| breaks: <owner>` (rule, criterion), `| test: <test id>` (test), or `| from: <state> "
                "| planted: none|<what was set by hand> | flow: <public command> | fix: refuse|recover` (robustness; "
                "flow needed when planted is none; optional `| seen: <url> | severe: data-loss|security`)")
FINDING_KEYS = ("class", "kind", "at", "breaks", "test", "from", "planted", "flow", "fix", "seen", "severe")
REPRODUCTION = ("from", "planted", "flow", "fix", "seen")
KIND_NEEDS = {"rule": ("breaks",), "criterion": ("breaks",), "test": ("test",), "robustness": ("from", "planted", "fix")}
CHOICES = {"kind": tuple(KIND_NEEDS), "fix": ("refuse", "recover"), "severe": ("data-loss", "security")}
SEEN = re.compile(r"https?://\S+")   # a `seen:` link to a real occurrence (precondition before recovery)


def would_be_note(f: dict[str, str | None]) -> str | None:
    """Why block F would be a note (a robustness block whose starting state was set by hand or that no public
    command produces, unless it links a state seen for real or is severe; issue-lifecycle #lanes-review-findings),
    else None."""
    return None if f["seen"] or f["severe"] else unreachable(f)


def unreachable(f: dict[str, str | None]) -> str | None:
    """Why robustness block F is not shown reachable (its starting state set by hand, or no public command
    produces it), else None."""
    if f["mark"] != "block" or f["kind"] != "robustness":
        return None
    why = [f"state set by hand: {f['planted']}"] if (f["planted"] or "").lower() != "none" else []
    why += [] if f["flow"] else ["no public command produces its starting state"]
    return "; ".join(why) or None


def finding_lines(text: str) -> tuple[list[dict[str, str | None]], list[str]]:
    """(TEXT's `Finding:` lines in the verdict reader's scope, each {mark, FINDING_KEYS..., would_be_note}, why a
    line is unusable, naming the finding and the field) (form: FINDING_FORM)."""
    found: list[dict[str, str | None]] = []
    why: list[str] = []
    values = [m.group(1) for ln in outside(text) if (m := FINDING_LINE.match(ln))]
    for n, value in enumerate(values, 1):
        mark, *parts = [p.strip() for p in value.split("|")]
        f: dict[str, str | None] = {"mark": mark.strip("`").lower(), **dict.fromkeys(FINDING_KEYS)}
        bad: list[str] = []
        for p in parts:
            k, sep, v = (x.strip().strip("`") for x in p.partition(":"))
            if not sep or k not in FINDING_KEYS or not v or f[k] is not None:
                bad.append(f"`{p}`" + (" repeats a field" if sep and k in FINDING_KEYS and f[k] is not None else ""))
            else:
                f[k] = v
        name = f"finding {n}" + (f" (class {f['class']})" if f["class"] else "") + f" `Finding: {value}`"
        if f["mark"] not in ("block", "note"):
            bad.append(f"starts `{mark}`, not `block` or `note`")
        bad += [f"has {k} `{f[k]}`, not one of {', '.join(c)}" for k, c in CHOICES.items() if f[k] and f[k] not in c]
        if bad:
            why.append(f"{name}: {'; '.join(bad)}; write {FINDING_FORM}")
            continue
        if missing := [k for k in ("class", "kind", "at") if not f[k]]:
            why.append(f"{name} has no `{missing[0]}:`; every finding names class, kind and at; write {FINDING_FORM}")
            continue
        kind = cast("str", f["kind"])
        if kind != "robustness" and (repro := [k for k in REPRODUCTION if f[k]]):
            why.append(f"{name} is kind: {kind} but carries `{repro[0]}:`: a block with a reproduction is robustness "
                       "whatever it cites; write `kind: robustness`, or drop from, planted, flow, fix and seen (a rule or "
                       "criterion block names `breaks:` and `at:`, the line that breaches it; a test block `test:`)")
            continue
        needs = [*KIND_NEEDS[kind], *(["flow"] if kind == "robustness" and (f["planted"] or "").lower() == "none" else [])]
        if missing := [k for k in needs if not f[k]]:
            why.append(f"{name} has no `{missing[0]}:`, which a {kind} finding needs"
                       + (" when planted is none" if missing[0] == "flow" else "") + f"; write {FINDING_FORM}")
            continue
        if f["mark"] == "block" and kind == "robustness" and f["fix"] == "recover" and not SEEN.fullmatch(f["seen"] or ""):
            why.append(f"{name} asks `fix: recover` with no `seen: <url>` linking a real occurrence of its starting state: "
                       "a precondition comes before recovery (issue-lifecycle #lanes-review-findings); ask `fix: refuse`, "
                       "the command refusing that state and naming what is in the way, or link where it was seen for "
                       "real (`| seen: <url>`)")
        found.append({**f, "would_be_note": would_be_note(f)})
    return found, why


def shadow_lines(findings: list[dict[str, str | None]]) -> list[str]:
    """The verdict comment's shadow: each block that would be a note, then their count, when any finding blocks."""
    blocks = [f for f in findings if f["mark"] == "block"]
    notes = [f"Would be note: {f['class']} ({f['would_be_note']})" for f in blocks if f["would_be_note"]]
    return [*notes, f"Shadow: {len(notes)} of {len(blocks)} blocks would be notes"] if blocks else []


# One header line per severe unreachable block (issue-lifecycle #lanes-review-findings; its reader: merge_ask.SEVERE):
# told to the owner, never asked.
CLOSES = " | closes: "
BY_REFUSAL = "refusal of its starting state, with its test"
FOLLOW_UP = "follow-up issue "


def severe_lines(findings: list[dict[str, str | None]]) -> list[str]:
    """`Severe unreachable: <class> | at: <at> | from: <from> | severe: <kind> | closes: <BY_REFUSAL>` for each severe
    block of FINDINGS whose starting state is not shown reachable (unreachable)."""
    return [f"Severe unreachable: {f['class']} | at: {f['at']} | from: {f['from']} | severe: {f['severe']}{CLOSES}{BY_REFUSAL}"
            for f in findings if f["severe"] and unreachable(f)]


def severe_key(line: str) -> str:
    """A `Severe unreachable:` line's block: the line up to what closes it."""
    return line.split(CLOSES, 1)[0].strip()


def posted_severe(header: str) -> list[str]:
    """The `Severe unreachable:` lines of a verdict comment's HEADER (the text before its rounds), as written."""
    return [ln.strip() for ln in header.splitlines() if merge_ask.SEVERE.match(ln)]


def kept_severe(kept: list[str], new: list[str]) -> list[str]:
    """KEPT (the posted comment's lines, each block's closing as last written: a follow-up stays named), then each of
    NEW whose block KEPT lacks: a later round only adds."""
    have = {severe_key(x) for x in kept}
    return [*kept, *dict.fromkeys(x for x in new if severe_key(x) not in have)]


def log_shadow(pr: int, head: str, findings: list[dict[str, str | None]]) -> None:
    """Append one `shadow` line per would-be note to the lane log HERDR_PANE_ID supervises (comms #handoff-kind-shadow),
    or say on stderr why none was written."""
    notes = [f for f in findings if f["would_be_note"]]
    if not notes:
        return
    pane = os.environ.get("HERDR_PANE_ID", "")
    log = lane_log(lane_cli.state_dir(), pane) if pane else None
    if log is None:
        print(f"verdict: {len(notes)} shadow line(s) not logged: this pane ({pane or 'no HERDR_PANE_ID'}) supervises no "
              "lane record in $(octo-feather-state)/lanes", file=sys.stderr)
        return
    at = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
    with log.open("a", encoding="utf-8") as out:   # one write, the kit's way (handoff_log.encode)
        out.write("".join(encode({"at": at, "kind": "shadow", "pr": pr, "head": head, "class": f["class"],
                                  "where": f["at"], "reason": f["would_be_note"]}) + "\n" for f in notes))
    print(f"verdict: {len(notes)} shadow line(s) logged in {log}", file=sys.stderr)


# --- escapes: a would-be note later met for real (issue-lifecycle #lanes-review-findings; comms #handoff-kind-escape;
# the director's condition 1 on #1586: keyed by class and where, never class alone; #1591) ---

Key = tuple[str, str]   # (class, where)


@dataclasses.dataclass(frozen=True)
class Logged:
    """One hand-off log line of kind escape or shadow, with the lane log holding it and SEQ, its place in the
    session's logs read in order (handoff_log.lane_logs, then line by line)."""

    log: Path
    line: dict[str, object]
    seq: int = 0

    @property
    def key(self) -> Key:
        return str(self.line["class"]), where_key(str(self.line["where"]))

    @property
    def when(self) -> dt.datetime:
        return utc(self.line.get("at")) or dt.datetime.min.replace(tzinfo=dt.timezone.utc)


def logged(state: Path, kind: str) -> list[Logged]:
    """Every KIND line (escape or shadow) with a string class and where, across every lane log of session STATE
    (handoff_log.lane_logs); OSError or MalformedLineError on a log that cannot be read."""
    lines = [Logged(log, x, n) for n, (log, x) in enumerate((log, x) for log in lane_logs(state) for x in read_log(log)[0])]
    return [x for x in lines if x.line.get("kind") == kind and isinstance(x.line.get("class"), str)
            and isinstance(x.line.get("where"), str)]


def open_escapes(escapes: list[Logged]) -> dict[Key, list[Logged]]:
    """Each escape key still open, its sightings (escape lines with no commit) that no clear of the key (an escape
    line with a commit) comes after, oldest first. After: in the same log, a later line (its seq), whatever the
    times say (review round 5 at 54dfc53e: a sighting appended in the clear's second was lost); in another log, an
    `at` at or after the sighting's."""
    clears = [e for e in escapes if "commit" in e.line]
    out: dict[Key, list[Logged]] = {}
    for e in sorted(escapes, key=lambda x: (x.when, x.seq)):
        if "commit" not in e.line and not any(
                c.key == e.key and (c.seq > e.seq if c.log == e.log else c.when >= e.when) for c in clears):
            out.setdefault(e.key, []).append(e)
    return out


def read_book(state: Path, what: str) -> tuple[list[Logged], list[Logged]]:
    """(escape lines, shadow lines) of every lane log of STATE; Refuse naming the log and WHAT was not done."""
    try:
        return logged(state, "escape"), logged(state, "shadow")
    except (OSError, UnicodeDecodeError, MalformedLineError) as e:
        raise Refuse(f"a lane log is unreadable ({e}), so the escapes cannot be read: fix that line, then rerun; {what}")


def tripwire(pr: int, head: str, findings: list[dict[str, str | None]]) -> tuple[list[dict[str, str | None]], list[dict[str, str]]]:
    """(FINDINGS with no block labelled a would-be note at an open escape's class and where, the escapes this review
    meets for real: each block with `seen: <url>` whose class and where an earlier would-be note had, a shadow line of
    any lane but this review's own (PR and HEAD), unless an open escape there has that evidence already). Read from
    every lane log of the caller's session state."""
    escapes, shadows = read_book(lane_cli.state_dir(), "nothing posted")
    noted = {s.key for s in shadows if (s.line.get("pr"), s.line.get("head")) != (pr, head)}
    seen = open_escapes(escapes)
    met: list[dict[str, str]] = []
    for f in findings:
        if f["mark"] != "block" or not f["seen"] or not SEEN.fullmatch(f["seen"]):
            continue
        key = (cast("str", f["class"]), where_key(cast("str", f["at"])))
        if key in noted and f["seen"] not in {str(e.line.get("evidence")) for e in seen.get(key, [])}:
            met.append({"class": key[0], "where": key[1], "evidence": f["seen"]})
    shut = {*seen, *((m["class"], m["where"]) for m in met)}
    out = [{**f, "would_be_note": None} if (f["class"], where_key(cast("str", f["at"]))) in shut else f for f in findings]
    return out, list({json.dumps(m, sort_keys=True): m for m in met}.values())


def log_escapes(met: list[dict[str, str]]) -> None:
    """Append one `escape` line per escape MET to the lane log HERDR_PANE_ID supervises (comms #handoff-kind-escape),
    or say on stderr why none was written."""
    if not met:
        return
    pane = os.environ.get("HERDR_PANE_ID", "")
    log = lane_log(lane_cli.state_dir(), pane) if pane else None
    if log is None:
        print(f"verdict: {len(met)} escape line(s) not logged ({', '.join(m['class'] + ' at ' + m['where'] for m in met)}): "
              f"this pane ({pane or 'no HERDR_PANE_ID'}) supervises no lane record in $(octo-feather-state)/lanes; record "
              "each with `octo-feather-lane escape <lane> <class> <where> <evidence url>`", file=sys.stderr)
        return
    append(log, [{"kind": "escape", **m} for m in met])
    for m in met:
        print(f"verdict: escape of class {m['class']} at {m['where']} (seen {m['evidence']}) logged in {log}", file=sys.stderr)


def append(log: Path, lines: list[dict[str, object]]) -> None:
    """LINES, each stamped `at` now, appended to LOG in one write (handoff_log.encode)."""
    at = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%S.%fZ}"   # microseconds: open_escapes orders logs by it
    with log.open("a", encoding="utf-8") as out:
        out.write("".join(encode({"at": at, **x}) + "\n" for x in lines))


def default_branch() -> str:
    """origin's default branch here, as a ref: origin/HEAD's target, else origin/main."""
    rc, ref = git("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD", ok=(0, 1, 128))
    return ref.strip() if not rc and ref.strip() else "origin/main"


def touched(sha: str) -> list[str]:
    """The files commit SHA changes against its first parent (a root commit: every file it holds)."""
    parents = git("rev-list", "--parents", "-n", "1", sha)[1].split()[1:]
    args = ("diff", "--name-only", "--no-renames", parents[0], sha) if parents else ("ls-tree", "-r", "--name-only", sha)
    return [x for x in git(*args)[1].splitlines() if x]


@no_traceback
def cmd_escape(args: list[str]) -> int:
    """`escape LANE CLASS WHERE EVIDENCE` records one by hand; `escape --clear CLASS WHERE COMMIT [--file PATH]` clears
    an open one (--help, escape)."""
    if args[:1] == ["--clear"]:
        return clear_escape(args[1:])
    if len(args) != 4:
        raise Refuse("usage: octo-feather-lane escape LANE CLASS WHERE EVIDENCE | escape --clear CLASS WHERE COMMIT "
                     f"[--file PATH] (got {' '.join(args) or 'nothing'})")
    lane, cls, at, evidence = (a.strip() for a in args)
    if not lane_cli.NAME.fullmatch(lane) or lane.endswith((".toml", ".jsonl")):
        raise Refuse(f"LANE must be the lane record's name without .toml, e.g. gh12 (got {lane!r}); nothing recorded")
    where = where_key(at)
    if not cls or not where or "|" in cls + where:
        raise Refuse(f"CLASS and WHERE must be the block's class tag and its `at:` (got {cls!r}, {at!r}); nothing recorded")
    if not SEEN.fullmatch(evidence):
        raise Refuse(f"EVIDENCE must be an http(s) link to where it was met for real (got {evidence!r}); nothing recorded")
    state = lane_cli.state_dir()
    record = state / "lanes" / f"{lane}.toml"
    if not record.is_file():
        raise Refuse(f"no open lane {lane}: {record} does not exist; name an open lane's record; nothing recorded")
    escapes = read_book(state, "nothing recorded")[0]
    if evidence in {str(e.line.get("evidence")) for e in open_escapes(escapes).get((cls, where), [])}:
        print(f"escape: class {cls} at {where} is open with that evidence already; nothing recorded", file=sys.stderr)
        return 0
    log = record.with_suffix(".handoffs.jsonl")
    append(log, [{"kind": "escape", "class": cls, "where": where, "evidence": evidence}])
    print(f"escape: class {cls} at {where} (seen {evidence}) logged in {log}", file=sys.stderr)
    return 0


def clear_escape(args: list[str]) -> int:
    file = None
    if "--file" in args and args.index("--file") + 1 < len(args):
        i = args.index("--file"); file = args[i + 1].strip().strip("/"); args = args[:i] + args[i + 2:]
    if len(args) != 3 or not SHA.fullmatch(args[2]) or file == "":
        raise Refuse(f"usage: octo-feather-lane escape --clear CLASS WHERE COMMIT [--file PATH], COMMIT a commit sha (got "
                     f"{' '.join(args) or 'nothing'})")
    cls, where, want = args[0].strip(), where_key(args[1]), args[2]
    state = lane_cli.state_dir()
    escapes = read_book(state, "nothing recorded")[0]
    sightings = open_escapes(escapes).get((cls, where))
    if not sightings:
        keys = ", ".join(f"{c} at {w}" for c, w in open_escapes(escapes)) or "none"
        raise Refuse(f"no open escape of class {cls} at {where} in {state / 'lanes'} (open: {keys}); nothing recorded")
    if git("cat-file", "-e", f"{want}^{{commit}}", ok=(0, 1, 128))[0]:
        raise Refuse(f"commit {want} is not in this repo: run it in the repo's checkout after git fetch origin; nothing recorded")
    sha = git("rev-parse", f"{want}^{{commit}}")[1].strip()
    main = default_branch()
    if git("rev-parse", "--verify", "-q", f"{main}^{{commit}}", ok=(0, 1, 128))[0]:
        raise Refuse(f"no {main} here, the default branch: git fetch origin, then rerun; nothing recorded")
    if git("merge-base", "--is-ancestor", sha, main, ok=(0, 1))[0]:
        raise Refuse(f"commit {sha[:12]} is not on {main}, the default branch: an escape clears when its refusal reaches "
                     "main; name the commit on main adding the refusal and its test (git fetch origin first); nothing recorded")
    is_path = not git("cat-file", "-e", f"{sha}:{where}", ok=(0, 1, 128))[0]
    if is_path and file:
        raise Refuse(f"{where} is a path in {sha[:12]}'s tree: --file names the file holding a public command's "
                     "decision; drop it; nothing recorded")
    if not is_path and not file:
        raise Refuse(f"{where} is no path in {sha[:12]}'s tree, so a public command: name the file holding its decision "
                     "with --file PATH; nothing recorded")
    path = file or where
    files = touched(sha)
    if not any(x == path or x.startswith(path.rstrip("/") + "/") for x in files):
        raise Refuse(f"commit {sha[:12]} does not touch {path} (it changes {', '.join(files[:8]) or 'nothing'}"
                     f"{', ...' if len(files) > 8 else ''}): name the commit on {main} adding the refusal at {path} "
                     "and its test; nothing recorded")
    last = sightings[-1]
    append(last.log, [{"kind": "escape", "class": cls, "where": where, "evidence": last.line.get("evidence"), "commit": sha}])
    print(f"escape: class {cls} at {where} cleared by {sha[:12]} on {main}; logged in {last.log}", file=sys.stderr)
    return 0


def cmd_fields(args: list[str]) -> int:
    if len(args) != 1:
        raise Refuse(f"usage: octo-feather-lane fields REPORT|- (got {' '.join(args) or 'nothing'})")
    try:
        report = sys.stdin.read() if args[0] == "-" else Path(args[0]).read_text()
    except (OSError, UnicodeDecodeError) as e:
        raise Refuse(f"cannot read report {args[0]} ({e}): pass a report file, or - for stdin")
    cls, cwhy = check_lines(report)
    checks = []
    for c in cls if cls != ["Checks: none"] else []:
        path, rule, reads, kind = CHECK_SHAPE.fullmatch(c[len("Check: "):]).groups()
        o = OWNED.fullmatch(rule)
        checks.append({"path": path, "rule": o.group(1), "owner": o.group(2).strip(), "reads": reads, "class": kind})
    owners, onone, owhy = owner_lines(report)
    decided, cleared, dwhy = merge_ask.decision_lines(report)
    findings, fwhy = finding_lines(report)
    other = {}
    for l in outside(report):
        m = FIELD_LINE.match(l)
        if m and m.group(1) not in ("Check", "Checks", "Owner", "Owners", "Finding"):
            other.setdefault(m.group(1), []).append(m.group(2))
    print(json.dumps({"Check": {"lines": checks, "none": cls == ["Checks: none"] and not cwhy, "errors": cwhy},
                      "Owner": {"lines": owners, "none": onone and not owhy, "errors": owhy},
                      "Decision": {"owner": decided, "cleared": cleared, "errors": dwhy},
                      "Finding": {"lines": findings, "shadow": shadow_lines(findings), "severe": severe_lines(findings),
                                  "errors": fwhy}, "fields": other}))
    return 0


pr_base = merge_ask.pr_base   # the base a PR's commits are read against (its docstring)


def unnamed_blocks(verdict: str, findings: list[dict[str, str | None]], fwhy: list[str]) -> list[str]:
    """Why a blocking report names no `Finding: block` line (FINDINGS, FWHY: finding_lines), else none."""
    if verdict == "blocking" and not fwhy and not any(f["mark"] == "block" for f in findings):
        return [f"report says `Verdict: blocking` with no `Finding: block` line: name each finding on its own line {FINDING_FORM}"]
    return []


# The review report's forms, oldest first, each with the refusals it added (the rule: issue-lifecycle
# #lanes-review-record). A form change is made here alone: its entry, last, holding each refusal it adds.
# `octo-feather-handoff report` records the last form's name in each result it keeps; verdict asks a report kept under
# an earlier one only the refusals of its form and those before it (report_form).
REPORT_FORMS: "dict[str, tuple[Callable[[str, list[dict[str, str | None]], list[str]], list[str]], ...]]" = {
    "": (),                             # a result kept before forms were recorded
    "finding-lines": (unnamed_blocks,),   # #1604
}


def report_form(report: str) -> str:
    """The form of REPORT (a key of REPORT_FORMS): as the result files of the lane HERDR_PANE_ID supervises record it,
    REPORT found there whole (a file, one entry with its heading, or one entry's report alone; found more than once,
    the latest form; a name REPORT_FORMS lacks, the last); found in none, the last."""
    names, pane = list(REPORT_FORMS), os.environ.get("HERDR_PANE_ID", "")
    log = lane_log(lane_cli.state_dir(), pane) if pane else None
    found: list[int] = []
    for f in sorted(results_dir(log).glob("*.md")) if log else []:
        try:
            text = f.read_text()
        except (OSError, UnicodeDecodeError):
            continue
        whole = text.strip() == report.strip()
        found += [names.index(form) if form in names else len(names) - 1
                  for form, e, r in entries(text) if whole or report.strip() in (e.strip(), r.strip())]
    return names[max(found, default=len(names) - 1)]


@no_traceback
def cmd_verdict(args: list[str]) -> int:
    from merge_ask import pr_commits
    args, repo = take_repo(args)
    res = "--resolution" in args
    args = [a for a in args if a != "--resolution"]
    if len(args) != 3:
        raise Refuse(f"usage: octo-feather-lane verdict PR HEAD REPORT|- [--resolution] [--repo O/R] (got {' '.join(args) or 'nothing'})")
    pr = pr_number(args[0]); want = args[1]
    if not SHA.fullmatch(want):
        raise Refuse(f"HEAD must be a commit sha (7 to 40 hex), got {want!r}")
    try:
        report = sys.stdin.read() if args[2] == "-" else Path(args[2]).read_text()
    except (OSError, UnicodeDecodeError) as e:
        raise Refuse(f"cannot read report {args[2]} ({e}): pass the code review's report file, or - for stdin")
    if not report.strip():
        raise Refuse(f"report {args[2]} is empty: pass the code review's report")
    vs = verdicts(report)
    if not vs:
        raise Refuse("report names no verdict: add a line `Verdict: clear` or `Verdict: blocking` in the verdict reader's scope (scope: .agents/skills/code-review/SKILL.md (Verdict step))")
    if len(set(vs)) > 1:
        raise Refuse(f"report gives verdicts that disagree ({', '.join(vs)}): keep one `Verdict:` line in the verdict reader's scope (scope: .agents/skills/code-review/SKILL.md (Verdict step)), the reviewer's final verdict, then rerun")
    verdict = vs[-1]
    cls, why = check_lines(report)
    decided, cleared, dwhy = merge_ask.decision_lines(report)
    why += dwhy
    prior, pwhy = merge_ask.prior_lines(report)
    why += pwhy
    findings, fwhy = finding_lines(report)
    why += fwhy
    withdrawn, wwhy = merge_ask.withdrawn_lines(report)
    why += wwhy
    form = report_form(report)   # issue-lifecycle #lanes-review-record
    names = list(REPORT_FORMS)
    why += [w for f in names[: names.index(form) + 1] for added in REPORT_FORMS[f] for w in added(verdict, findings, fwhy)]
    earlier = form != names[-1]
    if earlier:
        print(f"verdict: the report's kept result records an earlier form ({form or 'none recorded'}): its round is "
              "posted labelled as of it (issue-lifecycle #lanes-review-record)", file=sys.stderr)
    why += [f"finding `{f['class']}` at {f['at']} is severe ({f['severe']}) and not shown reachable ({unreachable(f)}) "
            f"but asks `fix: {f['fix']}`: only a refusal of its starting state, with its test, closes it in this round "
            "(issue-lifecycle #lanes-review-findings); write `fix: refuse` (where a refusal cannot close it, the "
            "supervisor files its follow-up with `octo-feather-lane follow-up PR` after the verdict is posted)"
            for f in findings if f["severe"] and unreachable(f) and f["fix"] != "refuse"]
    if why:
        raise Refuse("; ".join(why) + "; fix the report, then rerun")
    proxy = [c for c in cls if c.endswith("| class: proxy")]
    if proxy and verdict == "clear":
        raise Refuse(f"report says `Verdict: clear` with a proxy check ({proxy[0]}): a proxy check blocks "
                     "(docs/adr/0008); make it a blocking finding and `Verdict: blocking`, then rerun")
    covers = merge_ask.ruling_covers(report)
    if bad := [u for u in covers if not merge_ask.ruling_form(u)]:
        raise Refuse(f"`Ruling covers: {bad[0]}` is not `Ruling covers: <the URL of the GitHub issue or issue comment "
                     "where the owner's ruling is written>`, as the call links it; fix the report, then rerun")
    if other := next((m.group(1) for ln in outside(report) if (m := FIELD_LINE.match(ln))
                      and m.group(1) != "Ruling covers" and RULING_WORD.search(m.group(1))), None):
        raise Refuse(f"`{other}:` names a ruling in another form: name each ruling the review covers on its own line "
                     "`Ruling covers: <url>`, the URL exactly as the call's log links it (its `ruling`), the only "
                     "form merge-ask reads; fix the report, then rerun")
    d = pr_view(pr, "headRefOid,baseRefName,comments", repo)
    head = cast("str", d["headRefOid"])
    at = [oid for oid, _ in pr_commits(pr, head, pr_base(cast("str | None", d["baseRefName"]) or "", None)) if head_matches(want, oid)]
    if len(at) != 1:
        raise Refuse(f"HEAD {want} is {'ambiguous among the commits' if at else 'not a commit'} of PR #{pr} (head {head[:12]}): "
                     f"push the reviewed head, or name the head the review judged in full")
    judged = at[0]
    findings, met = tripwire(pr, judged, findings)
    shadow = "".join(f"{s}\n" for s in shadow_lines(findings))
    if res:   # the review of a main merge's resolution alone (issue-lifecycle #lanes-one-head)
        _, files = merge_resolution(judged)
        marker = RESOLUTION_MARKER.format(judged.lower())
        was = next((c.get("body") or "" for c in cast("list[dict[str, str]]", d["comments"] or [])
                    if (c.get("body") or "").lstrip().startswith(marker)), "")
        severe = kept_severe(posted_severe(was.split("\n### Findings", 1)[0]), severe_lines(findings))   # as verdict's
        body = (f"{marker}\n## Code review verdict: resolution of a main merge\n\nMerge: {judged}\nFiles: {', '.join(files)}\n"
                f"PR head: {head}\nVerdict: {verdict}\n" + "".join(f"{c}\n" for c in [*cls, *severe]) + shadow
                + f"\n### Findings\n\n{report.strip()}\n")
        out, said = post_comment(pr, repo, cast("list[dict[str, object]]", d["comments"]), marker, body, f"resolution verdict for {judged[:12]}")
        print(f"verdict: {said} ({verdict}, resolution of merge {judged[:12]})", file=sys.stderr)
        if said != "unchanged":   # a rerun posting the same comment logs nothing again
            log_shadow(pr, judged, findings)
        log_escapes(met)   # a rerun too: met holds none already logged
        print(out)
        return 0
    mine = [c for c in cast("list[dict[str, str]]", d["comments"] or []) if (c.get("body") or "").lstrip().startswith(MARKER)]
    base = pr_base(cast("str | None", d["baseRefName"]) or "", None)
    posted = mine[0]["body"] if len(mine) == 1 else ""
    robust = tuple(dict.fromkeys(cast("str", f["class"]) for f in findings if f["mark"] == "block"
                                 and f["kind"] == "robustness")) if verdict == "blocking" else ()
    rounds, k = review_rounds(report, judged, base, posted, verdict, tuple(cls), robust, earlier=earlier,
                              prior=None if prior is None else tuple(prior), decisions=tuple(decided))
    rounds[k] = answered(merge_ask.posted_rounds(posted)[0], rounds, k, withdrawn)
    standing = [(n, c) for n, c in merge_ask.recorded_checks(rounds) if c.endswith("| class: proxy")]
    if rounds[-1].verdict == "clear" and standing:   # issue-lifecycle #lanes-review-record
        raise Refuse("report says `Verdict: clear` while the review record holds a proxy check: " + "; ".join(
            f"round {n}'s `{c}`" for n, c in standing) + " (a proxy check blocks, docs/adr/0008; issue-lifecycle "
            "#lanes-review-record); class it again in this report under that file and rule (its path, a line or none, "
            "and the same rule, `class: exact` or `class: declaration`), withdraw it where that rule allows ("
            + "; ".join(f"`Withdrawn: {merge_ask.subject_text(c)} | reason: <why>`" for _, c in standing)
            + "), or post `Verdict: blocking`; nothing posted")
    lines = [ln for n, r in enumerate(rounds, 1) for ln in r.line(n)]
    was = merge_ask.decision_lines(posted.split(f"\n{merge_ask.ROUNDS}", 1)[0])   # kept: not withdrawable
    rec = merge_ask.record(rounds)   # the prior criteria and owner decisions held (issue-lifecycle #lanes-review-record)
    carried = [x for _, x in rec.of("decision")] + [f"Opt-out cleared: {c}" for c in dict.fromkeys([*was[1], *cleared])]
    if rec.prior is not None:
        carried.append(f"Prior affected: {' '.join(rec.prior) or 'none'}")
    carried += kept_severe(posted_severe(posted.split(f"\n{merge_ask.ROUNDS}", 1)[0]), severe_lines(findings))
    body = (f"{MARKER}\n## Code review verdict\n\nHead: {rounds[-1].end}\nPR head: {head}\nVerdict: {rounds[-1].verdict}\n"
            + "".join(f"{c}\n" for c in [*merge_ask.check_set(rounds), *carried]) + "".join(f"Ruling covers: {u}\n" for u in covers) + shadow
            + f"\n{merge_ask.ROUNDS}\n\n" + "".join(f"{x}\n" for x in lines)
            + f"\n### Findings\n\n{report.strip()}\n")
    out, said = post_comment(pr, repo, d["comments"], MARKER, body, "verdict")
    print(f"verdict: {said} ({verdict}, head {judged[:12]})", file=sys.stderr)
    if said != "unchanged":
        log_shadow(pr, judged, findings)
    log_escapes(met)   # a rerun too: met holds none already logged
    tell_precondition(pr, judged, rounds)   # a rerun too: the lane log says what was told
    print(out)
    return 0


# The director's "narrow the precondition" message (issue-lifecycle #lanes-review-findings; comms
# #handoff-kind-precondition; #1590), sent from the supervisor's pane, as the kit's herdr-say bounds a send.
SAY = KIT / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-say"
TELL_BOUND, TELL_GRACE = 20, 15   # herdr-say --timeout; a send still running TELL_GRACE s past it is killed


def repeated(rounds: list[merge_ask.Round]) -> list[tuple[str, int]]:
    """Each robustness class the last of ROUNDS blocks on that the round before it also blocked on, with the number
    of rounds in a row, up to the last, that blocked on it."""
    out: list[tuple[str, int]] = []
    for c in rounds[-1].robust if rounds else ():
        n = next((k for k, r in enumerate(reversed(rounds)) if c not in r.robust), len(rounds))
        if n >= 2:
            out.append((c, n))
    return out


def tell_precondition(pr: int, head: str, rounds: list[merge_ask.Round]) -> None:
    """Tell the director (`herdr-say --parent`) to narrow the precondition, once per class `repeated` names for the
    round ending at HEAD, and log one `precondition` line each (pr, class, rounds, head) in the lane log
    HERDR_PANE_ID supervises; a class that log already holds for PR and HEAD is not told again. No lane log: nothing
    sent, said on stderr."""
    due = repeated(rounds)
    if not due:
        return
    pane = os.environ.get("HERDR_PANE_ID", "")
    log = lane_log(lane_cli.state_dir(), pane) if pane else None
    if log is None:
        print(f"verdict: the director was not told to narrow the precondition ({', '.join(c for c, _ in due)}): this "
              f"pane ({pane or 'no HERDR_PANE_ID'}) supervises no lane record in $(octo-feather-state)/lanes", file=sys.stderr)
        return
    try:
        lines = read_log(log)[0] if log.exists() else []
    except (OSError, MalformedLineError) as e:
        raise Refuse(f"the verdict is posted; the lane log {log} is unreadable ({e}), so the director was not told to "
                     "narrow the precondition: fix that line, then rerun the same verdict")
    told = {x.get("class") for x in lines if x.get("kind") == "precondition" and x.get("pr") == pr and x.get("head") == head}
    for c, n in due:
        if c in told:
            continue
        msg = (f"narrow the precondition: class {c}, {n} rounds, PR #{pr} (review rounds in a row blocking on this "
               "robustness class; issue-lifecycle #lanes-review-findings)")
        with subprocess.Popen([str(SAY), "--timeout", str(TELL_BOUND), "--parent", msg], stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True) as p:
            try:
                _, err = p.communicate(timeout=TELL_BOUND + TELL_GRACE)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                _, err = p.communicate()
                err = f"still running {TELL_BOUND + TELL_GRACE} s on, killed"
        if p.returncode:
            raise Refuse(f"the verdict is posted; the director was not told to narrow the precondition (class {c}): "
                         f"herdr-say exited {p.returncode} ({' '.join(err.split())[:300]}): rerun the same verdict "
                         "to send it")
        at = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
        with log.open("a", encoding="utf-8") as out:
            out.write(encode({"at": at, "kind": "precondition", "pr": pr, "class": c, "rounds": n, "head": head}) + "\n")
        print(f"verdict: told the director to narrow the precondition (class {c}, {n} rounds); logged in {log}",
              file=sys.stderr)


class Comment(TypedDict):
    """A PR comment as follow-up reads it (schemas/gh-pr-verdict-comments.schema.json)."""

    body: str
    url: str


class VerdictComments(TypedDict):
    """`gh pr view PR --json headRefOid,baseRefName,comments`, as that schema admits it."""

    headRefOid: str
    baseRefName: str
    comments: list[Comment]


VERDICT_COMMENTS = KIT / "schemas" / "gh-pr-verdict-comments.schema.json"


def verdict_comments(pr: int, repo: str | None) -> VerdictComments:
    """PR's head, base and comments, gh's answer validated once against VERDICT_COMMENTS by the kit's locked jsonschema
    (quality #acceptance-edge-validated), then trusted."""
    d = pr_view(pr, "headRefOid,baseRefName,comments", repo)
    p = kit_python("-c", merge_ask.VALIDATE, str(VERDICT_COMMENTS), stdin=json.dumps(d), capture=True)
    if p.returncode:
        said = "; ".join(p.stderr.strip().splitlines())[:300] or f"exit {p.returncode}"
        raise Refuse(f"gh pr view {pr}'s answer fails schemas/{VERDICT_COMMENTS.name} ({said}): check the gh on PATH "
                     "(gh --version); nothing filed")
    return cast("VerdictComments", d)


def rewritten(body: str, lines: dict[str, str]) -> str:
    """Verdict comment BODY, each header line a key of LINES replaced by its value; the report quoted under it
    never rewritten."""
    header, sep, rest = body.partition("\n### Findings\n")
    return "\n".join(lines.get(ln.strip(), ln) for ln in header.split("\n")) + sep + rest


@no_traceback
def cmd_follow_up(args: list[str]) -> int:
    """`follow-up PR [--repo O/R]` (--help, follow-up): one issue per open severe unreachable block of PR's review
    comments (its verdict comment and each resolution verdict), filed through the target's tracker skill, that comment
    then naming it as closing that block."""
    args, repo = take_repo(args)
    if len(args) != 1:
        raise Refuse(f"usage: octo-feather-lane follow-up PR [--repo O/R] (got {' '.join(args) or 'nothing'})")
    pr = pr_number(args[0])
    d = verdict_comments(pr, repo)
    mine = [c for c in d["comments"] if c["body"].lstrip().startswith(MARKER)]
    resolved = [c for c in d["comments"] if merge_ask.RESOLUTION_HEAD.match(c["body"].lstrip())]
    if len(mine) > 1 or not [*mine, *resolved]:
        raise Refuse(f"PR #{pr} has {len(mine)} review verdict comments and {len(resolved)} resolution verdicts: "
                     f"post the verdict with `octo-feather-lane verdict {pr} <head> <report>`"
                     + (", or delete all but one verdict comment" if mine else "") + "; nothing filed")
    filed: list[str] = []
    for c in [*mine, *resolved]:
        filed += follow_up_comment(pr, repo, d, c)
    if not filed:
        print(f"follow-up: nothing to file: PR #{pr}'s review comments have no open severe unreachable block",
              file=sys.stderr)
    print("\n".join(filed))
    return 0


def follow_up_comment(pr: int, repo: str | None, d: VerdictComments, c: Comment) -> list[str]:
    """Review comment C of PR (D its view): one issue filed per open severe unreachable block, then C rewritten to
    name it, before the next (a rerun files nothing twice); the lines rewritten."""
    from tracker_calls import tracker
    marker = c["body"].lstrip().split("\n", 1)[0]   # the comment's own marker line, which post_comment finds it by
    what = "verdict" if marker == MARKER else "resolution verdict"
    body, url = c["body"], c["url"]
    header, _, report = body.partition("\n### Findings\n")
    lines = posted_severe(header.split(f"\n{merge_ask.ROUNDS}", 1)[0])
    current = {severe_key(x): f for f in finding_lines(report)[0] for x in severe_lines([f])}
    todo = [x for x in lines if x.endswith(CLOSES + BY_REFUSAL) and severe_key(x) in current]
    named = [x for x in lines if x.split(CLOSES, 1)[-1].startswith(FOLLOW_UP)]
    if named and not todo:
        print(f"follow-up: {what} {url}: {len(named)} block(s) closed by a follow-up issue already", file=sys.stderr)
    env = {"GH_REPO": repo} if repo else None
    comments: list[Comment] = [c]
    filed: dict[str, str] = {}
    for x in todo:
        f = current[severe_key(x)]
        line = " | ".join([f"Finding: {f['mark']}", *(f"{k}: {f[k]}" for k in FINDING_KEYS if f[k])])
        text = (f"Follow-up of a severe unreachable review block of PR #{pr} (issue-lifecycle #lanes-review-findings): "
                f"a refusal of its starting state cannot close it in the lane, so this issue holds its reproduction; "
                f"the owner is told, not asked. Review comment: {url} (PR head {d['headRefOid']} onto "
                f"{d['baseRefName']})\n\n{line}\n\n## The review report\n\n{report.strip()}\n")
        title = f"Severe unreachable: {f['class']} at {f['at']} (PR #{pr})"
        key = tracker("issue-create", "--title", title, "--body-file", "-", err=Refuse, env=env, stdin=text).strip()
        if not key or len(key.split()) != 1:
            raise Refuse(f"issue-create printed {key[:200]!r}, no issue key: check the tracker; the review comments "
                         "name each follow-up filed before it, rerun to file the rest")
        filed[x] = f"{severe_key(x)}{CLOSES}{FOLLOW_UP}{key}"
        body = rewritten(body, filed)
        post_comment(pr, repo, comments, marker, body, what)
        comments = [Comment(body=body, url=url)]
        print(f"follow-up: filed issue {key} for {severe_key(x)}; the {what} names it as closing that block",
              file=sys.stderr)
    return list(filed.values())


RANGE_LINE = re.compile(r"^Range:[ \t]*(.*?)\s*$")
RANGE = re.compile(r"`?([0-9a-fA-F]{7,40})\.\.([0-9a-fA-F]{7,40})`?")


def review_rounds(report: str, judged: str, base: str, posted: str, verdict: str, checks: tuple[str, ...],
                  robust: tuple[str, ...] = (), *, earlier: bool = False, prior: tuple[str, ...] | None = None,
                  decisions: tuple[str, ...] = ()) -> tuple[list[merge_ask.Round], int]:
    """(the rounds of POSTED (the PR's verdict comment, '' for none) with the review REPORT of JUDGED (its VERDICT,
    CHECKS, ROBUST block classes, PRIOR criteria and owner DECISIONS; EARLIER: kept under an earlier form) added, its
    Range checked against git and BASE, the PR's base branch, the new round's index) (#1220; the rules: --help,
    verdict, Review rounds)."""
    said = [m.group(1) for l in outside(report) if (m := RANGE_LINE.match(l))]
    form = "`Range: <from>..<to>`, the commit the review diffed from and the head it reviewed (scope: .agents/skills/code-review/SKILL.md (Verdict step))"
    if not said:
        raise Refuse(f"report names no Range: add {form}, then rerun")
    if len(set(said)) > 1:
        raise Refuse(f"report gives Ranges that disagree ({', '.join(said)}): keep one {form}, then rerun")
    m = RANGE.fullmatch(said[0])
    if not m:
        raise Refuse(f"`Range: {said[0]}` is not {form}, each a commit sha (7 to 40 hex); fix the report, then rerun")
    ends: list[str] = []
    for x in m.groups():
        rc, sha = git("rev-parse", "--verify", "-q", f"{x}^{{commit}}", ok=(0, 1, 128))
        if rc:
            raise Refuse(f"Range {said[0]}: {x} is not a commit here: git fetch origin, or fix the report's Range")
        ends.append(sha.strip())
    start, end = ends
    if end != judged:
        raise Refuse(f"Range {said[0]} ends at {end[:12]}, not HEAD {judged[:12]}: the Range's head is the head the review "
                     "judged; fix the report's Range or HEAD, then rerun")
    if git("merge-base", "--is-ancestor", start, end, ok=(0, 1))[0]:
        raise Refuse(f"Range {said[0]}: {start[:12]} is not an ancestor of {end[:12]}: a review diffs from a commit "
                     "before the head it reviews; fix the report's Range, then rerun")
    rounds = merge_ask.posted_rounds(posted)[0]
    for k, r in enumerate(rounds):   # a legacy Head as a commit here, so a delta may start on it
        if r.kind == "legacy":
            rc, sha = git("rev-parse", "--verify", "-q", f"{r.end}^{{commit}}", ok=(0, 1, 128))
            rounds[k] = dataclasses.replace(r, end=sha.strip() if not rc else r.end)
    last = rounds[-1] if rounds else None
    kind: merge_ask.Kind
    same = [k for k, r in enumerate(rounds) if (r.start, r.end) == (start, end)]
    if same:   # the report superseding a posted round, replaced in place (issue-lifecycle #lanes-review-record)
        k = same[-1]
        new = merge_ask.Round(start, end, rounds[k].kind, verdict, checks, robust, earlier, prior, decisions)
        return [*rounds[:k], new, *rounds[k + 1:]], k
    if last and start == last.end:
        kind = "delta"
    elif not git("merge-base", "--is-ancestor", start, base, ok=(0, 1, 128))[0]:
        kind = "full"
    else:
        fork = git("merge-base", base, end, ok=(0, 1))[1].strip()[:12] or base
        at = f"at {last.end[:12]}, the head the last posted round ended on" if last else "at the head of a posted round (none is posted)"
        raise Refuse(f"Range {said[0]} starts neither on {base} (a full round: the lane from main) nor {at} (a delta "
                     f"round): post the round that reviewed up to {start[:12]} first, or review the lane from "
                     f"{fork} ({base}) and post that report")
    return [*rounds, merge_ask.Round(start, end, kind, verdict, checks, robust, earlier, prior, decisions)], len(rounds)


def answered(old: list[merge_ask.Round], rounds: list[merge_ask.Round], k: int,
             withdrawn: list[tuple[tuple[str, ...], str, str]]) -> merge_ask.Round:
    """Round K of ROUNDS, the report's (OLD the rounds posted before it), with its WITHDRAWN lines recorded, by the
    review record's rule (issue-lifecycle #lanes-review-record); refused, nothing posted, as --help (verdict, Review
    rounds) says."""
    new, sup = rounds[k], old[k] if len(old) == len(rounds) else None
    held = merge_ask.record(old).held
    if sup:
        held |= {key: (k + 1, x) for x in sup.entries() if (key := merge_ask.entry_subject(x))}
    mine = {merge_ask.entry_subject(x) for x in new.entries()}

    def way(x: str) -> str:
        return f"`Withdrawn: {merge_ask.subject_text(x)} | reason: <why>`"

    files: set[str] | None = None
    gone: list[merge_ask.Withdrawal] = []
    for key, text, reason in withdrawn:
        if key in mine:
            raise Refuse(f"`Withdrawn: {text}` withdraws what this report names: keep one of them; nothing posted")
        if key not in held:
            holds = "; ".join(f"round {n}'s `{x}` ({way(x)})" for n, x in held.values()) or "nothing"
            raise Refuse(f"`Withdrawn: {text}` names nothing the review record holds (issue-lifecycle "
                         f"#lanes-review-record); it holds: {holds}; nothing posted")
        n, x = held[key]
        if key[0] == "check" and files is None and n != k + 1 and new.kind != "full":
            files = set(git("diff", "--name-only", new.start, new.end)[1].split())
        if n != k + 1 and new.kind != "full" and not (key[0] == "check" and key[1] in (files or set())):
            r = rounds[n - 1]
            raise Refuse(f"`Withdrawn: {text}`: round {n}'s `{x}` is withdrawn only by the report superseding round {n} "
                         f"(`Range: {r.start[:12]}..{r.end[:12]}`), a review of the whole lane"
                         + (f", or a round whose range changes {key[1]}" if key[0] == "check" else "")
                         + " (issue-lifecycle #lanes-review-record); nothing posted")
        gone.append(merge_ask.Withdrawal(x, n, reason))
    said = {key for key, _, _ in withdrawn}
    if left := [x for x in (sup.entries() if sup else []) if (key := merge_ask.entry_subject(x)) not in mine | said]:
        raise Refuse(f"this report supersedes round {k + 1} (`Range: {new.start[:12]}..{new.end[:12]}`) and leaves "
                     "unanswered: " + "; ".join(f"round {k + 1}'s `{x}`" for x in left) + " (issue-lifecycle "
                     "#lanes-review-record); name each again in this report, or withdraw it: "
                     + "; ".join(way(x) for x in left) + "; nothing posted")
    kept = [w for w in (sup.withdrawn if sup else ()) if merge_ask.entry_subject(w.entry) not in mine | said]
    return dataclasses.replace(new, withdrawn=(*kept, *gone))


def merge_resolution(merge: str) -> tuple[str, list[str]]:
    """(MERGE's full sha, the files its resolution changed), refused for a commit that is not a merge or a merge that
    changes nothing beyond git's automatic merge (no resolution to review)."""
    if git("cat-file", "-e", f"{merge}^{{commit}}", ok=(0, 1, 128))[0]:
        raise Refuse(f"commit {merge} is not in this repo: run it in the lane worktree after git fetch origin")
    sha, *parents = git("rev-list", "--parents", "-n", "1", merge)[1].split()
    if len(parents) < 2:
        raise Refuse(f"commit {sha[:12]} is not a merge: a resolution review covers a merge of main; any other change needs a full review")
    files = resolution_files(sha)
    if not files:   # which merge keeps the verdict with no review: spec #lanes-one-head
        raise Refuse(f"merge {sha[:12]} changes nothing beyond git's automatic merge: there is no resolution to review "
                     "(a clean merge keeps the review verdict by merge-ask's check alone)")
    return sha, files


@no_traceback
def cmd_resolution(args: list[str]) -> int:
    if len(args) != 1 or not SHA.fullmatch(args[0]):
        raise Refuse(f"usage: octo-feather-lane resolution MERGE, MERGE a commit sha (got {' '.join(args) or 'nothing'})")
    sha, files = merge_resolution(args[0])
    subject = git("log", "-1", "--format=%s", sha)[1].strip()
    print(f"Resolution of merge {sha} {subject[:60]!r} (git show --remerge-diff; issue-lifecycle #lanes-one-head):")
    print(f"Files: {', '.join(files)}")
    print(git(*merge_ask.driver_config(sha), "show", "--remerge-diff", "--format=", sha)[1].strip("\n"))
    return 0


def post_comment(pr: int, repo: str | None, comments: list, marker: str, body: str, what: str) -> tuple[str, str]:
    """Create, or update in place, PR's one comment starting with MARKER (a WHAT comment): (its URL, created|updated|unchanged)."""
    mine = [c for c in comments or [] if (c.get("body") or "").lstrip().startswith(marker)]
    if len(mine) > 1:
        raise Refuse(f"PR #{pr} has {len(mine)} {what} comments ({' '.join(c.get('url') or '?' for c in mine)}): delete all but one, then rerun")
    api = f"repos/{repo or '{owner}/{repo}'}"
    if mine:
        m = COMMENT_URL.fullmatch(mine[0].get("url") or "")
        if not m:
            raise Refuse(f"{what} comment has no issuecomment URL ({mine[0].get('url')!r}): delete it, then rerun")
        if mine[0]["body"].strip() == body.strip():
            return mine[0]["url"], "unchanged"
        call, said = ["-X", "PATCH", f"{api}/issues/comments/{m.group(3)}"], "updated"
    else:
        call, said = ["-X", "POST", f"{api}/issues/{pr}/comments"], "created"
    with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
        json.dump({"body": body}, f); f.flush()
        out = gh(["api", *call, "--input", f.name, "--jq", ".html_url"],
                 f"the {what} comment was not {said}; fix the cause (gh auth status, network), then rerun").strip()
    if not COMMENT_URL.fullmatch(out):
        raise Refuse(f"comment {said} but gh printed no comment URL ({out[:100]!r}): rerun to print it")
    return out, said


# --- the advisory judge (spec judgment #boundary-advisory-judge, #rule-advisory, issue #156) ---

EVALS = KIT / "evals"
JUDGMENT_MARKER = "<!-- octo-feather-model-judgment: {} -->"
STATE_MAX = 20000   # state characters quoted in the comment (GitHub caps a comment at 65536)


def qa_module():
    """scripts/octo-feather-qa, whose classify() is the one classify path (the bench's): one mechanism, not a second."""
    loader = importlib.machinery.SourceFileLoader("octo_feather_qa", str(KIT / "scripts" / "octo-feather-qa"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("octo_feather_qa", loader))
    loader.exec_module(mod)
    return mod


def calibration(cal: dict, qid: str) -> str:
    """The question's calibration status (spec judgment#rule-calibration) from its suite.json calibration: the kit model's
    held-out accuracy and Brier against its threshold, proposed or accepted. Display only: no gate reads it (#rule-advisory)."""
    ho, th = cal.get("held_out"), cal.get("threshold")
    try:
        acc, brier = float(ho["accuracy"]), float(ho["brier"])
        amin, bmax, accepted = float(th["accuracy_min"]), float(th["brier_max"]), th["accepted"]
    except (TypeError, KeyError, ValueError):
        raise Refuse(f"question {qid} has no calibration record: copy its bench's held-out accuracy and Brier and its threshold "
                     f"into evals/judgment-{qid}/suite.json calibration (shape: scripts/check-evals --help)")
    if accepted is not True:
        status = "no accepted threshold"
    elif acc >= amin and brier <= bmax:
        status = "meets accepted threshold"
    else:
        status = "below accepted threshold"
    return (f"{status} (held-out accuracy {acc:.3f}, Brier {brier:.3f}; threshold held-out accuracy >= {amin:.3f} and "
            f"Brier <= {bmax:.3f}, {'accepted' if accepted is True else 'proposed, not accepted'})")


@no_traceback
def cmd_judge(args: list[str]) -> int:
    args, repo = take_repo(args)
    state_file = None
    if "--state" in args and args.index("--state") + 1 < len(args):
        i = args.index("--state"); state_file = args[i + 1]; args = args[:i] + args[i + 2:]
    if len(args) != 2 or state_file is None:
        raise Refuse(f"usage: octo-feather-lane judge PR QUESTION --state FILE|- [--repo O/R] (got {' '.join(args) or 'nothing'})")
    pr = pr_number(args[0]); qid = args[1]
    suites = {p.parent.name[len("judgment-"):]: json.loads(p.read_text()) for p in sorted(EVALS.glob("judgment-*/suite.json"))}
    suites = {k: s for k, s in suites.items() if s.get("kind") == "judgment"}
    if qid not in suites:
        raise Refuse(f"no judgment question {qid!r}: name one of {', '.join(sorted(suites))} (evals/judgment-<question>/)")
    suite = suites[qid]
    try:
        model = qa_module().judgment_model(EVALS)   # the one reader of the one record (spec judgment#rule-one-model)
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Refuse(f"no kit judgment model ({e}): record it in evals/judgment-model.json (shape: scripts/check-evals --help)")
    if not isinstance(suite.get("calibration"), dict):
        raise Refuse(f"question {qid} has no calibration of the kit's model {model}: bench it (just qa --suite judgment-{qid}) "
                     f"and record `calibration` in evals/judgment-{qid}/suite.json (shape: scripts/check-evals --help)")
    cal = calibration(suite["calibration"], qid)
    q = json.loads((EVALS / f"judgment-{qid}" / "question.json").read_text())
    try:
        state = sys.stdin.read() if state_file == "-" else Path(state_file).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Refuse(f"cannot read state {state_file} ({e}): pass the file holding what the question is asked about "
                     f"(its shape: {q['state_shape']}), or - for stdin")
    if not state.strip():
        raise Refuse(f"state {state_file} is empty: pass what the question is asked about (its shape: {q['state_shape']})")
    d = pr_view(pr, "headRefOid,comments", repo)
    head = d["headRefOid"]
    review = [c for c in d["comments"] or [] if (c.get("body") or "").lstrip().startswith(MARKER)]
    rh = HEAD_LINE.search((review[0].get("body") or "").split("\n### Findings", 1)[0]) if len(review) == 1 else None
    if not rh:
        raise Refuse(f"no code review verdict comment on PR #{pr}: the judge answers beside the review; post it first with "
                     f"`octo-feather-lane verdict {pr} <head> <report>`" + (f" (found {len(review)}, keep one)" if review else ""))
    gate = subprocess.run([str(KIT / "scripts" / "check-gate-free"), "--refuse", "the advisory judge (octo-feather-lane judge)"],
                          stdout=subprocess.PIPE, text=True)
    if gate.stdout.strip() != "gate-free: ok":
        raise Refuse("refused inside just check, which stays deterministic and free (message above)")
    qa = qa_module()
    inp = {"question": q["question"], "labels": q["labels"], "criteria": {lb: q["label_help"][lb] for lb in q["labels"]},
           "cases": [{"id": "state", "state": state}], "classifiers": [model]}
    bench, _, _, problem = qa.classify(qa.qc_sandbox(), inp, int(suite.get("timeout_s", DEFAULT_TIMEOUT)), f"judge-{pr}-{qid}",
                                      purpose="judge")
    if problem:
        raise Refuse(f"the classify run failed ({problem}): fix the cause, then rerun")
    if model not in (bench.get("benched") or []):
        why = "a moving alias, never called" if model in (bench.get("skipped") or []) else "not an available classifier"
        raise Refuse(f"the kit's judgment model {model} is {why} (available: {', '.join(bench.get('available') or []) or 'none'}): "
                     f"check Pi's models and auth, or rebench and record another in evals/judgment-model.json")
    rows = bench.get("rows") or []
    _, _, choice, probs, _, ei = rows[0] if rows else (None, None, None, None, None, None)
    if choice not in q["labels"]:
        err = (bench.get("errors") or [])[ei] if ei is not None else f"answer {choice!r} is not one of {q['labels']}"
        raise Refuse(f"{model} gave no answer ({err}): rerun, or check the provider")
    conf = (probs or [None] * len(q["labels"]))[q["labels"].index(choice)]
    conf_s = f"{conf:.3f}" if isinstance(conf, (int, float)) else "unreported"
    fence = "`" * max(3, 1 + max((len(m) for m in re.findall(r"`+", state)), default=0))
    quoted = state if len(state) <= STATE_MAX else state[:STATE_MAX] + f"\n[... {len(state) - STATE_MAX} more characters]"
    marker = JUDGMENT_MARKER.format(qid)
    body = (f"{marker}\n## Model judgment: {qid}\n\nJudgment: {qa.JUDGMENT}\nQuestion: {qid}\nModel: {model}\nAnswer: {choice}\n"
            f"Confidence: {conf_s}\nCalibration: {cal}\nPR head: {head}\nReview head: {rh.group(1)}\n"
            f"State: {Path(state_file).name if state_file != '-' else 'stdin'} (sha256 {hashlib.sha256(state.encode()).hexdigest()[:12]}, "
            f"{len(state)} characters)\nModel record: evals/judgment-model.json\n"
            f"Calibrated by: {suite['calibration'].get('evidence', f'evals/judgment-{qid}/suite.json')}\n\n"
            f"### Question\n\n{q['question']}\n\n### State\n\n{fence}text\n{quoted.rstrip()}\n{fence}\n")
    out, said = post_comment(pr, repo, d["comments"], marker, body, f"{qid} judgment")
    print(f"judge: {said} ({qid}: {choice}, confidence {conf_s}, model judgment by {model}; calibration: {cal})", file=sys.stderr)
    print(out)
    return 0


# This module's chunks of octo-feather-lane --help, joined in lane_cli.HELP_ORDER by lane_cli.help_doc.
HELP = {
    "verdict-usage": """\
  octo-feather-lane verdict PR HEAD REPORT|- [--resolution] [--repo O/R]
                                   create, or update in place, the PR's one review verdict
                                   comment (marker, head, verdict, check set, rounds, findings); prints its URL
  octo-feather-lane resolution MERGE
                                   the code reviewer's brief after a main merge that resolved a conflict or
                                   changed anything beyond git's automatic merge (when: issue-lifecycle
                                   #lanes-one-head): its files and what `git show --remerge-diff` prints for it,
                                   read with the merge driver (merge-ask, Status files)
""",
    "judge": """\
  octo-feather-lane judge PR QUESTION --state FILE|- [--repo O/R]
                                   the kit's judgment model answers it on FILE's text; create, or
                                   update in place, the PR's one comment for QUESTION, labelled a model judgment

`judge` (spec judgment #boundary-advisory-judge) runs beside a code review: it refuses until the PR has
its verdict comment. QUESTION is a judgment suite's name without `judgment-` (test-quality, exact-or-proxy,
ticket-slice, call-evidence); every question is asked of the kit's one judgment model, evals/judgment-model.json
`model` (spec judgment#rule-one-model).
The caller names the state (a file, or - for stdin), in the question's state_shape (evals/judgment-<id>/question.json);
nothing is derived from prose. It runs through octo-feather-qa's classify path (the bench's Pi extension command,
no agent, in the qa sandbox; what it calls: octo-feather-qa --help; refused inside a check run), asking only that model.
The comment carries `Judgment: model judgment ...`, Question, Model, Answer, Confidence (the chosen label's
probability), Calibration (the question's held-out accuracy and Brier and its threshold from suite.json `calibration`, proposed or
accepted, and its status: below accepted threshold, no accepted threshold or meets accepted threshold; spec judgment
#rule-calibration), PR head, Review head (the verdict comment's), then the question and the state; prints its URL.
merge-ask, on pass, prints each such comment as one line under `Model judgments` after the section, beside the
review verdict; no gate reads one (spec judgment #rule-advisory): merge-ask passes or fails the same without it.

`verdict` writes through gh (never under the qc sandbox's offline gh). REPORT is the code review's
report, a file or - for stdin. Its fields (the verdict, the check field, the Owner field) and the
reader scope: .agents/skills/code-review/SKILL.md step 4, **Report fields**. The last verdict line
in scope is the verdict, and lines that disagree are refused. What the check field classifies:
docs/adr/0008, Who builds what. Refused: no
verdict, neither check form, both, a malformed Check line, a class other than exact, proxy or declaration, and
a `class: proxy` line with `Verdict: clear` (a proxy check blocks; the declaration class: docs/adr/0008 rung 2), and a
`Verdict: clear` report the review record refuses (below), naming each proxy check it leaves standing as the record
holds it, its round and the ways out, the `Withdrawn:` line among them; nothing posted. The comment's header carries
the lines; merge-ask prints them under the section for the owner. It also carries the report's owner decision
lines and `Opt-out cleared: <commit sha>` lines (form: Report fields, above; refused: an owner decision line with
nothing after its colon, a cleared value that is no sha), the owner decisions as the review record holds them
(below), the cleared lines of the comment it replaces kept: only merge-ask's tier reads them (merge-ask, Reasons).
It carries a `Prior affected:` line too, the criteria the review record holds (`none` when no round names one;
refused: a line in another form): merge-ask reads it (merge-ask, Prior affected). The header carries the report's `Ruling covers:
<url>` lines too, each the URL a spec call links as its ruling (scripts/octo-feather-spec-status, call log; refused
in another form, as is any other field line in scope whose name holds the word ruling or rulings, as
`Rulings: ... covered by #1458's ...`, naming that field and this form): the reviewer's word that the
owner's ruling covers that call's change (merge-ask's tier, below);
each post carries the report's own, never an earlier round's.
Findings (rule: issue-lifecycle #lanes-review-findings; form: Report fields, above): one `Finding:` line per
finding, `Finding: block|note | class: <tag> | kind: rule|criterion|test|robustness | at: <path[:line] or public
command>`, then `| breaks: <owner>` for rule and criterion, `| test: <test id>` for test, `| from: <state> |
planted: none|<what was set by hand> | flow: <public command> | fix: refuse|recover` for robustness (flow
needed when planted is none), optionally `| seen: <url> | severe: data-loss|security`. Refused, naming the
finding and the field: `Verdict: blocking` with no `Finding: block` line, a line missing a field its kind needs,
an unknown, repeated or empty field, a value outside its choices, and a rule, criterion or test line carrying
from, planted, flow, fix or seen (a block with a reproduction is robustness whatever it cites). Shadow (no
verdict changes): a robustness block whose `planted:` is not none, or with no `flow:`, would be a note, unless it
carries `seen:` (a state seen for real) or `severe:` (below); the header
carries one `Would be note: <class> (<reason>)` line each, then `Shadow: <k> of <n> blocks would be notes` when
any finding blocks, and a post that changes the comment appends one `shadow` line per such block (pr, head,
class, where, reason: comms #handoff-kind-shadow) to the hand-off log of the lane whose record names the caller's
HERDR_PANE_ID its supervisor (as `octo-feather-handoff spawn --caller` finds it); none: nothing written, said on
stderr. Severe (owner's rule, #1586: told, not asked): a block with `severe:` is never a would-be note; one not
shown reachable (planted not none, or no flow) must ask `fix: refuse`, else refused (only a refusal of its state,
with its test, closes it in that round), and the header carries one `Severe unreachable: <class> | at: <at> |
from: <from> | severe: <kind> | closes: refusal of its starting state, with its test` line each, kept by later
rounds (a later round only adds; a line `follow-up` rewrote keeps its issue), a --resolution comment's by a
later post for the same merge; merge-ask and digest show them.
Precondition first (#1590): a robustness block asking `fix: recover` with no `seen: <url>` (an http(s) link to
where its starting state was met for real) is refused, naming the finding and `fix: refuse` (the command refusing
that state, naming what is in the way) as the fix to ask for. Each round of a blocking report keeps its robustness
blocks' classes (`  - Robustness blocks: <class> | <class>` under its round line). When the round posted blocks
on a robustness class the round before it also blocked on, verdict, after the post, sends the director
`narrow the precondition: class <c>, <n> rounds, PR #<pr> (...)` (n: the rounds in a row, up to this one, that
blocked on it) through the kit's `herdr-say --timeout 20 --parent`, then appends one `precondition` line (pr,
class, rounds, head: comms #handoff-kind-precondition) to the lane log found as for `shadow`; a class that log
holds for the PR and this round's head is not sent again (a rerun sends and logs nothing more). No lane log:
nothing sent, said on stderr; a send that fails: exit 1 naming it, nothing logged, the same verdict's rerun sends it.
Escapes (#1591; `escape`, below): verdict reads every lane log of the session (lanes/*.handoffs.jsonl, then
lanes/archive/*.handoffs.jsonl; one unreadable: exit 1, nothing posted). A block of a class at a where (its `at:`,
`:<line>` dropped) with an open escape of that class there is labelled no would-be note, in any lane; the same class
elsewhere still is. A block with `seen: <url>` whose class and where a `shadow` line of another review (any lane;
not this PR and head) already has records one `escape` line (class, where, evidence: the url; comms
#handoff-kind-escape) in the lane log found as for `shadow`, that block then labelled no would-be note either; one
open there with that url already: none (a rerun logs nothing more). No lane log: nothing written, said on stderr.
HEAD is the head the review judged, H, a commit
of the PR (7+ hex prefix); the comment names it (`Head:`) and the PR's head when posted (`PR head:`).
Review rounds (rule: issue-lifecycle #lanes-one-head, #acceptance-verdict-covers-lane): the report's one `Range:`
line (its form: Report fields, above). Refused: no Range, `to` not HEAD, `from` not an ancestor of `to`, and a
`from` that is neither a commit of the PR's base branch (a full round) nor exactly the head the last posted round
ended on (a delta round), naming that head and the two ways out. The comment keeps every posted round under
`### Rounds` (`- Round N: <from>..<to>, full|delta, verdict V`, under it its check lines, its `Prior affected:`
and owner decision lines, and one `Withdrawn: <the entry as the record held it> | named by round N | reason: <why>`
line per entry its report withdrew), a report of a posted round's range replacing that round in place, the rounds
after it kept, and the header's `Head:` and `Verdict:` the last round's. The review record (issue-lifecycle
#lanes-review-record) is what its rounds make: its header's `Check:` lines are its checks, the latest full round's,
then each later delta's; its `Prior affected:` line and owner decision lines too. A report that rule refuses
(`Withdrawn:` form: Report fields, above) is refused naming each entry as the record holds it and the `Withdrawn:`
line to write; nothing posted. A comment posted before #1899 held its prior criteria and owner
decisions in its header only: those count as named by its last round. A comment posted before
rounds counts as one round, the whole lane ending at its Head (`legacy`), so the next round may be a delta from
it. --resolution comments take no Range.
Earlier forms (rule: issue-lifecycle #lanes-review-record): REPORT's form is what its result file, among those of
the lane the caller's HERDR_PANE_ID supervises, records (octo-feather-handoff --help, report; the forms and what each
added: lane_review.REPORT_FORMS); a round of an earlier form reads `- Round N: <from>..<to>, full|delta (earlier
form), verdict V`.
With --resolution, HEAD is such a merge, the review covering what `resolution` prints for it alone: the PR's one
comment for that merge names it (`Merge:`) and its resolution's files (`Files:`); refused for a commit that is no
merge or a merge with nothing beyond git's automatic merge.

  octo-feather-lane fields REPORT|-   a report's field lines as JSON (the parser verdict uses)

`fields` reads the lines in `verdict`'s reader scope (Report fields, above) and prints one JSON object:
"Check" {lines: [{path, rule, owner, reads, class}], none, errors} from the check field (errors:
`verdict`'s refusals, an absent field included); "Owner" {lines: [{path, rule, restated: [path...]}], none,
errors} from the Owner field (`:<line>` stripped from every path); "Decision" {owner: [line as written],
cleared: [sha], errors} from the owner decision and `Opt-out cleared:` lines (errors: `verdict`'s refusals);
"Finding" {lines: [{mark, class, kind, at, breaks, test, from, planted, flow, fix, seen, severe, would_be_note}],
shadow: [line...], severe: [line...], errors} from the Finding lines (an absent field null; would_be_note: the shadow's reason, null
for a block that stays one and for a note; shadow and severe: the Would be note, Shadow and Severe unreachable lines the verdict comment carries; errors: `verdict`'s
refusals of their form, the blocking report with no block aside); "fields" {Name: [value...]} for every
other `Name: value` line in scope (Name: a capital, then letters or -, in words one space apart: `Prior art`). Exit 0; 1 on an unreadable report.
The factory evals' field_lines fact runs it (scripts/octo-feather-qa).

""",
    "escape": """\
  octo-feather-lane escape LANE CLASS WHERE EVIDENCE
                                   record by hand one escape: a would-be note of CLASS at WHERE met for real
  octo-feather-lane escape --clear CLASS WHERE COMMIT [--file PATH]
                                   clear the open escape of CLASS at WHERE: its refusal reached main in COMMIT

`escape` (issue-lifecycle #lanes-review-findings; the line: comms #handoff-kind-escape) keeps the escapes `verdict`
reads (verdict, Escapes, above), keyed by class and where, never class alone. WHERE is a path (`:<line>` dropped) or
a public command, as a Finding line's `at:`. Recording appends one `escape` line (class, where, evidence) to lanes/
LANE.handoffs.jsonl; refused: no record lanes/LANE.toml, EVIDENCE no http(s) link; one open there with that
evidence: nothing recorded, exit 0. An escape is open while a sighting (a line with no commit) has no clear of its
class and where after it: in its own log a later line, in another log one whose `at` is the same or later (each line's
`at` to the microsecond). --clear, run in the target's checkout, appends one
`escape` line with commit (the full sha) and the evidence it clears to the log of the newest open sighting. Refused,
nothing recorded, naming why: no open escape of CLASS at WHERE; COMMIT not a commit here; COMMIT not on origin's
default branch (origin/HEAD's target, else origin/main; git fetch origin first); COMMIT not touching WHERE (a file
it changes against its first parent is WHERE or under it); WHERE no path in COMMIT's tree with no --file (a public
command: --file names the file holding its decision, which COMMIT must touch); --file with WHERE a path. The
report counts and lists them (report). Exit 0 recorded, 1 refused.

""",
    "follow-up": """\
  octo-feather-lane follow-up PR [--repo O/R]
                                   file one follow-up issue per open severe unreachable block of the
                                   PR's verdict comment; the comment then names it as closing that block

`follow-up` (issue-lifecycle #lanes-review-findings; the owner's rule on #1586: told, not asked) is run by the
supervisor where a refusal of a severe unreachable block's starting state cannot close it in the lane. It reads
the PR's review comments (`gh pr view PR --json headRefOid,baseRefName,comments`, validated against
schemas/gh-pr-verdict-comments.schema.json before it is read): its verdict comment and each --resolution
verdict (several verdict comments, or no review comment at all: refused, nothing filed), each in turn. An open
block: a header `Severe unreachable:` line (verdict, above) still closed by a refusal whose block is in that
comment's report (its Finding line, as `fields` reads it; a block a later round dropped was closed by its
refusal). For each, in order, it files one issue through the target's tracker skill's issue-create (never `gh
issue create`; --repo given, in that repo through GH_REPO), titled `Severe unreachable: <class> at <at> (PR
#<n>)`, its body the block's Finding line, then the report quoted under it (the reproduction), then edits that
comment (gh api PATCH) so that line ends `| closes: follow-up issue <key>`, the report untouched; prints each
rewritten line. merge-ask and digest show the line as it stands. Rerun: a line naming an issue is never filed
again; none open prints `nothing to file` on stderr, exit 0. Exit 1 refused (gh's answer outside its schema, several
verdict comments or no review comment, issue-create failing or printing no key, gh failing), naming the fix;
issues filed before a failure are named in their comments already.

""",
}
