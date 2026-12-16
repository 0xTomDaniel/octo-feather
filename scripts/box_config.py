#!/usr/bin/env python3
"""The box's own config files: each optional, under ${XDG_CONFIG_HOME:-~/.config}/octo-feather,
outside the kit's tracked source, read at every use, so an edit takes effect with no commit. The
settings file box.toml (issue-lifecycle spec #lanes-start; lane_brake.py) and the role overlays
agents/<role>.md (roles spec #role-overlay; scripts/pi-role). One loader for both: where each file
lives (path), and its settings checked against its schema in the kit's schemas/ (fault).

The schema check runs the kit's locked jsonschema in the kit's project environment
(kit_env.kit_python), as merge_ask.py checks gh's answers: this module stays standard library only
(AGENTS.md). How a command finds this module: the docstring of scripts/correction_lanes.py.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, cast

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
