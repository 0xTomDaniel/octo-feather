"""The kit tests' one validated reader of JSON another tool wrote, which a scenario reads (quality
spec #acceptance-edge-validated, #edge-validation-practice): parsed by json, validated once at
the edge by the kit's pinned jsonschema (pyproject.toml, uv.lock) against a strict schema,
failing with the field it rejects, then typed; code past it takes the typed value.

  valid(text, schema, what)    TEXT's JSON once SCHEMA holds for it
  first_request(log, who)      the first request a real Pi sent the testkit's model provider
                               (provider.py --log LOG), a PiRequest; LOG then emptied
  session(path, who)           the entries of a Pi session file a real Pi wrote, SessionEntry each

A scenario run as its file's command by a python3 without jsonschema re-runs itself in the kit's
locked environment (scripts/kit_env.py), as testkit/capture.py does."""

from __future__ import annotations

import json
import os
import sys
from typing import TYPE_CHECKING, NamedTuple, NotRequired, TypedDict, cast

from kit_env import kit_python

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

REEXEC = "OCTO_FEATHER_EDGE_KIT_ENV"
try:
    import jsonschema
except ImportError:
    if os.environ.get(REEXEC):
        sys.exit("testkit.edge: jsonschema not importable in the kit's environment: uv sync")
    sys.exit(kit_python(sys.argv[0], *sys.argv[1:], env={**os.environ, REEXEC: "1"}).returncode)


def valid(text: str, schema: Mapping[str, object], what: str) -> object:
    """TEXT's JSON once SCHEMA holds for it; else fails naming WHAT and the failing field."""
    doc: object = json.loads(text)
    try:
        jsonschema.validate(doc, schema)
    except jsonschema.ValidationError as e:
        at = ".".join(map(str, e.absolute_path)) or "the document"
        msg = f"{what}: {at}: {e.message}"
        raise AssertionError(msg) from e
    return doc


# A chat completions request body as Pi at the kit's pin (pi-version) sends it on its first turn
# (api openai-completions): every field it sends, unknown ones refused; the first message the
# system prompt (role system or developer), its content a string or text parts.
TEXT_PART = {
    "type": "object",
    "required": ["type", "text"],
    "additionalProperties": False,
    "properties": {"type": {"const": "text"}, "text": {"type": "string"}},
}
MESSAGE = {
    "type": "object",
    "required": ["role", "content"],
    "additionalProperties": False,
    "properties": {
        "role": {"enum": ["system", "developer", "user"]},
        "content": {"anyOf": [{"type": "string"}, {"type": "array", "items": TEXT_PART}]},
    },
}
TOOL = {
    "type": "object",
    "required": ["type", "function"],
    "additionalProperties": False,
    "properties": {
        "type": {"const": "function"},
        "function": {
            "type": "object",
            "required": ["name", "description", "parameters"],
            "additionalProperties": False,
            "properties": {
                "name": {"type": "string"},
                "description": {"type": "string"},
                "parameters": {"type": "object"},
            },
        },
    },
}
REQUEST = {
    "type": "object",
    "required": ["model", "messages", "stream"],
    "additionalProperties": False,
    "properties": {
        "model": {"type": "string"},
        "messages": {
            "type": "array",
            "minItems": 1,
            "items": MESSAGE,
            # items holds past prefixItems only (draft 2020-12): the first, a MESSAGE too.
            "prefixItems": [
                {"allOf": [MESSAGE, {"properties": {"role": {"enum": ["system", "developer"]}}}]}
            ],
        },
        "stream": {"type": "boolean"},
        "stream_options": {
            "type": "object",
            "additionalProperties": False,
            "properties": {"include_usage": {"type": "boolean"}},
        },
        "store": {"type": "boolean"},
        "max_completion_tokens": {"type": "integer"},
        "tools": {"type": "array", "items": TOOL},
        "reasoning_effort": {"type": "string"},
    },
}


class _Part(TypedDict):
    text: str


class _Message(TypedDict):
    content: str | list[_Part]


class _Function(TypedDict):
    name: str


class _Tool(TypedDict):
    function: _Function


class _Request(TypedDict):
    """REQUEST's fields read, as validated."""

    model: str
    messages: list[_Message]
    tools: NotRequired[list[_Tool]]
    reasoning_effort: NotRequired[str]


