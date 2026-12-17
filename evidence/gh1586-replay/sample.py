#!/usr/bin/env python3
"""sample.py: the seeded replay of 80 past blocking code-review findings (ticket #1592; the sample rule:
#1586 issuecomment-7488249176). Rerun: python3 evidence/gh1586-replay/sample.py (from anywhere).

Population: every hand-off log line with `kind: finding`, `source: code-review`, `blocking: true`, in
$(octo-feather-state)/lanes/*.handoffs.jsonl and lanes/archive/*.handoffs.jsonl, of lanes whose results folder
(<lane>.results beside the log) holds a review report, ordered by (log file name, line number). A review report is
one section of a results file: from a `## <at> <name> (code-reviewer)` header line to the next `## <at> <name>
(<role>)` header (a resumed reviewer appends one more). Frozen at UNTIL (sample.labels.json `until`, the draw's
time): a line or a report dated after it is not counted, so the logs growing after the draw change nothing.
Draw: random.Random(1586).sample(population, 80). The script prints the population size and the 80 (log, line)
pairs.

Match: a drawn finding's report is the latest review report of its lane dated at or before the finding line whose
text holds the finding's class verbatim (the supervisor logs each finding from the report it consumed, seconds
after it). None: unmatched, listed, never guessed. The label's `report` must name the matched report.

Labels (sample.labels.json `findings`, by `<log name>:<line>`): the `Finding:` line the reviewer would have declared
(issue-lifecycle #lanes-review-findings), from the report's own words; each from/planted/flow/severe/seen value
backed by verbatim quotes the script finds in the report (text compared with em and en dashes as `-` and home
paths as check-home-paths writes them, as the copies are kept). Each is written to sample/<lane>-<line>.md (the
report, the marker, the Finding line) and read by `scripts/octo-feather-lane fields`; a Finding error but a
recover block's want of a seen link (counted, #1590) refuses.

Later failure, for each would-be note (class C, finding line at T): (a) a correction issue of this repo for C
created after T: an issue whose title starts with the correction lanes' marker `[correction-lane C]`
(scripts/correction_lanes.py MARK), read from corrections.json (`gh issue list --repo 0xTomDaniel/octo-feather
--state all --search "correction-lane in:title" --limit 1000 --json number,title,createdAt`, kept beside this
file; --refresh reruns it); (b) a later blocking code-review finding line of class C (dated after T, not after
UNTIL, in its lane or any other) whose report shows it as kind test or links a state seen for real: each such
line is labelled in sample.labels.json `later` (its report, kind, seen; quote-backed), and the script refuses
one unlabelled. Writes sample.md. Exit 0, or 1 naming the first refusal.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SEED, DRAW = 1586, 80
MARK = "<!-- gh1592 sample: the reviewer's finding as a Finding line (sample.labels.json) -->"
QUOTED = ("from", "planted", "flow", "severe", "seen")
B1 = "asks `fix: recover` with no `seen: <url>`"  # verdict's refusal of a recover block with no seen link
HEADER = re.compile(r"^## (\S+) (\S+) \((\S+)\)$", re.MULTILINE)
DASHES = str.maketrans({"\u2014": "-", "\u2013": "-"})
HOME = re.compile(r"/home/[^/\s]+")
STATE = re.compile(r"/home/[^/\s]+/\.local/state/octo-feather\b")
CORRECTION = re.compile(r"^\[correction-lane (\S+)\]")
GH_LIST = [
    "gh",
    "issue",
    "list",
    "--repo",
    "0xTomDaniel/octo-feather",
    "--state",
    "all",
    "--search",
    "correction-lane in:title",
    "--limit",
    "1000",
    "--json",
    "number,title,createdAt",
]


def when(s: object) -> dt.datetime | None:
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def normal(text: str) -> str:
    """TEXT as kept and compared: dashes as `-`, home paths as check-home-paths writes them."""
    return HOME.sub("~", STATE.sub("$(octo-feather-state)", text.translate(DASHES)))


@dataclass(frozen=True)
class Line:
    log: str  # the log file's name
    n: int  # its line number
    lane: str
    at: dt.datetime
    cls: str
    summary: str

    @property
    def key(self) -> str:
        return f"{self.log}:{self.n}"


@dataclass(frozen=True)
class Report:
    rid: str  # <results file's first 8 characters>@<section header's at>
    at: dt.datetime
    text: str


def state_dir() -> Path:
    out = subprocess.run(
        [str(ROOT / "scripts" / "octo-feather-state")], capture_output=True, text=True, check=True
    )
    return Path(out.stdout.strip())


def reports(log: Path, until: dt.datetime) -> list[Report]:
    """The review reports of LOG's lane dated at or before UNTIL, oldest first."""
    found: list[Report] = []
    for p in sorted(log.with_name(log.name.replace(".handoffs.jsonl", ".results")).glob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        heads = list(HEADER.finditer(text))
        for i, h in enumerate(heads):
            at = when(h.group(1))
            if h.group(3) == "code-reviewer" and at is not None and at <= until:
                end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
                found.append(Report(f"{p.name[:8]}@{h.group(1)}", at, text[h.start() : end]))
    return sorted(found, key=lambda r: r.at)


def blocking_lines(log: Path, until: dt.datetime) -> list[Line]:
    """LOG's blocking code-review finding lines dated at or before UNTIL."""
    out: list[Line] = []
    for n, raw in enumerate(log.read_bytes().splitlines(), 1):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        if not (
            isinstance(d, dict)
            and d.get("kind") == "finding"
            and d.get("source") == "code-review"
            and d.get("blocking") is True
        ):
            continue
        at = when(d.get("at"))
        if at is None or at > until:
            continue
        out.append(
            Line(
                log.name,
                n,
                log.name.removesuffix(".handoffs.jsonl"),
                at,
                str(d.get("class")),
                str(d.get("summary") or ""),
            )
        )
    return out


def logs(state: Path) -> list[Path]:
    lanes = state / "lanes"
    return sorted(
        [*lanes.glob("*.handoffs.jsonl"), *lanes.glob("archive/*.handoffs.jsonl")],
        key=lambda p: p.name,
    )


def population(state: Path, until: dt.datetime) -> tuple[list[Line], dict[str, list[Report]]]:
    pop: list[Line] = []
    by_lane: dict[str, list[Report]] = {}
    for log in logs(state):
        rs = reports(log, until)
        if rs:
            by_lane[log.name] = rs
            pop += blocking_lines(log, until)
    return sorted(pop, key=lambda x: (x.log, x.n)), by_lane


def match(f: Line, rs: list[Report]) -> Report | None:
    found = [r for r in rs if r.at <= f.at and f.cls in r.text]
    return found[-1] if found else None


def refuse(why: str) -> None:
    sys.exit(f"sample: {why}")


def fields_of(path: Path) -> dict[str, object]:
    r = subprocess.run(
        [str(ROOT / "scripts" / "octo-feather-lane"), "fields", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode:
        refuse(f"octo-feather-lane fields {path} exited {r.returncode}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def entries(label: dict[str, object]) -> list[dict[str, object]]:
    """A label's Finding lines with their quotes: one, or several when the log line summarizes several blocks."""
    if "findings" in label:
        return list(label["findings"])  # type: ignore[arg-type]
    return [{k: v for k, v in label.items() if k in ("finding", "quotes")}]


def quoted(key: str, text: str, e: dict[str, object]) -> str:
    """E's Finding line, each from/planted/flow/severe/seen value backed by quotes found in TEXT (normal form)."""
    line = str(e["finding"])
    vals = {k.strip(): v.strip() for k, _, v in (p.partition(":") for p in line.split("|")[1:])}
    quotes = e.get("quotes") or {}
    assert isinstance(quotes, dict)
    for f in QUOTED:
        if f not in vals or vals[f].lower() == "none":  # planted: none sets nothing by hand
            continue
        said = quotes.get(f) or []
        if not said:
            refuse(f"{key} `{line}`: {f}: has no quote from the report")
        for q in said:
            if normal(q) not in text:
                refuse(f"{key} {f}: quote not in the report: {q!r}")
    return line


def quote_block(text: str) -> str:
    """TEXT as one Markdown blockquote: the verdict reader reads no line inside it (its own Finding lines too)."""
    return "".join(f"> {ln}".rstrip() + "\n" for ln in text.rstrip("\n").split("\n"))


def later_failures(
    note: Line,
    f: dict[str, object],
    pop_all: list[Line],
    corrections: list[dict[str, str]],
    later: dict[str, dict[str, object]],
    texts: dict[str, str],
) -> tuple[list[str], list[str]]:
    """(each later failure of would-be note F, logged as NOTE: named, then each later line of its class examined;
    each candidate line refused for want of a label)."""
    cls, found, missing, seen_lines = str(f["class"]), [], [], []
    for c in corrections:
        m = CORRECTION.match(c["title"])
        at = when(c["createdAt"])
        if m and m.group(1) == cls and at is not None and at > note.at:
            found.append(f"correction issue #{c['number']} `{c['title']}` filed {c['createdAt']}")
    for x in pop_all:
        if x.cls != cls or x.at <= note.at:
            continue
        lab = later.get(x.key)
        if lab is None:
            missing.append(x.key)
            continue
        seen_lines.append(f"{x.key} ({lab.get('kind')}{', seen' if lab.get('seen') else ''})")
        for q in lab.get("quotes") or []:  # type: ignore[union-attr]
            if normal(str(q)) not in texts.get(str(lab.get("report")), ""):
                refuse(f"later {x.key}: quote not in its report {lab.get('report')}: {q!r}")
        if lab.get("kind") == "test" or lab.get("seen"):
            what = "kind test" if lab.get("kind") == "test" else f"seen {lab['seen']}"
            found.append(f"later blocking finding {x.key} ({x.at:%Y-%m-%dT%H:%M:%SZ}, {what})")
    return found, missing, seen_lines


def main() -> int:  # noqa: C901, PLR0912, PLR0915  one pass, in the order the docstring states
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument(
        "--state", type=Path, help="the session state dir (default: octo-feather-state's)"
    )
    ap.add_argument(
        "--refresh", action="store_true", help="rerun the gh issue list into corrections.json"
    )
    ap.add_argument(
        "--dump", type=Path, help="write each drawn finding's matched report here (reading notes)"
    )
    args = ap.parse_args()
    state = args.state or state_dir()
    labels = json.loads((HERE / "sample.labels.json").read_text())
    until = when(labels["until"])
    assert until is not None
    pop, by_lane = population(state, until)
    drawn = random.Random(SEED).sample(pop, DRAW)
    print(f"sample: population {len(pop)} (until {labels['until']}); drawn {DRAW}:")
    print(" ".join(f"({x.log}, {x.n})" for x in drawn))
    matched = {x.key: match(x, by_lane[x.log]) for x in drawn}
    if args.dump:
        args.dump.mkdir(parents=True, exist_ok=True)
        for x in drawn:
            r = matched[x.key]
            head = f"# {x.key} {x.at:%Y-%m-%dT%H:%M:%SZ} class {x.cls}\n# summary: {x.summary}\n"
            head += f"# report: {r.rid if r else 'UNMATCHED'}\n\n"
            (args.dump / f"{x.lane}-{x.n}.md").write_text(head + (normal(r.text) if r else ""))
        return 0
    if args.refresh:
        out = subprocess.run(GH_LIST, capture_output=True, text=True, check=True).stdout
        issues = sorted(json.loads(out), key=lambda c: c["number"])
        (HERE / "corrections.json").write_text(
            json.dumps(issues, indent=1, ensure_ascii=False) + "\n"
        )
    corrections = json.loads((HERE / "corrections.json").read_text())
    found: dict[str, dict[str, object]] = labels["findings"]
    if extra := sorted(set(found) - {x.key for x in drawn}):
        refuse(f"labels for lines not drawn: {', '.join(extra)}")
    out_dir = HERE / "sample"
    out_dir.mkdir(exist_ok=True)
    rows: list[tuple[Line, str, list[dict[str, object]], list[str]]] = []
    unmatched: list[Line] = []
    texts: dict[str, str] = {}
    for x in drawn:
        r = matched[x.key]
        if r is None:
            if x.key in found:
                refuse(f"{x.key} is labelled but matches no review report")
            unmatched.append(x)
            continue
        lab = found.get(x.key)
        if lab is None:
            refuse(f"{x.key} (class {x.cls}, report {r.rid}) has no label")
        if lab.get("report") != r.rid:
            refuse(f"{x.key}: the label names report {lab.get('report')}, the match is {r.rid}")
        text = normal(r.text)
        texts[r.rid] = text
        lines = [quoted(x.key, text, e) for e in entries(lab)]
        path = out_dir / f"{x.lane}-{x.n}.md"
        path.write_text(
            f"Hand-off log line {x.key} (class {x.cls}), its report {r.rid}, quoted:\n\n"
            + quote_block(text)
            + f"\n{MARK}\n"
            + "".join(f"{ln}\n" for ln in lines)
        )
        got = fields_of(path)["Finding"]
        assert isinstance(got, dict)
        if other := [e for e in got["errors"] if B1 not in e]:
            refuse(f"{path}: {other[0]}")
        if len(got["lines"]) != len(lines):
            refuse(
                f"{path}: fields read {len(got['lines'])} Finding lines, the label gives {len(lines)}"
            )
        rows.append(
            (x, r.rid, got["lines"], [*got["severe"], *("B1: " + e for e in got["errors"])])
        )
    # later failures of each would-be note
    pop_all = sorted(
        (ln for log in logs(state) for ln in blocking_lines(log, until)), key=lambda y: (y.log, y.n)
    )
    later: dict[str, dict[str, object]] = labels.get("later", {})
    texts = {r.rid: normal(r.text) for rs in by_lane.values() for r in rs}
    failures: dict[str, list[str]] = {}
    looked: dict[str, list[str]] = {}
    for x, _, fs, _ in rows:
        for f in fs:
            if f["would_be_note"]:
                got, missing, examined = later_failures(x, f, pop_all, corrections, later, texts)
                if missing:
                    refuse(
                        f"{x.key}'s would-be note ({f['class']}): later blocking lines with no `later` label: "
                        + ", ".join(missing)
                    )
                failures[f"{x.key} {f['class']}"] = got
                looked[f"{x.key} {f['class']}"] = examined
    (HERE / "sample.md").write_text(
        summary(len(pop), labels["until"], drawn, unmatched, rows, failures, looked)
    )
    blocks = sum(len(fs) for _, _, fs, _ in rows)
    notes = sum(1 for _, _, fs, _ in rows for f in fs if f["would_be_note"])
    print(
        f"sample: {len(rows)} matched, {len(unmatched)} unmatched, {blocks} blocks, {notes} would be notes, "
        f"{sum(len(v) for v in failures.values())} later failures: {HERE / 'sample.md'}"
    )
    return 0


def summary(
    size: int,
    until: str,
    drawn: list[Line],
    unmatched: list[Line],
    rows: list[tuple[Line, str, list[dict[str, object]], list[str]]],
    failures: dict[str, list[str]],
    looked: dict[str, list[str]],
) -> str:
    blocks = [(x, rid, f) for x, rid, fs, _ in rows for f in fs]
    notes = [(x, f) for x, _, f in blocks if f["would_be_note"]]
    severe = [(x, f) for x, _, f in blocks if f["severe"]]
    recover = [(x, f) for x, _, f in blocks if f["fix"] == "recover"]
    by_kind = Counter(str(f["kind"]) for _, _, f in blocks)
    note_class = Counter(str(f["class"]) for _, f in notes)
    hits = {k: v for k, v in failures.items() if v}
    out = [
        "# gh1586 sample replay: 80 blocking code-review findings (#1592)",
        "",
        "Written by `python3 evidence/gh1586-replay/sample.py` (its docstring: population, draw, match, labels, "
        "later failures). The labels (sample.labels.json) are the reviewer's declaration replayed from the report's "
        "own words (ADR 0008 rung 3, class declaration), every from/planted/flow/severe/seen value backed by a "
        "verbatim quote the script found; each read by `scripts/octo-feather-lane fields` from sample/<lane>-<line>.md.",
        "",
        "Rerun: `python3 evidence/gh1586-replay/sample.py` (reads the session state; `--refresh` reruns the "
        "correction issues' gh list). The population is frozen at the draw's time so the growing logs change "
        "nothing; that cut is the one thing beside the ticket's rule.",
        "",
        "Match: a drawn line's report is the latest review report (a `(code-reviewer)` section of the lane's results "
        "folder) dated at or before the line whose text holds the line's class verbatim. Correction issues: "
        '`gh issue list --search "correction-lane in:title"` filtered to titles starting with the correction '
        "lanes' marker `[correction-lane <class>]` (scripts/correction_lanes.py MARK), kept in corrections.json.",
        "",
        f"- Population: {size} lines (frozen at {until}).",
        f"- Drawn: {len(drawn)} (random.Random({SEED}).sample; the pairs below).",
        f"- Matched to a review report: {len(rows)}; unmatched: {len(unmatched)} (listed below).",
        f"- Blocks: {len(blocks)} Finding lines from the {len(rows)} matched lines (a log line summarizing several "
        f"blocks of its report carries each); by kind: "
        + ", ".join(f"{k} {n}" for k, n in sorted(by_kind.items()))
        + ".",
        f"- Would-be notes: {len(notes)} of {len(blocks)} blocks; by class: "
        + (", ".join(f"{c} {n}" for c, n in sorted(note_class.items())) or "none")
        + ".",
        f"- Severe (data-loss or security; blocks, never notes, told to the owner): {len(severe)}.",
        f"- Recover asks (`fix: recover`; verdict refuses one with no seen link, #1590): {len(recover)}.",
        f"- Later-failure matches: {sum(len(v) for v in hits.values())} "
        f"(for {len(hits)} of {len(notes)} would-be notes).",
        "",
        "## Later failures of each would-be note",
        "",
        "A correction issue of the note's class filed after it (corrections.json), or a later blocking code-review "
        "finding of its class in any lane whose report shows it as kind test or linking a state seen for real "
        "(sample.labels.json `later`).",
        "",
    ]
    for k, v in failures.items():
        out.append(
            f"- {k}: "
            + ("; ".join(v) if v else "none")
            + f" (later blocking lines of its class examined: {', '.join(looked[k]) or 'none'})"
        )
    out += [
        "",
        "## Each block",
        "",
        "| log line | report | class | kind | at | label |",
        "|---|---|---|---|---|---|",
    ]
    for x, rid, f in blocks:
        label = f"would be note: {f['would_be_note']}" if f["would_be_note"] else "block"
        if f["severe"]:
            label = f"block, severe {f['severe']} (fix: {f['fix']})"
        elif f["fix"] == "recover":
            label += " (fix: recover, no seen link: verdict refuses it, B1)"
        out.append(f"| {x.key} | {rid} | {f['class']} | {f['kind']} | `{f['at']}` | {label} |")
    out += [
        "",
        "## Unmatched (no review report of the lane, dated at or before the line, holds its class)",
        "",
    ]
    out += [f"- {x.key} ({x.at:%Y-%m-%dT%H:%M:%SZ}, class {x.cls}): {x.summary}" for x in unmatched]
    out += ["", "## The draw", "", " ".join(f"({x.log}, {x.n})" for x in drawn)]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    sys.exit(main())
