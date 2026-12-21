#!/usr/bin/env python3
"""The box's own config files under ${XDG_CONFIG_HOME:-~/.config}/octo-feather (what each is and
when it is read: issue-lifecycle spec #lanes-start for box.toml, lane_brake.py; roles spec
#role-overlay for agents/<role>.md, scripts/pi-role). One loader for both: where each file lives
(path), and its settings checked against its schema in the kit's schemas/ (fault: settings a
caller parsed; from_yaml: a role overlay's frontmatter, parsed here first; box_setting: one
setting of box.toml, parsed here first, for scripts/pi-role). Since neither file
keeps a history, one logger for both (logged): each value changed since the last the box's
director log holds, one line appended there.

Both run the kit's locked jsonschema, and from_yaml the kit's locked PyYAML, in the kit's project
environment (kit_env.kit_python), as merge_ask.py checks gh's answers: this module stays standard
library only (AGENTS.md). How a command finds this module: the docstring of
scripts/correction_lanes.py.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, cast

import tomllib
from handoff_log import MalformedLineError, encode, read_log
from kit_env import KIT, kit_python

if TYPE_CHECKING:
    from collections.abc import Mapping

SCHEMAS = KIT / "schemas"
# The box's settings file (issue-lifecycle spec #lanes-start) and its schema: lane_brake.py reads
# the whole file for the lane start, box_setting one setting for any other reader.
BOX = "box.toml"
BOX_SCHEMA = SCHEMAS / "box-settings.schema.json"
# The schema check both scripts below end with: check(DOC, SCHEMA_PATH) is [the first error's
# setting], [] when the settings hold, so a setting that is itself None still fails.
CHECK = """import json, sys, jsonschema
def check(doc, schema_path):
    schema = json.load(open(schema_path, encoding="utf-8"))
    v = jsonschema.validators.validator_for(schema)
    v.check_schema(schema)
    for e in v(schema).iter_errors(doc):
        path = list(e.absolute_path)
        # no path: propertyNames' error, its instance the name
        return [path[0] if path else e.instance]
    return []
"""
# VALIDATE prints the first error's setting as JSON, {key}, so a refusal names it; nothing when the
# settings hold.
VALIDATE = (
    CHECK
    + """for key in check(json.loads(sys.stdin.read()), sys.argv[1]):
    print(json.dumps({"key": key}))
"""
)
# FROM_YAML reads stdin as one restricted YAML mapping: one block mapping of scalar keys to plain or
# quoted scalars, each key once, every scalar text (no implicit type: `off` stays "off", `null` and
# `3` stay text); no anchor, alias, tag, list, nested or flow mapping, block scalar or second
# document; comments and an empty text (no settings) allowed. It prints one JSON line:
# {syntax} where the text is no such mapping, {key, value} where the schema check fails, else
# {values}.
FROM_YAML = (
    CHECK
    + """import yaml
def say(**o):
    print(json.dumps(o, default=str))
    sys.exit(0)
class Strict(yaml.SafeLoader):
    yaml_implicit_resolvers = {}  # each plain scalar text, as a quoted one
def mapping(loader, node):
    keys = [loader.construct_object(k) for k, _ in node.value]
    twice = [k for k in keys if keys.count(k) > 1]
    if twice:
        why = f"key {twice[0]!r} set twice"
        raise yaml.MarkedYAMLError(problem=why, problem_mark=node.start_mark)
    return loader.construct_mapping(node)
Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
text = sys.stdin.read()
try:
    docs = depth = 0
    for ev in yaml.parse(text, Loader=Strict):
        if isinstance(ev, yaml.AliasEvent) or getattr(ev, "anchor", None):
            say(syntax="an anchor or alias")
        if getattr(ev, "tag", None):
            say(syntax=f"a tag ({ev.tag})")
        if isinstance(ev, yaml.SequenceStartEvent):
            say(syntax="a list")
        if isinstance(ev, yaml.MappingStartEvent):
            depth += 1
            if depth > 1 or ev.flow_style:
                say(syntax="a nested or flow mapping")
        if isinstance(ev, yaml.ScalarEvent) and ev.style in ("|", ">"):
            say(syntax="a block scalar")
        if isinstance(ev, yaml.DocumentStartEvent):
            docs += 1
            if docs > 1:
                say(syntax="a second document")
    doc = yaml.load(text, Loader=Strict)
