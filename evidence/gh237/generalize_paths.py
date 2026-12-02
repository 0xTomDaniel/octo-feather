#!/usr/bin/env python3
"""Generalize absolute home and Pi session-file paths in the kit's tracked files (#1386, #237).

Owner rulings on #237: 2026-11-19 "generalize the paths to work on any box"; 2026-10-27 the
rewrite is a committed script's output, not hand edits. This is that script, kept as evidence.

    generalize_paths.py           rewrite every tracked file in scope in place, and `git mv` each
                                  tracked path whose name holds a cwd-encoded home; rerun: no change
                                  (a refused tape, below: exit 1, nothing written)
    generalize_paths.py --check   change nothing; print `path:line` for each hit left in scope
                                  (`path:0` for a hit in a file's own name); exit 1 on any, else 0

Shapes matched (generic only; the script names no box's user, host or e-mail):

    absolute home    /home/<name>/... or /Users/<name>/... at the start of a path: not right after
                     a path character (so `$t/home/...` and `/tmp/x/home/...` stay), but after
                     a JSON `\\n` or `\\t` escape it counts
    encoded home     -home-<name>- in a Pi session dir name, as Pi encodes a cwd (`/` to `-`, the
                     whole wrapped in `--`): `--home-<name>-src-octo-feather--`

Rewrite table, one form per shape, first row that fits wins (<name> any user, REST the path's rest):

    /home/<name>/.local/state/octo-feather/sessions/<key>/REST   $(octo-feather-state)/REST
    /home/<name>/.local/state/octo-feather/sessions/<key>        $(octo-feather-state)
    /home/<name>/.local/state/octo-feather/sessions   ~/.local/state/octo-feather/sessions
    /home/<name>/.local/state/octo-feather/REST                  $(octo-feather-state)/REST
    /home/<name>/.local/state/octo-feather (the root itself)     ~/.local/state/octo-feather
    /home/<name>/src/octo-feather[-SUFFIX]/REST (kit clone, lane worktree)   <worktree>/REST
    /home/<name>/REST (any other file under a home dir)          ~/REST
    /home/<name> (the home dir itself)                           ~
    any of these as a Pi skill's <location> text                 XML-escaped: &lt;worktree&gt;/...
    any of these in a recorded bash call's "command" string      ~/REST (shell text: `<` redirects)
    /Users/<name>/...                                            as /home/<name>/...
    -home-<name>- (encoded cwd, in a session file's path or a session dir's name)   -home-<user>-

So an absolute session file /home/<name>/.pi/agent/sessions/--home-<name>-src-X--/F becomes
~/.pi/agent/sessions/--home-<user>-src-X--/F. A session dir under the octo-feather state root
is a session's own (octo-feather-state prints it for that session; the default session's is the
root, which is why the root's contents map to `$(octo-feather-state)` too).

The tapes, tests/gate/kit/testkit/recordings/ (#1388): a tape stays a real recording (owner ruling
2026-12-01 #237): its calls and answers change only by regeneration from a real run or by its
recorder's own filter. Each recording's `source` is the recorder's note of where it was taken, not
recorded bytes (director ruling 2026-12-02 on #1390), so the rewrite, by the same table as every
file, may change it, whatever its JSON value, and nothing else: a tape whose calls or answers (the
tape's JSON with each recording's `source` dropped) would change is refused, its path on stderr,
and the run writes nothing and exits 1. --check lists a tape's hits as any file's. A tape is never
renamed.

Out of scope (never read, never rewritten): vendored skills (.agents/skills/NAME/ for each Skillfile `github` entry), .skillfile/,
LICENSE, NOTICE, docs/specs/.viz/, docs/specs/.style/, scripts/check_rules.py (#1389) and this
script. Only path strings change; JSON and JSONL stay valid (a rewrite is inside a string, its
replacement holds no character JSON escapes).

Label-data edits (owner ruling, check-refs exempts label data as frozen history): the judgment
suites' label data is verbatim history, so only the path prefix is redacted there, never another
word. Files touched by this run:

    evals/judgment-criterion-evidence/cases.json
    evals/judgment-exact-or-proxy/REPORT.md
    evals/judgment-exact-or-proxy/reference/expectations.json

Recorded-run data (director ruling 2026-12-02 #1390): every tracked file under evidence/*/runs/
is a run record an evidence script reads back by identity (evidence/gh1393/beside.py joins its
repo with the gate's own record and reads its logs dir), so only the home prefix is redacted
there, /home/<name>/REST and /Users/<name>/REST to ~/REST, never <worktree> or
$(octo-feather-state): distinct repos and dirs stay distinct, and the reader expands `~`.

Python standard library only (AGENTS.md Rules, kit scripts).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SELF = "evidence/gh237/generalize_paths.py"
SKIP_FILES = {"LICENSE", "NOTICE", "scripts/check_rules.py", SELF}
TAPES = "tests/gate/kit/testkit/recordings/"  # only each recording's source rewritten (docstring)
SKIP_DIRS = (
    ".skillfile/",
    "docs/specs/.viz/",
    "docs/specs/.style/",
)

NAME = r"[A-Za-z0-9_][A-Za-z0-9_.-]*"
SEG = r"[^/\s\"'\\`<>()\[\]{},;|]+"  # one path segment
# A path start: after a JSON \n or \t escape, or after no path character.
START = r"(?:(?<=\\[nt])|(?<![A-Za-z0-9_.$}/\\-]))"
ABS = re.compile(START + r"/(?:home|Users)/" + NAME + r"(?![A-Za-z0-9_.-])(/" + SEG + r")*")
ENCODED = re.compile(r"(?<![A-Za-z0-9_.])-home-[A-Za-z0-9_.]+-")
ENCODED_FORM = "-home-<user>-"

STATE = "/.local/state/octo-feather"
RUNS = re.compile(r"evidence/[^/]+/runs/")  # recorded-run data: prefix only (docstring)
COMMAND = re.compile(r'"command"\s*:\s*"((?:[^"\\]|\\.)*)"')  # a JSON bash call's command string


def generalize(m: re.Match[str]) -> str:
    """One absolute home path, its form on any box (the table above): as shell text in a recorded
    bash call's command (there `<` is a redirect), XML-escaped as a Pi skill's <location> text (Pi
    escapes that list; a raw `<` ends the text)."""
    if any(a <= m.start() < b for a, b in (c.span(1) for c in COMMAND.finditer(m.string))):
        return "~" + rest_of(m.group(0))
    to = on_any_box(m.group(0))
    xml = m.string[max(0, m.start() - len("<location>")) : m.start()] == "<location>"
    return to.replace("<", "&lt;").replace(">", "&gt;") if xml else to


def rest_of(whole: str) -> str:
    """The path past /home/<name>, or "" for the home dir itself."""
    _, _, _, *rest = whole.split("/", 3)
    return "/" + rest[0] if rest else ""


def on_any_box(whole: str) -> str:
    rest = rest_of(whole)
    if rest == STATE or rest == STATE + "/sessions":
        return "~" + rest
    if rest.startswith(STATE + "/sessions/"):
        tail = rest[len(STATE + "/sessions/") :].split("/", 1)
        return "$(octo-feather-state)" + ("/" + tail[1] if len(tail) > 1 else "")
    if rest.startswith(STATE + "/"):
        return "$(octo-feather-state)" + rest[len(STATE) :]
    kit = re.match(r"/src/octo-feather(?:-[A-Za-z0-9_-]+)?(?![A-Za-z0-9_-]|\.[A-Za-z0-9])", rest)
    if kit:
        return "<worktree>" + rest[kit.end() :]
    return "~" + rest


def rewrite(text: str, run: bool = False) -> str:
    to = (lambda m: "~" + rest_of(m.group(0))) if run else generalize
    return ENCODED.sub(ENCODED_FORM, ABS.sub(to, text))


def calls(text: str) -> object:
    """A tape's calls and answers: its JSON with each recording's `source` dropped (a list of
    recordings, or an object of named lists: testkit/gh.py); text that is no JSON, itself."""
    try:
        doc: object = json.loads(text)
    except ValueError:
        return text

    def drop(rows: object) -> object:
        if not isinstance(rows, list):
            return rows
        return [
            {k: v for k, v in r.items() if k != "source"} if isinstance(r, dict) else r
            for r in rows
        ]

    return {k: drop(v) for k, v in doc.items()} if isinstance(doc, dict) else drop(doc)


def hits(text: str) -> list[int]:
    lines = enumerate(text.splitlines(), 1)
    return [n for n, line in lines if ABS.search(line) or ENCODED.search(line)]


def in_scope(path: str, vendored: tuple[str, ...]) -> bool:
    return path not in SKIP_FILES and not path.startswith(SKIP_DIRS + vendored)


def tracked() -> list[str]:
    cmd = ["git", "-C", str(ROOT), "ls-files", "-z"]
    out = subprocess.run(cmd, capture_output=True, check=True)
    return [p for p in out.stdout.decode().split("\0") if p]


def vendored_dirs() -> tuple[str, ...]:
    rows = (line.split() for line in (ROOT / "Skillfile").read_text().splitlines())
    return tuple(f".agents/skills/{r[2]}/" for r in rows if r[:1] == ["github"] and r[2:])


def read(path: str) -> str | None:
    try:
        return (ROOT / path).read_bytes().decode("utf-8")
    except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
        return None  # binary, or a submodule/symlink to a dir: no text to rewrite


def apply(writes: list[tuple[str, str]], moves: list[tuple[str, str]]) -> None:
    """Each file's new text, then each rename, once nothing was refused."""
    for path, new in writes:
        (ROOT / path).write_bytes(new.encode("utf-8"))
    for path, to in moves:
        (ROOT / to).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(ROOT), "mv", path, to], check=True)  # noqa: S607


