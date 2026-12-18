#!/usr/bin/env python3
"""replay.py: the gh1459 shadow replay (ticket #1588; design #1586 issuecomment-7488228960, section C).

Reads gh1459.labels.json beside this file: per blocking code-review report of lane gh1459 (its result file's
first 8 characters), each blocking finding as the `Finding:` line its reviewer would have declared, and for each
`from:`, `planted:`, `flow:` and `severe:` value one or more verbatim quotes from the original report. For each report it

  1. reads the original: SOURCE/<id>-*.md (default $(octo-feather-state)/lanes/gh1459.results), else, when SOURCE
     is absent, the original part of the committed gh1459/<id>.md (the text before the replay marker);
  2. refuses a from/planted/flow/severe value with no quote, and a quote not found verbatim in the original;
  3. writes gh1459/<id>.md: the original, the marker, then its Finding lines, absolute home paths written as the
     kit writes them (check-home-paths): $(octo-feather-state)/... for the state dir, ~/... for any other;
  4. runs `scripts/octo-feather-lane fields` on it (the parser `verdict` uses) and refuses a Finding error (but
     B1's, a recover block with no seen link, which it counts: #1590), a verdict other than blocking, or a line
     count other than the labels';

then writes gh1459.md: blocks and would-be notes in total, by report and by class, each block's label, and B1's
refusals. B2, the round count, is `verdict`'s on posted rounds: gh1459.precondition.md (its own header).
Exit 0, or 1 naming the first refusal (a refused quote writes nothing). Run from anywhere: python3 replay.py.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LANE = "gh1459"
MARK = "<!-- gh1586 replay: the reviewer's findings as Finding lines (gh1459.labels.json) -->"
QUOTED = ("from", "planted", "flow", "severe")
B1 = "asks `fix: recover` with no `seen: <url>`"  # verdict's refusal of a recover block with no seen link
HOME = re.compile(r"/home/[^/\s]+")
STATE = re.compile(r"/home/[^/\s]+/\.local/state/octo-feather\b")


def default_source() -> Path:
    state = subprocess.run(
        [str(ROOT / "scripts" / "octo-feather-state")], capture_output=True, text=True, check=True
    ).stdout.strip()
    return Path(state) / "lanes" / f"{LANE}.results"


def original(rid: str, source: Path) -> str:
    """Report RID as its reviewer wrote it."""
    if source.is_dir():
        found = sorted(source.glob(f"{rid}-*.md"))
        if len(found) != 1:
            sys.exit(f"replay: {len(found)} files {source}/{rid}-*.md; want one")
        return found[0].read_text()
    committed = HERE / LANE / f"{rid}.md"
    if not committed.is_file():
        sys.exit(
            f"replay: no {source} and no {committed}: pass --source with the lane's results dir"
        )
    return committed.read_text().split(f"\n{MARK}\n", 1)[0]  # as written: text, then its tail


def checked(rid: str, text: str, finding: dict[str, object]) -> str:
    """FINDING's line, its from/planted/flow/severe values each backed by a quote found in TEXT."""
    line = str(finding["finding"])
    quotes = finding.get("quotes") or {}
    assert isinstance(quotes, dict)
    fields = dict(
        (k.strip(), v.strip()) for k, _, v in (p.partition(":") for p in line.split("|")[1:])
    )
    for field in QUOTED:
        if field not in fields:
            continue
        said = quotes.get(field) or []
        if not said:
            sys.exit(f"replay: {rid} `{line}`: {field}: has no quote from the report")
        for q in said:
            if q not in text:
                sys.exit(f"replay: {rid} {field}: quote not in the original report: {q!r}")
    return line


