#!/usr/bin/env python3
"""QC's picture comparison of a built screen with its accepted evolutionary prototype (prototyping
spec #to-main-harden, #to-main-compare, #to-main-pictures, #after-accept-mapping; ADR 0032, 0035),
read by scripts/octo-feather-qc (pictures); its `shoot` mode is the command qc runs in its sandbox.

Which criteria: a status file whose accepted_commit A carries a `Prototype-Candidate` trailer (an
accepted evolutionary prototype: octo-feather-prototype --help, The candidate on disk). Its steps:
each `<li data-step>` of the `<ol data-mockup-steps>` of each prototype mockup of the spec's set at
A (`<spec dir>/mockups/<spec stem>/*.mockup.html` with `<meta name="mockup-prototype">`, Spec Chat
authoring, Walkthrough), named `<mockup file>#<step>`, its criteria in `data-illustrates`, reached
on the route the meta names by its own `data-press` (a click) and `data-type` with `data-text`
(typed) actions from the step before. Both sides read the steps at A, so the same step is found by
the same actions. Widths: 1440 and 390 (Spec Chat's desktop and phone frames).

Pictures (shoot, one qc sandbox run, one browser build): each side served by the target's own
`Prototype command:` (the AGENTS.md line at that side's root, run by `sh -c` with PORT a free
loopback port, as octo-feather-prototype serves it): the accepted side from a checkout of A, the
built side from the judged head. agent-browser (the kit's pin, agent-browser-version) walks each
mockup at each width in its own session and takes a full-page PNG at each step; each built one is
compared with its accepted one by `agent-browser diff screenshot --baseline` (its
mismatchPercentage and dimensionMismatch at the contract's threshold), which writes the diff
picture. Why its diff and no hand-written one: it is the browser tool the prototyper already
drives, pinned, and the tolerance was measured in its figures (#1478, design update).

Tolerance: qc.toml at the head, `[prototype] max_mismatch_percent` and `threshold`
(schemas/qc.v2.schema.json), 0 and 0 by default: run-to-run noise under one browser build measured
0 at threshold 0; a target whose screen shows noise (animation, a clock, a late font) measures
it and sets both. A step over it, or whose picture size differs, fails each criterion it
illustrates, naming the step and width (qc: decision source picture comparison, its record the
comparison's); every step within leaves the criterion its own proof's result (the comparison
never proves one alone). A picture that cannot be taken on either side (no browser, the prototype
command does not answer, an action's selector finds nothing, agent-browser's answer rejected at
the edge: Diff, doctor_chrome) turns a pass into insufficient evidence naming the step, the side
and why. In the qc sandbox agent-browser gets Chrome by path (environment) and its HOME and socket
dir on the run's private /tmp (shoot): the box's are read-only there.

Evidence (octo-feather-evidence, the target's store, never git): the accepted pictures, one record
at A per step (accepted/<mockup>/<step>/<width>.png beside prototype.accepted.json, naming the step
and the environment: agent-browser's version, the browser build and the run they were taken in,
the qc sandbox or another, compare's WHERE), taken once per step, width and environment and
reused while a record names that same environment; and per judged criterion
one record at the head, prototype/<mockup>/<step>/<width>/{built,accepted,diff}.png beside
prototype.compare.json (each step and width's figures, the tolerance, the environment and the
accepted record), so the record shows the built screen beside the accepted one.

An interface call (prototyping #after-accept; issue-lifecycle #gates-spec-calls, kind interface,
its fields: octo-feather-spec-status --help) moves a step's baseline: a step the newest undenied
interface call in the spec's `<slug>.calls.jsonl` at the head names is compared with the screen
at that call's `commit`, rendered in the same run as the built side (the side `baseline`, served
from a checkout of that commit as the accepted side is): never with a picture an earlier run
took, as a picture of one commit taken in another run or environment can differ by a few pixels
(CI, #1482: 5 of 1 296 000 between the call's own run and qc's sandbox). A denied call drops out,
so the step goes back to the next newest undenied call's, else the accepted picture. Each row
names the call (`call`, null on the accepted picture) and `accepted_record` is the call's
`after` record; the comparison record's accepted.png is that baseline as rendered. A call whose
commit the repo lacks leaves the step's picture not taken, naming the call.
`octo-feather-prototype call` takes a call's pictures through this module (compare, its ONLY
step, MORE adding the call's page to the after record).
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import tomllib

if TYPE_CHECKING:
    from collections.abc import Callable

    # qc's runner: (CMD, read-only BINDS) -> (CMD's stdout, None when it never ran; the files it
    # wrote to $QC_SCREENSHOTS as (name, bytes); why it never ran).
    Runner = Callable[[list[str], list[str]], tuple[str | None, list[tuple[str, bytes]], str]]

KIT = Path(__file__).resolve().parent.parent
EVIDENCE_TOOL = KIT / "scripts" / "octo-feather-evidence"
AB = shutil.which("agent-browser") or "agent-browser"
WIDTHS = {1440: 900, 390: 844}  # each width the screen is laid out for: its viewport height
ACCEPTED = "prototype.accepted.json"
COMPARED = "prototype.compare.json"
CALLED = "prototype.call.json"  # an interface call's page, in its after record: {page, file}
RECORD_ID = re.compile(r"\d{8}T\d{6}Z-[0-9a-f]{8}")  # as octo-feather-evidence append names one
SHA = re.compile(r"[0-9a-f]{7,40}")
SERVE_S = 30  # how long a prototype command has to answer
STEP_S = 60  # how long one agent-browser command may take
SHOT_TRIES = 3  # captures of one step before its picture counts as not taken
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "wbr"}
STEP_DEPTH = 2  # a step's <li>: a child of <ol data-mockup-steps>
PERCENT = 100
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_MAX = 2**31 - 1  # the largest width or height a PNG header holds
SIDES = ("accepted", "baseline", "built")  # baseline: an interface call's commit, rendered


@dataclass(frozen=True)
class Step:
    """One walkthrough step of a prototype mockup: its MOCKUP file, NAME, the criteria it
    ILLUSTRATES, the ROUTE its walkthrough starts on and the ACTIONS (press or type, selector,
    text) reaching it from the step before."""

    mockup: str
    name: str
    illustrates: tuple[str, ...]
    route: str
    actions: tuple[tuple[str, str, str], ...]

    @property
    def id(self) -> str:
        return f"{self.mockup}#{self.name}"

    def picture(self, width: int) -> str:
        """The step's picture name at WIDTH: <mockup>/<step>/<width>."""
        return f"{self.mockup.removesuffix('.mockup.html')}/{self.name}/{width}"


