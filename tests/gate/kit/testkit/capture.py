#!/usr/bin/env python3
"""Capture: record a tape of real gh answers from a committed scenario (#1388, #237).

    capture.py NAME...    run scenario NAME (testkit/scenarios/NAME.json) against the real gh and
                          write its tape (testkit/recordings/<the scenario's tape>)

A scenario is JSON: `tape` (the file under recordings/), `repo` (OWNER/NAME: the scratch dir the
commands run in is a git repo whose origin is that GitHub repository, so gh fills {owner}/{repo}
and an issue command's repository as in a clone of it; or a list of them, the commands run once
per repository, in order, each in its own scratch clone, each recording's source naming its
repository), `about` (what the run records, into each recording's source), `commands` (each an
argv; `{kit}` stands for the kit root), for a tape that is a JSON object of named recording
lists, `group` (the one list this scenario records; the tape's other lists stay as they are),
and `want` (an answer, a call's whole stdout, that some listed repository must still give: when
no call gives it, the capture fails naming each repository and what it answered, and writes no
tape; so a tape of a setting several public projects share survives one of them changing it,
and a refresh where all have changed stops). Each command runs with a `gh` first on PATH that runs
the real gh and logs the call: its argv and its answer (stdout, stderr, exit), in call order. The
tape is the testkit's recording format, the one testkit/gh.py replays: a list of {request, out, err,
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

Edges validated (quality spec #acceptance-edge-validated) by the kit's pinned jsonschema: the
scenario (schemas/capture-scenario.schema.json) and, for a group, the existing tape
(schemas/gh-tape.schema.json) before any command runs; each call log line
(schemas/capture-call.schema.json) and the tape it builds (gh-tape) before it writes. A missing or
unknown field refuses, naming the file and the field, and writes no tape. Run from a python
without jsonschema, it re-runs itself in the kit's locked environment (scripts/kit_env.py).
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
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict, cast

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from kit_env import kit_python  # noqa: E402

if TYPE_CHECKING:
    from jsonschema.protocols import Validator

REEXEC = "OCTO_FEATHER_CAPTURE_KIT_ENV"
try:
    import jsonschema
except ImportError:
    if os.environ.get(REEXEC):
        fix = f"uv sync --locked --project {ROOT}"
        sys.exit(f"capture: jsonschema not importable in the kit's environment: {fix}")
    again = kit_python(__file__, *sys.argv[1:], env={**os.environ, REEXEC: "1"})
    sys.exit(again.returncode)


class Call(TypedDict):
    """One logged gh call (LOGGER's line)."""

    argv: list[str]
    gh_repo: str | None
    out: str
    err: str
    exit: int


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
    repo: str | list[str]
    about: str
    commands: list[list[str]]
    group: NotRequired[str]
    want: NotRequired[str]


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


def checked(doc: object, schema: str, where: str) -> None:
    """Exit, naming WHERE and each missing or unknown field, unless DOC satisfies schemas/SCHEMA."""
    s = json.loads((ROOT / "schemas" / schema).read_text())
    v = cast("Validator", jsonschema.Draft202012Validator(s))
    # jsonschema types an instance as its JSON union; DOC is parsed JSON, unchecked until here.
    errors = sorted(
        v.iter_errors(cast("Any", doc)), key=lambda e: [str(x) for x in e.absolute_path]
    )
    if not errors:
        return
    for e in errors:
        at = ".".join(str(x) for x in e.absolute_path) or "(top)"
        sys.stderr.write(f"capture: {where}: {at}: {e.message} ({schema})\n")
    sys.exit(f"capture: {where}: refused; no tape written")


def read_json(p: Path) -> object:
    """P's JSON, or exit naming P."""
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"capture: {p.relative_to(ROOT)}: unreadable: {e}")


def groups(tape: Path) -> dict[str, object]:
    """The existing grouped TAPE, validated, or exit naming it and the field."""
    old = read_json(tape)
    checked(old, "gh-tape.schema.json", str(tape.relative_to(ROOT)))
    if not isinstance(old, dict):
        sys.exit(f"capture: {tape.relative_to(ROOT)}: (top): a list, not named groups")
    return cast("dict[str, object]", old)