def fields(path: Path) -> dict[str, object]:
    r = subprocess.run(
        [str(ROOT / "scripts" / "octo-feather-lane"), "fields", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode:
        sys.exit(
            f"replay: octo-feather-lane fields {path} exited {r.returncode}: {r.stderr.strip()}"
        )
    return json.loads(r.stdout)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--source", type=Path, help="the lane's results dir (default: the state dir's)")
    args = ap.parse_args()
    source = args.source or default_source()
    labels = json.loads((HERE / f"{LANE}.labels.json").read_text())
    texts: dict[str, str] = {}
    for rid, found in labels["reports"].items():
        text = original(rid, source)
        lines = [checked(rid, text, f) for f in found]
        tail = "" if text.endswith("\n") else "\n"
        text = HOME.sub("~", STATE.sub("$(octo-feather-state)", text))
        texts[rid] = f"{text}{tail}\n{MARK}\n" + "".join(f"{ln}\n" for ln in lines)
    (HERE / LANE).mkdir(exist_ok=True)
    rows = []
    for rid, text in texts.items():
        path = HERE / LANE / f"{rid}.md"
        path.write_text(text)
        got = fields(path)
        fnd = got["Finding"]
        assert isinstance(fnd, dict)
        if other := [e for e in fnd["errors"] if B1 not in e]:
            sys.exit(f"replay: {path}: {other[0]}")
        if got["fields"].get("Verdict") != ["blocking"]:  # type: ignore[union-attr]
            sys.exit(f"replay: {path} is not one `Verdict: blocking` report")
        if len(fnd["lines"]) != len(labels["reports"][rid]):
            sys.exit(
                f"replay: {path}: fields read {len(fnd['lines'])} Finding lines, labels give "
                f"{len(labels['reports'][rid])}"
            )
        rows.append((rid, fnd["lines"], fnd["shadow"], fnd["severe"], fnd["errors"]))
    (HERE / f"{LANE}.md").write_text(summary(rows, source))
    blocks = sum(len([f for f in ls if f["mark"] == "block"]) for _, ls, *_ in rows)
    notes = sum(len([f for f in ls if f["would_be_note"]]) for _, ls, *_ in rows)
    print(f"replay: {len(rows)} reports, {blocks} blocks, {notes} would be notes: {HERE / LANE}.md")
    return 0


def told(f: dict[str, str | None], lines: list[str]) -> bool:
    """Whether block F has a `Severe unreachable:` line among LINES (fields' Finding.severe)."""
    key = f"Severe unreachable: {f['class']} | at: {f['at']} | from: {f['from']} | severe: {f['severe']} |"
    return any(x.startswith(key) for x in lines)


def summary(
    rows: list[tuple[str, list[dict[str, str | None]], list[str], list[str], list[str]]],
    source: Path,
) -> str:
    blocks = [(rid, f) for rid, ls, *_ in rows for f in ls if f["mark"] == "block"]
    notes = [(rid, f) for rid, f in blocks if f["would_be_note"]]
    told_lines = [x for *_, sev, _ in rows for x in sev]
    b1 = [(rid, e) for rid, *_, errs in rows for e in errs]
    severe = [(rid, f) for rid, f in blocks if told(f, told_lines)]
    recover = [(rid, f) for rid, f in severe if f["fix"] != "refuse"]
    by_class = Counter(str(f["class"]) for _, f in blocks)
    note_class = Counter(str(f["class"]) for _, f in notes)
    out = [
        f"# {LANE} shadow replay (#1588)",
        "",
        "Written by `python3 evidence/gh1586-replay/replay.py` (its docstring): each of the lane's blocking "
        "code-review reports with its blocking findings as `Finding:` lines (gh1459.labels.json, every "
        "from/planted/flow value backed by a verbatim quote the script found in the original), read by "
        "`scripts/octo-feather-lane fields`. The labels are the reviewer's declaration replayed from the "
        "report's own words (ADR 0008 rung 3, class declaration), not a rerun of any reproduction. "
        f"Originals read from: `{source.name}` of the state dir, else the committed copies; home "
        "paths written as check-home-paths asks.",
        "",
        f"Reports: {len(rows)}. Blocks: {len(blocks)}. Would be notes: {len(notes)} of {len(blocks)}. "
        f"Severe unreachable (blocks, never notes; #1589): {len(severe)}, of which {len(recover)} ask "
        "`fix: recover`, which `verdict` refuses (only a refusal closes one in its round). Recover blocks "
        f"refused for want of a seen link (B1, #1590): {len(b1)}, in "
        f"{', '.join(dict.fromkeys(rid for rid, _ in b1)) or 'no report'}.",
        "",
        "## By report",
        "",
        "| report | blocks | would be notes | block classes (kind) | shadow line |",
        "|---|---|---|---|---|",
    ]
    for rid, ls, shadow, *_ in rows:
        bl = [f for f in ls if f["mark"] == "block"]
        kinds = ", ".join(f"{f['class']} ({f['kind']})" for f in bl)
        out.append(
            f"| {rid} | {len(bl)} | {len([f for f in bl if f['would_be_note']])} | {kinds} | "
            f"{shadow[-1] if shadow else ''} |"
        )
    out += ["", "## By class", "", "| class | blocks | would be notes |", "|---|---|---|"]
    out += [f"| {c} | {n} | {note_class[c]} |" for c, n in sorted(by_class.items())]
    out += [
        "",
        "## Each block",
        "",
        "| report | class | kind | at | label |",
        "|---|---|---|---|---|",
    ]
    for rid, f in blocks:
        label = f"would be note: {f['would_be_note']}" if f["would_be_note"] else "block"
        if told(f, told_lines):
            label = f"block, severe {f['severe']} unreachable (fix: {f['fix']})"
        out.append(f"| {rid} | {f['class']} | {f['kind']} | `{f['at']}` | {label} |")
    out += ["", "## B1: recover refused for want of a seen link (#1590)", ""]
    out += [f"- {rid}: {e}" for rid, e in b1]
    out += [
        "",
        "B2, the round count, runs on posted rounds, so `verdict` itself replays it: "
        "gh1459.precondition.md.",
    ]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    sys.exit(main())