class PiRequest(NamedTuple):
    """A Pi request's fields a scenario compares."""

    model: str
    thinking: str  # its reasoning_effort, "" where Pi sent none
    tools: tuple[str, ...]  # each tool's name, as sent
    system: str  # the first message's text: the system prompt


def first_request(log: Path, who: str) -> PiRequest:
    """The first request LOG holds, WHO's, validated; then LOG emptied for the next."""
    lines = log.read_text().splitlines() if log.exists() else []
    assert lines, f"{who}: the provider saw no request"
    log.write_text("")
    req = cast("_Request", valid(lines[0], REQUEST, f"{who}: first request"))
    c = req["messages"][0]["content"]
    return PiRequest(
        req["model"],
        req.get("reasoning_effort", ""),
        tuple(t["function"]["name"] for t in req.get("tools", [])),
        c if isinstance(c, str) else "".join(p["text"] for p in c),
    )


# A Pi session file's entries as Pi at the kit's pin (pi-version) writes them, one JSON object a
# line: each entry type's fields, unknown ones refused; a message's role and every field Pi
# writes on a message of that version (system, user, assistant, tool result).
_ID = {"type": "string", "minLength": 1}
_PARENT = {"type": ["string", "null"]}
_ENTRY_MESSAGE = {
    "type": "object",
    "required": ["role", "content", "timestamp"],
    "additionalProperties": False,
    "properties": {
        "role": {"enum": ["system", "user", "assistant", "toolResult"]},
        **{
            k: {}
            for k in (
                "content", "timestamp", "sections", "toolsAdded", "api", "durationMs", "model",
                "provider", "rawStopReason", "responseId", "responseModel", "stopReason",
                "thinkingLevel", "usage", "errorMessage", "details", "isError", "toolCallId",
                "toolName",
            )
        },
    },
}  # fmt: skip


def _entry(kind: str, fields: dict[str, object]) -> dict[str, object]:
    """One entry type's schema: TYPE, its id, parentId and timestamp, and FIELDS, all required."""
    props = {
        "type": {"const": kind},
        "id": _ID,
        "parentId": _PARENT,
        "timestamp": {"type": "string"},
    }
    return {
        "type": "object",
        "required": [*props, *fields],
        "additionalProperties": False,
        "properties": props | fields,
    }


SESSION_ENTRY = {
    "oneOf": [
        {
            "type": "object",
            "required": ["type", "id", "timestamp", "version", "cwd"],
            "additionalProperties": False,
            "properties": {
                "type": {"const": "session"},
                "id": _ID,
                "timestamp": {"type": "string"},
                "version": {"type": "integer"},
                "cwd": {"type": "string"},
            },
        },
        _entry("model_change", {"provider": {"type": "string"}, "modelId": {"type": "string"}}),
        _entry("thinking_level_change", {"thinkingLevel": {"type": "string"}}),
        _entry("message", {"message": _ENTRY_MESSAGE}),
        _entry(
            "compaction",
            {
                "summary": {"type": "string"},
                "firstKeptEntryId": _ID,
                "tokensBefore": {"type": "integer"},
                "fromHook": {"type": "boolean"},
                "systemMessage": {},
                "usage": {"type": "object"},
            },
        ),
    ]
}


class _EntryMessage(TypedDict):
    role: str


class _Entry(TypedDict):
    """SESSION_ENTRY's fields read, as validated."""

    type: str
    id: str
    message: NotRequired[_EntryMessage]
    summary: NotRequired[str]
    firstKeptEntryId: NotRequired[str]


class SessionEntry(NamedTuple):
    """A Pi session entry's fields a scenario reads, as validated: its type and id; a message's
    role, else ""; a compaction's summary and first kept entry, else ""."""

    kind: str
    id: str
    role: str
    summary: str
    first_kept: str


def session(path: Path, who: str) -> list[SessionEntry]:
    """The entries of the Pi session file at PATH, WHO's, each validated against SESSION_ENTRY."""
    out: list[SessionEntry] = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        e = cast("_Entry", valid(line, SESSION_ENTRY, f"{who}: {path.name} line {n}"))
        out.append(
            SessionEntry(
                e["type"],
                e["id"],
                e["message"]["role"] if "message" in e else "",
                e.get("summary", ""),
                e.get("firstKeptEntryId", ""),
            )
        )
    return out