@dataclass(frozen=True)
class Tolerance:
    max_mismatch_percent: float = 0.0
    threshold: float = 0.0


@dataclass
class Outcome:
    """One criterion's comparison: OVER (each step over tolerance, named with its width), MISSING
    (each picture not taken, named with its side and why), the ROWS of figures and their RECORD."""

    over: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    rows: list[dict[str, Any]] = field(default_factory=list)
    record: str | None = None


class RejectedError(ValueError):
    """A field of a response this module's edge rejects, named in its message."""


def _obj(v: object, where: str) -> dict[str, object]:
    if not isinstance(v, dict):
        msg = f"{where}: {type(v).__name__}, not a JSON object"
        raise RejectedError(msg)
    return cast("dict[str, object]", v)


def _int(d: dict[str, object], key: str, where: str) -> int:
    v = d.get(key)
    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
        msg = f"{where}.{key}: {v!r}, not a whole number of 0 or more"
        raise RejectedError(msg)
    return v


def _str(d: dict[str, object], key: str, where: str) -> str:
    v = d.get(key)
    if not isinstance(v, str):
        msg = f"{where}.{key}: {v!r}, not a string"
        raise RejectedError(msg)
    return v


def _percent(d: dict[str, object], key: str, where: str) -> float:
    v = d.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= PERCENT:
        msg = f"{where}.{key}: {v!r}, not a percentage from 0 to 100"
        raise RejectedError(msg)
    return float(v)


def _exact(d: dict[str, object], keys: set[str], where: str) -> None:
    if set(d) != keys:
        msg = f"{where}: fields {sorted(set(d) - keys)} unknown, {sorted(keys - set(d))} missing"
        raise RejectedError(msg)


def _json(text: str, where: str) -> object:
    try:
        return json.loads(text)
    except ValueError:
        msg = f"{where}: not JSON ({' '.join(text.split())[:120]!r})"
        raise RejectedError(msg) from None


@dataclass(frozen=True)
class Diff:
    """One step picture's comparison: the PERCENT of its pixels past the threshold, DIFFERENT and
    TOTAL pixels, and SIZE (the two sizes when the built picture's differs, else None)."""

    percent: float
    different: int
    total: int
    size: str | None

    @staticmethod
    def of_tool(text: str) -> Diff:
        """`agent-browser diff screenshot --json`'s answer, validated once here (quality
        #edge-validation-kit; hand-written: kit scripts stay stdlib-only). Read: success (true, else
        its error), data's mismatchPercentage (0 to 100), differentPixels and totalPixels (whole,
        different at most total), dimensionMismatch (null, or actual and expected {width,
        height}). Its other fields (diffPath, match, lifecycle) are not read and change between
        releases, so they pass unchecked rather than rejected."""
        top = _obj(_json(text, "answer"), "answer")
        if top.get("success") is not True:
            msg = f"success: {top.get('success')!r} (error: {str(top.get('error'))[:200]})"
            raise RejectedError(msg)
        data = _obj(top.get("data"), "data")
        n, of = _int(data, "differentPixels", "data"), _int(data, "totalPixels", "data")
        if n > of:
            msg = f"data.differentPixels: {n}, more than data.totalPixels {of}"
            raise RejectedError(msg)
        dim, size = data.get("dimensionMismatch"), None
        if dim is not None:
            dims = _obj(dim, "data.dimensionMismatch")
            got = {
                k: _obj(dims.get(k), f"data.dimensionMismatch.{k}") for k in ("actual", "expected")
            }
            at = {k: f"data.dimensionMismatch.{k}" for k in got}
            wh = {k: (_int(v, "width", at[k]), _int(v, "height", at[k])) for k, v in got.items()}
            size = "built {}x{}, accepted {}x{}".format(*wh["actual"], *wh["expected"])
        return Diff(_percent(data, "mismatchPercentage", "data"), n, of, size)

    @staticmethod
    def of_record(d: dict[str, object], where: str) -> Diff:
        """A Diff as shoot wrote it (asdict), validated as it comes back from the sandbox."""
        _exact(d, {"picture", "percent", "different", "total", "size"}, where)
        size = d["size"]
        if size is not None and not isinstance(size, str):
            msg = f"{where}.size: {size!r}, not a string or null"
            raise RejectedError(msg)
        n, of = _int(d, "different", where), _int(d, "total", where)
        return Diff(_percent(d, "percent", where), n, of, size)


@dataclass(frozen=True)
class Shot:
    """The shoot run's answer: each picture not taken, (side, why) by picture, and each compared
    picture's Diff."""

    failed: dict[str, tuple[str, str]]
    diffs: dict[str, Diff]

    @staticmethod
    def of_answer(text: str) -> Shot:
        """Shoot's one JSON line, validated as it comes back from the qc sandbox (every field
        exact: this module writes it)."""
        top = _obj(_json(text, "picture run answer"), "picture run answer")
        _exact(top, {"failed", "diffs"}, "picture run answer")
        failed: dict[str, tuple[str, str]] = {}
        diffs: dict[str, Diff] = {}
        for k, x in enumerate(_list(top["failed"], "failed")):
            f = _obj(x, f"failed[{k}]")
            _exact(f, {"picture", "side", "why"}, f"failed[{k}]")
            side = _str(f, "side", f"failed[{k}]")
            if side not in SIDES:
                msg = f"failed[{k}].side: {side!r}, not one of {SIDES}"
                raise RejectedError(msg)
            failed.setdefault(
                _str(f, "picture", f"failed[{k}]"), (side, _str(f, "why", f"failed[{k}]"))
            )
        for k, x in enumerate(_list(top["diffs"], "diffs")):
            d = _obj(x, f"diffs[{k}]")
            diffs[_str(d, "picture", f"diffs[{k}]")] = Diff.of_record(d, f"diffs[{k}]")
        return Shot(failed, diffs)