except yaml.YAMLError as e:
    say(syntax=" ".join(str(e).split()))
doc = {} if doc is None else doc
if not isinstance(doc, dict):
    say(syntax="no `key: value` lines")
if not all(isinstance(k, str) and isinstance(v, str) for k, v in doc.items()):
    say(syntax="a key or value that is no text")
for key in check(doc, sys.argv[1]):
    say(key=key, value=doc.get(key))
say(values=doc)
"""
)


class Read(NamedTuple):
    """A config file's settings as from_yaml read them: VALUES when they hold; else the one fault,
    SYNTAX (why the text is no restricted YAML mapping), KEY (the setting the schema refuses: one
    it does not list, or one of the wrong kind or range) with its VALUE, or UNVALIDATED (why it
    could not be checked)."""

    values: dict[str, object]
    syntax: str = ""
    key: str = ""
    unvalidated: str = ""
    value: object = None


def path(env: Mapping[str, str], name: str | Path) -> Path:
    """The box's config file NAME: ${XDG_CONFIG_HOME:-~/.config}/octo-feather/NAME."""
    base = env.get("XDG_CONFIG_HOME") or str(Path(env.get("HOME", "~")) / ".config")
    return Path(base).expanduser() / "octo-feather" / name


def box_setting(env: Mapping[str, str], key: str) -> tuple[Path, object, str]:
    """The box's settings file (BOX) and its setting KEY, checked against BOX_SCHEMA alone (fault):
    its value (None where the file or the setting is absent) and ''; or None and why the file or
    the setting cannot be used, with the fix."""
    f = path(env, BOX)
    try:
        given = tomllib.loads(f.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return f, None, ""
    except (OSError, ValueError) as e:
        why = " ".join(str(e).split())[:200]
        return f, None, f"is no TOML settings file ({why}); fix: correct it, or remove it"
    if key not in given:
        return f, None, ""
    bad = fault(json.dumps({key: given[key]}, default=str), BOX_SCHEMA)
    if bad is None:
        return f, given[key], ""
    if bad[1]:
        return f, None, f"not validated ({bad[0]}); fix: run `just setup` in the kit"
    return (
        f,
        None,
        (
            f"{key} {' '.join(str(given[key]).split())[:60]!r} is not as {BOX_SCHEMA} lists it;"
            f" fix: set it as {KIT / 'box.template.toml'} shows, or remove it"
        ),
    )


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


def run(script: str, stdin: str, schema: Path) -> dict[str, object] | str:
    """SCRIPT's one JSON line on STDIN against SCHEMA, in the kit's environment ({} when it printed
    none), or why it could not run."""
    try:
        p = kit_python("-c", script, str(schema), stdin=stdin, capture=True)
    except OSError as e:
        return f"cannot run uv ({e})"
    if p.returncode:
        return "; ".join(p.stderr.strip().splitlines())[:300] or f"exit {p.returncode}"
    return cast("dict[str, object]", json.loads(p.stdout)) if p.stdout.strip() else {}


def fault(doc: str, schema: Path) -> tuple[str, bool] | None:
    """DOC, a config file's settings as JSON text, against SCHEMA: None when they hold; else the
    setting at fault (one the schema does not list, or one of the wrong kind or range), False; or
    why they could not be validated, True."""
    out = run(VALIDATE, doc, schema)
    if isinstance(out, str):
        return out, True
    return (str(out["key"]), False) if out else None


def from_yaml(text: str, schema: Path) -> Read:
    """TEXT, a config file's settings as one restricted YAML mapping (FROM_YAML), parsed by PyYAML
    and checked against SCHEMA (Read)."""
    out = run(FROM_YAML, text, schema)
    if isinstance(out, str):
        return Read({}, unvalidated=out)
    if "values" in out:
        return Read(cast("dict[str, object]", out["values"]))
    if "key" in out:
        return Read({}, key=str(out["key"]) or "(empty)", value=out.get("value"))
    return Read({}, syntax=str(out.get("syntax") or "no answer"))
