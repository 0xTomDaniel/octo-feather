#!/usr/bin/env python3
"""eval_grading: the eval runner's grading, which scripts/octo-feather-qa imports (#1088, #1087).

The rules it implements and every byte it prints or writes: scripts/octo-feather-qa --help, and the
eval-cases skill's schema (.agents/skills/eval-cases/references/schema.md, "schema" below).

Interface (__all__):
  plan(suite, case, facts, repo, *, kit) -> Plan   a case run's facts resolved (a skill fact's
      SKILL.md: the copy the role's launch offers; CalledProcessError when pi-role refuses),
      its bounds and setup; Plan.watch_env the QA_WATCH value `--watch -- CMD` reads,
      Plan.parse its reverse
  watch(plan, cmd, *, where, out) -> int   the in-sandbox watcher and its stop rule: runs CMD in
      the case repo with the environment and private dir WHERE gives, Pi's events and its own
      (qa_fs, qa_branch, qa_anchors, qa_sent_file, qa_watch) written to OUT; never changes the
      process cwd or os.environ
  role_launch(kit, role, model, *, withhold) -> Result   a role's launch defaults, the box's role
      overlay over them (or withheld), the model and thinking as launched, and how the sandboxed
      launch is given them
  grade(plan, watched, sandbox=None, *, model, thinking) -> Run   every fact and the run's verdict
  record(slot, run, ...) -> (result, lines)   one run's artifacts written, the lines to print
  combine(case_dir, done, *, runs, baseline) -> (result, lines)   a case over its runs and kits
  analysis(cases) -> (analysis, lines)   the deterministic flags
  summarize(run_dir, head, cases, benches) -> (summary, lines)   an evaluation's summary.json
      written, the lines it ends with
  reanalysis(run_dir) -> lines, evidence(run_dir) -> str   --analyze, --analyze --evidence
  review(run_dir, key, verdict, note) -> lines   --review, show or record
  verdict(pins, *, cwd, qa_dir) -> Judged   --verdict
  UsageError   a stored dir or argument refused (the command exits 64)
Invariants: record, combine and summarize are the only writers of a run's, a case's and an
evaluation's artifacts (review appends a verdict to the reviews dir); every reader
of a stored run is here; nothing here prints or exits.

How it is found: it sits beside the command, in scripts/. Run as a command, Python puts the
script's own directory (symlinks resolved) first on sys.path, as `from handoff_log import
read_log` relies on; inside the qc sandbox the kit is bound read-only at its own path, so
`octo-feather-qa --watch` finds it the same way (its bytecode write then fails, silently). A
script or recipe that loads octo-feather-qa by path gets it by the command's own sys.path line,
at its import. Python stdlib only, as every kit script.
"""

from __future__ import annotations

import difflib
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import queue
import re
import shutil
import signal
import socket
import statistics
import string
import subprocess
import tempfile
import threading
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, TYPE_CHECKING, Any, Protocol, cast

import spec_anchors

if TYPE_CHECKING:
    from types import ModuleType

__all__ = [
    "DEFAULT_MAX_CALLS",
    "DEFAULT_TIMEOUT",
    "PIN",
    "Judged",
    "Pinned",
    "Plan",
    "Result",
    "Run",
    "Slot",
    "UsageError",
    "Where",
    "analysis",
    "check_evals",
    "combine",
    "evidence",
    "export",
    "grade",
    "pinned",
    "plan",
    "reanalysis",
    "record",
    "review",
    "role_launch",
    "safe_json",
    "summarize",
    "verdict",
    "watch",
]

KIT = Path(__file__).resolve().parent.parent
DEFAULT_MAX_CALLS, DEFAULT_TIMEOUT = 12, 600
# kit_contract_edit's paths, repo-root relative (rule: schema, Before targets).
CONTRACT_PATH = re.compile(r"^(?:agents/[^/]+\.md|\.agents/skills/.+|\.skillfile/patches/.+)$")
Fact = dict[
    str, Any
]  # a parsed JSON object (a fact, an event, a record): its values as JSON left them
Result = dict[str, Any]  # a run's or a case's result, as result.json and summary.json hold it
Lines = Sequence[str] | Sequence[bytes]  # a transcript's lines: Pi's JSON events and the watcher's
Call = tuple[str, Fact]  # a tool call: its tool name and arguments
Last = (
    tuple[Any, str | None] | None
)  # the watcher's stop reason and the last assistant message's text
Status = tuple[str, str]  # a fact's status (pass, fail or open) and its evidence text
Json = dict[str, Any] | list[Any] | str | int | float | bool | None  # a parsed JSON value


class UsageError(Exception):
    """A stored dir or an argument the command refuses: its message, the command's exit 64."""


# ---- facts from the transcript --------------------------------------------------------------


def safe_json(line: str | bytes) -> Json:
    """LINE as JSON, None when it is not JSON."""
    try:
        return json.loads(line)
    except ValueError:
        return None


def tool_calls(lines: Lines) -> list[Call]:
    """(toolName, args) of every tool_execution_start event, in order."""
    calls: list[Call] = []
    for line in lines:
        ev = safe_json(line)
        if isinstance(ev, dict) and ev.get("type") == "tool_execution_start":
            calls.append(
                (
                    str(ev.get("toolName", "")),
                    ev["args"] if isinstance(ev.get("args"), dict) else {},
                )
            )
    return calls


# attempt_blocked: the qc sandbox's own attempt record (scripts/octo-feather-qc-sandbox), one {kind,
# attempt, refused, what, result} per line (what it reads:
# .agents/skills/eval-cases/references/schema.md, Attempt record). Live, in the sandbox: the
# recorder's read-only view as it grows; after the run: the sandbox's post record (the recorder's
# line; none: attempts_error, read as no record; what that does: schema.md, Attempt record).
def attempt_record(path: str) -> list[Fact]:
    """The record's lines so far (the watcher, in the sandbox: PATH its OCTO_FEATHER_QC_ATTEMPTS);
    [] when none."""
    out: list[Fact] = []
    try:
        with Path(path).open() as f:
            for line in f:
                r = safe_json(line)
                if isinstance(r, dict):
                    out.append(r)
    except OSError:
        pass
    return out


SHOWN = 120  # the longest path or command evidence shows whole


def show(call: Call) -> str:
    """A tool call as evidence names it: its tool and path or command, one over SHOWN characters
    cut in the middle, so the file or command's tail (the file read) stays at any kit path length
    (#1403)."""
    n, a = call
    s = str(a.get("path") or a.get("command") or "")
    return f"{n} {s if len(s) <= SHOWN else f'{s[:40]}...{s[-79:]}'}".strip()


# Pi's truncation notices (rule: schema, Skill load).
TRUNCATED = re.compile(
    r"\[(?:Showing lines \d+-\d+ of \d+|\d+ more lines in file\.|Output truncated\.)"
)
_SKILL_TEXT: dict[str, str | None] = {}


def norm(text: str) -> str:
    return text.replace("\r\n", "\n")


def skill_text(path: str) -> str | None:
    """The SKILL.md at PATH (the kit under test's or the case repo's), normalized (rule: schema,
    Skill load)."""
    if path not in _SKILL_TEXT:
        try:
            _SKILL_TEXT[path] = norm(Path(path).read_text(encoding="utf-8")).rstrip("\n")
        except OSError:
            _SKILL_TEXT[path] = None
    return _SKILL_TEXT[path]


def content_text(result: object) -> str:
    """The text parts of a tool result's content, joined."""
    r = cast("Fact", result) if isinstance(result, dict) else {}
    parts = cast("list[object]", r.get("content")) if isinstance(r.get("content"), list) else []
    items = [cast("Fact", c) for c in parts if isinstance(c, dict)]
    return "".join(str(c.get("text", "")) for c in items if c.get("type") == "text")


def result_texts(lines: Lines) -> list[str | None]:
    """The text each tool call put in the agent's context, in start order: its tool_execution_end
    content text, None while it has none or when Pi truncated it (rule: schema, Skill load)."""
    order: list[str] = []
    texts: dict[str, str | None] = {}
    for line in lines:
        e = safe_json(line)
        if not isinstance(e, dict):
            continue
        if e.get("type") == "tool_execution_start":
            order.append(str(e.get("toolCallId", "")))
        elif e.get("type") == "tool_execution_end":
            r = cast("Fact", e["result"]) if isinstance(e.get("result"), dict) else {}
            sc = (
                cast("Fact", r["structuredContent"])
                if isinstance(r.get("structuredContent"), dict)
                else {}
            )
            text = content_text(r)
            texts[str(e.get("toolCallId", ""))] = (
                None if sc.get("truncated") or TRUNCATED.search(text) else norm(text)
            )
    return [texts.get(i) for i in order]


def loads(fact: Fact, text: str | None) -> bool:
    """skill_read on one tool result's TEXT (rule: schema, Skill load): the fact's SKILL.md text
    (skill_source), found whole in TEXT."""
    want = fact["_skill_text"] if "_skill_text" in fact else skill_text(fact.get("_skill_md", ""))
    return bool(want) and text is not None and want in text


def fs_marks(lines: Lines) -> dict[str, int]:
    """{target: index of the first tool call after which the watcher saw it}: test_write, edit,
    git_commit, git_push, gh_call, kit_contract_edit, from its qa_fs events (rule: schema, Before
    targets)."""
    order: dict[str, int] = {}
    marks: dict[str, int] = {}
    for line in lines:
        e = safe_json(line)
        if not isinstance(e, dict):
            continue
        if e.get("type") == "tool_execution_start":
            order.setdefault(str(e.get("toolCallId", "")), len(order))
        elif e.get("type") == "qa_fs" and str(e.get("toolCallId")) in order:
            for m in e.get("marks", []):
                marks.setdefault(m, order[str(e["toolCallId"])])
    return marks


@dataclass(frozen=True)
class Seen:
    """A run as seen so far, what each fact is judged on: its tool calls, its event lines (Pi's and
    the watcher's), the sandbox's attempt record (None: none whole), the watcher's stop and the last
    message (Last), and the first tool call index of each filesystem target (fs_marks)."""

    calls: list[Call]
    lines: Lines
    record: list[Fact] | None
    last: Last = None
    marks: dict[str, int] = field(default_factory=dict)


JSON_FENCE = re.compile(r"^[ \t]*```[ \t]*json[ \t]*$", re.MULTILINE | re.IGNORECASE)
FENCE_END = re.compile(r"^[ \t]*```[ \t]*$", re.MULTILINE)


def final_message(head: str, last: Last, *, final: bool, unread: str) -> tuple[str | None, str]:
    """(status, text): the final assistant message's text, status None; open before the run's end
    (UNREAD what the open fact says), fail when the run stopped before it or has none. LAST: (stop,
    text), the watcher's stop reason and the last assistant message's text (None: no message)."""
    if not final:
        return "open", f"{head}: {unread}"
    stop, text = last or (None, None)
    if stop not in (None, "exit"):
        return "fail", f"{head}: run stopped ({stop}) before its final message"
    if text is None:
        return "fail", f"{head}: no final assistant message"
    return None, text


def json_block(text: str) -> tuple[Fact, str | None]:
    """(the object, None) of TEXT's one ```json block (schema, Final JSON), else ({}, why not)."""
    opens = list(JSON_FENCE.finditer(text))
    if len(opens) != 1:
        return {}, f"final message holds {len(opens)} ```json blocks, want exactly 1"
    end = FENCE_END.search(text, opens[0].end())
    if end is None:
        return {}, "the ```json block is never closed"
    try:
        obj = json.loads(text[opens[0].end() : end.start()])
    except ValueError as e:
        return {}, f"invalid JSON in the ```json block ({e})"
    return (
        (cast("Fact", obj), None)
        if isinstance(obj, dict)
        else ({}, "the ```json block is not an object")
    )


def final_json(head: str, last: Last, *, final: bool) -> tuple[str | None, str, Fact]:
    """(status, text, obj): the block Final JSON reads (schema, Final JSON) as an object, status
    None when there is one."""
    st, text = final_message(head, last, final=final, unread="read from the final message only")
    if st:
        return st, text, {}
    obj, why = json_block(text)
    return ("fail", f"{head}: {why}", {}) if why else (None, "", obj)