@dataclass(frozen=True)
class PngSize:
    """A PNG picture's WIDTH and HEIGHT in pixels, from its header."""

    width: int
    height: int

    @staticmethod
    def of_file(data: bytes) -> PngSize:
        """The size `agent-browser screenshot` wrote into its PNG, validated once here (quality
        #edge-validation-kit; hand-written: kit scripts stay stdlib-only, and only the header is
        read): the 8-byte PNG signature, then the first chunk, IHDR, of length 13, its width and
        height each a whole number from 1 to 2^31 - 1 (the PNG specification's bounds)."""
        if len(data) < len(PNG_SIGNATURE) + 8 + 13:
            msg = f"file: {len(data)} bytes, too short for a PNG signature and IHDR chunk"
            raise RejectedError(msg)
        if data[:8] != PNG_SIGNATURE:
            msg = f"signature: {data[:8]!r}, not the PNG signature"
            raise RejectedError(msg)
        length, kind = struct.unpack(">I4s", data[8:16])
        if kind != b"IHDR" or length != 13:  # noqa: PLR2004 (IHDR's fixed length, PNG spec)
            msg = f"first chunk: {kind!r} of length {length}, not IHDR of length 13"
            raise RejectedError(msg)
        width, height = struct.unpack(">II", data[16:24])
        for name, v in (("width", width), ("height", height)):
            if not 1 <= v <= PNG_MAX:
                msg = f"IHDR.{name}: {v}, not from 1 to {PNG_MAX}"
                raise RejectedError(msg)
        return PngSize(width, height)


def _list(v: object, where: str) -> list[object]:
    if not isinstance(v, list):
        msg = f"{where}: {type(v).__name__}, not a JSON array"
        raise RejectedError(msg)
    return cast("list[object]", v)


def doctor_chrome(text: str) -> str:
    """The Chrome `agent-browser doctor --offline --quick --json` names, validated once here
    (quality #edge-validation-kit; hand-written: kit scripts stay stdlib-only). Read: checks, each
    an object; the one whose id is chrome.installed, its status pass and its message ending
    ` at <absolute path>` (doctor gives the path in no field of its own, so its message is read;
    a path that is no file is rejected). Its other fields and checks change between releases and
    pass unchecked."""
    top = _obj(_json(text, "answer"), "answer")
    checks = [_obj(c, f"checks[{k}]") for k, c in enumerate(_list(top.get("checks"), "checks"))]
    c = next((c for c in checks if c.get("id") == "chrome.installed"), None)
    if c is None:
        msg = "checks: no chrome.installed check"
        raise RejectedError(msg)
    status, message = _str(c, "status", "chrome.installed"), _str(c, "message", "chrome.installed")
    path = message.rpartition(" at ")[2]
    if (
        status != "pass"
        or " at " not in message
        or not Path(path).is_absolute()
        or not Path(path).is_file()
    ):
        msg = f"chrome.installed: {status} {message!r}, no Chrome file at an absolute path"
        raise RejectedError(msg)
    return path


def _matching(d: dict[str, object], key: str, form: re.Pattern[str], where: str) -> str:
    v = _str(d, key, where)
    if not form.fullmatch(v):
        msg = f"{where}.{key}: {v!r}, not of the form {form.pattern}"
        raise RejectedError(msg)
    return v


@dataclass(frozen=True)
class Call:
    """An interface call of a spec's call log (module docstring): AT, the STEPS it names, the
    COMMIT whose screen is their new baseline, its BEFORE and AFTER evidence records, and whether
    the owner DENIED it."""

    at: str
    steps: tuple[str, ...]
    commit: str
    before: str
    after: str
    denied: bool

    @staticmethod
    def of_line(c: dict[str, object], where: str) -> Call:
        """One interface call's line, validated once here: the fields this module reads (the
        other fields of a call are octo-feather-spec-status check's)."""
        steps = [_str({"step": x}, "step", f"{where}.steps") for x in _list(c.get("steps"), where)]
        if not steps or not all("#" in x for x in steps):
            msg = f"{where}.steps: {steps!r}, not a list of <mockup file>#<step>"
            raise RejectedError(msg)
        denied = c.get("denied")
        if denied is not None:
            _obj(denied, f"{where}.denied")
        return Call(
            _str(c, "at", where), tuple(steps), _matching(c, "commit", SHA, where),
            _matching(c, "before", RECORD_ID, where), _matching(c, "after", RECORD_ID, where),
            denied is not None,
        )  # fmt: skip


def interface_calls(log: Path) -> list[Call]:
    """The interface calls of the call log LOG in its order (none without one), each line read
    once here; RejectedError naming the line and field."""
    return _calls_of(log.read_text(encoding="utf-8") if log.is_file() else "", log.name)


def _calls_of(text: str, name: str) -> list[Call]:
    out: list[Call] = []
    for n, line in enumerate(text.splitlines(), 1):
        where = f"{name}:{n}"
        c = _obj(_json(line, where), where) if line.strip() else {}
        if c.get("kind") == "interface":
            out.append(Call.of_line(c, where))
    return out


