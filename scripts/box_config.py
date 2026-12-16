#!/usr/bin/env python3
"""The box's own config files: each optional, under ${XDG_CONFIG_HOME:-~/.config}/octo-feather,
outside the kit's tracked source, read at every use, so an edit takes effect with no commit. The
settings file box.toml (issue-lifecycle spec #lanes-start; lane_brake.py) and the role overlays
agents/<role>.md (roles spec #role-overlay; scripts/pi-role). One loader for both: where each file
lives (path), and its settings checked against its schema in the kit's schemas/ (fault). Since
neither file keeps a history, one logger for both (logged): each value changed since the last the
box's director log holds, one line appended there.

The schema check runs the kit's locked jsonschema in the kit's project environment
(kit_env.kit_python), as merge_ask.py checks gh's answers: this module stays standard library only
(AGENTS.md). How a command finds this module: the docstring of scripts/correction_lanes.py.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import TYPE_CHECKING, cast

from handoff_log import MalformedLineError, encode, read_log
from kit_env import KIT, kit_python

if TYPE_CHECKING:
    from collections.abc import Mapping

SCHEMAS = KIT / "schemas"
# VALIDATE prints the first error's setting as JSON, {key}, so a refusal names it; nothing when the
# settings hold.
VALIDATE = """import json, sys, jsonschema
schema = json.load(open(sys.argv[1], encoding="utf-8"))
v = jsonschema.validators.validator_for(schema)
v.check_schema(schema)
for e in v(schema).iter_errors(json.loads(sys.stdin.read())):
    path = list(e.absolute_path)
    key = path[0] if path else e.instance  # no path: propertyNames' error, its instance the name
    print(json.dumps({"key": key}))
    break
"""


def path(env: Mapping[str, str], name: str | Path) -> Path:
    """The box's config file NAME: ${XDG_CONFIG_HOME:-~/.config}/octo-feather/NAME."""
    base = env.get("XDG_CONFIG_HOME") or str(Path(env.get("HOME", "~")) / ".config")
    return Path(base).expanduser() / "octo-feather" / name


def logged(
    env: Mapping[str, str],
    mark: Mapping[str, str],
    values: Mapping[str, tuple[object, object]],
    file: Path,
    source: str,
) -> list[str]:
    """Each of VALUES (key to its value in the box's config FILE and its default) that differs from
    the last one the box's director log (${XDG_STATE_HOME:-~/.local/state}/octo-feather/
    DIRECTOR_LOG) holds for MARK's fields (kind, and any other naming whose value it is) and its
    key, else from its default: one line appended to that log, {at, **MARK, key, value, previous,
    file}. What is said of each, the change named with SOURCE (how a line names FILE), or why none
    was logged."""
    if not values:
        return []
    # Here, not at the top: correction_lanes' imports cost every pi-role launch tens of ms.
    from correction_lanes import DIRECTOR_LOG  # noqa: PLC0415

    base = env.get("XDG_STATE_HOME") or str(Path(env.get("HOME", "~")) / ".local" / "state")
    log = Path(base).expanduser() / "octo-feather" / DIRECTOR_LOG
    kind = mark["kind"]
    try:
        lines = read_log(log)[0] if log.is_file() else []
    except (OSError, ValueError, MalformedLineError) as e:
        return [f"{kind}s: changes not logged: {log} unread ({type(e).__name__}: {e})"]

    def shown(v: object) -> str:  # one line, 60 characters at most
        return "unset" if v is None else " ".join(str(v).split())[:60]

    said: list[str] = []
    for k, (now, default) in values.items():
        last = [
            x for x in lines if x.get("key") == k and all(x.get(f) == v for f, v in mark.items())
        ]
        previous = last[-1].get("value") if last else default
        if now == previous:
            continue
        at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        line = {"at": at, **mark, "key": k, "value": now, "previous": previous, "file": str(file)}
        change = f"{k} {shown(previous)} -> {shown(now)} ({source})"
        try:
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as f:
                f.write(encode(line) + "\n")
        except OSError as e:
            said.append(f"{kind} changed: {change}, not logged in {log} ({e.strerror or e})")
            continue
        said.append(f"{kind} changed: {change}, logged in {log}")
    return said


def fault(doc: str, schema: Path) -> tuple[str, bool] | None:
    """DOC, a config file's settings as JSON text, against SCHEMA: None when they hold; else the
    setting at fault (one the schema does not list, or one of the wrong kind or range), False; or
    why they could not be validated, True."""
    try:
        p = kit_python("-c", VALIDATE, str(schema), stdin=doc, capture=True)
    except OSError as e:
        return f"cannot run uv ({e})", True
    if p.returncode:
        return "; ".join(p.stderr.strip().splitlines())[:300] or f"exit {p.returncode}", True
    if not p.stdout.strip():
        return None
    e = cast("dict[str, object]", json.loads(p.stdout))  # VALIDATE's own line
    return str(e["key"]), False
