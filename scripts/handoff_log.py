#!/usr/bin/env python3
"""Existing handoff JSONL encoding and line-isolated reading, using kit stdlib json."""

import json
from pathlib import Path
from typing import cast

import tomllib

# The identity fields every reader keys on (a line's kind and time, the agent's name, role, pane and
# Pi session id): a string wherever a line has one (quality #acceptance-edge-validated, #1131). A
# hand-written check: kit scripts stay stdlib-only, and the log's other fields are open per kind.
STRINGS = ("kind", "at", "name", "role", "pane", "session")


class MalformedLineError(ValueError):
    """A hand-off log line whose field has the wrong type: names the file, line number and field."""

    def __init__(self, path: Path, line: int, field: str, value: object) -> None:
        super().__init__(
            f"{path} line {line}: field {field} is {type(value).__name__}, not a string:"
            f" fix that line, then rerun"
        )


class UnreadLineError(MalformedLineError):
    """A hand-off log line that is no JSON object, met where the log must be read whole (a log that
    protects what it names): names the file and its line numbers."""

    def __init__(self, path: Path, lines: list[int]) -> None:
        ValueError.__init__(  # its own message, not its base's
            self,
            f"{path} line {', '.join(map(str, lines))}: not a JSON object, so whatever it names is"
            " unseen: fix or remove that line, then rerun",
        )


def encode(record: dict[str, object]) -> str:
    """Encode every field without imposing a handoff schema."""
    return json.dumps(record, ensure_ascii=False)


def lane_log(state: Path, pane: str) -> Path | None:
    """The hand-off log of the lane whose record in session STATE (octo-feather-state) names PANE
    its `supervisor`, or None (octo-feather-handoff, spawn --caller)."""
    records = sorted((state / "lanes").glob("*.toml"))
    lane = next((r for r in records if supervisor(r) == pane), None)
    return lane.with_suffix(".handoffs.jsonl") if lane is not None else None


def lane_logs(state: Path) -> list[Path]:
    """Every lane's hand-off log in session STATE: the open lanes' (lanes/*.handoffs.jsonl),
    then the archived ones' (lanes/archive/*.handoffs.jsonl), each by name."""
    lanes = state / "lanes"
    archived = sorted((lanes / "archive").glob("*.handoffs.jsonl"))
    return [*sorted(lanes.glob("*.handoffs.jsonl")), *archived]


# The lines that name an agent of the log's lane by its Pi session id (octo-feather-handoff spawn,
# herdr-close's parked and close lines).
AGENT_KINDS = ("spawn", "worker-spawn", "parked", "close")


def agent_lines(path: Path, *, whole: bool = False) -> list[dict[str, object]]:
    """The hand-off log at PATH's AGENT_KINDS lines that name a Pi session id (`session`, a
    non-empty string); none when it is absent. MalformedLineError as read_log; WHOLE (a log that
    protects what it names: an open lane's, the director's): UnreadLineError on any line that is
    no JSON object, else such a line is passed over (it only names fewer); OSError on a log not
    read."""
    if not path.exists():
        return []
    lines, bad = read_log(path)
    if whole and bad:
        raise UnreadLineError(path, bad)
    return [x for x in lines if x.get("kind") in AGENT_KINDS and x.get("session")]


def sessions(path: Path, pane: str | None = None, *, whole: bool = False) -> set[str]:
    """The Pi session ids the hand-off log at PATH names on its AGENT_KINDS lines (only those of
    PANE's lines, when given); none when it is absent. Errors and WHOLE as agent_lines."""
    return {
        cast("str", x["session"])
        for x in agent_lines(path, whole=whole)
        if pane is None or x.get("pane") == pane
    }


def supervisor(record: Path) -> object:
    """The lane RECORD's `supervisor`, or None when it is unreadable."""
    try:
        return tomllib.loads(record.read_text()).get("supervisor")
    except (OSError, tomllib.TOMLDecodeError):
        return None


def read_log(path: Path) -> tuple[list[dict[str, object]], list[int]]:
    """The hand-off log's JSON object lines, and numbers of lines that are not one;
    MalformedLineError on an object line whose STRINGS field is not a string."""
    lines: list[dict[str, object]] = []
    bad: list[int] = []
    for i, line in enumerate(path.read_bytes().splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            record = None
        if isinstance(record, dict):
            record = cast("dict[str, object]", record)
            for field in STRINGS:
                if field in record and not isinstance(record[field], str):
                    raise MalformedLineError(path, i, field, record[field])
            lines.append(record)
        else:
            bad.append(i)
    return lines, bad