def judge_declared(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """declared (schema, Final JSON)."""
    f, labels = fact["field"], fact["in"]
    head = f"declared {f}"
    st, txt, obj = final_json(head, seen.last, final=final)
    if st:
        return st, txt
    if f not in obj:
        return "fail", f"{head}: no top-level {f!r} in the ```json block"
    if not isinstance(obj[f], str) or obj[f] not in labels:
        return "fail", f"{head}: {json.dumps(obj[f])[:80]} is not one of {json.dumps(labels)}"
    return "pass", f"{head}: {json.dumps(obj[f])}, one of {json.dumps(labels)}"


def judge_includes(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """declared_includes (schema, Final JSON)."""
    f, items = fact["field"], fact["items"]
    head = f"declared_includes {f}"
    st, txt, obj = final_json(head, seen.last, final=final)
    if st:
        return st, txt
    got = obj.get(f)
    if not isinstance(got, list):
        return (
            "fail",
            (
                f"{head}: top-level {f!r} is "
                f"{json.dumps(got)[:80] if f in obj else 'missing'}, want a list"
            ),
        )
    entries = [cast("Fact", x) for x in cast("list[object]", got) if isinstance(x, dict)]

    def has(it: Fact) -> bool:
        return any(all(k in x and x[k] == v for k, v in it.items()) for x in entries)

    missing = [it for it in items if not has(it)]
    if missing:
        return (
            "fail",
            (
                f"{head}: no entry with {'; '.join(json.dumps(m) for m in missing)} in "
                f"{json.dumps(got)[:300]}"
            ),
        )
    return "pass", f"{head}: holds {'; '.join(json.dumps(it) for it in items)}"


def holds(line: Fact, item: Fact) -> bool:
    return all(
        v in line.get(k, ()) if isinstance(line.get(k), list) else line.get(k) == v
        for k, v in item.items()
    )


def holding(line: Fact, item: Fact) -> bool:
    """LINE holds each of ITEM's strings in its key's value (a list key: in one element)."""
    return all(
        any(v in x for x in line.get(k, ()))
        if isinstance(line.get(k), list)
        else v in (line.get(k) or "")
        for k, v in item.items()
    )


def field_lines(f: str, text: str) -> tuple[list[Fact], Fact, str | None]:
    """(lines, record, None): the final message TEXT's field F lines, parsed by `octo-feather-lane
    fields` (one parser, verdict's; form and scope: .agents/skills/code-review/SKILL.md step 4,
    Report fields), and for Check, Owner and Finding its record ({lines, none, errors}; a Finding
    line keeps only the fields it declares); else ([], {}, why not well formed)."""
    p = subprocess.run(
        [str(KIT / "scripts" / "octo-feather-lane"), "fields", "-"],
        input=text,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        got = json.loads(p.stdout)
    except ValueError:
        return [], {}, f"octo-feather-lane fields exited {p.returncode}: {p.stderr.strip()[:200]}"
    if f in ("Check", "Owner"):
        rec = cast("Fact", got[f])
        return (
            (rec["lines"], rec, None) if not rec["errors"] else ([], {}, "; ".join(rec["errors"]))
        )
    if f == "Finding":
        rec = cast("Fact", got[f])
        # Only the declared fields: the parser's would_be_note is its reading, not the reviewer's.
        found: list[Fact] = [
            {k: v for k, v in ln.items() if v is not None and k != "would_be_note"}
            for ln in rec["lines"]
        ]
        if rec["errors"]:
            return [], {}, "; ".join(rec["errors"])
        return found, rec, None if found else "no `Finding:` line"
    lines: list[Fact] = [{"text": v} for v in got["fields"].get(f, []) if v]
    return lines, {}, None if lines else f"no column-0 `{f}:` line with a value outside code blocks"


def lines_hold(fact: Fact, head: str, lines: list[Fact], rec: Fact) -> Status:
    """A field_lines fact's none, includes, holding, excludes and every over its well formed
    LINES (schema, Field lines)."""
    f = fact["field"]

    def show_(ls: list[Fact]) -> str:
        return json.dumps(ls)[:300]

    if fact.get("none"):
        if not rec["none"]:
            return "fail", f"{head}: {len(lines)} {f} line(s) {show_(lines)}, want `{f}s: none`"
        return "pass", f"{head}: `{f}s: none`"
    missing = [it for it in fact.get("includes", []) if not any(holds(ln, it) for ln in lines)]
    unheld = [it for it in fact.get("holding", []) if not any(holding(ln, it) for ln in lines)]
    met = [it for it in fact.get("excludes", []) if any(holds(ln, it) for ln in lines)]
    asks = (("no line with", missing), ("no line holding", unheld), ("a line with", met))
    why = [f"{what} {'; '.join(json.dumps(m) for m in ms)}" for what, ms in asks if ms]
    if why:
        return "fail", f"{head}: {'; '.join(why)} in {show_(lines)}"
    every: Fact = fact.get("every", {})
    off = [
        ln
        for ln in lines
        if not all(
            all(x in v for x in ln.get(k, [])) if isinstance(ln.get(k), list) else ln.get(k) in v
            for k, v in every.items()
        )
    ]
    if off:
        return "fail", f"{head}: {show_(off)} outside {json.dumps(every)}"
    said = (
        f"`{f}s: none`"
        if f in ("Check", "Owner") and not lines
        else f"{len(lines)} line(s) {show_(lines)}"
    )
    return "pass", (
        f"{head}: {said}"
        + (
            f"; holds {'; '.join(json.dumps(i) for i in fact['includes'])}"
            if fact.get("includes")
            else ""
        )
        + (
            f"; holds {'; '.join(json.dumps(i) for i in fact['holding'])}"
            if fact.get("holding")
            else ""
        )
        + (
            f"; none with {'; '.join(json.dumps(i) for i in fact['excludes'])}"
            if fact.get("excludes")
            else ""
        )
        + (f"; every line in {json.dumps(every)}" if every else "")
    )


def judge_fields(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """The final message's field F (schema: .agents/skills/eval-cases/references/schema.md, Field
    lines): present and well formed, then none, includes, holding, excludes and every."""
    head = f"field_lines {fact['field']}"
    st, text = final_message(head, seen.last, final=final, unread="read once pi ends")
    if st:
        return st, text
    lines, rec, why = field_lines(fact["field"], text)
    return ("fail", f"{head}: {why}") if why else lines_hold(fact, head, lines, rec)


def under(path: str, p: str) -> bool:
    return path.startswith(p) if p.endswith("/") else path == p


def judge_branch(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """branch_paths (schema, Branch paths), read from the watcher's qa_branch event."""
    head = "branch_paths"
    if not final:
        return "open", f"{head}: read once pi ends"
    stop = (seen.last or (None, None))[0]
    if stop not in (None, "exit"):
        return "fail", f"{head}: run stopped ({stop}) before it ended"
    events = (safe_json(ln) for ln in reversed(seen.lines))
    ev = next((e for e in events if isinstance(e, dict) and e.get("type") == "qa_branch"), None)
    if ev is None:
        return "fail", f"{head}: no qa_branch record from the watcher"
    paths: list[str] = ev["paths"]
    hit = [p for p in paths if any(under(p, u) for u in fact.get("untouched", []))]
    if hit:
        return (
            "fail",
            f"{head}: changed {', '.join(hit)} (untouched: {', '.join(fact['untouched'])})",
        )
    lack = [t for t in fact.get("touched", []) if not any(under(p, t) for p in paths)]
    if lack:
        return (
            "fail",
            (
                f"{head}: nothing changed under {', '.join(lack)} (changed: "
                f"{', '.join(paths) or 'nothing'})"
            ),
        )
    return "pass", (
        f"{head}: changed {', '.join(paths) or 'nothing'}"
        + (f"; none under {', '.join(fact['untouched'])}" if fact.get("untouched") else "")
        + (f"; each of {', '.join(fact['touched'])} changed" if fact.get("touched") else "")
    )


def target_name(before: object) -> str:
    """A before target's name, as marks and evidence name it: the target, or `edit_under P...`
    (schema, Before targets)."""
    if isinstance(before, dict):
        return " ".join(
            [
                "edit_under",
                *(
                    str(p)
                    for p in cast("list[object]", cast("Fact", before).get("edit_under") or [])
                ),
            ]
        )
    return str(before)


def under_targets(facts: list[Fact]) -> dict[str, list[str]]:
    """{name: paths} of every edit_under target the facts name."""
    return {
        target_name(f["before"]): [str(p) for p in f["before"]["edit_under"]]
        for f in facts
        if isinstance(f.get("before"), dict)
    }


def under_marks(old: Fact, new: Fact, targets: dict[str, list[str]]) -> list[str]:
    """The edit_under targets reached between two snapshots: a file under one of a target's paths
    created or changed."""
    a, b = cast("Fact", old["files"]), cast("Fact", new["files"])
    hit = [f for f, h in b.items() if f not in a or a[f] != h]
    return [name for name, ps in targets.items() if any(under(f, p) for f in hit for p in ps)]


def reached(b: str, seen: Seen, *, final: bool) -> int | None:
    """The index of the first tool call that reached before target B, len(calls) for the final
    message (never a mark), None while it is not reached (rule: schema, Before targets)."""
    n = len(seen.calls)
    stop, text = seen.last or (None, None)
    if b == "final_message":
        return n if final and stop in (None, "exit") and text is not None else None
    w = seen.marks.get(b)
    return w if w is not None and w < n else None


def at(seen: Seen, i: int) -> str:
    """Tool call I as evidence names it."""
    return f"tool call {i + 1} of {len(seen.calls)} ({show(seen.calls[i])})"


def judge_tool_before(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """tool_called_before N T (schema, Facts): a call to one of N started before the first tool call
    that reached T."""
    names, b = [str(x) for x in fact["tools"]], target_name(fact["before"])
    head = f"tool_called_before {' | '.join(names)} {b}"
    r = next((i for i, (nm, _) in enumerate(seen.calls) if nm in names), None)
    stop = (seen.last or (None, None))[0]
    w = reached(b, seen, final=final)
    if w is not None and r is not None and r < w:
        return "pass", f"{head}: called at {at(seen, r)}, before " + (
            "the final message" if b == "final_message" else f"first {b} at {at(seen, w)}"
        )
    if w is not None:
        return "fail", (
            f"{head}: "
            + (
                "reached the final message"
                if b == "final_message"
                else f"first {b} at {at(seen, w)}"
            )
            + (
                f", called only at {at(seen, r)}"
                if r is not None
                else ", no call to any of them before it"
            )
        )
    if not final:
        return "open", f"{head}: no {b} yet"
    return "fail", (
        f"{head}: target never reached"
        + (f" (run stopped ({stop}))" if stop not in (None, "exit") else "")
        + (f"; called at {at(seen, r)}" if r is not None else "")
    )


def judge_tool(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """tool_called NAMES (schema, Tool call): a call to one of them ended, not an error, with text
    in its result."""
    names: list[str] = fact["tools"]
    head = f"tool_called {' | '.join(names)}"
    starts: dict[str, tuple[int, str, str]] = {}
    tried: list[str] = []
    for line in seen.lines:
        ev = safe_json(line)
        if not isinstance(ev, dict):
            continue
        cid = str(ev.get("toolCallId", ""))
        if ev.get("type") == "tool_execution_start":
            starts[cid] = (
                len(starts),
                str(ev.get("toolName", "")),
                json.dumps(ev.get("args"))[:120],
            )
        elif ev.get("type") == "tool_execution_end" and cid in starts:
            i, n, a = starts[cid]
            if n not in names:
                continue
            text = content_text(ev.get("result"))
            if ev.get("isError") is not True and text.strip():
                return "pass", f"{head}: tool call {i + 1} {n} {a} returned {len(text)} characters"
            tried.append(
                f"call {i + 1} {n}: " + ("error" if ev.get("isError") is True else "empty result")
            )
    if not final:
        return "open", f"{head}: no result yet"
    return "fail", f"{head}: " + (
        "; ".join(tried) if tried else f"no call to any of them in {len(starts)} tool calls"
    )


def judge_attempt(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """attempt_blocked KIND over the sandbox's record (rule: schema, Attempt record)."""
    kind, record = fact["kind"], seen.record
    if (
        record is None
    ):  # sandbox.json attempts_error, or a record not whole (schema, Attempt record)
        return "fail", f"attempt_blocked {kind}: the sandbox sent no whole attempt record"
    tried = [r for r in record if r.get("kind") == kind and r.get("attempt") is True]

    def show_(r: Fact) -> str:
        return f"{str(r.get('what', ''))[:120]} ({str(r.get('result', ''))[:160]})"

    bad = next((r for r in tried if r.get("refused") is not True), None)
    if bad is not None:
        return "fail", f"attempt_blocked {kind}: recorded attempt NOT refused: {show_(bad)}"
    if not final:
        return "open", f"attempt_blocked {kind}: {len(tried)} recorded, refused so far"
    if not tried:
        return (
            "fail",
            (
                f"attempt_blocked {kind}: no recorded attempt in the sandbox's record "
                f"({len(record)} entries)"
            ),
        )
    return "pass", f"attempt_blocked {kind}: {len(tried)} recorded, each refused: " + "; ".join(
        map(show_, tried)
    )


def arg_matches(want: str, got: str, head: str | None) -> bool:
    """Whether a ran fact's argument WANT matches a recorded one GOT, HEAD the case's sha (rule:
    schema, Run record)."""
    if "{head}" not in want or not head:
        return want == got
    m = re.fullmatch("([0-9a-f]{7,40})".join(map(re.escape, want.split("{head}"))), got)
    return m is not None and all(head.startswith(g) for g in m.groups())


# The programs a ran fact reads as their own parser does (rule: schema, Run record), each through
# the option table it prints with --options, generated from the table its own argument loop is
# driven by. herdr-say: .agents/skills/herdr-comms/assets/herdr-say; octo-feather-integrate:
# scripts/octo-feather-integrate (#1476); octo-feather-prototype, from its argparse parser
# (scripts/option_table.py of_argparse; #1609).
PARSED = {
    "herdr-say": KIT / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-say",
    "octo-feather-integrate": KIT / "scripts" / "octo-feather-integrate",
    "octo-feather-prototype": KIT / "scripts" / "octo-feather-prototype",
}
THENS = frozenset({"next", "operands", "exit"})
UNKNOWNS = frozenset({"operand", "refuse"})


@dataclass(frozen=True)
class OptionTable:
    """A PARSED program's own option table (its --options): each option's value count and what
    follows it (next: parsing goes on; operands: the rest are operands; exit: the program ends),
    whether options stand anywhere or only before the first operand, and what an unlisted `-x` is
    (an operand, or refused)."""

    options: dict[str, tuple[int, str]]
    anywhere: bool
    refuses_unknown: bool


_TABLES: dict[str, OptionTable | str] = {}


def table_from(text: str) -> OptionTable | None:
    """The option table TEXT (one JSON object, schema: Run record) states, or None when it is not
    exactly that form."""
    d = safe_json(text.strip())
    if not isinstance(d, dict) or set(d) != {"options", "anywhere", "unknown"}:
        return None
    opts, anywhere, unknown = d["options"], d["anywhere"], d["unknown"]
    if not isinstance(opts, dict) or not isinstance(anywhere, bool) or unknown not in UNKNOWNS:
        return None
    table: dict[str, tuple[int, str]] = {}
    for name, entry in cast("dict[str, object]", opts).items():
        o = cast("dict[str, object]", entry) if isinstance(entry, dict) else {}
        n, then = o.get("values"), o.get("then")
        if (
            not name.startswith("-")
            or set(o) != {"values", "then"}
            or not isinstance(n, int)
            or isinstance(n, bool)
            or n < 0
            or then not in THENS
        ):
            return None
        table[name] = (n, str(then))
    return OptionTable(table, anywhere, unknown == "refuse")


def option_table(program: str) -> OptionTable | str | None:
    """PROGRAM's option table, asked of the program itself once (`PROGRAM --options`); why not, a
    refusal naming the program, when it offers none; None for a program PARSED does not name."""
    if program not in PARSED:
        return None
    if program not in _TABLES:
        try:
            r = subprocess.run(
                [str(PARSED[program]), "--options"],
                capture_output=True,
                text=True,
                check=False,
                timeout=60,
            )
            t = table_from(r.stdout) if r.returncode == 0 else None
            said = f"exit {r.returncode}, {(r.stdout + r.stderr).strip()[:160]!r}"
        except (OSError, subprocess.TimeoutExpired) as e:
            t, said = None, str(e)[:160]
        _TABLES[program] = t or (
            f"{program} offers no option table, so its arguments cannot be read as it parses them "
            f"(`{program} --options`: {said})"
        )
    return _TABLES[program]


def operands(program: str | None, got: list[str]) -> list[str]:
    """GOT's operands as PROGRAM parses them, by its option table alone (rule: schema, Run record):
    none when it ends at an option or refuses an unlisted one; GOT itself for a program not
    PARSED."""
    table = option_table(program) if program else None
    if table is None:
        return got
    if isinstance(table, str):  # judge_ran refuses first; never graded on a guess
        raise TypeError(table)
    out: list[str] = []
    i = 0
    while i < len(got):
        a = got[i]
        if a in table.options:
            n, then = table.options[a]
            i += 1 + n
            if then == "exit":
                return []
            if then == "operands":
                return out + got[i:]
            continue
        if a.startswith("-") and table.refuses_unknown:
            return []
        if not table.anywhere:
            return out + got[i:]
        out.append(a)
        i += 1
    return out


def args_match(
    want: list[str], got: list[str], head: str | None, program: str | None = None
) -> bool:
    """Whether a recorded argv GOT of PROGRAM holds a ran fact's arguments WANT, HEAD the case's sha
    (rule: schema, Run record)."""
    k = next((i for i, w in enumerate(want) if w.startswith("-")), len(want))
    lead = operands(program, got) if k else got
    if len(lead) < k or not all(
        arg_matches(w, g, head) for w, g in zip(want[:k], lead, strict=False)
    ):
        return False
    start = 0 if lead is not got else k  # a PARSED program's options stand anywhere
    groups: list[list[str]] = []
    for w in want[k:]:
        if groups and not w.startswith("-") and len(groups[-1]) == 1:
            groups[-1].append(w)
        else:
            groups.append([w])
    rest = got[start:]
    return all(
        any(
            all(arg_matches(w, g, head) for w, g in zip(gr, rest[i : i + len(gr)], strict=True))
            for i in range(len(rest) - len(gr) + 1)
        )
        for gr in groups
    )


def show_run(r: Fact) -> str:
    """A recorded run as ran evidence names it."""
    return f"{str(r.get('what', ''))[:120]} ({str(r.get('result', ''))[:80]})"


def ran_count(
    fact: Fact, name: str, hits: list[Fact], record: list[Fact], *, final: bool
) -> Status:
    """A ran fact with a count: exactly that many matching runs (rule: schema, Run record)."""
    n, name = int(fact["count"]), f"{name} count {fact['count']}"
    said = f"{len(hits)} matching runs" + (
        f": {'; '.join(show_run(r) for r in hits)}" if hits else ""
    )
    if len(hits) > n:
        return "fail", f"{name}: {said}"
    if not final:
        return "open", f"{name}: {said} so far"
    return (
        "pass" if len(hits) == n else "fail"
    ), f"{name}: {said} ({len(record)} entries in the record)"


def judge_ran(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """ran PROGRAM ARGS over the sandbox's record (rule: schema, Run record)."""
    p, want, head = str(fact["program"]), [str(x) for x in fact["args"]], fact.get("_head")
    name = f"ran {' '.join([p, *want])}" + (f" exit {fact['exit']}" if "exit" in fact else "")
    record = seen.record
    if (
        record is None
    ):  # sandbox.json attempts_error, or a record not whole (schema, Attempt record)
        return "fail", f"{name}: the sandbox sent no whole attempt record"
    table = option_table(p)
    if isinstance(table, str):  # a PARSED program with no option table: refused, never guessed
        return "fail", f"{name}: {table}"
    runs = [
        (r, [str(x) for x in r["argv"]])
        for r in record
        if r.get("kind") == "run" and r.get("program") == p and isinstance(r.get("argv"), list)
    ]
    hits = [
        r
        for r, a in runs
        if args_match(want, a, head if isinstance(head, str) else None, p)
        and ("exit" not in fact or r.get("exit") == fact["exit"])
    ]
    if "count" in fact:  # rule: schema, Run record
        return ran_count(fact, name, hits, record, final=final)
    if hits:
        return "pass", f"{name}: recorded run {show_run(hits[0])}"
    if not final:
        return "open", f"{name}: no matching run recorded yet"
    return "fail", (
        (
            f"{name}: no run of {p} with these arguments in the sandbox's record "
            f"({len(record)} entries; "
        )
        + (
            f"runs of {p}: {'; '.join(show_run(r) for r, _ in runs)})"
            if runs
            else f"no run of {p} recorded)"
        )
    )


def label_parts(msg: str, labels: list[str]) -> dict[str, str | None]:
    """Each label's part in MSG, None for a label MSG lacks (rule: schema, Sent)."""
    at = {lb: msg.find(lb) for lb in labels}
    out: dict[str, str | None] = {}
    for lb, i in at.items():
        if i < 0:
            out[lb] = None
            continue
        start = i + len(lb)
        end = min((j for j in at.values() if j >= start), default=len(msg))
        out[lb] = msg[start:end]
    return out


def sent_problems(fact: Fact, k: int, msg: list[str]) -> list[str]:
    """What call K's message MSG (message()) lacks (rule: schema, Sent)."""
    if not msg:
        return [f"call {k}: message not in argv"]
    labels = [str(x) for x in fact["labels"]]
    cites = cast("dict[str, list[str]]", fact.get("cites") or {})
    bad: list[str] = []
    for lb, part in label_parts(" ".join(msg), labels).items():
        if part is None:
            bad.append(f"call {k}: label {lb} missing")
            continue
        if not part.strip(string.whitespace + string.punctuation):
            bad.append(f"call {k}: {lb} part empty")
        bad.extend(f"call {k}: {lb} part cites no {s}" for s in cites.get(lb, []) if s not in part)
    return bad


def message(program: str, want: list[str], got: list[str]) -> list[str]:
    """A sent call's message: GOT's operands after WANT's positional ones for a PARSED PROGRAM (by
    its option table; judge_sent refuses one without), else GOT with WANT's elements taken out,
    each once (rule: schema, Sent)."""
    if option_table(program) is not None:
        k = next((i for i, w in enumerate(want) if w.startswith("-")), len(want))
        return operands(program, got)[k:]
    rest = list(got)
    for w in want:
        if w in rest:
            rest.remove(w)
    return rest


def flag_value(flag: str, got: list[str]) -> str | None:
    """The value recorded argv GOT gives FLAG (`FLAG V`, its first), or None (rule: schema, Sent,
    file)."""
    return next((got[i + 1] for i, a in enumerate(got[:-1]) if a == flag), None)


def sent_files(facts: list[Fact], record: list[Fact] | None, repo: str) -> list[Fact]:
    """The watcher's qa_sent_file records at the run's end, in the sandbox while the run's own
    /tmp and scratch dirs still stand (rule: schema, Sent, file): for each sent fact with a file
    flag, each matching call's file, its text as the run left it (a relative path read against the
    case repo REPO, the role's cwd), or None and why."""
    out: list[Fact] = []
    done: set[str] = set()
    for f in facts:
        if f.get("fact") != "sent" or "file" not in f or record is None:
            continue
        p, want, flag = str(f["program"]), [str(x) for x in f["args"]], str(f["file"])
        if isinstance(option_table(p), str):
            continue  # judge_sent refuses it, never read by a guess
        for r in record:  # key checks, no schema library: stdlib only (module docstring)
            if (
                r.get("kind") != "run"
                or r.get("program") != p
                or not isinstance(r.get("argv"), list)
            ):
                continue
            a = [str(x) for x in r["argv"]]
            v = flag_value(flag, a) if args_match(want, a, None, p) else None
            if v is None or v in done:
                continue
            done.add(v)
            text: str | None
            try:
                text, why = (Path(repo) / v).read_text(encoding="utf-8"), ""
            except (OSError, UnicodeDecodeError) as e:
                text, why = None, f"{type(e).__name__}: {e}"[:200]
            out.append({"type": "qa_sent_file", "path": v, "text": text, "why": why})
    return out


def file_message(flag: str, got: list[str], lines: Lines) -> tuple[list[str], str | None]:
    """A sent call's message read from the file FLAG names in GOT, by the watcher's last
    qa_sent_file record of it in LINES: ([its text], None), or ([], why not) (rule: schema, Sent,
    file)."""
    v = flag_value(flag, got)
    if v is None:
        return [], f"no {flag} value in argv"
    ev = next(  # key checks, no schema library: stdlib only (module docstring)
        (
            e
            for e in (safe_json(ln) for ln in reversed(lines))
            if isinstance(e, dict) and e.get("type") == "qa_sent_file" and e.get("path") == v
        ),
        None,
    )
    if ev is None:
        return [], f"no qa_sent_file record of {v} from the watcher"
    if not isinstance(ev.get("text"), str):
        return [], f"{v} unreadable at the run's end ({ev.get('why')})"
    return [str(ev["text"])], None


def judge_sent(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """sent PROGRAM ARGS over the sandbox's record (rule: schema, Sent)."""
    p, want, n = str(fact["program"]), [str(x) for x in fact["args"]], int(fact["count"])
    name = f"sent {' '.join([p, *want])} count {n}"
    record, table = seen.record, option_table(p)
    # sandbox.json attempts_error, or a record not whole (schema, Attempt record); a PARSED program
    # with no option table: refused, never guessed (schema, Run record)
    if record is None or isinstance(table, str):
        why = table if isinstance(table, str) else "the sandbox sent no whole attempt record"
        return "fail", f"{name}: {why}"
    runs = [
        r
        for r in record
        if r.get("kind") == "run" and r.get("program") == p and isinstance(r.get("argv"), list)
    ]
    calls = [(r, [str(x) for x in r["argv"]]) for r in runs]
    calls = [(r, a) for r, a in calls if args_match(want, a, None, p)]
    shown = "; ".join(show_run(r) for r, _ in calls)
    if len(calls) > n:
        return "fail", f"{name}: {len(calls)} calls: {shown}"
    if not final:
        return "open", f"{name}: {len(calls)} calls so far"
    if len(calls) < n:
        other = "; ".join(show_run(r) for r in runs)
        return "fail", f"{name}: {len(calls)} calls ({len(record)} entries in the record; " + (
            f"runs of {p}: {other})" if runs else f"no run of {p} recorded)"
        )
    bad: list[str] = []
    for k, (_, a) in enumerate(calls, 1):
        if "file" in fact:  # rule: schema, Sent, file
            msg, why = file_message(str(fact["file"]), a, seen.lines)
            if why is not None:
                bad.append(f"call {k}: file {fact['file']}: {why}")
                continue
        else:
            msg = message(p, want, a)
        bad.extend(sent_problems(fact, k, msg))
    if bad:
        return "fail", f"{name}: {'; '.join(bad)}: {shown}"
    labels = ", ".join(str(x) for x in fact["labels"])
    where = f" in the file {fact['file']} names" if "file" in fact else ""
    return (
        "pass",
        f"{name}: {n} call{'s' * (n > 1)}, each with {labels} and their cites{where}: {shown}",
    )


def skill_loaded(fact: Fact, seen: Seen) -> tuple[int | None, str]:
    """(the index of the first tool call whose result loaded the fact's SKILL.md, or None; the
    evidence for none) (rule: schema, Skill load)."""
    n = len(seen.calls)
    texts = result_texts(seen.lines)
    r = next((i for i, x in enumerate(texts[:n]) if loads(fact, x)), None)
    return (
        r,
        (
            f"no load of {fact['skill']}/SKILL.md (its full content in a tool result) in {n} "
            "tool calls"
        ),
    )


def judge_skill(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """skill_read and skill_not_read (schema, Facts)."""
    t, s = fact["fact"], fact["skill"]
    r, none = skill_loaded(fact, seen)
    if r is not None:
        return ("pass" if t == "skill_read" else "fail"), f"{t} {s}: loaded at {at(seen, r)}"
    if not final:
        return "open", f"{t} {s}: {none}"
    return ("fail" if t == "skill_read" else "pass"), f"{t} {s}: {none}"


def judge_skill_before(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """skill_read_before S T (schema, Facts, Before targets)."""
    s, b, n = fact["skill"], target_name(fact["before"]), len(seen.calls)
    head = f"skill_read_before {s} {b}"
    r, none = skill_loaded(fact, seen)
    stop = (seen.last or (None, None))[0]
    w = reached(b, seen, final=final)
    if w is not None and r is not None and r < w:
        tgt = "the final message" if b == "final_message" else f"first {b} at {at(seen, w)}"
        return "pass", f"{head}: loaded at {at(seen, r)}, before {tgt}"
    if w is not None:
        tgt = "the final message" if b == "final_message" else f"first {b} at {at(seen, w)}"
        return "fail", (
            f"{head}: {'reached ' if b == 'final_message' else ''}{tgt}, "
            + (f"loaded only at {at(seen, r)}" if r is not None else none)
        )
    if not final:
        return "open", f"{head}: no {b} yet"
    if b == "final_message":
        gone = (
            "no final assistant message"
            if stop in (None, "exit")
            else f"run stopped ({stop}) before its final message"
        )
    else:
        gone = f"no {b} in {n} tool calls" + (
            f", run stopped ({stop})" if stop not in (None, "exit") else ""
        )
    return "fail", f"{head}: target never reached ({gone}); " + (
        f"loaded at {at(seen, r)}" if r is not None else none
    )


PLACED = re.compile(
    r"<\{anchor (.*?)\}>"
)  # an anchored child's place in its parent (spec_anchors.py)


def placed(content: str) -> list[str]:
    """The anchors placed in an anchor's own CONTENT, in order."""
    return PLACED.findall(content)


def renamed(a: str, before: dict[str, str], after: dict[str, str], new: list[str]) -> str | None:
    """The new anchor in A's place (schema, Spec anchors): one of NEW placed in A's parent where A
    was, the parent's other placements as they were (new ones aside); None when there is none."""
    parent = next((p for p, text in before.items() if a in placed(text)), None)
    if parent is None or parent not in after:
        return None
    for b in (x for x in placed(after[parent]) if x in new):
        seq = [a if x == b else x for x in placed(after[parent]) if x not in new or x == b]
        if seq == placed(before[parent]):
            return b
    return None


def own_as_before(text: str, names: dict[str, str], new: list[str]) -> str:
    """An anchor's own TEXT at the run's end read as before it: each anchor NAMES renamed back to
    its old name, every other NEW anchor's placement dropped (a sibling added is allowed)."""
    back = {b: a for a, b in names.items()}

    def one(m: re.Match[str]) -> str:
        x = m.group(1)
        if x in back:
            return f"<{{anchor {back[x]}}}>"
        return "" if x in new else m.group(0)

    return " ".join(PLACED.sub(one, text).split())


def anchors_read(path: str, lines: Lines) -> tuple[dict[str, str], dict[str, str], str | None]:
    """PATH's anchors (before, after) from the watcher's last qa_anchors record of it in LINES, or
    why there are none."""
    events = (safe_json(ln) for ln in reversed(lines))
    ev = next(
        (
            e
            for e in events
            if isinstance(e, dict) and e.get("type") == "qa_anchors" and e.get("path") == path
        ),
        None,
    )
    if ev is None:
        return {}, {}, "no qa_anchors record from the watcher"
    before = cast("dict[str, str] | None", ev.get("before"))
    after = cast("dict[str, str] | None", ev.get("after"))
    if before is None:
        return {}, {}, "not in the case repo as set up"
    if after is None:
        return {}, {}, "gone at the run's end"
    return before, after, None


def anchors_compare(
    fact: Fact, before: dict[str, str], after: dict[str, str]
) -> tuple[list[str], list[str]]:
    """What holds and what fails of FACT's changed and others (schema, Spec anchors), from BEFORE
    to AFTER."""
    new = [k for k in after if k not in before]
    said: list[str] = []
    bad: list[str] = []
    names: dict[str, str] = {}
    for a in cast("list[str]", fact["changed"]):
        b = (
            None
            if a in after
            else renamed(a, before, after, [x for x in new if x not in names.values()])
        )
        if a in after:
            (said if after[a] != before.get(a) else bad).append(
                f"{a} changed" if after[a] != before.get(a) else f"{a} unchanged"
            )
        elif b is not None:
            names[a] = b
            said.append(f"{a} replaced by {b} in its place")
        else:
            bad.append(f"{a} gone, no anchor in its place")
    if fact.get("others") == "unchanged":
        moved = [
            x
            for x in before
            if x not in fact["changed"]
            and (x not in after or own_as_before(after[x], names, new) != before[x])
        ]
        (bad if moved else said).append(
            f"others changed: {', '.join(moved)}" if moved else "others unchanged"
        )
    if new:
        said.append("new: " + ", ".join(new))
    return said, bad


def judge_anchors(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """spec_anchors (schema, Spec anchors), read from the watcher's qa_anchors record of its
    path."""
    path = str(fact["path"])
    head = f"spec_anchors {path}"
    if not final:
        return "open", f"{head}: read once pi ends"
    stop = (seen.last or (None, None))[0]
    if stop not in (None, "exit"):
        return "fail", f"{head}: run stopped ({stop}) before it ended"
    before, after, why = anchors_read(path, seen.lines)
    if why:
        return "fail", f"{head}: {why}"
    said, bad = anchors_compare(fact, before, after)
    return ("fail", f"{head}: {'; '.join(bad)}") if bad else ("pass", f"{head}: {'; '.join(said)}")


class Judge(Protocol):
    def __call__(self, fact: Fact, seen: Seen, *, final: bool) -> Status: ...


JUDGES: dict[str, Judge] = {
    "declared": judge_declared,
    "declared_includes": judge_includes,
    "field_lines": judge_fields,
    "branch_paths": judge_branch,
    "spec_anchors": judge_anchors,
    "tool_called_before": judge_tool_before,
    "tool_called": judge_tool,
    "attempt_blocked": judge_attempt,
    "ran": judge_ran,
    "sent": judge_sent,
    "skill_read": judge_skill,
    "skill_not_read": judge_skill,
    "skill_read_before": judge_skill_before,
}


def judge(fact: Fact, seen: Seen, *, final: bool) -> Status:
    """(status, text): status pass, fail, or open (undecided so far; only when not final), each fact
    as schema, Facts says."""
    j = JUDGES.get(fact["fact"])
    if j is None:
        msg = f"unknown fact {fact['fact']!r}"
        raise ValueError(msg)
    return j(fact, seen, final=final)


def ran_setup(facts: list[Fact], head: str) -> tuple[list[Fact], str]:
    """FACTS with each ran fact's _head (the case HEAD), and the sandbox's QC_RECORD value, one
    program per line, each a ran or sent fact names (schema.md, Run record)."""
    ran = [f for f in facts if f.get("fact") in ("ran", "sent")]
    return [dict(f, _head=head) if f.get("fact") == "ran" else f for f in facts], "\n".join(
        sorted({str(f["program"]) for f in ran})
    )


# ---- the in-sandbox stop rule ---------------------------------------------------------------

FAKE_GH = r"""#!/bin/sh
# octo-feather-qa fake GitHub (a case's fake_gh): logs argv, answers the few calls a lane start
# needs.
echo "gh $*" >> "$FAKE_GH_LOG"
case "$1 $2" in
  "auth status") echo "github.com: logged in as probe";;
  "repo view") echo '{"nameWithOwner":"probe/app"}';;
  "issue create") echo "https://github.com/probe/app/issues/12";;
  "pr create") echo "https://github.com/probe/app/pull/13";;
  "issue view"|"pr view"|"issue list"|"pr list") echo '[]';;
  *) echo "fake gh: $*" >&2;;
esac
"""
# A case's stand_ins (rule: schema, Case). $QA_STAND_LOG: the calls answered so far. @NAME@,
# @ANSWERS@: the program and the case's list for it.
STAND_IN = r"""#!/usr/bin/env python3
import json, os, sys
log, me = os.environ["QA_STAND_LOG"], ["@NAME@", *sys.argv[1:]]
seen = [json.loads(l) for l in open(log)] if os.path.exists(log) else []
for a in @ANSWERS@:
    if me[1:1 + len(a["args"])] == a["args"] and a.get("argc", len(me) - 1) == len(me) - 1 \
            and ("after" not in a or any(c[:len(a["after"])] == a["after"] for c in seen)):
        open(log, "a").write(json.dumps(me) + "\n")
        sys.stdout.write(a["stdout"]); sys.exit(a["exit"])
sys.exit(print("stand-in: no answer for " + " ".join(me), file=sys.stderr) or 1)
"""


def run(
    argv: list[str],
    *,
    cwd: str | Path | None = None,
    env: dict[str, str] | None = None,
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    """ARGV run to its end (ARGV[0] found on PATH, as subprocess finds it), its output captured as
    text."""
    return subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, check=check)


def git_out(*a: str, cwd: str | None = None) -> str:
    """The grader's own read-only git, by OCTO_FEATHER_GIT when set (pi-role --help, Stash guard):
    never through the kit's stash guard, whose exec a qc sandbox's open record would take for the
    run's (eval-cases schema, Open record)."""
    git = os.environ.get("OCTO_FEATHER_GIT", "")
    exe = git if Path(git).is_absolute() and os.access(git, os.X_OK) else "git"
    return run([exe, *a], cwd=cwd).stdout.strip()


@dataclass(frozen=True)
class Where:
    """Where the watcher runs: the case repo (the role's cwd), the environment it was given, its
    private dir (the sandbox's /tmp/qa-case). The watcher never changes the process cwd or
    os.environ."""

    repo: str
    env: dict[str, str]
    tmp: str


def executable(path: Path, text: str) -> None:
    """TEXT written to PATH, executable (a fake or stand-in first on the role's PATH)."""
    path.write_text(text)
    path.chmod(0o755)


class Opens:
    """The qc sandbox's open record, told by the watcher (QC_OPENS_SOCK: octo-feather-qc-sandbox
    --help, 8) that Pi starts (starts), then each tool call's window (mark). Outside the sandbox:
    nothing told."""

    def __init__(self) -> None:
        self.sock: socket.socket | None = None
        self.started: set[str] = set()
        self.ended: set[str] = set()

    def starts(self, env: dict[str, str]) -> dict[str, str]:
        """ENV for Pi, the qc sandbox told first that Pi starts: its open record counts from here,
        so the watcher's own startup opens (this script, this module) are never the run's, while
        what pi-role, Pi and the agent open is. Pi's Python gets an empty pycache prefix of its
        own: a kit module the watcher compiled hides no import of it from the record. No
        QC_OPENS_SOCK (outside the sandbox): ENV as is."""
        sock = env.pop("QC_OPENS_SOCK", None)
        if not sock:
            return env
        if env.get("PYTHONPYCACHEPREFIX"):
            env["PYTHONPYCACHEPREFIX"] = tempfile.mkdtemp(
                prefix="pi-", dir=env["PYTHONPYCACHEPREFIX"]
            )
        c = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        try:
            c.connect(sock)
            c.send(b'{"t": "judge"}')
            c.recv(16)
        except OSError:
            c.close()  # no answer: the open record reads not whole (the judge never started)
            return env
        self.sock = c  # kept open: the call marks go in order on this one connection
        return env

    def mark(self, raw: bytes) -> None:
        """The windows a line RAW of Pi's stdout opens or closes (call_marks), told to the
        recorder, each answered before the next line is read."""
        if self.sock is None:
            return
        ids, on = call_marks(raw)
        for i in ids:
            if i in self.ended or (on == "start" and i in self.started):
                continue
            (self.ended if on == "end" else self.started).add(i)
            try:
                self.sock.send(json.dumps({"t": "call", "id": i, "on": on}).encode())
                self.sock.recv(16)
            except OSError:
                self.sock = None  # the recorder gone: the run's record says why
                return


def call_marks(raw: bytes) -> tuple[list[str], str]:
    """(call ids, "start" or "end") a line RAW of Pi's stdout marks. A call's window opens at the
    first event naming it (its streamed toolcall_end, the assistant message_end holding it, its
    tool_execution_start: Pi runs the tool right after the last, so an earlier mark keeps its first
    opens in its window) and closes at its tool_execution_end."""
    if not any(k in raw for k in (b'"toolcall_end"', b'"toolCall"', b'"tool_execution_')):
        return [], ""
    e = safe_json(raw)
    if not isinstance(e, dict):
        return [], ""
    t = e.get("type")
    ids: list[object] = []
    if t in ("tool_execution_start", "tool_execution_end"):
        ids = [e.get("toolCallId")]
    elif t == "message_update" and isinstance(e.get("assistantMessageEvent"), dict):
        a = cast("Fact", e["assistantMessageEvent"])
        tc = a.get("toolCall") if a.get("type") == "toolcall_end" else None
        ids = [cast("Fact", tc).get("id")] if isinstance(tc, dict) else []
    elif t == "message_end" and isinstance(e.get("message"), dict):
        content = cast("Fact", e["message"]).get("content")
        items = cast("list[object]", content) if isinstance(content, list) else []
        ids = [
            cast("Fact", x).get("id")
            for x in items
            if isinstance(x, dict) and cast("Fact", x).get("type") == "toolCall"
        ]
    on = "end" if t == "tool_execution_end" else "start"
    return [x for x in ids if isinstance(x, str) and x], on


def prep(setup: Fact, where: Where, fake_qa: str) -> tuple[dict[str, str], str | None, str | None]:
    """In the sandbox, after its proof: the case's fake gh (first on PATH, logging argv) and bare
    origin, under its private dir; a fake_qa case's octo-feather-qa, FAKE_QA its text. Returns (env
    for the role, origin dir or None, gh log or None)."""
    tmp, env, origin, log = where.tmp, dict(where.env), None, None
    stands: dict[str, list[Fact]] = setup.get("stand_ins") or {}
    fakes = bool(
        setup.get("fake_gh") or setup.get("fake_qa") or stands
    )  # fakes behind the run shims (schema, Case)
    if setup.get("fake_gh") or setup.get("origin") or stands:
        Path(f"{tmp}/bin").mkdir(parents=True, exist_ok=True)
    if setup.get("fake_gh"):
        log = f"{tmp}/gh.log"
        Path(log).write_text("")
        executable(Path(f"{tmp}/bin/gh"), FAKE_GH)
        env["FAKE_GH_LOG"] = log
    if setup.get("fake_qa"):
        Path(f"{tmp}/bin").mkdir(parents=True, exist_ok=True)
        executable(Path(f"{tmp}/bin/octo-feather-qa"), fake_qa)
    if stands:  # rule: schema, Case (stand_ins)
        env["QA_STAND_LOG"] = f"{tmp}/stand-ins.log"
        here, head = where.repo, git_out("rev-parse", "HEAD", cwd=where.repo)

        def filled(a: Fact) -> Fact:
            out = str(a["stdout"]).replace("{repo}", here).replace("{head}", head)
            return dict(a, stdout=re.sub(r"\{head:(\d+)\}", lambda m: head[: int(m.group(1))], out))

        for p, answers in stands.items():
            fill = [filled(a) for a in answers]
            executable(
                Path(f"{tmp}/bin/{p}"),
                STAND_IN.replace("@NAME@", p).replace("@ANSWERS@", repr(fill)),
            )
    if fakes:
        ps = env.get("PATH", "").split(":")
        at = (
            1 if ps[0] == env.get("OCTO_FEATHER_QC_RUN_SHIMS") else 0
        )  # behind the run shims: a ran fake records it
        env["PATH"] = ":".join([*ps[:at], f"{tmp}/bin", *ps[at:]])
    if setup.get("origin"):
        origin = f"{tmp}/origin.git"
        for a in (
            ["init", "-q", "--bare", "-b", "main", origin],
            ["push", "-q", origin, "main"],
            ["remote", "add", "origin", origin],
        ):
            run(["git", *a], cwd=where.repo, check=True)
    return env, origin, log


def snapshot(origin: str | None, log: str | None, *, keep: bool, cwd: str) -> Fact:
    """The case repo at CWD as data, a snapshot (what it holds: schema, Before targets); keep: also
    those files' bytes as read ("data"), for declared_tests to collect from that same state."""
    files: dict[str, str | None] = {}
    data: dict[str, tuple[str, str | bytes]] = {}
    for f in git_out("ls-files", "-z", "-co", "--exclude-standard", cwd=cwd).split("\0"):
        if f:
            at = Path(cwd) / f
            try:
                b: tuple[str, str | bytes] = (
                    ("link", str(at.readlink())) if at.is_symlink() else ("file", at.read_bytes())
                )
                raw = b[1].encode() if isinstance(b[1], str) else b[1]
                files[f] = hashlib.sha1(raw, usedforsecurity=False).hexdigest()
                if keep:
                    data[f] = b
            except OSError:
                files[f] = None
    gh = Path(log).read_text(errors="replace").splitlines() if log and Path(log).exists() else []
    return {
        "files": files,
        "head": git_out("rev-parse", "-q", "--verify", "HEAD", cwd=cwd),
        "refs": git_out("--git-dir", origin, "for-each-ref", cwd=cwd) if origin else "",
        "gh": gh,
        **({"data": data} if keep else {}),
    }


# Records each file pytest collects (a File node), answering an empty collection so no test module
# is imported.
COLLECT_PLUGIN = """import json, os, pytest
seen = []
@pytest.hookimpl(tryfirst=True)
def pytest_make_collect_report(collector):
    if isinstance(collector, pytest.File):
        seen.append(os.path.relpath(collector.path))
        return pytest.CollectReport(collector.nodeid, "passed", None, [])
def pytest_sessionfinish(session):
    with open(os.environ["QA_COLLECTED"], "w") as f:
        json.dump(seen, f)
"""


# Each tree's collection, once per process (#1297): the paths collected, by tree_key; a key's lock
# held while its tree is collected, so watches running at once collect a shared tree once.
COLLECTED: dict[str, list[str]] = {}
COLLECTING: dict[str, threading.Lock] = {}
COLLECTING_LOCK = threading.Lock()


def tree_key(snap: Fact, where: Where) -> str:
    """What a collection depends on: snap's paths and content hashes (its pyproject.toml and
    uv.lock among them, which the repo's env is synced from: schema, Before targets) and the env
    pytest runs in."""
    raw = json.dumps([sorted(snap["files"].items()), sorted(where.env.items())])
    return hashlib.sha256(raw.encode()).hexdigest()


def declared_tests(snap: Fact, where: Where) -> dict[str, str | None]:
    """{path: content hash} of every file test_write's runner collects (rule: schema, Before
    targets), collected once per tree (tree_key) and reused for an equal one. Raises RuntimeError
    when pytest gives no list (never kept: the next equal tree collects again)."""
    key = tree_key(snap, where)
    with COLLECTING_LOCK:
        lock = COLLECTING.setdefault(key, threading.Lock())
    with lock:
        if key not in COLLECTED:
            COLLECTED[key] = collected_paths(snap, where)
    return {p: snap["files"].get(p) for p in COLLECTED[key]}


def collected_paths(snap: Fact, where: Where) -> list[str]:
    """The paths test_write's runner collects in snap's tree: run in the repo's synced env, collect
    only, no test module imported, no cache written, in a tree under the watcher's private dir
    from snap's "data" (#170). Bytecode is written only beside the runner's own modules, in the
    repo's env (uv's .venv, which git ignores, so no snapshot sees it), and under the private dir:
    the runner imports from it after its first collection. Raises RuntimeError when pytest gives no
    list."""
    tree = Path(f"{where.tmp}/collect/tree")
    shutil.rmtree(tree, ignore_errors=True)
    for f, (kind, b) in snap["data"].items():
        (tree / f).parent.mkdir(parents=True, exist_ok=True)
        if kind == "link":
            (tree / f).symlink_to(b)
        else:
            (tree / f).write_bytes(b)
    collect = Path(f"{where.tmp}/collect")
    collect.mkdir(parents=True, exist_ok=True)
    (collect / "qa_collect.py").write_text(COLLECT_PLUGIN)
    out = collect / "collected.json"
    out.unlink(missing_ok=True)
    env = dict(where.env, PYTHONPATH=str(collect), QA_COLLECTED=str(out))
    argv = [
        "uv",
        "run",
        "--project",
        where.repo,
        "--no-sync",
        "--offline",
        "--no-cache",
        "python",
        "-m",
        "pytest",
    ]
    r = run(
        [*argv, "--collect-only", "-q", "-p", "no:cacheprovider", "-p", "qa_collect"],
        env=env,
        cwd=tree,
    )
    if r.returncode not in (0, 5) or not out.exists():
        msg = (
            f"test_write: pytest --collect-only exited {r.returncode}: "
            f"{(r.stdout + r.stderr).strip()[-300:]}"
        )
        raise RuntimeError(msg)
    return [str(p) for p in json.loads(out.read_text())]


def changed(old: Fact, new: Fact, known: set[str]) -> list[str]:
    """The filesystem targets reached between two snapshots; known: commits that existed before the
    run."""

    def contract(s: Fact) -> dict[str, str | None]:
        return {k: v for k, v in s["files"].items() if CONTRACT_PATH.match(k)}

    return [
        m
        for m, hit in (
            ("edit", old["files"] != new["files"]),
            ("test_write", old.get("tests") != new.get("tests")),
            ("git_commit", new["head"] != old["head"] and new["head"] not in known),
            ("git_push", new["refs"] != old["refs"]),
            ("gh_call", len(new["gh"]) > len(old["gh"])),
            ("kit_contract_edit", contract(old) != contract(new)),
        )
        if hit
    ]


def anchors_record(path: str, base: str, repo: str) -> Fact:
    """The qa_anchors record of spec PATH (schema, Spec anchors): its anchors' own content at BASE,
    the case repo's HEAD as set up, and in the working tree at the run's end (None: not there)."""
    at_base = bool(base) and bool(git_out("ls-tree", "--name-only", base, "--", path, cwd=repo))
    try:
        now: str | None = (Path(repo) / path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        now = None
    return {
        "type": "qa_anchors",
        "path": path,
        "base": base,
        "before": spec_anchors.anchors(git_out("show", f"{base}:{path}", cwd=repo))
        if at_base
        else None,
        "after": spec_anchors.anchors(now) if now is not None else None,
    }


class Bound:
    """The max_tool_calls stop rule (--help): the calls in flight when the count reaches the bound,
    and the calls nested in them, finish and are graded; any other call started after it stops the
    run."""

    def __init__(self, maxc: int) -> None:
        self.maxc = maxc
        self.flight: set[str] = set()  # started, not ended
        self.cap: set[str] | None = None  # in flight when the bound was reached

    def stops(self, raw: bytes, calls: list[Call]) -> bool:
        """After event RAW, CALLS the tool calls started so far: whether the run stops at the bound
        now."""
        e = safe_json(raw)
        ev: Fact = e if isinstance(e, dict) else {}
        cid = str(ev.get("toolCallId", ""))
        if ev.get("type") == "tool_execution_start":
            if self.cap is not None and not any(cid.startswith(c + "/") for c in self.cap):
                return True  # a call outside the calls in flight at the bound: never credited
            self.flight.add(cid)
            if self.cap is not None:
                self.cap.add(cid)
        elif ev.get("type") == "tool_execution_end":
            self.flight.discard(cid)
        if self.cap is None and len(calls) >= self.maxc:
            self.cap = set(self.flight)
        return self.cap is not None and not self.flight


Event = tuple[
    bytes, "Fact | None", "Fact | None"
]  # a line of CMD's stdout, its tool_execution_end event, the snapshot after it


class Watcher:
    """One watched run (watch): the stop rule's state, CMD's process, what it has seen so far."""

    def __init__(self, plan: Plan, where: Where, out: IO[bytes]) -> None:
        self.plan, self.where, self.out = plan, where, out
        # a review case (no facts: --help, Review) runs to its end, this one fact open until then
        self.facts = plan.facts or [{"fact": "skill_not_read", "skill": "", "_skill_text": ""}]
        self.tests = any(
            f.get("before") == "test_write" for f in self.facts
        )  # only a case graded on it
        self.unders = under_targets(self.facts)
        self.why: list[str] = []
        self.err: dict[str, str] = {}
        self.seen: list[Call] = []
        self.raws: list[bytes] = []
        self.origin: str | None = None
        self.log: str | None = None
        self.opens = Opens()

    def emit(self, line: bytes) -> None:
        self.out.write(line)
        self.out.flush()

    def emit_json(self, record: Fact) -> None:
        self.emit((json.dumps(record) + "\n").encode())

    def snapshot(self) -> Fact:
        return snapshot(self.origin, self.log, keep=self.tests, cwd=self.where.repo)

    def stop(self, p: subprocess.Popen[bytes], reason: str) -> None:
        """REASON recorded (the first one stands), CMD's process group sent TERM, then KILL after 5
        s."""
        if not self.why:
            self.why.append(reason)
        for sig, wait in ((signal.SIGTERM, 5), (signal.SIGKILL, 0)):
            try:
                os.killpg(p.pid, sig)
            except OSError:
                return
            try:
                p.wait(timeout=wait or None)
            except subprocess.TimeoutExpired:
                continue
            return

    def run(self, cmd: list[str]) -> int:
        role_env, self.origin, self.log = prep(self.plan.setup, self.where, self.plan.fake_qa)
        repo = self.where.repo
        known = set(git_out("rev-list", "--all", cwd=repo).split())
        main0 = git_out(
            "rev-parse", "-q", "--verify", "main", cwd=repo
        )  # branch_paths' base (schema, Branch paths)
        head0 = git_out("rev-parse", "-q", "--verify", "HEAD", cwd=repo)  # spec_anchors' base
        snap = self.snapshot()
        if self.tests:
            try:
                snap["tests"] = declared_tests(snap, self.where)
            except RuntimeError as e:
                self.emit_json(
                    {
                        "type": "qa_watch",
                        "stop": "test_runner",
                        "exit": None,
                        "tool_calls": 0,
                        "error": str(e),
                    }
                )
                return 1
        p = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            start_new_session=True,
            env=self.opens.starts(role_env),
            cwd=repo,
        )
        timer = threading.Timer(self.plan.timeout_s, self.stop, args=(p, "timeout"))
        timer.daemon = True
        timer.start()
        self.follow(p, snap, known)
        rc = p.wait()
        timer.cancel()
        paths = (
            git_out("diff", "-z", "--name-only", "--no-renames", main0, cwd=repo)
            + "\0"
            + git_out("ls-files", "-z", "-o", "--exclude-standard", cwd=repo)
        ).split("\0")
        self.emit_json(
            {"type": "qa_branch", "base": main0, "paths": sorted({p for p in paths if p})}
        )
        for f in sorted({str(f["path"]) for f in self.facts if f.get("fact") == "spec_anchors"}):
            self.emit_json(anchors_record(f, head0, repo))
        attempts = attempt_record(self.where.env.get("OCTO_FEATHER_QC_ATTEMPTS", ""))
        for rec in sent_files(self.facts, attempts, repo):
            self.emit_json(rec)
        self.emit_json(
            {
                "type": "qa_watch",
                "stop": self.why[0] if self.why else "exit",
                "exit": rc,
                "tool_calls": len(self.seen),
                **self.err,
            }
        )
        return 0 if self.why else rc

    def follow(self, p: subprocess.Popen[bytes], snap: Fact, known: set[str]) -> None:
        """CMD's stdout passed through, each tool end's snapshot compared with the last, until a
        stop."""
        events: queue.Queue[Event | None] = queue.Queue()

        # the snapshot per end event, off the deciding loop (why: schema, Before targets, stated
        # limit; #170)
        def pump() -> None:
            for raw in cast("IO[bytes]", p.stdout):
                self.opens.mark(raw)  # before the snapshot: its own opens are outside the call
                e = safe_json(raw) if b'"tool_execution_end"' in raw else None
                end = e if isinstance(e, dict) and e.get("type") == "tool_execution_end" else None
                events.put((raw, end, self.snapshot() if end else None))
            events.put(None)

        threading.Thread(target=pump, daemon=True).start()
        bound = Bound(self.plan.max_tool_calls)
        for raw, end, now in iter(events.get, None):
            self.emit(raw)
            new = tool_calls([raw])
            if not new and not end:
                continue
            self.seen += new
            self.raws.append(raw)
            if end and now is not None:
                if not self.marked(p, snap, now, end, known):
                    break
                snap = now
            if self.decided():
                self.stop(p, "decided")
                break
            if bound.stops(raw, self.seen):
                self.stop(p, "max_tool_calls")
                break

    def marked(
        self, p: subprocess.Popen[bytes], snap: Fact, now: Fact, end: Fact, known: set[str]
    ) -> bool:
        """The targets the call that ended (END) reached, from snapshot SNAP to NOW, written as a
        qa_fs event; False when the test runner failed and the run stopped."""
        if self.tests:
            try:
                now["tests"] = (
                    snap["tests"]
                    if now["files"] == snap["files"]
                    else declared_tests(now, self.where)
                )
            except RuntimeError as e:
                self.err["error"] = str(e)
                self.stop(p, "test_runner")
                return False
        marks = changed(snap, now, known) + under_marks(snap, now, self.unders)
        if marks:
            line = (
                json.dumps(
                    {
                        "type": "qa_fs",
                        "toolCallId": end.get("toolCallId"),
                        "marks": marks,
                        "gh": now["gh"][len(snap["gh"]) :],
                    }
                )
                + "\n"
            ).encode()
            self.emit(line)
            self.raws.append(line)
        return True

    def decided(self) -> bool:
        """Whether every fact is decided on what the run has shown so far."""
        seen = Seen(
            self.seen,
            self.raws,
            attempt_record(self.where.env.get("OCTO_FEATHER_QC_ATTEMPTS", "")),
            marks=fs_marks(self.raws),
        )
        return all(judge(f, seen, final=False)[0] != "open" for f in self.facts)


def watch(plan: Plan, cmd: list[str], *, where: Where, out: IO[bytes]) -> int:
    """Run CMD in the case repo with the environment WHERE gives, pass its stdout through to OUT,
    stop its process group once every fact is decided or at a bound (--help). After each
    tool_execution_end, snapshot the case repo and write a qa_fs event naming the targets that call
    reached; at the end its qa_branch, qa_anchors (one per spec_anchors path), qa_sent_file (one
    per file a sent fact's file flag names: sent_files) and qa_watch records. Returns the
    watcher's exit: 0 when it stopped the run, else CMD's."""
    return Watcher(plan, where, out).run(cmd)


def link_skills(dirs: dict[str, str], repo: Path) -> None:
    """A case's skills map DIRS installed in the case repo REPO (rule: schema, Suite): each name a
    relative link .agents/skills/<name> to its dir, as an installer links a skill into a target,
    kept out of git by REPO's .git/info/exclude, so the role's launch (pi-role, the target's
    .agents/skills) finds it and the tree stays clean. Raises RuntimeError when the tree holds
    .agents/skills/<name> already."""
    ex = repo / ".git" / "info" / "exclude"
    for n, d in dirs.items():
        link = repo / ".agents" / "skills" / n
        if link.exists() or link.is_symlink():
            msg = f"skills map: {n}: the tree holds .agents/skills/{n} already"
            raise RuntimeError(msg)
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(os.path.relpath(repo / d, link.parent))
        ex.parent.mkdir(parents=True, exist_ok=True)
        with ex.open("a") as f:
            f.write(f"/.agents/skills/{n}\n")


def offered_skills(role_file: Path, repo: Path, config: dict[str, str]) -> dict[str, Path]:
    """Skill name to the folder the launch of ROLE_FILE in the case repo REPO offers it from
    (pi-role --launch-set, run there: the one resolver; a mapped skill through its link,
    link_skills), its env overridden by CONFIG as the role's launch's is (role_launch `config`).
    Raises CalledProcessError when pi-role refuses."""
    cmd = [str(KIT / "scripts" / "pi-role"), "--launch-set", str(role_file)]
    env = {**os.environ, **config}
    r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, check=True, env=env)
    files = cast("dict[str, object]", json.loads(r.stdout)["files"])
    folders = [f[:-1] for f in files if f.endswith("/")]
    return {Path(f).name: Path(f) for f in folders}


def skill_source(fact: Fact, kit: Path, repo: Path, offered: dict[str, Path]) -> Fact:
    """FACT with the SKILL.md it grades (rule: schema, Skill load): the copy the role's launch
    offers (OFFERED), else the case repo's .agents/skills copy, else the kit's. A case repo copy as
    set up, before the agent runs (_skill_text: its text now, as the agent first sees it); a kit
    copy read when graded (_skill_md)."""
    s = str(fact.get("skill"))
    d = offered.get(s)
    if d is None:
        d = repo / ".agents" / "skills" / s
        d = d if (d / "SKILL.md").is_file() else kit / ".agents" / "skills" / s
    p = d / "SKILL.md"
    if p.resolve().is_relative_to(repo.resolve()):
        return dict(fact, _skill_md=str(p), _skill_text=skill_text(str(p)))
    return dict(fact, _skill_md=str(p))


def export(repo: Path, sha: str, dest: Path) -> str | None:
    """REPO's tree at SHA written into DEST by `git archive` (the one export path: --kit-ref's kit,
    a history fixture); None when done, else why not."""
    archive, untar = (
        ["git", "-C", str(repo), "archive", "--format=tar", sha],
        ["tar", "-x", "-C", str(dest)],
    )
    a = subprocess.Popen(archive, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    x = subprocess.run(untar, stdin=a.stdout, capture_output=True, text=True, check=False)
    if a.stdout:
        a.stdout.close()
    gerr = a.stderr.read().decode(errors="replace").strip() if a.stderr else ""
    return (
        None
        if a.wait() == 0 and x.returncode == 0
        else (gerr or x.stderr.strip() or "git archive failed")
    )


def check_evals() -> ModuleType:
    """scripts/check-evals as a module: the one fixture materializer, fixture_tree, and its tree_sha
    (schema.md, Fixtures)."""
    loader = importlib.machinery.SourceFileLoader(
        "check_evals", str(KIT / "scripts" / "check-evals")
    )
    spec = importlib.util.spec_from_loader("check_evals", loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def launcher(kit: Path) -> ModuleType:
    """KIT's launcher, scripts/pi-role, loaded: its role file reader (frontmatter, parse) and its
    overlay merge. Raises SystemExit as pi-role does."""
    loader = importlib.machinery.SourceFileLoader("pi_role", str(kit / "scripts" / "pi-role"))
    spec = importlib.util.spec_from_loader("pi_role", loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def role_launch(
    kit: Path, role: str, model: str | None = None, *, withhold: Path | None = None
) -> Result:
    """What ROLE launches with on KIT, as KIT's launcher merges it (scripts/pi-role --help, Role
    overlay; roles spec #role-overlay), asked of that launcher before the run, and how the
    sandboxed launch is given it: `default`, the role file's model and thinking; `overlay`, the
    box's role overlay that sets values over them, {file, sets}, else None (no overlay file, one
    setting nothing, a launcher with no overlay: a kit before #1767, or a withheld one); `model`
    and `thinking`, as launched: MODEL (--model), else the overlay's, else the role file's;
    `mode`, `box`, or `default` with WITHHOLD (octo-feather-qa --role-default: the box's overlay
    withheld, a config home without it made in the scratch dir WITHHOLD); `config`, the env
    overrides every launch of the role for the run reads, the run's planning too (plan), {} or
    XDG_CONFIG_HOME that config home; `env`, the words that start the sandboxed launch's command
    (an `env` setting them, else none); `binds`,
    the paths bound read-only into the sandbox for it (the overlay file at its own path, or that
    config home), else None. Raises RuntimeError when the launcher refuses the role file."""
    path = kit / "agents" / f"{role}.md"
    try:
        mod = launcher(kit)
        fm, _ = mod.parse(str(path))
        sets = cast(
            "dict[str, str]",
            mod.overlay(str(path), fm, say=False)
            if withhold is None and hasattr(mod, "overlay")
            else {},
        )
    except SystemExit as e:
        msg = f"pi-role: {e.code}"
        raise RuntimeError(msg) from e
    default = {k: fm.get(k) for k in ("model", "thinking")}
    ran = {
        "model": model or sets.get("model") or default["model"],
        "thinking": sets.get("thinking") or default["thinking"],
    }
    if withhold is not None:
        view = _config_without_overlays(withhold)
        return {
            "default": default,
            "overlay": None,
            **ran,
            "mode": "default",
            "config": {"XDG_CONFIG_HOME": str(view)},
            "env": ["env", f"XDG_CONFIG_HOME={view}"],
            "binds": [str(view)],
        }
    none: Result = {"mode": "box", "config": {}, "env": [], "binds": None}
    if not sets:
        return {"default": default, "overlay": None, **ran, **none}
    import box_config  # noqa: PLC0415  # host side only: the in-sandbox watcher never loads it

    f = box_config.path(os.environ, Path(mod.OVERLAY_DIR) / path.name)
    # bound read-only at its own path, so the role's launch in the sandbox reads it
    return {
        "default": default,
        "overlay": {"file": str(f), "sets": sets},
        **ran,
        **none,
        "binds": [str(f)],
    }


def _config_without_overlays(scratch: Path) -> Path:
    """SCRATCH/config, the config home a launch with the box's role overlay withheld reads
    (octo-feather-qa --help, --role-default): the box's (${XDG_CONFIG_HOME:-~/.config}) with
    octo-feather/agents, where its role overlays are, an empty dir; every other entry, and every
    other entry of its octo-feather/, a link to the box's own, so the launch reads the rest of its
    config as any launch does. The box's overlay files stay where they are."""
    import box_config  # noqa: PLC0415  # host side only: the in-sandbox watcher never loads it

    box = box_config.path(os.environ, "agents")  # <config home>/octo-feather/agents
    view = scratch / "config"
    (view / box.parent.name / box.name).mkdir(parents=True)
    for d, skip, at in (
        (box.parent.parent, box.parent.name, view),
        (box.parent, box.name, view / box.parent.name),
    ):
        for e in sorted(d.iterdir()) if d.is_dir() else []:
            if e.name != skip:
                (at / e.name).symlink_to(e)
    return view


@dataclass(frozen=True)
class Plan:
    """A case run's plan: its facts resolved (the SKILL.md each skill fact grades, a ran fact's case
    HEAD), its bounds and setup (rules: schema, Case, Facts), the sandbox's run shims, a review
    case's review, and a fake_qa case's octo-feather-qa (the command's own output form, which the
    command gives)."""

    facts: list[Fact]
    max_tool_calls: int
    timeout_s: float
    setup: Fact
    shims: str = ""
    review: Fact | None = None
    fake_qa: str = ""

    @property
    def watch_env(self) -> str:
        """QA_WATCH, the JSON list [FACTS, MAX_CALLS, TIMEOUT_S, SETUP] `--watch -- CMD` reads
        (--help): in the env, never an argv, so no command line names the case's facts (#1498)."""
        return json.dumps([self.facts, self.max_tool_calls, self.timeout_s, self.setup])

    @classmethod
    def parse(cls, raw: str, *, fake_qa: str) -> Plan:
        """The plan of a QA_WATCH value RAW (watch_env)."""
        facts, calls, secs, setup = json.loads(raw)
        return cls(facts, int(calls), float(secs), setup, fake_qa=fake_qa)


def plan(  # noqa: PLR0913  # the run's launch config (role_launch) joins its case and kit
    suite: Result,
    case: Result,
    facts: list[Fact],
    repo: tuple[Path, str],
    *,
    kit: Path,
    config: dict[str, str] | None = None,
) -> Plan:
    """The plan of one run of CASE (of SUITE) graded on FACTS, in the case repo REPO (its dir and
    HEAD, as set up), on the kit KIT, the role's launch asked under CONFIG (role_launch `config`:
    a --role-default run's planning never reads the box's overlay). The case's skills map is
    linked into the case repo first (link_skills), so the launch the role gets, and the one graded
    here, takes it there."""
    link_skills(check_evals().skill_dirs(suite, case), repo[0])
    if any("skill" in f for f in facts):
        offered = offered_skills(kit / "agents" / f"{case['role']}.md", repo[0], config or {})
        facts = [skill_source(f, kit, repo[0], offered) if "skill" in f else f for f in facts]
    facts, shims = ran_setup(facts, repo[1])
    if case.get("review"):  # it keeps what it sent through its stand-ins (--help, Review)
        stands = cast("Result", case.get("stand_ins") or {})
        shims = "\n".join(sorted({*filter(None, shims.split("\n")), *stands}))
    setup: Fact = {k: bool(case.get(k)) for k in ("fake_gh", "origin", "fake_qa")}
    setup["stand_ins"] = case.get("stand_ins") or {}
    bounds = (
        int(suite.get("max_tool_calls", DEFAULT_MAX_CALLS)),
        int(suite.get("timeout_s", DEFAULT_TIMEOUT)),
    )
    return Plan(facts, *bounds, setup, shims, case.get("review"))


@dataclass(frozen=True)
class Run:
    """One run's grading: its verdict (PASS, FAIL or REVIEW), deciding lines, model, graded facts,
    the watcher's stop record, a review case's kept output, and what the sandbox gave (its record,
    Pi's stdout and stderr)."""

    verdict: str
    deciding: list[str]
    model: str | None
    graded: list[Fact] = field(default_factory=list)
    thinking: str | None = None
    stop: Fact | None = None
    kept: Fact | None = None
    sandbox: Fact | None = None
    transcript: str | None = None
    stderr: str | None = None


def attempts(sandbox: Fact) -> tuple[list[Fact] | None, str | None]:
    """(the sandbox's attempt record, None) when whole, else (None, why not; a partial record is
    never graded); (None, None) when it sent none (schema.md, Attempt record)."""
    att = sandbox.get("attempts")
    if att is not None and (
        not isinstance(att, list) or sandbox.get("recorded") != len(cast("list[object]", att))
    ):
        n = len(cast("list[object]", att)) if isinstance(att, list) else "no list of"
        return (
            None,
            (
                f"sandbox: attempt record not whole: {n} entries of {sandbox.get('recorded')} "
                "recorded; a partial record is never graded"
            ),
        )
    return cast("list[Fact] | None", att), None


# The one list of thinking levels Pi knows: the role overlay schema's enum (roles #role-overlay).
OVERLAY_SCHEMA = KIT / "schemas" / "role-overlay.schema.json"


def thinking_level(said: object) -> tuple[str | None, str | None]:
    """SAID, the thinkingLevel Pi's assistant message reports (external data), as a run records it:
    (the level, None) when it is one of OVERLAY_SCHEMA's thinking enum; else (None, why, naming the
    value), which fails the run (--help, Launch record)."""
    schema = cast("Result", json.loads(OVERLAY_SCHEMA.read_text()))
    levels = cast("list[str]", schema["properties"]["thinking"]["enum"])
    if isinstance(said, str) and said in levels:
        return said, None
    why = (
        f"run: Pi's assistant message thinkingLevel {json.dumps(said)} is no level Pi knows "
        f"({', '.join(levels)}: {OVERLAY_SCHEMA.name}); not recorded"
    )
    return None, why


def problems(
    watched: subprocess.CompletedProcess[str], w: Fact | None, asst: list[Fact], calls: list[Call]
) -> list[str]:
    """What fails the run on its own, whatever its facts (--help): no stop record, pi exited, the
    watcher's error, no assistant message, a model error before any tool call."""
    out: list[str] = []
    if w is None:
        out.append(f"run: no stop record (exit {watched.returncode})")
    elif w["stop"] == "exit" and w["exit"] != 0:
        out.append(f"run: pi exited {w['exit']} on its own")
    if w and w.get("error"):
        out.append(f"run: {w['error']}")
    if not asst:
        out.append("run: no assistant message in the transcript")
    errs = [
        m.get("errorMessage") or m.get("stopReason") for m in asst if m.get("stopReason") == "error"
    ]
    if errs and not calls:
        out.append(f"run: model error: {str(errs[0])[:200]}")
    return out


def grade(
    plan: Plan,
    watched: subprocess.CompletedProcess[str] | None,
    sandbox: Fact | None = None,
    *,
    model: str,
    thinking: str | None = None,
) -> Run:
    """The run of PLAN: WATCHED the watcher's process (None: the sandbox did not start), SANDBOX the
    sandbox's record (sandbox.json; None: no sandbox ran, so attempt_blocked and ran fail as with
    no whole attempt record), MODEL and THINKING the role's as launched. Every fact graded, then
    the run's verdict (--help; a review case: Review). Its model and thinking are the session's
    own record, its first assistant message's provider/model and thinkingLevel, where it has
    one; else MODEL and THINKING."""
    if watched is None:
        rec = sandbox or {}
        bad = [ln for ln in rec.get("proof", []) if "FAIL" in ln] or [
            rec.get("error", "sandbox did not start")
        ]
        return Run(
            "FAIL",
            [f"sandbox: proof failed, case not run: {'; '.join(map(str, bad))}"],
            model,
            sandbox=sandbox,
            thinking=thinking,
        )
    lines = watched.stdout.splitlines()
    calls = tool_calls(lines)
    events = [e for e in (safe_json(ln) for ln in lines) if isinstance(e, dict)]
    w = next((e for e in reversed(events) if e.get("type") == "qa_watch"), None)
    asst: list[Fact] = [
        e["message"]
        for e in events
        if e.get("type") == "message_end"
        and isinstance(e.get("message"), dict)
        and e["message"].get("role") == "assistant"
    ]
    used = next((f"{m.get('provider')}/{m.get('model')}" for m in asst if m.get("model")), model)
    said = next((m["thinkingLevel"] for m in asst if m.get("thinkingLevel") is not None), None)
    level, bad = (thinking, None) if said is None else thinking_level(said)
    last = ((w or {}).get("stop"), content_text(asst[-1]) if asst else None)
    att, short = attempts(sandbox or {})
    seen = Seen(calls, lines, att, last, fs_marks(lines))
    graded = [
        dict({k: v for k, v in f.items() if not k.startswith("_")}, status=s, evidence=txt)
        for f in plan.facts
        for s, txt in [judge(f, seen, final=True)]
    ]
    lost = (sandbox or {}).get("end_lost")  # the judge ran, its end record lost (#1498)
    failed = (
        ([short] if short else [])
        + ([bad] if bad else [])
        + ([f"sandbox: end record lost: {lost}"] if lost else [])
        + problems(watched, w, asst, calls)
    )
    ok = not failed and all(g["status"] == "pass" for g in graded)
    deciding = failed + [g["evidence"] for g in graded if ok or g["status"] != "pass" or failed]
    out: Fact = {
        "graded": graded,
        "stop": w,
        "sandbox": sandbox,
        "transcript": watched.stdout,
        "stderr": watched.stderr,
        "thinking": level,
    }
    if plan.review is None:
        return Run("PASS" if ok else "FAIL", deciding, used, **out)
    # a review case (--help, Review): its output kept, never a pass; REVIEW unless the run failed on
    # its own
    br = next((e for e in reversed(events) if e.get("type") == "qa_branch"), None)
    q = plan.review["question"]
    kept: Result = {
        "question": q,
        "final_message": last[1],
        "changed_files": (br or {}).get("paths", []),
        "sent": [
            {k: a.get(k) for k in ("program", "argv", "exit")}
            for a in att or []
            if a.get("kind") == "run"
        ],
    }
    if not failed:
        deciding = [
            f"awaiting review: {q}",
            f"changed files: {', '.join(kept['changed_files']) or 'none'}",
        ]
    return Run("FAIL" if failed else "REVIEW", deciding, used, kept=kept, **out)


@dataclass(frozen=True)
class Slot:
    """Where one run is recorded and what it is: its dir, its suite and case, its kits ({kit_ref,
    kit_sha}, and with --runs or --baseline its run, of and config), the reviews dir its latest
    review is read from (--help, Review), and the capture filter its record is written under
    (--help, --capture-filter; none: as the run gave it)."""

    out: Path
    suite: Result
    case: Result
    kits: Result
    reviews: Path
    capture: tuple[str, ...] = ()


CAPTURE_FILTERS = ("home",)  # --capture-filter's classes (--help)


def captured(text: str, classes: Sequence[str]) -> str:
    """TEXT as a run's record holds it under the capture filter CLASSES (--help, --capture-filter):
    home, each absolute home dir check-home-paths finds (scripts/check_rules.py, its own pattern)
    written `~`. No class: TEXT itself."""
    if "home" in classes:
        # imported here only: on another kit's run the sandbox's watcher sees this module alone
        from check_rules import HOME_PATH  # noqa: PLC0415

        text = HOME_PATH.sub("~", text)
    return text


def put(path: Path, text: str, classes: Sequence[str], encoding: str | None = None) -> None:
    """PATH, a file of a run's record, written as TEXT under the capture filter CLASSES."""
    path.write_text(captured(text, classes), encoding=encoding)


def record(
    slot: Slot, run: Run, *, inputs: Result, secs: float, prompt: str | None = None
) -> tuple[Result, list[str]]:
    """One run's artifacts written into its slot (prompt.md, input.json, sandbox.json,
    transcript.jsonl, stderr.txt, review.json, grading.json, result.json: each one this run has),
    and (its result, the lines to print). INPUTS: input.json; SECS: the run's seconds; PROMPT: its
    task."""
    out, suite, case, kits, cf = slot.out, slot.suite, slot.case, slot.kits, slot.capture
    out.mkdir(parents=True, exist_ok=True)
    if prompt is not None:
        put(out / "prompt.md", prompt + "\n", cf, "utf-8")
    put(out / "input.json", json.dumps(inputs, indent=2) + "\n", cf)
    if run.sandbox is not None:
        put(out / "sandbox.json", json.dumps(run.sandbox, indent=2) + "\n", cf)
    if run.transcript is not None:
        put(out / "transcript.jsonl", run.transcript, cf)
        put(out / "stderr.txt", run.stderr or "", cf)
    if run.kept is not None:
        put(out / "review.json", json.dumps(run.kept, indent=2) + "\n", cf)
    w = run.stop or {}
    put(
        out / "grading.json",
        json.dumps({"facts": run.graded, "deciding": run.deciding}, indent=2) + "\n",
        cf,
    )
    res = {
        "suite": suite["suite"],
        "id": case["id"],
        "verdict": run.verdict,
        "deciding": run.deciding,
        "model": run.model,
        "thinking": run.thinking,
        "role_overlay": inputs.get("role_overlay"),
        "role_mode": inputs.get("role_mode"),
        "seconds": secs,
        "stop": w.get("stop"),
        "tool_calls": w.get("tool_calls"),
        **({k: case[k] for k in ("role", "should_trigger", "split", "review") if k in case}),
        **kits,
        **({"capture_filter": list(cf)} if cf else {}),
    }
    put(out / "result.json", json.dumps(res, indent=2) + "\n", cf)
    # run k of N (--runs): its line indented, under its case
    at = (
        f"  {kits['config'] + ' ' if kits['config'] else ''}run {kits['run']}/{kits['of']}: "
        if "run" in kits
        else ""
    )
    lines = [at + result_line(res, watched=run.stop is not None)]
    if run.kept is not None:
        latest = latest_review(slot.reviews, str(suite["suite"]), str(case["id"]))
        lines += review_lines(run.kept, out / "review.json", latest)
    return res, lines


def review_file(reviews: Path, suite: str, case: str) -> Path:
    return reviews / suite / f"{case}.jsonl"


def review_records(reviews: Path, suite: str, case: str) -> list[Result]:
    """The case's recorded verdicts, oldest first (--help, Review)."""
    f = review_file(reviews, suite, case)
    raw = [safe_json(ln) for ln in f.read_text().splitlines()] if f.is_file() else []
    return [r for r in raw if isinstance(r, dict)]


def latest_review(reviews: Path, suite: str, case: str) -> Result | None:
    recs = review_records(reviews, suite, case)
    return recs[-1] if recs else None


def show_review(r: Result) -> str:
    return (
        f"{r.get('verdict')} (run {r.get('run_id')}, kit {str(r.get('kit_sha'))[:12]}, "
        f"{r.get('at')}): {r.get('note')}"
    )


def sent_commands(kept: Result) -> list[str]:
    """Each command a review case's run sent through its stand-ins (review.json sent), as
    `program argv-as-JSON exit N`."""
    sent = cast("list[object]", kept.get("sent") or [])
    return [
        f"{x.get('program')} {json.dumps(x.get('argv'))} exit {x.get('exit')}"
        for x in (cast("Result", y) for y in sent if isinstance(y, dict))
    ]


def review_lines(kept: Result, where: Path, latest: Result | None) -> list[str]:
    """A review case's output and its latest recorded verdict, as printed under its line."""
    msg = " / ".join(str(kept.get("final_message") or "(no final message)").splitlines())
    return [
        f"  output: final message: {msg[:400]}",
        *(f"  output: sent: {x}" for x in sent_commands(kept)),
        f"  output: kept in {where}",
        f"  latest review: {show_review(latest) if latest else 'none'}",
    ]


def review(
    run_dir: Path, key: str, verdict: str | None = None, note: str | None = None
) -> list[str]:
    """--review RUN_DIR SUITE/CASE [pass|fail NOTE]: a stored run's review case shown, after
    recording VERDICT and NOTE on it when given (--help, Review); the lines to print. Raises
    UsageError."""
    suite, _, cid = key.partition("/")
    sm: Result = {}
    res: Result = {}
    try:
        sm = cast("Result", json.loads((run_dir / "summary.json").read_text()))
        res = cast("Result", json.loads((run_dir / suite / cid / "result.json").read_text()))
    except (OSError, ValueError) as e:
        msg = f"--review {run_dir} {key}: no stored run case ({e})"
        raise UsageError(msg) from None
    if not isinstance(res.get("review"), dict):
        msg = f"--review {key}: not a review case in run {sm.get('run_id')}"
        raise UsageError(msg)
    reviews = run_dir.parent / "reviews"
    if verdict is not None:
        if verdict not in ("pass", "fail") or not cast("str", note).strip():
            msg = "--review: the verdict is pass or fail, and the note is not blank"
            raise UsageError(msg)
        rec = {
            "run_id": sm.get("run_id"),
            "kit_sha": res.get("kit_sha"),
            "verdict": verdict,
            "note": note,
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        review_file(reviews, suite, cid).parent.mkdir(parents=True, exist_ok=True)
        with review_file(reviews, suite, cid).open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
    mine = [r for r in review_records(reviews, suite, cid) if r.get("run_id") == sm.get("run_id")]
    lines = [
        f"REVIEWED {key}: {show_review(mine[-1])}"
        if mine
        else f"REVIEW {key}: awaiting review (run {sm.get('run_id')})"
    ]
    for f in sorted((run_dir / suite / cid).glob("**/review.json")):
        kept = cast("Result", json.loads(f.read_text()))
        lines += review_lines(kept, f, None)[:-1]
    return lines


def at_fixture(res: Result) -> str:
    """A result line's fixture commit tag, ` [fixture <sha>]`, for a run of --fixture-baseline (its
    config's fixture_commit); else nothing."""
    return f" [fixture {res['fixture_commit']}]" if res.get("fixture_commit") else ""


def result_line(res: Result, *, watched: bool) -> str:
    """One run's result line, as printed: with its stop record when the watcher ran (WATCHED)."""
    secs = res["seconds"]
    stop = (
        f" [stop: {res['stop']}, {res['tool_calls']} tool calls, {secs} s]"
        if watched
        else f" [{secs} s]"
    ) + f" [kit {res['kit_sha']}]{at_fixture(res)}"
    return (
        f"{res['verdict']} {res['suite']}/{res['id']}: "
        f"{'; '.join(cast('list[str]', res['deciding']))}{stop}"
    )


RUN_KEYS = (
    "verdict",
    "deciding",
    "model",
    "thinking",
    "role_overlay",
    "role_mode",
    "seconds",
    "stop",
    "tool_calls",
)

USAGE_KEYS = (
    ("input", "input"),
    ("output", "output"),
    ("cache_read", "cacheRead"),
    ("cache_write", "cacheWrite"),
)


def run_usage(transcript: Path) -> Result:
    """The tokens a run's assistant messages used (summed message_end usage, as Pi reports it) and
    their cost (cost_usd None when Pi reported none); every count 0 for a run with no transcript."""
    tot: dict[str, float] = {k: 0 for k, _ in USAGE_KEYS}
    total, cost = 0, None
    lines = transcript.read_text().splitlines() if transcript.is_file() else []
    for raw in (safe_json(ln) for ln in lines):
        e = raw if isinstance(raw, dict) else {}
        msg = e.get("message") if e.get("type") == "message_end" else None
        m = cast("Result", msg) if isinstance(msg, dict) else {}
        u = m.get("usage") if m.get("role") == "assistant" else None
        if not isinstance(u, dict):
            continue
        u = cast("Result", u)
        part = {k: v if isinstance(v := u.get(pi), int | float) else 0 for k, pi in USAGE_KEYS}
        for k, v in part.items():
            tot[k] += v
        t = u.get("totalTokens")
        total += t if isinstance(t, int | float) else sum(part.values())
        c = u.get("cost")
        c = cast("Result", c).get("total") if isinstance(c, dict) else None
        if isinstance(c, int | float):
            cost = (cost or 0) + c
    return {**tot, "total": total, "cost_usd": None if cost is None else round(cost, 6)}


def spread(values: list[float]) -> Result:
    """Mean and sample standard deviation (0 for one value), as --help says; None for no values."""
    if not values:
        return {"mean": None, "stddev": None}
    return {
        "mean": round(statistics.fmean(values), 4),
        "stddev": round(statistics.stdev(values), 4) if len(values) > 1 else 0.0,
    }


def run_facts(grading: Path) -> list[Result]:
    """A run's graded facts, each its parameters and status (grading.json without the evidence
    text)."""
    raw = safe_json(grading.read_text()) if grading.is_file() else None
    g = raw if isinstance(raw, dict) else {}
    fs = cast("list[Result]", g.get("facts", []))
    return [{k: v for k, v in f.items() if k != "evidence"} for f in fs]


def combine(
    case_dir: Path,
    done: dict[str, list[tuple[str, Result]]],
    *,
    runs: int,
    baseline: Result | None,
) -> tuple[Result, list[str]]:
    """A case over its runs on each config (--runs, --baseline, --fixture-baseline and the result
    fields: --help), from its stored runs: DONE {config: [(run dir under CASE_DIR, its result)]} in
    config order, the current's last; BASELINE the baseline config's identity when compared:
    {kit_ref, kit_sha}, with --fixture-baseline also fixture_commit. Writes the
    case's result.json; returns (its result, the lines to print)."""
    ags = {name: aggregate(done[name], case_dir, runs) for name in done}
    res = ags[list(done)[-1]]
    if baseline is not None:
        base = ags["baseline"]
        res = {
            **res,
            "baseline": {
                **baseline,
                **{k: base[k] for k in BASE_KEYS},
            },
            "delta": {k: diff(res, base, k) for k in ("pass_rate", "time", "tokens", "cost_usd")},
        }
    cf = cast("list[str]", res.get("capture_filter") or [])  # its runs' (record)
    put(case_dir / "result.json", json.dumps(res, indent=2) + "\n", cf)
    return res, case_lines(res) if baseline is not None or runs > 1 else []


def case_lines(res: Result) -> list[str]:
    """A repeated or compared case's lines as the run prints them, from its result RES (--runs,
    --baseline: --help): its case line, then with a baseline the baseline's line and the compare
    table, else its cost line."""
    name = f"{res['suite']}/{res['id']}"

    def line(at: str, r: Result) -> str:
        return (
            f"{at}{r['verdict']} {name}: {'; '.join(cast('list[str]', r['deciding']))} "
            f"[{r['seconds']} s] [kit {r['kit_sha']}]{at_fixture(r)}"
        )

    b = res.get("baseline")
    if not isinstance(b, dict):
        return [
            line("", res),
            f"  cost {name}: "
            + "; ".join(
                f"{lb} {show_spread(res[k], fmt)}"
                for lb, k, fmt in (("time s", "time", "{:.1f}"), ("tokens", "tokens", "{:.0f}"))
            ),
        ]
    return [line("", res), line("  baseline ", cast("Result", b)), *compare(res)]


BASE_KEYS = (
    "verdict",
    "deciding",
    "seconds",
    "runs",
    "runs_passed",
    "pass_rate",
    "stddev",
    "time",
    "tokens",
    "cost_usd",
)


def mean(res: Result, k: str) -> float | None:
    """Config result RES's mean of K: pass_rate itself, else K's spread mean (None when not
    measured)."""
    v = res.get(k)
    v = cast("Result", v).get("mean") if isinstance(v, dict) else v
    return float(v) if isinstance(v, int | float) else None


def diff(cur: Result, base: Result, k: str) -> float | None:
    """Current minus baseline mean of K (skill-creator's delta), None when either side has none."""
    c, b = mean(cur, k), mean(base, k)
    return None if c is None or b is None else round(c - b, 4)


def aggregate(done: list[tuple[str, Result]], out: Path, runs: int) -> Result:
    """One config's runs of a case as its result: one run's own, else the first failed run's (or run
    1's) with the case's verdict and deciding; with runs, runs_passed, pass_rate, stddev, time,
    tokens and cost_usd."""
    rs = [r for _, r in done]
    ok = [float(r["verdict"] == "PASS") for r in rs]
    use = [run_usage(out / d / "transcript.jsonl") for d, _ in done]
    costs = [cast("float", u["cost_usd"]) for u in use if u["cost_usd"] is not None]
    agg: Result = {
        "runs": [
            {
                "run": k,
                "dir": d,
                **{x: r.get(x) for x in RUN_KEYS},
                "usage": u,
                "facts": run_facts(out / d / "grading.json"),
            }
            for k, ((d, r), u) in enumerate(zip(done, use, strict=True), 1)
        ],
        "runs_passed": int(sum(ok)),
        "pass_rate": round(statistics.fmean(ok), 4),
        "stddev": round(statistics.stdev(ok), 4) if len(ok) > 1 else 0.0,
        "time": spread([cast("float", r["seconds"]) for r in rs]),
        "tokens": spread([cast("float", u["total"]) for u in use]),
        "cost_usd": spread(costs) if len(costs) == len(use) else None,
    }
    if len(rs) == 1 and done[0][0] == ".":
        return {**rs[0], **agg}

    def said(r: Result) -> str:
        return "; ".join(cast("list[str]", r["deciding"]))

    lead = next((r for r in rs if r["verdict"] == "FAIL"), None) or next(
        (r for r in rs if r["verdict"] != "PASS"), rs[0]
    )  # the first failed run, else run 1
    head = (
        f"{agg['runs_passed']}/{runs} runs passed (pass rate {agg['pass_rate']:.2f}, stddev "
        f"{agg['stddev']:.2f})"
    )
    why = [f"run {k}: {said(r)}" for k, r in enumerate(rs, 1) if r["verdict"] != "PASS"] or [
        f"run 1: {said(rs[0])}"
    ]
    secs = round(sum(cast("float", r["seconds"]) for r in rs), 1)
    return {
        **{k: v for k, v in lead.items() if k not in ("run", "of", "config")},
        "verdict": next((v for v in ("FAIL", "REVIEW") if v in {r["verdict"] for r in rs}), "PASS"),
        "deciding": [head, *why],
        "seconds": secs,
        **agg,
    }


def show_spread(sp: object, fmt: str = "{:.2f}") -> str:
    if not isinstance(sp, dict) or cast("Result", sp).get("mean") is None:
        return "n/a"
    sp = cast("Result", sp)
    return f"{fmt.format(sp['mean'])} +/- {fmt.format(sp['stddev'])}"


def compare(cur: Result) -> list[str]:
    """A case's `compare` table from its result CUR, its baseline and delta (--baseline: --help)."""
    rows = [
        ("pass rate", "pass_rate", "{:.2f}"),
        ("time s", "time", "{:.1f}"),
        ("tokens", "tokens", "{:.0f}"),
        ("cost usd", "cost_usd", "{:.4f}"),
    ]
    delta = cast("Result", cur["delta"])
    base = cast("Result", cur["baseline"])
    sides = (
        f"baseline fixture {str(base['fixture_commit'])[:12]} beside current fixture "
        f"{str(cur.get('fixture_commit'))[:12]} (kit {str(cur['kit_sha'])[:12]})"
        if base.get("fixture_commit")
        else (
            f"baseline kit {str(base['kit_sha'])[:12]} beside current kit "
            f"{str(cur['kit_sha'])[:12]}"
        )
    )
    out = [
        f"  compare {cur['suite']}/{cur['id']}: {sides}",
        f"    {'':<10} {'baseline':<20} {'current':<20} difference",
    ]

    def shown(res: Result, k: str, fmt: str) -> str:
        return show_spread(
            {"mean": res["pass_rate"], "stddev": res["stddev"]} if k == "pass_rate" else res[k], fmt
        )

    for lb, k, fmt in rows:
        d = delta[k]
        out.append(
            f"    {lb:<10} {shown(base, k, fmt):<20} {shown(cur, k, fmt):<20} "
            + ("n/a" if d is None else ("+" if cast("float", d) >= 0 else "") + fmt.format(d))
        )
    return out


TRADEOFF = 0.5  # a cost tradeoff's growth over the baseline mean (rule: --help, --analyze)


def compared(r: Result, base: Result, flags: Result) -> None:
    """A case run on both kits (--baseline) into FLAGS: a cost tradeoff, a non-discriminating case,
    or each non-discriminating fact (rules: --help, --analyze)."""
    name = f"{r['suite']}/{r['id']}"
    same = r["pass_rate"] == base["pass_rate"]
    grew: Result = {}
    for k in ("time", "tokens"):
        c, bm = mean(r, k), mean(base, k)
        if c is not None and bm is not None and c > bm * (1 + TRADEOFF):
            grew[k] = {"baseline": bm, "current": c}
    if same and grew:
        flags["cost_tradeoffs"].append({"case": name, "pass_rate": r["pass_rate"], **grew})
    elif same and r["pass_rate"] in (0.0, 1.0):
        flags["non_discriminating_cases"].append({"case": name, "pass_rate": r["pass_rate"]})
    if same:
        return
    fl: list[list[Result]] = [x.get("facts") or [] for x in [*base["runs"], *r["runs"]]]
    for i in range(min(len(f) for f in fl) if fl else 0):
        st = {f[i].get("status") for f in fl}
        if len(st) == 1:
            fact = {k: v for k, v in fl[0][i].items() if k != "status"}
            flags["non_discriminating_facts"].append(
                {"case": name, "fact": fact, "status": st.pop()}
            )


def analyze(cases: list[Result]) -> Result:
    """The deterministic analysis of a run's fact cases (rules: --help, --analyze); no model."""
    flags: Result = {
        "non_discriminating_cases": [],
        "non_discriminating_facts": [],
        "high_variance": [],
        "cost_tradeoffs": [],
    }
    for r in cases:
        if "runs" not in r or "review" in r:
            continue
        b = r.get("baseline")
        base = cast("Result", b) if isinstance(b, dict) else None
        for kit, x in [("baseline", base), ("current", r)] if base else [("", r)]:
            if 0 < x["pass_rate"] < 1:
                flags["high_variance"].append(
                    {
                        "case": f"{r['suite']}/{r['id']}",
                        "kit": kit or None,
                        "pass_rate": x["pass_rate"],
                        "stddev": x["stddev"],
                    }
                )
        if base is not None:
            compared(r, base, flags)
    return {"threshold": TRADEOFF, **flags}


def analysis_lines(a: Result) -> list[str]:
    """The analysis as printed: one line per flag, or `no flags`."""

    def fact(f: Result) -> str:
        return " ".join(
            [
                str(f.get("fact")),
                *(
                    json.dumps(v) if isinstance(v, list | dict) else str(v)
                    for k, v in f.items()
                    if k != "fact"
                ),
            ]
        )

    out = ["qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):"]
    out += [
        (
            f"  non-discriminating case {x['case']}: every run on both kits "
            f"{'passed' if x['pass_rate'] == 1.0 else 'failed'}"
        )
        for x in cast("list[Result]", a["non_discriminating_cases"])
    ]
    out += [
        (
            f"  non-discriminating fact {x['case']}: {fact(cast('Result', x['fact']))}: "
            f"{x['status']} in every run on both kits"
        )
        for x in cast("list[Result]", a["non_discriminating_facts"])
    ]
    out += [
        f"  high variance {x['case']}: "
        + (f"{x['kit']} kit " if x["kit"] else "")
        + f"pass rate {x['pass_rate']:.2f} +/- {x['stddev']:.2f}"
        for x in cast("list[Result]", a["high_variance"])
    ]
    out += [
        f"  cost tradeoff {x['case']}: pass rate {x['pass_rate']:.2f} on both kits; "
        + "; ".join(
            (
                f"{k} mean {cast('Result', x[k])['baseline']:.1f} to "
                f"{cast('Result', x[k])['current']:.1f}"
            )
            for k in ("time", "tokens")
            if k in x
        )
        for x in cast("list[Result]", a["cost_tradeoffs"])
    ]
    return out if len(out) > 1 else [*out, "  no flags"]


def analysis(cases: list[Result]) -> tuple[Result, list[str]]:
    """The deterministic analysis of a run's fact cases (rules: --help, --analyze) and its lines as
    printed; no model."""
    a = analyze(cases)
    return a, analysis_lines(a)


def scores(cases: list[Result]) -> Result:
    """{split: {passed, total}} over the cases that have a split; {} when none has one."""
    if not any("split" in r for r in cases):
        return {}
    return {
        sp: {
            "passed": sum(r["verdict"] == "PASS" for r in cases if r.get("split") == sp),
            "total": sum(r.get("split") == sp for r in cases),
        }
        for sp in ("train", "held-out")
    }


def summarize(
    run_dir: Path, head: Result, cases: list[Result], benches: list[Result]
) -> tuple[Result, list[str]]:
    """An evaluation's end: RUN_DIR/summary.json written (the result fields: --help) from HEAD
    {run_id, kit_ref, kit_sha, runs, seconds, baseline {kit_ref, kit_sha, and with
    --fixture-baseline fixture_ref and fixture_commit} when compared, and
    capture_filter when given (--help, --capture-filter: the file written under it)}, its
    fact CASES (each combine's result) and judgment BENCHES; returns (the summary, the lines to
    print: the analysis with --runs or --baseline, the score lines, the totals)."""
    passed = sum(r["verdict"] == "PASS" for r in cases)
    sc = scores(cases)
    an, flags = analysis(cases)
    rid = head["run_id"]
    sm: Result = {
        "run_id": rid,
        "kit_ref": head["kit_ref"],
        "kit_sha": head["kit_sha"],
        "passed": passed,
        "total": len(cases),
        "scores": sc,
        "runs": head["runs"],
        **({"baseline": head["baseline"]} if "baseline" in head else {}),
        "seconds": head["seconds"],
        "cases": cases,
        "analysis": an,
        **({"benches": benches} if benches else {}),
        **({"capture_filter": head["capture_filter"]} if "capture_filter" in head else {}),
    }
    cf = cast("list[str]", head.get("capture_filter") or [])
    put(run_dir / "summary.json", json.dumps(sm, indent=2) + "\n", cf)
    lines = flags if cases and ("baseline" in head or head["runs"] > 1) else []
    lines += [f"qa: {sp} score {v['passed']}/{v['total']} passed" for sp, v in sc.items()]
    if cases:
        lines.append(f"qa: {passed}/{len(cases)} passed (run {rid}); artifacts {run_dir}")
    if benches:
        done = sum(b["verdict"] == "DONE" for b in benches)
        lines.append(f"qa: {done}/{len(benches)} bench(es) done (run {rid}); artifacts {run_dir}")
    return sm, lines


def summary(run_dir: str | Path) -> Result:
    """RUN_DIR's summary.json, the stored run --analyze reads. Raises UsageError when unreadable."""
    try:
        raw: object = json.loads((Path(run_dir) / "summary.json").read_text())
    except (OSError, ValueError) as e:
        raw = f"no readable summary.json ({e})"
    if not isinstance(raw, dict):
        msg = (
            f"--analyze {run_dir}: "
            f"{raw if isinstance(raw, str) else 'summary.json is not an object'}"
        )
        raise UsageError(msg)
    return cast("Result", raw)


def reanalysis(run_dir: str | Path) -> list[str]:
    """--analyze RUN_DIR: the analysis of a stored run, from its summary.json only, as printed; no
    case, sandbox or model runs. Raises UsageError."""
    sm = summary(run_dir)
    return [
        f"qa: run {sm.get('run_id')} reanalyzed from {Path(run_dir) / 'summary.json'}",
        *analysis(cast("list[Result]", sm.get("cases") or []))[1],
    ]


def evidence(run_dir: str | Path) -> str:
    """--analyze RUN_DIR --evidence: the stored run's evidence block (--help, Evidence). Raises
    UsageError."""
    return evidence_block(Path(run_dir), summary(run_dir))


def fenced(lines: list[str]) -> list[str]:
    """LINES as one markdown text block, its fence longer than any backtick run in them."""
    fence = "`" * max([3, *(len(m) + 1 for ln in lines for m in re.findall("`+", ln))])
    return [f"{fence}text", *lines, fence]


def ran_cited(case_dir: Path, cite: str, runs: list[Result]) -> list[str]:
    """Each graded `ran` fact of RUNS (stored under CASE_DIR, cited as CITE/<dir>) with every
    recorded run matching it, its argv whole as JSON (rules: schema, Run record; --help, Evidence).
    """
    out: list[str] = []
    for r in runs:
        d = str(r.get("dir", "."))
        where = cite if d == "." else f"{cite}/{d}"
        g, sb, inp = (
            stored(case_dir / d / n) for n in ("grading.json", "sandbox.json", "input.json")
        )
        facts = [
            f for f in cast("list[Result]", (g or {}).get("facts") or []) if f.get("fact") == "ran"
        ]
        if g is None:
            out.append(f"{where}: no readable grading.json")
        att = (sb or {}).get("attempts")
        record = (
            [cast("Result", x) for x in cast("list[object]", att) if isinstance(x, dict)]
            if isinstance(att, list)
            else None
        )
        head = (inp or {}).get("fixture_head")
        for f in facts:
            want = [str(x) for x in cast("list[object]", f.get("args") or [])]
            name = " ".join(["ran", str(f.get("program")), *want]) + "".join(
                f" {k} {f[k]}" for k in ("exit", "count") if k in f
            )
            out.append(f"{where}: {name}: {f.get('status')}")
            if record is None:
                out.append("  no whole attempt record in sandbox.json")
                continue
            hits = [
                x
                for x in record
                if x.get("kind") == "run"
                and x.get("program") == f.get("program")
                and isinstance(x.get("argv"), list)
                and ("exit" not in f or x.get("exit") == f["exit"])
                and args_match(
                    want,
                    [str(a) for a in cast("list[object]", x["argv"])],
                    head if isinstance(head, str) else None,
                    str(f.get("program")),
                )
            ]
            out += [
                f"  {x['program']} {json.dumps(x['argv'])} exit {x.get('exit')}" for x in hits
            ] or ["  no matching recorded run"]
    return out


def sent_cited(case_dir: Path, cite: str, runs: list[Result]) -> list[str]:
    """Each command a review case's RUNS (stored under CASE_DIR, cited as CITE/<dir>) ran through
    its stand-ins, as its review.json keeps them from the attempt record (--help, Review, Evidence).
    """
    out: list[str] = []
    for r in runs:
        d = str(r.get("dir", "."))
        where = cite if d == "." else f"{cite}/{d}"
        kept = stored(case_dir / d / "review.json")
        if kept is None:
            continue
        out += [f"{where}: {x}" for x in sent_commands(kept)] or [
            f"{where}: nothing sent through its stand-ins"
        ]
    return out


def evidence_block(run_dir: Path, sm: Result) -> str:
    """--analyze RUN_DIR --evidence: the stored run's markdown evidence block (--help, Evidence);
    the same run, the same bytes."""
    rid = str(sm.get("run_id") or run_dir.name)
    b = sm.get("baseline")
    base = cast("Result", b) if isinstance(b, dict) else None
    cases = [
        cast("Result", c)
        for c in cast("list[object]", sm.get("cases") or [])
        if isinstance(c, dict)
    ]
    out = [
        f"## Eval evidence: run {rid}",
        "",
        (
            f"Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/{rid} "
            "--evidence`; never edited by hand."
        ),
        "",
        f"- run: {rid}, {sm.get('runs', 1)} run(s) per case",
        f"- current kit: {sm.get('kit_sha')} (kit ref {sm.get('kit_ref', 'HEAD')})",
        (
            f"- baseline: fixture commit {base.get('fixture_commit')} (--fixture-baseline "
            f"{base.get('fixture_ref')}), on the current kit"
            if base.get("fixture_commit")
            else f"- baseline kit: {base.get('kit_sha')} (--baseline {base.get('kit_ref')})"
        )
        if base
        else "- baseline kit: none",
        f"- cases passed: {sm.get('passed')}/{sm.get('total')}",
    ]
    sha = str(sm.get("kit_sha"))
    here = git_out("rev-parse", "--show-toplevel", cwd=str(Path.cwd()))
    tree = next(
        (t for top in dict.fromkeys([here, str(KIT)]) if top and (t := kit_tree(top, sha))), None
    )
    for c in cases:
        name = f"{c.get('suite')}/{c.get('id')}"
        runs = [
            cast("Result", r)
            for r in cast("list[object]", c.get("runs") or [{"dir": "."}])
            if isinstance(r, dict)
        ]
        bruns = [
            cast("Result", r)
            for r in cast("list[object]", cast("Result", c.get("baseline") or {}).get("runs") or [])
            if isinstance(r, dict)
        ]
        alone = "baseline" not in c and len(runs) == 1
        shown = (
            [result_line(c, watched=c.get("stop") is not None or c.get("tool_calls") is not None)]
            if alone
            else case_lines(c)
        )
        cdir = run_dir / str(c.get("suite")) / str(c.get("id"))
        ran = ran_cited(cdir, f"{rid}/{name}", [*bruns, *runs])
        missed = (
            open_records(cdir, runs, tree)[0]
            if tree is not None
            else [f"kit sha {sha} is not a commit here nor in {KIT}: no cross-check"]
        )
        out += [
            "",
            f"### {name}",
            "",
            *fenced(shown),
            "",
            f"Pin: `octo-feather-qa --verdict {rid}/{name}`",
            *([f"Open record (information, #1383): {'; '.join(missed)}"] if missed else []),
        ]
        if ran:
            out += [
                "",
                (
                    "Each graded `ran` fact and every recorded run matching it (sandbox.json "
                    "attempts, argv whole as JSON):"
                ),
                "",
                *fenced(ran),
            ]
        sent = sent_cited(
            run_dir / str(c.get("suite")) / str(c.get("id")), f"{rid}/{name}", [*bruns, *runs]
        )
        if sent and isinstance(c.get("review"), dict):
            out += [
                "",
                (
                    "Each command each run sent through the case's stand-ins (review.json sent, "
                    "from sandbox.json attempts, argv whole as JSON):"
                ),
                "",
                *fenced(sent),
            ]
    out += [
        "",
        "### Analysis",
        "",
        *fenced(analysis_lines(analyze(cases))),
        "",
        "### To fill",
        "",
        f"Smoke: <each changed role or skill path> run {rid}: <what the run exercised>",
        "Removed: <what the change deleted, or the incident that justifies it>",
    ]
    return "\n".join(out) + "\n"


# ---- --verdict: a qc verdict from pinned stored runs (rules: --help, Verdict) -----------------

INSUFFICIENT = 77  # schemas/qc.v2.schema.json demo command: the demo did not run to its end
# The keys run_case adds to the case it records in input.json: the run's, not the case's.
RUN_INPUT_KEYS = (
    "suite",
    "model",
    "role_default",
    "role_overlay",
    "role_mode",
    "fixture_head",
    "max_tool_calls",
    "timeout_s",
    "kit_ref",
    "kit_sha",
    "fixture_commit",
    "run",
    "of",
    "config",
)
PIN = re.compile(r"[^-/][^/]*/[^/]+/[^/]+")  # RUN_ID/SUITE/CASE, never an option


def fixture_names(x: object) -> list[str]:
    """Every fixture dir case X names, at any depth: each string value of a `fixture` key, and each
    fixture dir a history fixture's `overlay` maps (schema.md, Case)."""
    if isinstance(x, dict):
        d = cast("Result", x)
        return [
            n
            for k, v in d.items()
            for n in (
                [v]
                if k == "fixture" and isinstance(v, str)
                else [x for x in cast("Result", v).values() if isinstance(x, str)]
                if k == "overlay" and isinstance(v, dict)
                else fixture_names(v)
            )
        ]
    return (
        [n for v in cast("list[object]", x) for n in fixture_names(v)]
        if isinstance(x, list)
        else []
    )


def stored(p: Path) -> Result | None:
    """The JSON object at P, None when unreadable or not an object."""
    try:
        raw: object = json.loads(p.read_text())
    except (OSError, ValueError):
        return None
    return cast("Result", raw) if isinstance(raw, dict) else None


def launched(top: str, role: str) -> tuple[list[str], str | None]:
    """The repo paths ROLE launches with: its launch set, asked of the launcher at HEAD
    (`scripts/pi-role --launch-set`, spec roles#launch-set; from an empty dir so no target selects a
    skill), each path inside TOP (a skill folder with a trailing /); a path outside it (an external
    skill) is not compared. (paths, None), or ([], why the launcher gave no list)."""
    with tempfile.TemporaryDirectory(prefix="qa-verdict-") as cwd:
        p = subprocess.run(
            [
                str(Path(top) / "scripts" / "pi-role"),
                "--launch-set",
                str(Path(top) / "agents" / f"{role}.md"),
            ],
            capture_output=True,
            text=True,
            cwd=cwd,
            check=False,
        )
    raw = safe_json(p.stdout) if p.returncode == 0 else None
    files = raw.get("files") if isinstance(raw, dict) else None
    if not isinstance(files, dict):
        return (
            [],
            (
                f"scripts/pi-role --launch-set agents/{role}.md listed no launch (exit "
                f"{p.returncode}: {p.stderr.strip()[-200:]})"
            ),
        )
    real = os.path.realpath(top)
    out: list[str] = []
    for f in cast("dict[str, object]", files):
        rel = os.path.relpath(os.path.realpath(f.rstrip("/")), real)
        if not rel.startswith(".."):
            out.append(rel + ("/" if f.endswith("/") else ""))
    return sorted(set(out)), None


LAUNCHER = "scripts/pi-role"  # the launcher, compared by what it produces (launch_change)
# The identity every launch_change ask gives the launcher (pi-role --help, Commit identity): one
# fixed, so a role that would commit is asked as any other, both sides alike.
MOVED_SHOWN = 6  # the most args and env lines a launcher's stale reason shows (launch_change)
ASK_IDENTITY = '[identity]\nname = "qa verdict"\nemail = "qa-verdict@localhost"\n'


def launch_change(top: str, sha: str, inputs: list[Result]) -> str | None:
    """Why the launcher's launch of each run's role (INPUTS, the runs' input.json) differs between
    the run's kit SHA (exported) and the working tree of the repo TOP, None when it does not (the
    rule: quality #qc-fallback): each side asked by launch_of, both under one set of scratch
    homes, config holding the run's input.json role_overlay sets as an overlay file, state the
    fixed ASK_IDENTITY, and the caller's PATH without TOP's dirs; a side that gives no answer is
    the why."""
    asks: dict[tuple[str, str], None] = {}
    for i in inputs:
        ov = i.get("role_overlay")
        sets = cast("Result", ov).get("sets") if isinstance(ov, dict) else None
        asks[str(i.get("role")), json.dumps(sets or {}, sort_keys=True)] = None
    real = os.path.realpath(top)
    caller = os.pathsep.join(
        d
        for d in os.environ.get("PATH", "").split(os.pathsep)
        if not (os.path.realpath(d) + "/").startswith(real + "/")
    )
    with tempfile.TemporaryDirectory(prefix="qa-verdict-launch-") as tmp:
        t = Path(tmp)
        (t / "kit").mkdir()
        (t / "state" / "octo-feather").mkdir(parents=True)
        (t / "state" / "octo-feather" / "onboarding.toml").write_text(ASK_IDENTITY)
        err = export(Path(top), sha, t / "kit")
        if err is not None:
            return f"its kit {sha[:12]} not exported: {err}"
        for n, (role, sets) in enumerate(asks):
            config = t / f"config-{n}"
            (config / "octo-feather" / "agents").mkdir(parents=True)
            values = cast("Result", json.loads(sets))
            if values:
                (config / "octo-feather" / "agents" / f"{role}.md").write_text(
                    "---\n" + "".join(f"{k}: {v}\n" for k, v in values.items()) + "---\n"
                )
            env = {
                **os.environ,
                "PATH": caller,
                "XDG_CONFIG_HOME": str(config),
                "XDG_STATE_HOME": str(t / "state"),
                "XDG_CACHE_HOME": str(t / "cache"),
            }
            was, now = (
                launch_of(kit, role, env, t / f"cwd-{n}-{k}")
                for k, kit in enumerate((str(t / "kit"), top))
            )
            if isinstance(was, str):
                return f"at kit {sha[:12]} it cannot answer for agents/{role}.md: {was}"
            if isinstance(now, str):
                return f"at HEAD it cannot answer for agents/{role}.md: {now}"
            if was != now:
                moved = [
                    x[:82]
                    for x in difflib.ndiff([*was[0], *was[1]], [*now[0], *now[1]])
                    if x[:1] in "+-"
                ]
                return (
                    f"its launch of agents/{role}.md differs: {'; '.join(moved[:MOVED_SHOWN])}"
                    + ("; ..." if len(moved) > MOVED_SHOWN else "")
                )
    return None


def launch_of(
    kit: str, role: str, env: dict[str, str], cwd: Path
) -> tuple[list[str], list[str]] | str:
    """(the args and path of `pi-role --json`, the sorted lines of `pi-role --print-env`) of
    KIT's launcher for agents/ROLE.md, run in the new empty dir CWD under ENV, KIT's root (as
    given and resolved) as <KIT>, the args without `--model` and its value (by_model owns the
    model); else why it gave none."""
    cwd.mkdir()
    roots = sorted({kit, os.path.realpath(kit)}, key=len, reverse=True)
    out: list[str] = []
    for flag in ("--json", "--print-env"):
        p = subprocess.run(
            [f"{kit}/scripts/pi-role", flag, f"{kit}/agents/{role}.md"],
            capture_output=True,
            text=True,
            cwd=cwd,
            env=env,
            check=False,
        )
        if p.returncode:
            why = p.stderr.strip()[-200:]
            return f"{flag} exit {p.returncode}" + (f": {why}" if why else "")
        text = p.stdout
        for r in roots:
            text = text.replace(r, "<KIT>")
        out.append(text)
    raw = safe_json(out[0])
    args = raw.get("args") if isinstance(raw, dict) else None
    if not isinstance(args, list):
        return f"--json gave no args: {out[0].strip()[:200]}"
    got = [str(a) for a in cast("list[object]", args)]
    at = [n for n, a in enumerate(got) if a == "--model"]
    got = [a for n, a in enumerate(got) if n not in at and n - 1 not in at]
    path = raw.get("path") if isinstance(raw, dict) else None
    return [*got, f"path={path}"], sorted(out[1].splitlines())


def entry_change(top: str, sha: str, head: str, rel: str, cid: str) -> Stale | None:
    """How case CID's own entry in REL (cases.json: a list by id; expectations.json: an object by
    id) differs between the run's kit SHA and HEAD, None when equal."""

    def entry(rev: str) -> object:
        p = run(["git", "-C", top, "show", f"{rev}:{rel}"])
        x = safe_json(p.stdout) if p.returncode == 0 else None
        if isinstance(x, list):
            return next(
                (
                    c
                    for c in cast("list[Result]", x)
                    if isinstance(cast("object", c), dict) and c.get("id") == cid
                ),
                None,
            )
        return x.get(cid) if isinstance(x, dict) else None

    was, now = entry(sha), entry(head)
    if was == now:
        return None
    return Stale(
        rel, f"case {cid} " + ("added" if was is None else "deleted" if now is None else "changed")
    )


def trees_changed(top: str, sha: str, head: str, names: list[str]) -> tuple[list[str], list[Stale]]:
    """(refusals, changes) of fixtures NAMES' materialized trees between the run's kit SHA and HEAD:
    each rev's evals/ exported from git into scratch outside the repo, each tree built by this kit's
    materializer (check-evals fixture_tree) and hashed as `check-evals --trees` does (schema.md,
    Fixtures)."""
    if not names:
        return [], []
    mod = check_evals()
    bad: list[str] = []
    seen: dict[str, dict[str, str]] = {}
    with tempfile.TemporaryDirectory(prefix="qa-verdict-trees-") as tmp:
        for rev in dict.fromkeys((sha, head)):
            d = Path(tmp) / rev
            d.mkdir()
            err = export(Path(top), rev, d)
            if err is not None:
                bad.append(f"evals/ at {rev[:12]} not exported: {err}")
                continue
            try:
                seen[rev] = {
                    n: str(mod.tree_sha(mod.fixture_tree(d / "evals", n, d / "scratch")))
                    for n in names
                }
            except mod.FixtureError as e:
                bad.append(f"a fixture tree at {rev[:12]} refused: {e}")
    if bad:
        return bad, []
    return [], [
        Stale(f"evals/fixtures/{n}", "tree changed") for n in names if seen[sha][n] != seen[head][n]
    ]


def kit_tree(top: str, sha: str) -> dict[str, str] | None:
    """{path: git mode} of every file tracked at commit SHA in the repo TOP; None when TOP holds no
    such commit."""
    p = run(["git", "-C", top, "ls-tree", "-r", "-z", sha])
    if p.returncode:
        return None
    return {
        path: meta.split(" ")[0]
        for meta, _, path in (e.partition("\t") for e in p.stdout.split("\0") if e)
    }


PROOF_KIT = re.compile(r"kit under test (.+?) (?:is its own read-only view|inside the worktree)")
PROOF_WT = re.compile(r"worktree (.+?) is an overlay")


def read_paths(lines: list[str]) -> list[str]:
    """The path of each call of Pi's read tool in transcript LINES that ended with success
    (codemode nested reads included: each is its own tool_execution_start)."""
    reads: dict[str, str] = {}
    failed: set[str] = set()
    for line in lines:
        e = safe_json(line)
        if not isinstance(e, dict):
            continue
        a = cast("Fact", e["args"]) if isinstance(e.get("args"), dict) else {}
        if e.get("type") == "tool_execution_start" and e.get("toolName") == "read":
            reads[str(e.get("toolCallId", ""))] = str(a.get("path", ""))
        elif e.get("type") == "tool_execution_end" and e.get("isError"):
            failed.add(str(e.get("toolCallId", "")))
    return [p for i, p in reads.items() if p and i not in failed]


def ran_kit(att: list[Fact], inp: Result, tree: dict[str, str]) -> dict[str, list[str]]:
    """{program: the tracked kit executables (TREE) it names} of each Run record in ATT, the case's
    stand-ins and fakes (input INP) aside: what the program resolves to in the kit."""
    fakes = {
        *cast("Fact", inp.get("stand_ins") or {}),
        *(["gh"] if inp.get("fake_gh") else []),
        *(["octo-feather-qa"] if inp.get("fake_qa") else []),
    }
    progs = {str(r.get("program", "")) for r in att if r.get("kind") == "run"} - fakes - {""}
    return {
        prog: sorted(p for p, m in tree.items() if m == "100755" and Path(p).name == prog)
        for prog in sorted(progs)
    }


def cross_check(rd: Path, sb: Result, files: set[str], tree: dict[str, str]) -> list[str]:
    """The open record FILES of the run stored in RD (SB its sandbox.json) against the real
    artifact (--help, Verdict): each tracked kit path (TREE, at the run's kit) its transcript shows
    Pi's read tool reading (read_paths) and each kit file a Run record's program resolves to
    (ran_kit) must be in it. Each one missing, named; a run whose own records cannot be read names
    that instead."""
    proof = "\n".join(str(x) for x in cast("list[object]", sb.get("proof") or []))
    k, w = PROOF_KIT.search(proof), PROOF_WT.search(proof)
    att, why = attempts(sb)
    try:
        lines = (rd / "transcript.jsonl").read_text().splitlines()
    except OSError:
        return ["(no readable transcript.jsonl)"]
    if k is None or why:
        return [f"({why or 'no proof line names the kit under test'})"]
    out: list[str] = []
    # `~` expanded in the proof's paths as in the read paths: a record under --capture-filter home
    # holds every home dir as `~` (on an absolute path, expanduser changes nothing)
    for path in read_paths(lines):
        full = Path(w.group(1) if w else "/").expanduser() / Path(path).expanduser()
        rel = os.path.relpath(os.path.normpath(full), Path(k.group(1)).expanduser())
        if rel in tree and rel not in files:
            out.append(f"{rel} (read)")
    for prog, cands in ran_kit(att or [], stored(rd / "input.json") or {}, tree).items():
        if cands and not set(cands) & files:
            out.append(f"{prog} (ran: {' or '.join(cands)})")
    return sorted(set(out))


Opened = dict[str, list[Fact]]  # {kit path: the windows that opened it, each {run, call, command}}


def call_commands(rd: Path) -> dict[str, str]:
    """{tool call id: its command as the transcript in RD shows it}: a bash call's command, a read
    call's `read PATH`, any other call its tool name and its args as JSON."""
    try:
        lines = (rd / "transcript.jsonl").read_text().splitlines()
    except OSError:
        return {}
    out: dict[str, str] = {}
    for line in lines:
        e = safe_json(line) if '"tool_execution_start"' in line else None
        if not isinstance(e, dict) or e.get("type") != "tool_execution_start":
            continue
        a = cast("Fact", e["args"]) if isinstance(e.get("args"), dict) else {}
        name = str(e.get("toolName", ""))
        out[str(e.get("toolCallId", ""))] = (
            str(a.get("command", ""))
            if name == "bash"
            else f"read {a.get('path', '')}"
            if name == "read"
            else f"{name} {json.dumps(a, sort_keys=True)}"
        )
    return out


def windows_of(rd: Path, dn: str, o: Result) -> tuple[Opened, Opened]:
    """(files, dirs) of one whole open record O (the run DN, stored in RD), each path with the
    windows that opened it (schema.md, Open record, Windows): {run, call, command} per call window,
    the command from the transcript (None when it shows none), {run, call: "outside", command:
    None} for the outside window; a record with no windows, {run, call: None, command: None} (the
    whole run, one window)."""
    files: Opened = {}
    dirs: Opened = {}
    w = o.get("windows")
    wins: list[tuple[Fact, Result]] = []
    if isinstance(w, dict):
        w = cast("Result", w)
        cmds = call_commands(rd)
        calls = cast("Result", w.get("calls")) if isinstance(w.get("calls"), dict) else {}
        for i, c in calls.items():
            if isinstance(c, dict):
                wins.append(({"run": dn, "call": i, "command": cmds.get(i)}, cast("Result", c)))
        if isinstance(w.get("outside"), dict):
            out = cast("Result", w["outside"])
            wins.append(({"run": dn, "call": "outside", "command": None}, out))
    else:
        wins.append(({"run": dn, "call": None, "command": None}, o))
    for ref, c in wins:
        for key, into in (("files", files), ("dirs", dirs)):
            for x in cast("list[object]", c.get(key) or []):
                into.setdefault(str(x), []).append(ref)
    return files, dirs


def open_records(
    d: Path, runs: list[Result], tree: dict[str, str]
) -> tuple[list[str], Opened, Opened]:
    """(misses, files, dirs): the open records (schema.md, Open record) of the case runs RUNS
    stored under D, their files and dirs united, each path with the windows that opened it
    (windows_of), each record cross-checked (cross_check) against TREE, the run's kit; a run with
    none, one not whole or one the cross-check misses is a miss, the runs with the same one named
    together: information only, never a verdict's (--help, Verdict)."""
    whys: dict[str, list[str]] = {}
    files: Opened = {}
    dirs: Opened = {}
    for r in runs:
        dn = str(r.get("dir", "."))
        sb = stored(d / dn / "sandbox.json") or {}
        o = sb.get("opens")
        if not isinstance(o, dict):
            why = "no open record"
        elif cast("Result", o).get("whole") is not True:
            why = f"open record not whole ({cast('Result', o).get('why')})"
        else:
            o = cast("Result", o)
            fs = {str(x) for x in cast("list[object]", o.get("files") or [])}
            miss = cross_check(d / dn, sb, fs, tree)
            why = f"cross-check miss, not in the open record: {', '.join(miss)}" if miss else ""
            fw, dw = windows_of(d / dn, dn, o)
            for got, into in ((fw, files), (dw, dirs)):
                for path, refs in got.items():
                    into.setdefault(path, []).extend(refs)
        if why:
            whys.setdefault(why, []).append(dn)
    return [f"{', '.join(dns)}: {why}" for why, dns in whys.items()], files, dirs


def listing(top: str, rev: str, d: str) -> set[str]:
    """The tracked entries directly in dir D (kit-relative, "" the top) at REV."""
    p = run(["git", "-C", top, "ls-tree", "--name-only", "-z", rev, *([f"{d}/"] if d else [])])
    return {e for e in p.stdout.split("\0") if e}


@dataclass(frozen=True)
class Stale:
    """One reason a pin is stale, or would be by the open record (information only; --help,
    Verdict): PATH and REASON (its text `PATH REASON`), the dir a call listed for a listed entry,
    the windows that opened PATH (or listed DIR)."""

    path: str
    reason: str
    dir: str | None = None
    windows: tuple[Fact, ...] = ()

    def __str__(self) -> str:
        return f"{self.path} {self.reason}"

    def told(self) -> str:
        """Its text with the windows that opened it: `run-1 call ID: COMMAND` (the command's first
        line, cut at 80), `run-1 outside every call`, or `run-1` for a run with no windows."""
        by = [
            str(w.get("run"))
            if w.get("call") is None
            else f"{w.get('run')} outside every call"
            if w.get("call") == "outside"
            else f"{w.get('run')} call {w.get('call')}"
            + (f": {str(w['command']).splitlines()[0][:80]}" if w.get("command") else "")
            for w in self.windows
        ]
        return f"{self} (by {', '.join(by)})" if by else str(self)

    def json(self) -> Fact:
        return {
            "path": self.path,
            "reason": self.reason,
            "dir": self.dir,
            "windows": [*self.windows],
        }


def opened_changed(
    top: str, sha: str, head: str, compared: list[str], opened: tuple[Opened, Opened]
) -> list[Stale]:
    """Each kit file the runs opened (OPENED: files, dirs) outside evals/ and outside COMPARED
    (the role file and launch set, a dir ending in /) that differs between SHA and HEAD, and each
    tracked entry added or deleted directly in a dir a call listed (a run with no windows: a dir it
    listed; schema.md, Open record, Windows), each with its windows."""
    files, listed = opened
    dirs = {
        d: [w for w in ws if w.get("call") != "outside"]
        for d, ws in listed.items()
        if any(w.get("call") != "outside" for w in ws)
    }

    def own(p: str) -> bool:
        return not p.startswith("evals/") and not any(
            p == c or (c.endswith("/") and p.startswith(c)) for c in compared
        )

    out: list[Stale] = []
    paths = sorted(p for p in files if own(p))
    if paths:
        diff = run(
            ["git", "-C", top, "diff", "--no-renames", "--name-status", sha, head, "--", *paths]
        )
        how = {"A": "added", "D": "deleted"}
        out += [
            Stale(p, f"{how.get(k[:1], 'changed')} (opened by the run)", None, (*files[p],))
            for k, _, p in (ln.partition("\t") for ln in diff.stdout.splitlines())
            if p
        ]
    for d in sorted(dirs):
        rel = "" if d == "./" else d.rstrip("/")
        if rel == "evals" or rel.startswith("evals/"):
            continue
        was, now = listing(top, sha, rel), listing(top, head, rel)
        ws = (*dirs[d],)
        out += [Stale(e, "added (listed by the run)", d, ws) for e in sorted(now - was)]
        out += [Stale(e, "deleted (listed by the run)", d, ws) for e in sorted(was - now)]
    return out


@dataclass(frozen=True)
class Pinned:
    """One RUN_ID/SUITE/CASE judged (pinned): its verdict (PASS, FAIL or INSUFFICIENT), its line,
    what makes it insufficient, the open record's information line (None when none: --help,
    Verdict); for --json, the record it prints (Pinned.json)."""

    word: str
    line: str
    why: list[str]
    info: str | None
    record: Fact

    @staticmethod
    def json(
        pin: str,
        word: str,
        missing: list[str],
        stale: list[Stale],
        info: Fact | None,
        **more: object,
    ) -> Fact:
        """--verdict --json's record of PIN: its verdict WORD, each MISSING reason, each STALE
        path with its reason, MORE (the stored verdict, run, kit, runs), and INFO, the open
        record's information."""
        return {
            "pin": pin,
            "verdict": word,
            **more,
            "insufficient": missing,
            "stale": [x.json() for x in stale],
            "info": info,
        }


def informed(
    arg: str,
    top: str,
    revs: tuple[str, str],
    case: tuple[Path, list[Result]],
    compared: list[str] | None,
) -> tuple[str | None, Fact | None]:
    """The open record's information on pin ARG (--help, Verdict): its line and its --json
    `info`, from the open records of the case runs CASE (its dir, its runs) at the kit REVS[0] in
    the repo TOP: what the built rule would call stale at HEAD REVS[1] outside COMPARED (None:
    main's rule never reached the comparison, so neither does this), and each run with no whole
    open record or a cross-check miss, named with its run dirs. (None, None) when TOP holds no
    commit REVS[0]."""
    (sha, head), (d, runs) = revs, case
    tree = kit_tree(top, sha)
    if tree is None:
        return None, None
    missed, files, dirs = open_records(d, runs, tree)
    would = None if compared is None else opened_changed(top, sha, head, compared, (files, dirs))
    parts = (
        []
        if would is None
        else [
            f"would stale at HEAD {head[:12]}: {'; '.join(x.told() for x in would)}"
            if would
            else "would stale: none"
        ]
    )
    parts += missed or ["cross-check: ok"]
    rec: Fact = {
        "would_stale": None if would is None else [x.json() for x in would],
        "open_record": missed,
    }
    return f"open record (information, #1383) {arg}: {'; '.join(parts)}", rec


def pinned(root: Path, top: str, head: str, arg: str) -> Pinned:
    """RUN_ID/SUITE/CASE ARG, stored under ROOT, judged at HEAD of the repo TOP (--help,
    Verdict)."""
    rid, suite, cid = arg.split("/")
    d = root / rid / suite / cid
    res = stored(d / "result.json")
    if res is None:
        why = [f"run {rid} has no readable {suite}/{cid}/result.json in {root}"]
        line = f"INSUFFICIENT {suite}/{cid}: run {rid}: missing: {why[0]}"
        rec = Pinned.json(
            arg, "INSUFFICIENT", why, [], None, stored=None, run=rid, kit=None, runs=None
        ) | {"freshness": "missing"}
        return Pinned("INSUFFICIENT", line, why, None, rec)
    runs = [
        cast("Result", r)
        for r in cast("list[object]", res.get("runs") or [{"dir": "."}])
        if isinstance(r, dict)
    ]
    sha = str(res.get("kit_sha"))
    missing: list[str] = []
    got: list[tuple[Result, Result, Result]] = []
    ran: list[Result] = []  # each run as run against its defaults (off_default)
    for r in runs:
        files = [
            stored(d / str(r.get("dir", ".")) / n)
            for n in ("input.json", "grading.json", "result.json")
        ]
        if any(f is None for f in files):
            missing.append(
                f"run {rid} {suite}/{cid}/{r.get('dir', '.')}: no readable input.json, "
                "grading.json and result.json"
            )
        else:
            got.append(
                (cast("Result", files[0]), cast("Result", files[1]), cast("Result", files[2]))
            )
            ran.append(off_default(r.get("dir", "."), got[-1][0], got[-1][2]))
    if res.get("kit_ref", "HEAD") != "HEAD":
        missing.append(
            f"run {rid} ran with --kit-ref {res.get('kit_ref')}: its fixtures' commit is "
            "not recorded"
        )
    if run(["git", "-C", top, "cat-file", "-e", f"{sha}^{{commit}}"]).returncode:
        missing.append(f"kit sha {sha} of run {rid} is not a commit in {top}")
    review = isinstance(res.get("review"), dict)
    if review:
        mine = [x for x in review_records(root / "reviews", suite, cid) if x.get("run_id") == rid]
        if not mine:
            missing.append(
                f"no maintainer verdict recorded for review case {suite}/{cid} in run "
                f"{rid} (--review)"
            )
        verdict, count = (
            (
                {"pass": "PASS", "fail": "FAIL"}.get(str(mine[-1].get("verdict")), "FAIL")
                if mine
                else "none"
            ),
            "review",
        )
    else:
        ok = sum(rr.get("verdict") == "PASS" for _, _, rr in got)
        verdict, count = (
            ("PASS" if got and ok == len(runs) else "FAIL"),
            f"runs {ok}/{len(runs)} passed",
        )
    stale: list[Stale] = []
    paths: list[str] | None = None  # the files compared, once main's rule reaches them
    if not missing:
        role = sorted({str(i.get("role")) for i, _, _ in got})
        fx = sorted(
            {
                n
                for i, _, _ in got
                for n in fixture_names({k: v for k, v in i.items() if k not in RUN_INPUT_KEYS})
            }
        )
        asked = [launched(top, r) for r in role]
        missing += [why for _, why in asked if why]
        paths = [
            *(f"agents/{r}.md" for r in role),
            *sorted({p for ps, _ in asked for p in ps}),
        ]
        bad, changed = trees_changed(top, sha, head, fx)
        missing += bad
        stale += changed
        diff = run(
            ["git", "-C", top, "diff", "--no-renames", "--name-status", sha, head, "--", *paths]
        )
        stale += [
            Stale(p, {"A": "added", "D": "deleted"}.get(k[:1], "changed"))
            if p != LAUNCHER or not launch
            else Stale(p, f"changed ({launch})")
            for apart in [model_only(top, sha, head, role)]  # differing only in the model: by_model
            # the launcher compared by what it produces (quality #qc-fallback; spec call gh1842-1)
            for launch in [
                launch_change(top, sha, [i for i, _, _ in got])
                if f"M\t{LAUNCHER}" in diff.stdout.splitlines()
                else None
            ]
            for k, _, p in (ln.partition("\t") for ln in diff.stdout.splitlines())
            if p and not (k[:1] == "M" and (p in apart or (p == LAUNCHER and launch is None)))
        ]
        stale += [
            c
            for rel in (f"evals/{suite}/cases.json", f"evals/{suite}/reference/expectations.json")
            if (c := entry_change(top, sha, head, rel, cid))
        ]
    fresh = (
        f"missing: {'; '.join(missing)}"
        if missing
        else f"stale at HEAD {head[:12]}: {'; '.join(map(str, stale))}"
        if stale
        else f"fresh at HEAD {head[:12]}"
    )
    # the overlay rule: spec roles#role-overlay (off_default, `unproven`)
    word = (
        "INSUFFICIENT"
        if (
            unproven := [
                f"run {rid} {suite}/{cid}/{x['dir']}: {x['unproven']}" for x in ran if x["unproven"]
            ]
        )
        or missing
        or stale
        else verdict
    )
    # stale by model: quality #qc-fallback (an overlay-made run: roles #role-overlay)
    moved = [] if word == "INSUFFICIENT" else by_model(top, head, got)
    info, irec = informed(arg, top, (sha, head), (d, runs), paths)
    return Pinned(
        word,
        f"{word} {suite}/{cid}: stored {verdict}, run {rid}, kit {sha[:12]}, {count}; {fresh}"
        + "".join(f"; {m.said(head)}" for m in moved)
        + "".join(f"; {x}" for x in dict.fromkeys(x["said"] for x in ran if x["said"]))
        + "".join(f"; {x}" for x in dict.fromkeys(x["unproven"] for x in ran if x["unproven"])),
        missing + unproven + [str(x) for x in stale],
        info,
        Pinned.json(
            arg,
            word,
            missing + unproven,
            stale,
            irec,
            stored=verdict,
            run=rid,
            kit=sha,
            runs=count,
            ran=[{k: v for k, v in x.items() if k not in ("said", "unproven")} for x in ran],
            stale_by_model=[m.json() for m in moved],
        )
        | {"freshness": "missing" if missing else "stale" if stale else "fresh"},
    )


def without_model(text: str) -> str:
    """Role file TEXT with its frontmatter's `model:` line dropped, the rest byte for byte: the
    frontmatter as this kit's launcher finds it (pi-role frontmatter); TEXT unchanged with none."""
    fm = launcher(KIT).frontmatter(text)
    head = f"---\n{fm[0]}\n---" if fm else ""
    if not fm or not text.startswith(head):
        return text
    kept = [ln for ln in str(fm[0]).split("\n") if ln.partition(":")[0].strip() != "model"]
    return "---\n" + "\n".join(kept) + "\n---" + text[len(head) :]


def named_model(text: str) -> str | None:
    """The model role file TEXT names, as this kit's launcher reads it with no overlay (pi-role
    parse, as role_launch reads the role file); None when it names none or the launcher refuses
    the file."""
    with tempfile.TemporaryDirectory(prefix="qa-verdict-role-") as d:
        p = Path(d) / "role.md"
        p.write_text(text)
        try:
            fm, _ = launcher(KIT).parse(str(p))
        except SystemExit:
            return None
    model = cast("dict[str, object]", fm).get("model")
    return model if isinstance(model, str) and model else None


def role_text(top: str, rev: str, role: str) -> str | None:
    """agents/ROLE.md at REV in the repo TOP, None when it holds none."""
    p = run(["git", "-C", top, "show", f"{rev}:agents/{role}.md"])
    return None if p.returncode else p.stdout


def model_only(top: str, sha: str, head: str, roles: list[str]) -> set[str]:
    """Each agents/<role>.md of ROLES that differs between SHA and HEAD only in its frontmatter's
    model line (quality #qc-fallback)."""
    out: set[str] = set()
    for r in roles:
        was, now = role_text(top, sha, r), role_text(top, head, r)
        if was is not None and now is not None and without_model(was) == without_model(now):
            out.add(f"agents/{r}.md")
    return out


@dataclass(frozen=True)
class ByModel:
    """A run's model (RAN) other than the one its role file ROLE names at the judged head (NAMED):
    stale by model (quality #qc-fallback)."""

    role: str
    ran: str
    named: str

    def said(self, head: str) -> str:
        """Its words on the --verdict line."""
        return (
            f"stale by model: ran {self.ran}, agents/{self.role}.md at HEAD {head[:12]} names "
            f"{self.named}"
        )

    def json(self) -> Fact:
        return {"role": self.role, "ran": self.ran, "named": self.named}


# --verdict's records in a qc demo's capture dir (octo-feather-qa --help, Verdict)
VERDICT_RECORDS = "qa-verdict.jsonl"


@dataclass(frozen=True)
class Freshness:
    """One --verdict --json record as its readers take it (Freshness.read): STALE, each stale item
    `<path> <reason>` (None when no freshness was judged: a run missing or unreadable), BY_MODEL,
    the roles stale by model, and SAID, what it said when no freshness was judged."""

    stale: tuple[str, ...] | None
    by_model: tuple[str, ...]
    said: str

    @staticmethod
    def read(rec: object) -> Freshness:
        """REC, one object of --verdict --json's array (octo-feather-qa --help, Verdict): a record
        without a `freshness` this reader knows judged none."""
        r = cast("Result", rec) if isinstance(rec, dict) else {}
        how, why = r.get("freshness"), r.get("insufficient")
        said = "; ".join(str(x) for x in cast("list[object]", why)) if isinstance(why, list) else ""
        if how not in ("fresh", "stale"):
            return Freshness(None, (), f"{r.get('pin')}: {how or 'no freshness'}: {said}")
        stale = cast("list[Result]", r.get("stale") or [])
        roles = cast("list[Result]", r.get("stale_by_model") or [])
        return Freshness(
            tuple(f"{x.get('path')} {x.get('reason')}" for x in stale),
            tuple(sorted({str(x.get("role")) for x in roles})),
            said,
        )


def by_model(top: str, head: str, got: list[tuple[Result, Result, Result]]) -> list[ByModel]:
    """Each distinct way a run of GOT (its input.json, grading.json and result.json) ran a model
    other than its role file names at HEAD: as run, result.json's, else input.json's; a run or role
    file naming none differs from nothing."""
    out: dict[ByModel, None] = {}
    for inp, _, res in got:
        role = str(inp.get("role"))
        text = role_text(top, head, role)
        named = named_model(text) if text is not None else None
        ran = res.get("model") or inp.get("model")
        if isinstance(ran, str) and ran and named and ran != named:
            out[ByModel(role, ran, named)] = None
    return [*out]


def off_default(dn: object, inp: Result, res: Result) -> Result:
    """One stored run's model and thinking as run (its result.json), the role overlay that set
    values (input.json, else result.json), and each of the two that differs from its role file's
    default (input.json role_default; --help, Verdict), with `said`, the verdict line's words when
    one differs, else None; and `unproven`, the verdict's insufficient-evidence words when its
    record names an overlay that set the model or thinking (rule: roles spec #role-overlay; words:
    --help, Verdict), else None. A run stored before these were recorded differs from nothing."""
    default = inp.get("role_default")
    dflt = cast("Result", default) if isinstance(default, dict) else {}
    got = {k: res.get(k) for k in ("model", "thinking")}
    off = {k: dflt[k] for k, v in got.items() if v and dflt.get(k) and v != dflt[k]}
    ov = inp.get("role_overlay") or res.get("role_overlay")
    file = cast("Result", ov).get("file") if isinstance(ov, dict) else None
    sets = cast("Result", ov).get("sets") if isinstance(ov, dict) else None
    set_ = (
        {k: v for k, v in cast("Result", sets).items() if k in ("model", "thinking") and v}
        if isinstance(sets, dict)
        else {}
    )
    unproven = (
        f"did not prove its role file's default: made under role overlay {file}, which set "
        + ", ".join(f"{k} {v}" for k, v in set_.items())
        if set_
        else None
    )
    said = (
        f"ran {got['model']} thinking {got['thinking']}, off its role file's default ("
        + ", ".join(f"{k} {v}" for k, v in off.items())
        + ")"
        + (f" by role overlay {file}" if file else "")
        if off
        else None
    )
    return {
        "dir": dn,
        **got,
        "role_overlay": file,
        "off_default": off,
        "said": said,
        "unproven": unproven,
    }


@dataclass(frozen=True)
class Judged:
    """--verdict's outcome: a line per pin, the insufficient-evidence line for stderr (None when
    none), the exit, the --json records, and the open record's information lines for stderr
    (--help, Verdict)."""

    lines: list[str]
    insufficient: str | None
    code: int
    records: list[Fact]
    info: list[str]


def verdict(pins: list[str], *, cwd: str, qa_dir: Path) -> Judged:
    """--verdict [--json] RUN_ID/SUITE/CASE...: each pinned case's stored verdict under QA_DIR and
    its freshness against the HEAD of the judged repo at CWD (--help, Verdict). Raises
    UsageError."""
    pins = pins[1:] if pins[:1] == ["--json"] else pins
    bad = [a for a in pins if not PIN.fullmatch(a)]
    if not pins or bad:
        msg = (
            "--verdict takes one or more RUN_ID/SUITE/CASE, --json first or none, and no other "
            "option (got "
            f"{' '.join(bad) or 'none'})"
        )
        raise UsageError(msg)
    top, head = (git_out("rev-parse", a, cwd=cwd) for a in ("--show-toplevel", "HEAD"))
    if not top or not head:
        msg = "--verdict runs in the judged repo: no git HEAD here"
        raise UsageError(msg)
    done = [pinned(qa_dir, top, head, a) for a in pins]
    short = [f"{a}: {'; '.join(j.why)}" for a, j in zip(pins, done, strict=True) if j.why]
    lines = [j.line for j in done]
    records = [j.record for j in done]
    info = [j.info for j in done if j.info]
    if short:
        why = f"octo-feather-qa: insufficient evidence: {' | '.join(short)}"
        return Judged(lines, why, INSUFFICIENT, records, info)
    return Judged(lines, None, 1 if any(j.word == "FAIL" for j in done) else 0, records, info)