def main(argv: list[str]) -> int:
    check = argv == ["--check"]
    if argv and not check:
        sys.stderr.write("usage: generalize_paths.py [--check]\n")
        return 2
    vendored = vendored_dirs()
    found: list[str] = []
    writes: list[tuple[str, str]] = []
    moves: list[tuple[str, str]] = []
    refused: list[tuple[str, str]] = []
    for path in [p for p in tracked() if in_scope(p, vendored)]:
        text = read(path)
        if text is not None:
            if check:
                found += [f"{path}:{n}" for n in hits(text)]
            elif (new := rewrite(text, bool(RUNS.match(path)))) != text:
                tape_call = path.startswith(TAPES) and calls(new) != calls(text)
                (refused if tape_call else writes).append((path, new))
        if ENCODED.search(path) or ABS.search(path):
            if check:
                found.append(f"{path}:0")
            elif not path.startswith(TAPES):
                moves.append((path, rewrite(path)))
    if refused:
        sys.stderr.writelines(
            f"generalize_paths.py: {path}: a recorded call or answer holds a home path; only a"
            " tape's source is rewritten (director ruling 2026-12-02 #1390): re-record it\n"
            for path, _ in refused
        )
        sys.stderr.write("generalize_paths.py: refused, nothing written\n")
        return 1
    apply(writes, moves)
    sys.stdout.writelines(f"{line}\n" for line in found)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
