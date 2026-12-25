#!/usr/bin/env python3
"""Existing handoff JSONL encoding and line-isolated reading, using kit stdlib json."""

import json
import re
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


def encode(record: dict[str, object]) -> str:
    """Encode every field without imposing a handoff schema."""
    return json.dumps(record, ensure_ascii=False)


def lane_log(state: Path, pane: str) -> Path | None:
    """The hand-off log of the lane whose record in session STATE (octo-feather-state) names PANE
    its `supervisor`, or None (octo-feather-handoff, spawn --caller)."""
    records = sorted((state / "lanes").glob("*.toml"))
    lane = next((r for r in records if supervisor(r) == pane), None)
    return lane.with_suffix(".handoffs.jsonl") if lane is not None else None


def results_dir(log: Path) -> Path:
    """The result files' dir beside hand-off LOG: `<its stem>.results`."""
    return log.with_name(log.name.removesuffix(".handoffs.jsonl") + ".results")


# A result file's entry (octo-feather-handoff --help, report): its heading, then the line naming
# the review report's form it was kept under (lane_review.REPORT_FORMS; an entry kept before #1900
# has none), then the report.
HEADING = re.compile(r"^## \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ \S.* \(\S+\)$")
FORM_LINE = "<!-- octo-feather report form: {} -->"
FORM = re.compile(r"^<!-- octo-feather report form: (\S+) -->$")


def entry(heading: str, form: str, report: str) -> str:
    """A result file's entry for REPORT under HEADING, kept under FORM."""
    return f"{heading}\n{FORM_LINE.format(form)}\n\n{report.rstrip()}\n\n"


def entries(text: str) -> list[tuple[str, str, str]]:
    """Each entry of result file TEXT, in order: (the form it records, '' for none; the entry
    whole, heading on; its report alone)."""
    out: list[list[str]] = []
    for ln in text.split("\n"):
        if HEADING.match(ln):
            out.append([ln])
        elif out:
            out[-1].append(ln)
    found: list[tuple[str, str, str]] = []
    for lines in out:
        m = FORM.match(lines[1]) if len(lines) > 1 else None
        report = "\n".join(lines[2 if m else 1 :])
        found.append((m.group(1) if m else "", "\n".join(lines), report))
    return found


def lane_logs(state: Path) -> list[Path]:
    """Every lane's hand-off log in session STATE: the open lanes' (lanes/*.handoffs.jsonl),
    then the archived ones' (lanes/archive/*.handoffs.jsonl), each by name."""
    lanes = state / "lanes"
    archived = sorted((lanes / "archive").glob("*.handoffs.jsonl"))
    return [*sorted(lanes.glob("*.handoffs.jsonl")), *archived]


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