def baseline_call(calls: list[Call], step: str) -> Call | None:
    """The newest undenied call of CALLS naming STEP (the later line on a tie), or None."""
    named = [(c.at, k, c) for k, c in enumerate(calls) if step in c.steps and not c.denied]
    return max(named, key=lambda x: x[:2])[2] if named else None


def baseline_moved(root: str, spec: str, status: dict[str, Any], since: str, criterion: str) -> str:
    """Why CRITERION's comparison is not what it was at commit SINCE: a step of SPEC's accepted
    prototype illustrating it has another baseline call at the head than at SINCE (a call logged,
    denied or dropped since), or a call log either side rejects; else "" (qc's carry asks)."""
    accepted = candidate(root, status)
    walk = (
        [s for s in steps(root, accepted, spec) if criterion in s.illustrates] if accepted else []
    )
    if not walk:
        return ""
    log = Path(spec).with_name(Path(spec).name.removesuffix(".spec.html") + ".calls.jsonl")
    shown = _git(root, "show", f"{since}:{log.as_posix()}")
    try:
        now = interface_calls(Path(root, log))
        then = _calls_of(shown.stdout if shown.returncode == 0 else "", log.name)
    except RejectedError as e:
        return f"its call log is unreadable: {e}"
    moved = [s.id for s in walk if baseline_call(now, s.id) != baseline_call(then, s.id)]
    return (
        f"the interface call naming step {', '.join(moved)} changed since {since[:12]}"
        if moved
        else ""
    )


@dataclass(frozen=True)
class Record:
    """One evidence record as `octo-feather-evidence read --json` lists it: its ID, its OUTPUTS
    folder and the names of the files there."""

    id: str
    outputs: Path
    names: frozenset[str]


def records(root: str, commit: str) -> list[Record]:
    """The target's evidence records at COMMIT, `octo-feather-evidence read --json` validated once
    here (the fields read: record.id, record.outputs, dir); RejectedError naming the field."""
    p = _evidence("read", "--repo", root, "--commit", commit, "--json")
    if p.returncode:
        msg = f"octo-feather-evidence read: {' '.join(p.stderr.split())[:200]}"
        raise RejectedError(msg)
    out: list[Record] = []
    for k, x in enumerate(_list(_json(p.stdout, "evidence read"), "evidence read")):
        e = _obj(x, f"records[{k}]")
        rec = _obj(e.get("record"), f"records[{k}].record")
        names = _obj(rec.get("outputs"), f"records[{k}].record.outputs")
        folder = Path(_str(e, "dir", f"records[{k}]")) / "outputs"
        rid = _matching(rec, "id", RECORD_ID, f"records[{k}].record")
        out.append(Record(rid, folder, frozenset(names)))
    return out


def call_record(root: str, call: Call) -> Record:
    """CALL's after record, from the target's store; RejectedError when it holds none."""
    found = [x for x in records(root, call.commit) if x.id == call.after]
    if not found:
        msg = f"its after record {call.after} is not in this box's evidence store"
        raise RejectedError(msg)
    return found[0]


def call_page(root: str, call: Call) -> str:
    """The link of CALL's page (octo-feather-prototype call), from its after record."""
    rec = call_record(root, call)
    if CALLED not in rec.names:
        msg = f"its after record {call.after} holds no {CALLED}"
        raise RejectedError(msg)
    return _str(_obj(_json((rec.outputs / CALLED).read_text(), CALLED), CALLED), "page", CALLED)


