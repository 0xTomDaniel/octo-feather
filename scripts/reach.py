#!/usr/bin/env python3
"""The reach proof of the model a launch starts on (the rule: roles spec #launch-reach), kept,
read and made here for scripts/pi-role (pi-role --help, Reach proof: what a launch does with it).

Store: the Pi agent dir (PI_CODING_AGENT_DIR, else ~/.pi/agent), beside the models file a proof
tracks: octo-feather/reach/<vendor>/<id>.json, the probe's session record at <id>.jsonl. The qc
sandbox carves each entry of that dir back read-only, so an eval launch reads the box's proofs,
its models.json copy holding the same bytes; a proof it cannot keep there still serves that
launch, its line saying so.

The probe: one `pi -p` run on the model, with no tools, skills, extensions, MCP, context files or
project files, its session in a scratch dir. What it showed: its record's last assistant message,
the provider, model, stopReason and errorMessage Pi recorded. Standard library only (AGENTS.md).

The window: a proof also keeps the context window Pi uses for the model (spec #launch-reach),
asked of Pi itself once the probe answered: `pi --list-models ID` under the probe's flags (no
extension adds a model), its row of the model's provider and id, the `context` cell Pi prints
rounded (128K, 1.5M) read back in tokens; no such row or cell: no window (None). A proof made
before proofs kept the window holds none at all: not current, made again once.

Edges (quality spec #acceptance-edge-validated): Pi's session record and the proof file are read
by json, each field this module reads checked by hand for its type (answer(), current()), the rest
ignored; a record of another shape is no answer, a proof of another shape no proof (made again).
The reason: the kit's scripts stay standard library only (AGENTS.md), and the schema library,
jsonschema, runs only in the kit's environment (scripts/box_config.py), a process every launch
would start for a file this module itself wrote."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, cast

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

PROMPT = "Reply with the word ok."
PROBE_FLAGS = ("--approve", "--no-tools", "--no-skills", "--no-extensions", "--no-mcp",
               "--no-context-files", "--no-prompt-templates", "--no-themes")  # fmt: skip
PROBE_TIMEOUT_S = 180  # a route holding the probe longer gave no answer
ANSWERED = ("stop", "length", "toolUse")  # Pi's stopReason of a message the route answered
SHOWN = ("provider", "model", "api", "stopReason", "errorMessage")
Record = dict[str, object]


def answer(m: Record) -> Record:
    """Message M's SHOWN fields, each text or None (another type read as None)."""
    return {k: v if isinstance(v := m.get(k), str) else None for k in SHOWN}


def current(raw: object) -> Record | None:
    """A proof file's parsed RAW, its fields this module reads checked (the header, Edges); None
    when it is of another shape."""
    if not isinstance(raw, dict):
        return None
    rec = cast("Record", raw)
    over, record = rec.get("overlays"), rec.get("record")
    fields = (
        isinstance(rec.get("made"), str)
        and isinstance(rec.get("models_digest"), (str, type(None)))
        and isinstance(rec.get("window"), (int, type(None)))
        and isinstance(over, dict)
        and all(isinstance(v, str) for v in cast("Record", over).values())
        and isinstance(record, dict)
    )
    return {**rec, "record": answer(cast("Record", record))} if fields else None


class Own(NamedTuple):
    """The launching role's overlay as it bears on a proof: its file, whether it sets the model
    now, and setting: each box overlay file setting the model, by its digest (asked only when a
    proof is made)."""

    file: Path
    sets: bool
    setting: Callable[[], dict[str, str]]


class Proof(NamedTuple):
    """The proof a launch starts on: its file, the line the launch says, and the context window
    Pi uses for its model, in tokens (None: Pi listed none)."""

    file: Path
    said: str
    window: int | None


def agent_dir(env: Mapping[str, str]) -> Path:
    home = Path(env.get("HOME") or Path.home())
    return Path(env.get("PI_CODING_AGENT_DIR") or home / ".pi" / "agent")


