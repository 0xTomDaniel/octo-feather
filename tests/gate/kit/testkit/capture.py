#!/usr/bin/env python3
"""Capture: record a tape of real gh answers from a committed scenario (#1388, #237).

    capture.py NAME...    run scenario NAME (testkit/scenarios/NAME.json) against the real gh and
                          write its tape (testkit/recordings/<the scenario's tape>)

A scenario is JSON: `tape` (the file under recordings/), `repo` (OWNER/NAME: the scratch dir the
commands run in is a git repo whose origin is that GitHub repository, so gh fills {owner}/{repo}
and an issue command's repository as in a clone of it), `about` (what the run records, into each
recording's source), `commands` (each an argv; `{kit}` stands for the kit root), and, for a tape
that is a JSON object of named recording lists, `group` (the one list this scenario records; the
tape's other lists stay as they are). Each command runs with a `gh` first on PATH that runs the
real gh and logs the call: its argv and its answer (stdout, stderr, exit), in call order. The tape
is the testkit's recording format, the one testkit/gh.py replays: a list of {request, out, err,
exit, source}, `request` the call as gh.py's log line (argv joined by spaces, `GH_REPO=R ` first
when set). The tool overwrites the tape (or its group) with exactly the calls the run made.

Read-only: the logging gh refuses, before running the real one, any call that is not a read: only
`issue|pr view|list|diff|checks`, `run view|list`, `repo view`, `auth status`, and `api` as a GET
(no -X/--method but GET, no -f/-F/--field/--raw-field/--input), or `api graphql` whose query is
no mutation. A refused call fails the run and writes no tape.

Scrub at capture, never at replay (owner ruling 2026-12-01 #237, as vcrpy's
before_record_response): each answer's stdout and stderr, before it is written, has
  home path      the recording box's HOME, and any absolute home dir by pattern, /home/<user> or
                 /Users/<user> at a path's start (not after a path character; after a JSON \\n or
                 \\t escape it counts), replaced by `~`;
  session dir    a Pi session dir's cwd-encoded home, `-home-<user>-` (Pi writes a cwd's `/` as
                 `-`), replaced by `-home-<user>-` literally;
  commit e-mail  every e-mail address in a recorded commit's author or committer field (`author`,
                 `committer`, `authors` objects' `email`, at any depth of a JSON answer) and in
                 its signed verification `payload` (`author|committer NAME <ADDR> ...` lines),
                 other than the capture identity's own (GIT_AUTHOR_EMAIL, GIT_COMMITTER_EMAIL,
                 else `git config user.email`), replaced by `scrubbed@example.invalid` wherever it
                 stands in that answer.
No string table: the values come from the recording environment and these patterns. Each
recording's source names the tool, its scenario, this filter and the classes it replaced in the
tape, with counts (`none` when it replaced nothing).

Python standard library only.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NotRequired, TypedDict, cast


class Call(TypedDict):
    """One logged gh call (LOGGER's line)."""

    argv: list[str]
    gh_repo: str | None
    out: str
    err: str
    exit: int


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SCENARIOS = HERE / "scenarios"
TAPES = HERE / "recordings"
PLACEHOLDER = "scrubbed@example.invalid"

START = r"(?:(?<=\\[nt])|(?<![A-Za-z0-9_.$}/\\-]))"
HOME_DIR = re.compile(START + r"/(?:home|Users)/[A-Za-z0-9_][A-Za-z0-9_.-]*(?![A-Za-z0-9_.-])")
ENCODED = re.compile(r"(?<![A-Za-z0-9_.])-home-[A-Za-z0-9_.]+-")
PAYLOAD = re.compile(r"^(?:author|committer) .*? <([^<>\s]+)> ", re.MULTILINE)

# The logging gh: run by the scenario's commands as `gh`; LOG and REAL from the environment.
LOGGER = r"""#!/usr/bin/env python3
import json, os, subprocess, sys
a = sys.argv[1:]
READ = {("issue", "view"), ("issue", "list"), ("pr", "view"), ("pr", "list"), ("pr", "diff"),
        ("pr", "checks"), ("run", "view"), ("run", "list"), ("repo", "view"), ("auth", "status")}
def read() -> bool:
    if tuple(a[:2]) in READ:
        return True
    if a[:1] != ["api"]:
        return False
    if "--input" in a or any(m in a for m in ("-X", "--method")) and \
            any(a[i + 1].upper() != "GET" for i, x in enumerate(a[:-1]) if x in ("-X", "--method")):
        return False
    fields = [a[i + 1] for i, x in enumerate(a[:-1]) if x in ("-f", "-F", "--field", "--raw-field")]
    if not fields:
        return True
    q = [f.split("=", 1)[1] for f in fields if f.startswith("query=")]
    return "graphql" in a and bool(q) and not q[0].lstrip().startswith("mutation")
if not read():
    sys.stderr.write(f"capture: refused, not a read: gh {' '.join(a)}\n")
    sys.exit(97)
p = subprocess.run([os.environ["CAPTURE_REAL_GH"], *a], capture_output=True, text=True,
                   stdin=subprocess.DEVNULL)
with open(os.environ["CAPTURE_LOG"], "a") as f:
    f.write(json.dumps({"argv": a, "gh_repo": os.environ.get("GH_REPO"), "out": p.stdout,
                        "err": p.stderr, "exit": p.returncode}) + "\n")
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
sys.exit(p.returncode)
"""


class Scenario(TypedDict):
    """A scenario file (the module docstring)."""

    tape: str
    repo: str
    about: str
    commands: list[list[str]]
    group: NotRequired[str]


def identity() -> set[str]:
    """The capture identity's e-mail addresses (the docstring, commit e-mail)."""
    mine = {os.environ.get(k, "") for k in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL")} - {""}
    if mine:
        return mine
    ask = ["git", "config", "user.email"]
    p = subprocess.run(ask, capture_output=True, text=True, check=False)
    return {p.stdout.strip()} - {""}


def commit_emails(v: object, key: str = "") -> set[str]:
    """Each e-mail in a commit's author or committer field, or its verification payload."""
    found: set[str] = set()
    if isinstance(v, dict):
        d = cast("dict[str, object]", v)
        email = d.get("email")
        if key in ("author", "committer") and isinstance(email, str):
            found.add(email)
        for k, x in d.items():
            found |= commit_emails(x, k)
            if k == "payload" and isinstance(x, str):
                found |= set(PAYLOAD.findall(x))
    elif isinstance(v, list):
        for x in cast("list[object]", v):
            found |= commit_emails(x, "author" if key == "authors" else key)
    return found


def scrub(text: str, home: str, mine: set[str], counts: dict[str, int]) -> str:
    """TEXT with the docstring's classes replaced, each replacement counted in COUNTS."""
    try:
        addrs = commit_emails(json.loads(text)) - mine - {"", PLACEHOLDER}
    except ValueError:
        addrs: set[str] = set()
    for addr in sorted(addrs, key=len, reverse=True):
        counts["commit e-mail"] += text.count(addr)
        text = text.replace(addr, PLACEHOLDER)
    if home not in ("", "/"):
        n = len(re.findall(START + re.escape(home) + r"(?![A-Za-z0-9_.-])", text))
        text = re.sub(START + re.escape(home) + r"(?![A-Za-z0-9_.-])", "~", text)
        counts["home path"] += n
    text, n = HOME_DIR.subn("~", text)
    counts["home path"] += n
    text, n = ENCODED.subn("-home-<user>-", text)
    counts["session dir"] += n
    return text


def gh_version(real: str) -> str:
    out = subprocess.run([real, "--version"], capture_output=True, text=True, check=True).stdout
    return out.split()[2]


def capture(name: str) -> None:
    sc = cast("Scenario", json.loads((SCENARIOS / f"{name}.json").read_text()))
    real = shutil.which("gh")
    if real is None:
        sys.exit("capture: no gh on PATH")
    with tempfile.TemporaryDirectory(prefix="capture-") as t:
        tmp = Path(t)
        (tmp / "bin").mkdir()
        logger = tmp / "bin" / "gh"
        logger.write_text(LOGGER)
        logger.chmod(0o755)
        repo = tmp / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)  # noqa: S607
        url = f"https://github.com/{sc['repo']}.git"
        add = ["git", "-C", str(repo), "remote", "add", "origin", url]
        subprocess.run(add, check=True)
        log = tmp / "log.jsonl"
        log.touch()
        env = os.environ | {
            "PATH": f"{tmp / 'bin'}:{os.environ['PATH']}",
            "CAPTURE_LOG": str(log),
            "CAPTURE_REAL_GH": real,
        }
        for cmd in sc["commands"]:
            argv = [x.replace("{kit}", str(ROOT)) for x in cmd]
            p = subprocess.run(
                argv,
                cwd=repo,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                check=False,
            )
            if p.returncode == 97:
                sys.exit(f"capture: {name}: a call was refused; no tape written")
            sys.stderr.write(f"capture: {name}: exit {p.returncode}: {' '.join(argv)}\n")
        calls = [cast("Call", json.loads(x)) for x in log.read_text().splitlines()]
    counts = {"home path": 0, "session dir": 0, "commit e-mail": 0}
    home, mine = os.environ.get("HOME", ""), identity()
    recs: list[dict[str, object]] = []
    for c in calls:
        req = " ".join([f"GH_REPO={c['gh_repo']}", *c["argv"]] if c["gh_repo"] else c["argv"])
        out, err = scrub(c["out"], home, mine, counts), scrub(c["err"], home, mine, counts)
        recs.append({"request": req, "out": out, "err": err, "exit": c["exit"]})
    replaced = ", ".join(f"{k} ({n})" for k, n in counts.items() if n) or "none"
    source = (
        f"gh {gh_version(real)} on {sc['repo']}, {dt.datetime.now(dt.UTC).date()}: {sc['about']}; "
        f"captured by tests/gate/kit/testkit/capture.py from scenarios/{name}.json, scrubbed at "
        f"capture by its filter (home path, session dir, commit e-mail), replaced: {replaced}"
    )
    recs = [r | {"source": source} for r in recs]
    tape = TAPES / sc["tape"]
    if "group" in sc:
        whole = cast("dict[str, object]", json.loads(tape.read_text()))
        whole[sc["group"]] = recs
        data: object = whole
    else:
        data = recs
    tape.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    where = tape.relative_to(ROOT)
    sys.stderr.write(f"capture: {name}: {len(recs)} calls to {where}; {replaced}\n")


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        sys.stderr.write("usage: capture.py NAME... (testkit/scenarios/NAME.json)\n")
        return 64
    for name in argv:
        capture(name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