class _Mockup(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.route: str | None = None
        self.depth = 0  # inside <ol data-mockup-steps>: its open elements
        self.steps: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "meta" and a.get("name") == "mockup-prototype":
            self.route = a.get("content") or "/"
        if not self.depth:
            self.depth = int(tag == "ol" and "data-mockup-steps" in a)
            return
        self.depth += tag not in VOID
        if tag == "li" and "data-step" in a and self.depth == STEP_DEPTH:
            self.steps.append(
                {
                    "name": a["data-step"],
                    "illustrates": a.get("data-illustrates", "").split(),
                    "do": [],
                }
            )
        elif tag == "li" and self.steps and "data-press" in a:
            self.steps[-1]["do"].append(("press", a["data-press"], ""))
        elif tag == "li" and self.steps and "data-type" in a:
            self.steps[-1]["do"].append(("type", a["data-type"], a.get("data-text", "")))

    def handle_endtag(self, tag: str) -> None:
        if self.depth and tag not in VOID:
            self.depth -= 1


def _git(root: str, *a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", root, *a],  # noqa: S607 (git from PATH)
        capture_output=True, text=True, check=False,
    )  # fmt: skip


def candidate(root: str, status: dict[str, Any]) -> str | None:
    """STATUS's full accepted commit when it is an accepted evolutionary prototype's candidate (it
    carries Prototype-Candidate), else None."""
    a = str(status.get("accepted_commit") or "")
    fmt = "--format=%H %(trailers:key=Prototype-Candidate,valueonly)"
    p = _git(root, "log", "-1", fmt, f"{a}^{{commit}}")
    parts = p.stdout.split() if a and p.returncode == 0 else []
    return parts[0] if len(parts) > 1 else None


def steps(root: str, commit: str, spec: str) -> list[Step]:
    """Every walkthrough step of the prototype mockups of SPEC's set (SPEC relative to ROOT) at
    COMMIT, each mockup's in its order."""
    stem = Path(spec).name.removesuffix(".spec.html")
    folder = (Path(spec).parent / "mockups" / stem).as_posix()
    names = _git(root, "ls-tree", "--name-only", f"{commit}:{folder}").stdout.split()
    out: list[Step] = []
    for name in sorted(n for n in names if n.endswith(".mockup.html")):
        p = _Mockup()
        p.feed(_git(root, "show", f"{commit}:{folder}/{name}").stdout)
        if p.route is not None:  # a drawn mockup has no prototype to picture
            out += [
                Step(name, s["name"], tuple(s["illustrates"]), p.route, tuple(s["do"]))
                for s in p.steps
            ]
    return out


def tolerance(root: str) -> Tolerance:
    """The contract's [prototype] tolerance at ROOT (qc.toml), its defaults without one."""
    path = Path(root) / "qc.toml"
    doc = tomllib.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    t: dict[str, Any] = doc.get("prototype", {})
    return Tolerance(float(t.get("max_mismatch_percent", 0)), float(t.get("threshold", 0)))


def environment() -> tuple[dict[str, str], str] | str:
    """The browser environment pictures are taken in, ({agent_browser, browser}, the Chrome), or
    why there is none. The Chrome: $AGENT_BROWSER_EXECUTABLE_PATH, else the one `agent-browser
    doctor --offline` names (agent-browser's own search, its install dir first), handed to the
    sandbox by path: HOME there is read-only and holds no agent-browser state."""
    if not shutil.which(AB):
        return "agent-browser not on PATH (just install-check names its pin and install)"
    run = subprocess.run
    v = run([AB, "--version"], capture_output=True, text=True, check=False).stdout.strip()
    chrome = os.environ.get("AGENT_BROWSER_EXECUTABLE_PATH", "")
    if not chrome:
        doc = run(
            [AB, "doctor", "--offline", "--quick", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            chrome = doctor_chrome(doc.stdout)
        except RejectedError as e:
            return f"agent-browser doctor names no Chrome: {e}"
    chrome = str(Path(chrome).resolve())  # the file itself: the sandbox binds its folder
    b = run([chrome, "--version"], capture_output=True, text=True, check=False)
    if b.returncode:
        return f"browser {chrome} does not run: {(b.stderr or b.stdout).strip()[:200]}"
    return {"agent_browser": v, "browser": b.stdout.strip()}, chrome


def _evidence(*a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(EVIDENCE_TOOL), *a], capture_output=True, text=True, check=False)


def baselines(root: str, commit: str, env: dict[str, str]) -> dict[str, tuple[Path, str]]:
    """The accepted pictures the store holds at COMMIT taken in ENV, by picture name: (file, its
    record id), the newest record's."""
    p = _evidence("read", "--repo", root, "--commit", commit, "--json")
    out: dict[str, tuple[Path, str]] = {}
    found: list[dict[str, Any]] = json.loads(p.stdout) if p.returncode == 0 else []
    for x in found:
        rec: dict[str, Any] = x["record"]
        d = Path(x["dir"]) / "outputs"
        names: list[str] = list(rec["outputs"])
        if ACCEPTED not in rec["outputs"]:
            continue
        if json.loads((d / ACCEPTED).read_text()).get("environment") != env:
            continue
        for name in names:
            if name.startswith("accepted/") and name.endswith(".png"):
                out[name.removeprefix("accepted/").removesuffix(".png")] = (d / name, rec["id"])
    return out


@dataclass
class _Run:
    """One comparison's facts: the head's ROOT and HEAD, the spec's STEM, the ACCEPTED commit,
    the TOLerance, the ENVironment, the baseline pictures the store HAS (accepted, or a call's),
    and what the picture run gave: the FILES it took, its answer GOT, the accepted records it
    appended (TAKEN, by step); by step, the interface CALLS whose pictures are baselines, and why
    a call's are not to be had (BAD)."""

    root: str
    head: str
    stem: str
    accepted: str
    tol: Tolerance
    env: dict[str, str]
    has: dict[str, tuple[Path, str]]
    files: dict[str, bytes] = field(default_factory=dict)
    got: Shot = field(default_factory=lambda: Shot({}, {}))
    taken: dict[str, str] = field(default_factory=dict)
    calls: dict[str, Call] = field(default_factory=dict)
    bad: dict[str, str] = field(default_factory=dict)

    def accepted_bytes(self, pic: str) -> bytes | None:
        if f"accepted/{pic}.png" in self.files:
            return self.files[f"accepted/{pic}.png"]
        return self.has[pic][0].read_bytes() if pic in self.has else None


@dataclass(frozen=True)
class _Base:
    """A baseline side of one run: its SIDE (accepted, or baseline: an interface call's), the
    COMMIT served, the STEPS it pictures, and its checkout's ROOT."""

    side: str
    commit: str
    steps: list[str]
    root: str


def compare(  # noqa: PLR0913 (the head, the spec and its status, what is judged, the runner)
    root: str, head: str, spec: str, *, status: dict[str, Any], judged: dict[str, str],
    run: Runner, record: bool, where: str, only: str | None = None,
    more: Callable[[Path], None] | None = None,
) -> dict[str, Outcome]:  # fmt: skip
    """Each criterion of JUDGED ({anchor: its text at the head}) a step of SPEC's accepted
    prototype illustrates, compared step by step and width by width (module docstring), by
    anchor; none when STATUS names no accepted prototype. RUN takes the pictures in the qc
    sandbox; RECORD False (qc --no-sandbox): nothing appended to the store. WHERE names the run
    the pictures are taken in (the qc sandbox, the caller's own), part of their environment, so
    an accepted picture is reused only by a run of the same kind. ONLY: that one step id alone.
    MORE: called with each comparison record's folder before it is appended."""
    accepted = candidate(root, status)
    walk = steps(root, accepted, spec) if accepted else []
    wanted = [s for s in walk if set(s.illustrates) & set(judged) and only in (None, s.id)]
    if accepted is None or not wanted:
        return {}
    out = {i: Outcome() for i in judged if any(i in s.illustrates for s in wanted)}
    found = environment()
    if isinstance(found, str):
        return _unshot(out, wanted, found)
    env, chrome = found
    env = env | {"run": where}
    stem = Path(spec).name.removesuffix(".spec.html")
    r = _Run(root, head, stem, accepted, tolerance(root), env, baselines(root, accepted, env))
    _call_baselines(r, Path(root, spec).with_name(f"{stem}.calls.jsonl"), wanted)
    own = [s for s in wanted if s.id not in r.calls]  # compared with the accepted picture
    r.has = {n: x for n, x in r.has.items() if any(n == s.picture(w) for s in own for w in WIDTHS)}
    with tempfile.TemporaryDirectory(prefix="qc-prototype-") as tmp:
        base, tree = Path(tmp, "baselines"), Path(tmp, "accepted")
        for name, (f, _) in r.has.items():
            (base / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, base / f"{name}.png")
        fresh = [s.id for s in own if any(s.picture(w) not in r.has for w in WIDTHS)]
        made = {s: x.commit for s, x in r.calls.items() if s not in r.bad}  # by step
        bases = [_Base("accepted", accepted, fresh, str(Path(tmp, "base-0")))] * bool(fresh) + [
            _Base("baseline", c, [s for s, x in made.items() if x == c], str(Path(tmp, f"b{k}")))
            for k, c in enumerate(dict.fromkeys(made.values()))
        ]  # fmt: skip
        for b in bases:  # each baseline rendered from its commit, in this run
            _git(root, "clone", "-q", "--shared", "--no-checkout", root, b.root)
            _git(b.root, "checkout", "-q", "--detach", b.commit)
        plan = {
            "chrome": chrome, "threshold": r.tol.threshold, "wanted": [s.id for s in wanted],
            "walk": [{"id": s.id, "mockup": s.mockup, "route": s.route, "actions": s.actions,
                      "picture": [s.picture(w) for w in WIDTHS]} for s in walk],
            "bases": [asdict(b) for b in bases], "built": root,
            "baselines": {n: str(base / f"{n}.png") for n in r.has},
        }  # fmt: skip
        binds = [str(base)] * bool(r.has) + [b.root for b in bases] + [str(Path(chrome).parent)]
        cmd = ["python3", str(Path(__file__).resolve()), "shoot", json.dumps(plan)]
        stdout, shots, why = run(cmd, binds)
        got = _answer(stdout)
        if isinstance(got, str):
            return _unshot(out, wanted, why or got)
        r.files, r.got = dict(shots), got
        if record and fresh:
            tree = Path(bases[0].root)
            r.taken = _accepted_records(r, tree, [s for s in own if s.id in fresh])
        for s in wanted:
            _judge_step(r, s, out)
        for i, o in out.items():
            if o.rows and record:
                o.record = _compare_record(r, i, judged[i], o, more)
    return out


def _call_baselines(r: _Run, log: Path, wanted: list[Step]) -> None:
    """Each WANTED step's baseline call, from the call log LOG, into R (its commit is rendered in
    this run, as the accepted side is), or why it cannot be had (BAD: LOG unreadable, every
    step's; its commit not in the repo)."""
    try:
        calls = interface_calls(log)
    except RejectedError as e:
        r.bad = {s.id: f"the call log is unreadable: {e}" for s in wanted}
        return
    for s in wanted:
        if c := baseline_call(calls, s.id):
            r.calls[s.id] = c
            if _git(r.root, "cat-file", "-e", f"{c.commit}^{{commit}}").returncode:
                r.bad[s.id] = f"interface call at {c.at}: its commit {c.commit} is not in the repo"


def _unshot(out: dict[str, Outcome], wanted: list[Step], why: str) -> dict[str, Outcome]:
    for s in wanted:
        for i in (i for i in s.illustrates if i in out):
            out[i].missing += [f"picture of step {s.id}, both sides: {why}"]
    return out


def _answer(stdout: str | None) -> Shot | str:
    """The picture run's answer, its last line, or why there is none (the field it rejects)."""
    lines = (stdout or "").strip().splitlines()
    if not lines:
        return "the picture run gave no answer"
    try:
        return Shot.of_answer(lines[-1])
    except RejectedError as e:
        return f"the picture run's answer is unreadable: {e}"


def _judge_step(r: _Run, s: Step, out: dict[str, Outcome]) -> None:
    """Step S's figures at each width into each criterion it illustrates: a row, over or missing."""
    for w in WIDTHS:
        pic = s.picture(w)
        fail, diff = r.got.failed.get(pic), r.got.diffs.get(pic)
        bad, call = r.bad.get(s.id), r.calls.get(s.id)
        for i in (i for i in s.illustrates if i in out):
            if bad or fail or diff is None:
                side, why = ("baseline", bad) if bad else fail or ("built", "not compared")
                out[i].missing += [f"picture of step {s.id}, {side} side, at {w}: {why}"]
                continue
            size, pct, n, of = diff.size, diff.percent, diff.different, diff.total
            within = not size and pct <= r.tol.max_mismatch_percent
            rec = call.after if call else r.has[pic][1] if pic in r.has else r.taken.get(s.id)
            out[i].rows.append({
                "step": s.id, "width": w, "mismatch_percent": pct, "within": within,
                "different_pixels": n, "total_pixels": of, "size_differs": size,
                "accepted_record": rec,
                "call": {"at": call.at, "after": call.after} if call else None,
            })  # fmt: skip
            tol = r.tol
            than = f" (baseline: interface call at {call.at})" if call else ""
            if size:
                out[i].over += [f"step {s.id} at {w}: its picture's size differs ({size}){than}"]
            elif not within:
                out[i].over += [
                    (f"step {s.id} at {w}: {pct:g}% of pixels differ ({n} of {of}, threshold "
                     f"{tol.threshold:g}), over the tolerance {tol.max_mismatch_percent:g}%{than}")
                ]  # fmt: skip


def _accepted_records(r: _Run, tree: Path, wanted: list[Step]) -> dict[str, str]:
    """The accepted pictures this run took appended, one record per step at the accepted commit
    (the checkout TREE); each record id by step id."""
    rid: dict[str, str] = {}
    for s in wanted:
        mine = {
            w: r.files[f"accepted/{s.picture(w)}.png"]
            for w in WIDTHS
            if f"accepted/{s.picture(w)}.png" in r.files
        }
        if not mine:
            continue
        with tempfile.TemporaryDirectory(prefix="qc-accepted-") as d:
            for w, b in mine.items():
                f = Path(d, "accepted", f"{s.picture(w)}.png")
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(b)
            meta = {"step": s.id, "widths": sorted(mine), "environment": r.env}
            Path(d, ACCEPTED).write_text(json.dumps(meta, indent=2) + "\n")
            cid = f"{r.stem}#{s.illustrates[0]}"
            p = _evidence("append", "--repo", str(tree), "--criterion", cid, "--outputs", d)
        if p.returncode:
            msg = f"accepted pictures of {s.id} not appended: {p.stderr.strip()}"
            raise OSError(msg)
        rid[s.id] = p.stdout.strip()
    return rid


def _compare_record(
    r: _Run, i: str, text: str, o: Outcome, more: Callable[[Path], None] | None
) -> str:
    """Criterion I's comparison record at the head: each compared step's built, accepted and diff
    pictures, and the figures (module docstring); MORE adds its files first."""
    with tempfile.TemporaryDirectory(prefix="qc-compare-") as d:
        for row in o.rows:
            mockup, name = row["step"].split("#", 1)
            pic = f"{mockup.removesuffix('.mockup.html')}/{name}/{row['width']}"
            for side, b in (
                ("built", r.files.get(f"built/{pic}.png")),
                ("accepted", r.accepted_bytes(pic)),
                ("diff", r.files.get(f"diff/{pic}.png")),
            ):
                if b is not None:
                    f = Path(d, "prototype", pic, f"{side}.png")
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_bytes(b)
        meta = {"head": r.head, "accepted_commit": r.accepted, "tolerance": vars(r.tol),
                "environment": r.env, "steps": o.rows}  # fmt: skip
        Path(d, COMPARED).write_text(json.dumps(meta, indent=2) + "\n")
        if more:
            more(Path(d))
        cid = f"{r.stem}#{i}"
        p = _evidence(
            "append", "--repo", r.root, "--criterion", cid, "--criterion-text", text, "--outputs", d
        )
    if p.returncode:
        msg = f"comparison record for {cid} not appended: {p.stderr.strip()}"
        raise OSError(msg)
    return p.stdout.strip()


# --- shoot: inside the qc sandbox ---------------------------------------------------------------


def _prototype_command(root: Path) -> str | None:
    f = root / "AGENTS.md"
    text = f.read_text(encoding="utf-8") if f.is_file() else ""
    m = re.search(r"^Prototype command:\s*(.+?)\s*$", text, re.MULTILINE)
    return m[1] if m else None


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _serve(root: Path, log: Path) -> tuple[subprocess.Popen[bytes] | None, str]:
    """ROOT's prototype command on a free port: (its process, its address), or (None, why)."""
    cmd = _prototype_command(root)
    if cmd is None:
        return None, "no `Prototype command:` line in its AGENTS.md"
    port = _free_port()
    with log.open("wb") as out:
        p = subprocess.Popen(
            ["/bin/sh", "-c", cmd], cwd=root, env=os.environ | {"PORT": str(port)},
            stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
        )  # fmt: skip
    addr = f"http://127.0.0.1:{port}"
    end = time.monotonic() + SERVE_S
    while time.monotonic() < end:
        if p.poll() is not None:
            return None, f"the prototype command `{cmd}` exited {p.returncode}: {_last(log)}"
        try:
            urllib.request.urlopen(addr + "/", timeout=2).close()  # noqa: S310 (our loopback address)
        except urllib.error.HTTPError:
            return p, addr  # it answers
        except OSError:
            time.sleep(0.1)
            continue
        return p, addr
    _stop(p)
    return (
        None,
        f"the prototype command `{cmd}` did not answer at {addr} in {SERVE_S} s: {_last(log)}",
    )


def _last(log: Path) -> str:
    lines = [ln for ln in log.read_text(errors="replace").splitlines() if ln.strip()]
    return lines[-1][:300] if lines else "no output"


def _stop(p: subprocess.Popen[bytes]) -> None:
    with contextlib.suppress(OSError):
        os.killpg(p.pid, signal.SIGKILL)
    p.wait()


class _Browser:
    """One agent-browser session, its daemon's socket and state on the run's private /tmp."""

    def __init__(self, env: dict[str, str], session: str) -> None:
        self.env = env | {"AGENT_BROWSER_SESSION": session}

    def __call__(self, *a: str) -> tuple[bool, str]:
        """agent-browser A in this session: (whether it exited 0, what it said, on one line)."""
        ok, out, err = self.raw(*a)
        return ok, " ".join((err + " " + out).split())[:300]

    def raw(self, *a: str) -> tuple[bool, str, str]:
        try:
            p = subprocess.run(
                [AB, *a], env=self.env, capture_output=True, text=True, timeout=STEP_S, check=False
            )
        except subprocess.TimeoutExpired:
            return False, "", f"agent-browser {a[0]} took over {STEP_S} s"
        return p.returncode == 0, p.stdout, p.stderr


@dataclass
class _Shoot:
    """One side's walk: the PLAN, the SIDE (accepted, baseline: a call's commit, or built), the
    STEPS it pictures, its ADDRess, the OUTput folder, the agent-browser ENV, and the RESULT every
    side fills ({failed, diffs})."""

    plan: dict[str, Any]
    side: str
    steps: list[str]
    addr: str
    out: Path
    env: dict[str, str]
    result: dict[str, list[dict[str, Any]]]

    def walk(self) -> None:
        """Each mockup's walkthrough at each width, every wanted step pictured; on the built side,
        each compared with its accepted picture."""
        for k, mockup in enumerate(dict.fromkeys(s["mockup"] for s in self.plan["walk"])):
            walk = [s for s in self.plan["walk"] if s["mockup"] == mockup]
            for n, w in enumerate(WIDTHS):
                ab = _Browser(self.env, f"qc-{self.side}-{k}-{n}")
                why = ""
                for ok, said in (
                    ab("set", "viewport", str(w), str(WIDTHS[w])),
                    ab("open", self.addr + walk[0]["route"]),
                ):
                    why = why or ("" if ok else f"opening {walk[0]['route']}: {said}")
                for s in walk:
                    why = why or self.reach(ab, s)
                    if s["id"] in self.steps:
                        self.picture(ab, s["picture"][n], why)
                ab("close")

    def reach(self, ab: _Browser, s: dict[str, Any]) -> str:
        """Step S's actions done in AB, each then waited on to its page's load event
        (agent-browser's core skill, Waiting: networkidle never settles on a page that polls or
        streams): why one failed, or ""."""
        for kind, sel, text in s["actions"]:
            ok, said = ab("click", sel) if kind == "press" else ab("type", sel, text)
            ok, said = ab("wait", "--load", "load") if ok else (ok, said)
            if not ok:
                return f"action {kind} {sel!r} of step {s['id']}: {said}"
        return ""

    def picture(self, ab: _Browser, pic: str, why: str) -> None:
        # Every baseline, the accepted picture or a call's commit, is the built one's accepted/.
        shot = self.out / ("built" if self.side == "built" else "accepted") / f"{pic}.png"
        shot.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(SHOT_TRIES if not why else 0):
            # A press that submits a form navigates after the click returns, and a capture caught
            # in that navigation times out: wait on the new page's load, then take it again.
            ok, said = ab("screenshot", "--full", str(shot))
            why = "" if ok else f"screenshot: {said}"
            if ok:
                break
            ab("wait", "--load", "load")
        if why:
            self.result["failed"].append({"picture": pic, "side": self.side, "why": why})
        elif self.side == "built":
            self.diff(pic, shot)

    def diff(self, pic: str, shot: Path) -> None:
        """The built picture SHOT, the file itself, compared with its baseline file: shown alone in
        a browser whose viewport is its size (an image document draws it 1:1 at the origin), then
        `agent-browser diff screenshot`. Never the page again: a second capture of one page can
        differ from the first in a few text edge pixels (the qc sandbox on CI, #1482: 5 of
        1 296 000 at 1440, the saved pictures identical), so the record's two pictures are the ones
        compared."""
        base = self.plan["baselines"].get(pic) or str(self.out / "accepted" / f"{pic}.png")
        if not Path(base).is_file():
            return  # the accepted side's failure names it
        d = self.out / "diff" / f"{pic}.png"
        d.parent.mkdir(parents=True, exist_ok=True)
        t = str(self.plan["threshold"])
        try:
            size = PngSize.of_file(shot.read_bytes())
        except RejectedError as e:  # no comparison: the picture counts as not taken
            why = f"agent-browser screenshot {shot.name} rejected: {e}"
            self.result["failed"].append({"picture": pic, "side": "built", "why": why})
            return
        ab = _Browser(self.env, f"qc-{self.side}-diff")
        ab("set", "viewport", str(size.width), str(size.height))
        ab("open", shot.resolve().as_uri())
        _, out, err = ab.raw(
            "diff",
            "screenshot",
            "--baseline",
            base,
            "--full",
            "--threshold",
            t,
            "--output",
            str(d),
            "--json",
        )
        try:  # its JSON answer decides, whatever the exit status
            got = Diff.of_tool(out)
        except RejectedError as e:  # no comparison: the picture counts as not taken
            said = " ".join(err.split())[:200]
            why = f"agent-browser diff screenshot answer rejected: {e}" + (
                f" ({said})" if said else ""
            )
            self.result["failed"].append({"picture": pic, "side": "built", "why": why})
        else:
            self.result["diffs"].append({"picture": pic} | asdict(got))
        ab("close")


def shoot(plan: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """PLAN's pictures (compare) under $QC_SCREENSHOTS, accepted/, built/ and diff/<picture>.png:
    {failed: [{picture, side, why}], diffs: [{picture, Diff's fields}]} (Shot reads it)."""
    out = Path(os.environ.get("QC_SCREENSHOTS") or tempfile.mkdtemp(prefix="qc-shots-"))
    scratch = Path(tempfile.mkdtemp(prefix="qc-shoot-"))
    env = dict(os.environ, HOME=str(scratch / "home"), XDG_RUNTIME_DIR=str(scratch / "run"))
    env["AGENT_BROWSER_EXECUTABLE_PATH"] = plan["chrome"]
    for d in ("home", "run"):
        (scratch / d).mkdir(mode=0o700)
    result: dict[str, list[dict[str, Any]]] = {"failed": [], "diffs": []}
    sides = [(b["side"], b["root"], b["steps"]) for b in plan["bases"]]
    for k, (side, src, steps) in enumerate([*sides, ("built", plan["built"], plan["wanted"])]):
        root = Path(src)
        if side != "built":  # a writable copy: its scratch state dies with the run
            root = Path(
                shutil.copytree(root, scratch / f"base-{k}", ignore=shutil.ignore_patterns(".git"))
            )
        p, addr = _serve(root, scratch / f"{side}-{k}.log")
        if p is None:
            wanted = [s for s in plan["walk"] if s["id"] in steps]
            result["failed"] += [
                {"picture": pic, "side": side, "why": addr} for s in wanted for pic in s["picture"]
            ]
            continue
        try:
            _Shoot(plan, side, steps, addr, out, env, result).walk()
        finally:
            _stop(p)
    return result


if __name__ == "__main__":
    if sys.argv[1:2] == ["shoot"] and len(sys.argv) == len(["prog", "shoot", "PLAN"]):
        sys.stdout.write(json.dumps(shoot(json.loads(sys.argv[2]))) + "\n")
        sys.exit(0)
    sys.exit(
        "usage: prototype_compare.py shoot PLAN_JSON   (run by octo-feather-qc in its sandbox)"
    )