def digest(f: Path) -> str | None:
    """F's sha256, None when it is no file."""
    try:
        return hashlib.sha256(f.read_bytes()).hexdigest()
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
        return None


def stale(rec: Record, models: Path, own: Own) -> str:
    """Why proof REC is not current (when it is: roles spec #launch-reach), '' when it is; MODELS
    the box's Pi models file, OWN the launching role's overlay."""
    if "window" not in rec:
        return "no context window recorded in"
    if rec.get("models_digest") != digest(models):
        return f"the box's Pi models file {models} changed since"
    then = cast("dict[str, str]", rec.get("overlays") or {})
    now = digest(own.file) if own.sets else None
    if (own.sets or str(own.file) in then) and then.get(str(own.file)) != now:
        return f"role overlay {own.file} changed since"
    return ""


def shown(rec: Record) -> str:
    """What proof REC's session record showed, in words."""
    r = cast("Record", rec.get("record") or {})
    words = f"provider {r.get('provider')}, model {r.get('model')}"
    if r.get("stopReason") not in ANSWERED:
        error = r.get("errorMessage") or "no error message"
        words += f", no answer (stopReason {r.get('stopReason')}: {error})"
    return words


def windowed(w: int | None) -> str:
    """The context window W in words."""
    if w is None:
        return "Pi listed no context window for it (`pi --list-models`)"
    return f"the context window Pi uses for it: {w:,} tokens (`pi --list-models`)"


def window(model: str, env: Mapping[str, str]) -> int | None:
    """The context window Pi uses for MODEL, in tokens, as Pi lists it (the header, The window);
    None when Pi lists no row or no context cell for it."""
    vendor, _, mid = model.partition("/")
    cmd = ["pi", *PROBE_FLAGS, "--list-models", mid]  # pi as the probe finds it: env's PATH
    with tempfile.TemporaryDirectory(prefix="pi-role-reach-") as d:
        try:
            r = subprocess.run(
                cmd, cwd=d, env=dict(env),
                capture_output=True, text=True, timeout=PROBE_TIMEOUT_S,
                stdin=subprocess.DEVNULL, check=False,
            )  # fmt: skip
        except (subprocess.TimeoutExpired, OSError):
            return None
    rows = [line.split() for line in r.stdout.splitlines()]
    head = next((h for h in rows if h[:2] == ["provider", "model"] and "context" in h), None)
    row = next((x for x in rows if x[:2] == [vendor, mid]), None)
    if head is None or row is None or len(row) <= head.index("context"):
        return None
    cell = row[head.index("context")]
    unit = {"K": 1_000, "M": 1_000_000}.get(cell[-1:], 1)
    try:
        return round(float(cell[:-1] if unit > 1 else cell) * unit)
    except ValueError:
        return None


def last_answer(session: Path) -> Record | None:
    """SESSION's last assistant message (SHOWN of it), None when it holds none."""
    last: Record | None = None
    for line in session.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e: object = json.loads(line)
        except ValueError:
            continue
        m = cast("Record", e).get("message") if isinstance(e, dict) else None
        if isinstance(m, dict) and cast("Record", m).get("role") == "assistant":
            last = answer(cast("Record", m))
    return last


def probe(model: str, env: Mapping[str, str], at: Path) -> tuple[Record | None, str, str]:
    """One Pi run on MODEL: its record's last answer (None: no record, or none in it), the run's
    exit and output, and where its session record is kept (AT, else why not)."""
    with tempfile.TemporaryDirectory(prefix="pi-role-reach-") as d:
        sessions = Path(d) / "sessions"
        cmd = ["pi", *PROBE_FLAGS, "--session-dir", str(sessions), "--model", model, "-p", PROMPT]
        try:
            r = subprocess.run(
                cmd, cwd=d, env=dict(env), capture_output=True, text=True,
                timeout=PROBE_TIMEOUT_S, stdin=subprocess.DEVNULL, check=False,
            )  # fmt: skip
            said = (r.stderr.strip() or r.stdout.strip())[-300:] or "no output"
            ran = f"exit {r.returncode}: {said}"
        except subprocess.TimeoutExpired:
            ran = f"no end within {PROBE_TIMEOUT_S} s"
        except OSError as e:
            ran = f"pi did not start ({e})"
        files = sorted(sessions.glob("*.jsonl")) if sessions.is_dir() else []
        if not files:
            return None, ran, ""
        return last_answer(files[0]), ran, keep(at, files[0], None) or str(at)