def logged(log: Path, name: str) -> list[Call]:
    """The call log's calls, each line validated, or exit naming the line."""
    calls: list[Call] = []
    for i, x in enumerate(log.read_text().splitlines(), 1):
        try:
            line: object = json.loads(x)
        except ValueError as e:
            sys.exit(f"capture: {name}'s call log line {i}: not JSON: {e}; no tape written")
        checked(line, "capture-call.schema.json", f"{name}'s call log line {i}")
        calls.append(cast("Call", line))
    return calls


def gh_version(real: str) -> str:
    out = subprocess.run([real, "--version"], capture_output=True, text=True, check=True).stdout
    return out.split()[2]


def capture(name: str) -> None:
    path = SCENARIOS / f"{name}.json"
    raw = read_json(path)
    checked(raw, "capture-scenario.schema.json", str(path.relative_to(ROOT)))
    sc = cast("Scenario", raw)
    tape = TAPES / sc["tape"]
    whole = groups(tape) if "group" in sc else {}
    real = shutil.which("gh")
    if real is None:
        sys.exit("capture: no gh on PATH")
    repos = [sc["repo"]] if isinstance(sc["repo"], str) else sc["repo"]
    runs = [(r, run_on(sc, name, r, real)) for r in repos]
    if "want" in sc and not any(c["out"] == sc["want"] for _, calls in runs for c in calls):
        said = "; ".join(f"{r} answered {[c['out'] for c in calls]!r}" for r, calls in runs)
        why = f"no repository still answers {sc['want']!r}: {said}"
        sys.exit(f"capture: {name}: {why}; no tape written")
    counts = {"home path": 0, "session dir": 0, "commit e-mail": 0}
    home, mine = os.environ.get("HOME", ""), identity()
    recs: list[dict[str, object]] = []
    for repo, calls in runs:
        for c in calls:
            req = " ".join([f"GH_REPO={c['gh_repo']}", *c["argv"]] if c["gh_repo"] else c["argv"])
            out, err = scrub(c["out"], home, mine, counts), scrub(c["err"], home, mine, counts)
            recs.append({"request": req, "out": out, "err": err, "exit": c["exit"], "repo": repo})
    replaced = ", ".join(f"{k} ({n})" for k, n in counts.items() if n) or "none"
    recs = [r | {"source": source(sc, name, str(r.pop("repo")), real, replaced)} for r in recs]
    if "group" in sc:
        whole[sc["group"]] = recs
        data: object = whole
    else:
        data = recs
    checked(data, "gh-tape.schema.json", f"{tape.relative_to(ROOT)} (to write)")
    tape.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    where = tape.relative_to(ROOT)
    sys.stderr.write(f"capture: {name}: {len(recs)} calls to {where}; {replaced}\n")


def source(sc: Scenario, name: str, repo: str, real: str, replaced: str) -> str:
    """A recording's source: gh's version, REPO and the capture date, the scenario, the filter."""
    return (
        f"gh {gh_version(real)} on {repo}, {dt.datetime.now(dt.UTC).date()}: {sc['about']}; "
        f"captured by tests/gate/kit/testkit/capture.py from scenarios/{name}.json, scrubbed at "
        f"capture by its filter (home path, session dir, commit e-mail), replaced: {replaced}"
    )


def run_on(sc: Scenario, name: str, repo_name: str, real: str) -> list[Call]:
    """The scenario's commands run in a scratch clone whose origin is REPO_NAME; the calls."""
    with tempfile.TemporaryDirectory(prefix="capture-") as t:
        tmp = Path(t)
        (tmp / "bin").mkdir()
        logger = tmp / "bin" / "gh"
        logger.write_text(LOGGER)
        logger.chmod(0o755)
        repo = tmp / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)  # noqa: S607
        url = f"https://github.com/{repo_name}.git"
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
            said = f"{repo_name}: exit {p.returncode}: {' '.join(argv)}"
            sys.stderr.write(f"capture: {name}: {said}\n")
        return logged(log, name)


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        sys.stderr.write("usage: capture.py NAME... (testkit/scenarios/NAME.json)\n")
        return 64
    for name in argv:
        capture(name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