def keep(at: Path, session: Path | None, rec: Record | None) -> str:
    """The probe's SESSION record copied to AT, else proof REC written there (None: an old one
    removed); '' or why not (a read-only store, as in the qc sandbox)."""
    try:
        if rec is None and not session:
            at.unlink(missing_ok=True)
        else:
            at.parent.mkdir(parents=True, exist_ok=True)
            # a name of its own: launches proving at once each write theirs, the last one kept
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=at.parent, prefix=f".{at.name}.", delete=False
            ) as f:
                f.write(
                    session.read_text(encoding="utf-8")
                    if session
                    else json.dumps(rec, indent=1) + "\n"
                )
            Path(f.name).replace(at)
    except OSError as e:
        return f"not kept ({e})"
    return ""


def prove(model: str, source: str, own: Own, env: Mapping[str, str]) -> Proof | str:
    """MODEL's proof for a launch whose model SOURCE names, its role's overlay OWN: the box's
    current one, else one made now; or the refusal: the model, what the record showed, the fix."""
    vendor, _, mid = model.partition("/")
    models = agent_dir(env) / "models.json"
    at = agent_dir(env) / "octo-feather" / "reach" / vendor / f"{mid}.json"
    if not vendor or not mid or "/" in mid or "." in (vendor[0], mid[0]):
        return f"model {model!r} is no vendor/id; fix: name it as vendor/id in {source}"
    try:
        old = current(json.loads(at.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        old = None
    why = stale(old, models, own) if old else "no proof"
    if old and not why:
        made = old.get("made")
        record = at.with_suffix(".jsonl")
        w = cast("int | None", old.get("window"))
        said = f"its session record {record} showed {shown(old)}; {windowed(w)}"
        return Proof(at, f"model {model} proved by {at} (made {made}): {said}", w)
    last, ran, record = probe(model, env, at.with_suffix(".jsonl"))
    rec: Record = {
        "model": model,
        "made": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "models_file": str(models),
        "models_digest": digest(models),
        "overlays": own.setting(),
        "session": record,
        "record": last,
    }
    route = (
        f"make the box's route serve {model} (provider {vendor} in {models}; "
        f"`pi --list-models {vendor}` lists the models Pi knows), or set one it serves in {source}"
    )
    if last is None:
        keep(at, None, None)
        why = f"one Pi run on it wrote no session record ({ran})"
        return f"model {model} not proved: {why}; fix: {route}"
    answered = last.get("stopReason") in ANSWERED
    same = (last.get("provider"), last.get("model")) == (vendor, mid)
    if answered and same:
        rec["window"] = window(model, env)
    note = keep(at, None, rec if answered and same else None)
    seen = f"its session record {record} showed {shown(rec)}"
    if not answered:
        return f"model {model} not proved: one Pi run on it got no answer, {seen}; fix: {route}"
    if not same:
        return (
            f"model {model} not proved: one Pi run on it answered as another, {seen}, not "
            f"provider {vendor}, model {mid}; fix: name in {source} the model as the route serves "
            f"it (`pi --list-models {vendor}`), or add id {mid} under provider {vendor} in {models}"
        )
    again = (
        ""
        if why == "no proof"
        else f" again ({why} the proof of {old.get('made') if old else None})"
    )
    kept = f"{at}, {note}" if note else str(at)
    w = cast("int | None", rec["window"])
    return Proof(at, f"model {model} proved now{again}: {seen}; {windowed(w)}; proof {kept}", w)
