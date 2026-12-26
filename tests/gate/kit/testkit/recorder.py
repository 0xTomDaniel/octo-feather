"""Recording a scenario's own run against the real gh (#1790): a kit command that writes to
GitHub (`octo-feather-lane merge` merges and closes the lane's issue) cannot be captured by
capture.py, which refuses every write, so its tape comes from the scenario itself run once with
OCTO_FEATHER_RECORD set, as merge-guard-1266's and inbox-merge-ask-98's came from a real run with
real gh on PATH logging each call.

    OCTO_FEATHER_RECORD=<log.jsonl> python3 tests/gate/kit/<file>.py <scenario> <group>
    python3 tests/gate/kit/testkit/recorder.py TAPE GROUP LOG ABOUT

With OCTO_FEATHER_RECORD set, `use(s)` puts on the scenario's PATH, in the fake gh's place, a gh
that runs the real gh (`which gh` when the run started; its auth from GH_CONFIG_DIR, else
~/.config/gh of the recording user, the scenario's GH_TOKEN dropped) and appends each call to
the log: argv (a `--body-file -`'s stdin and an `--input FILE`'s text in their places, as
testkit/gh.py's request names them),
GH_REPO, stdout, stderr, exit, and the group the scenario names (`group(s, g)`).
The fake gh stays reachable for what the scenario sets up through its store (`fake_env`).
A scenario that records one command only, the rest replaying its tapes, runs that command with
`real(s, g)`'s env instead: the same logging real gh first on PATH for it alone. The
second command writes the log's calls of GROUP into recordings/TAPE as that group, each answer
scrubbed by capture.py's own filter (capture.scrub) and its source naming this procedure and
ABOUT, replacing the group (the tape's others kept). Never run in the gate: without
OCTO_FEATHER_RECORD, `use` is false and the scenario replays its tape.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from testkit import Scratch

RECORD = "OCTO_FEATHER_RECORD"
HERE = Path(__file__).resolve().parent
WRAPPER = r"""#!/usr/bin/env python3
import json, os, subprocess, sys
a = sys.argv[1:]
env = {k: v for k, v in os.environ.items() if k != "GH_TOKEN"}
env["GH_CONFIG_DIR"] = os.environ["RECORD_GH_CONFIG"]
body = None  # `--body-file -`: its stdin, sent on and logged in its place (testkit/gh.py's request)
if "--body-file" in a[:-1] and a[a.index("--body-file") + 1] == "-":
    body = sys.stdin.read()
p = subprocess.run([os.environ["RECORD_REAL_GH"], *a], input=body, capture_output=True, text=True,
                   env=env)
if body is not None:
    i = a.index("--body-file") + 1
    a = [*a[:i], json.dumps(body), *a[i + 1:]]
if "--input" in a[:-1]:  # `--input FILE`: logged as FILE's text (testkit/gh.py's request)
    i = a.index("--input") + 1
    a = [*a[:i], open(a[i]).read(), *a[i + 1:]]
with open(os.environ["OCTO_FEATHER_RECORD"], "a") as f:
    f.write(json.dumps({"argv": a, "gh_repo": os.environ.get("GH_REPO"), "out": p.stdout,
                        "err": p.stderr, "exit": p.returncode,
                        "group": os.environ.get("RECORD_GROUP", "")}) + "\n")
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
sys.exit(p.returncode)
"""


def use(s: Scratch) -> bool:
    """Whether this run records (OCTO_FEATHER_RECORD set): then S's gh is the logging real gh,
    the fake moved to S.root/fake-gh."""
    log = os.environ.get(RECORD)
    if not log:
        return False
    real = shutil.which("gh", path=os.environ["PATH"].replace(f"{s.bin}{os.pathsep}", ""))
    if real is None or Path(real).resolve().parent == HERE:
        msg = "recorder: no real gh on PATH"
        raise SystemExit(msg)
    fake = s.root / "fake-gh"
    fake.mkdir()
    (s.bin / "gh").rename(fake / "gh")
    _wrapper(s.bin)
    s.env |= _logging(real, log)
    return True


def real(s: Scratch, name: str) -> dict[str, str] | None:
    """Recording (OCTO_FEATHER_RECORD set): S's env for one command with the logging real gh
    first on PATH, its calls logged as group NAME (S's own gh, and its tapes, left as they are);
    else None."""
    log = os.environ.get(RECORD)
    if not log:
        return None
    found = shutil.which("gh", path=os.environ["PATH"])
    if found is None or Path(found).resolve().parent == HERE:
        msg = "recorder: no real gh on PATH"
        raise SystemExit(msg)
    at = s.root / "real-gh"
    at.mkdir(exist_ok=True)
    _wrapper(at)
    path = f"{at}{os.pathsep}{s.env['PATH']}"
    return s.env | _logging(found, log) | {"PATH": path, "RECORD_GROUP": name}


def _wrapper(at: Path) -> None:
    (at / "gh").write_text(WRAPPER)
    (at / "gh").chmod(0o755)


def _logging(real_gh: str, log: str) -> dict[str, str]:
    cfg = os.environ.get("GH_CONFIG_DIR") or str(Path.home() / ".config" / "gh")
    return {"RECORD_REAL_GH": real_gh, "RECORD_GH_CONFIG": cfg, RECORD: log}


def group(s: Scratch, name: str) -> None:
    """The calls from now on logged as group NAME."""
    s.env["RECORD_GROUP"] = name


def fake_env(s: Scratch) -> dict[str, str]:
    """S's env with the fake gh first on PATH (recording or not)."""
    fake = s.root / "fake-gh"
    if not fake.is_dir():
        return dict(s.env)
    return s.env | {"PATH": f"{fake}{os.pathsep}{s.env['PATH']}"}


def write(tape: str, name: str, log: Path, about: str) -> int:
    """LOG's calls of group NAME into recordings/TAPE as that group (the docstring)."""
    sys.path.insert(0, str(HERE))
    import capture  # noqa: PLC0415 (its scrub, the one filter)

    calls = [json.loads(x) for x in log.read_text().splitlines()]
    calls = [c for c in calls if c["group"] == name]
    real = shutil.which("gh") or "gh"
    ver = subprocess.run([real, "--version"], capture_output=True, text=True, check=True)
    counts = {"home path": 0, "session dir": 0, "commit e-mail": 0}
    home, mine = os.environ.get("HOME", ""), capture.identity()
    recs: list[dict[str, object]] = []
    for c in calls:
        req = " ".join([f"GH_REPO={c['gh_repo']}", *c["argv"]] if c["gh_repo"] else c["argv"])
        out = capture.scrub(c["out"], home, mine, counts)
        err = capture.scrub(c["err"], home, mine, counts)
        recs.append({"request": req, "out": out, "err": err, "exit": c["exit"]})
    replaced = ", ".join(f"{k} ({n})" for k, n in counts.items() if n) or "none"
    src = (
        f"gh {ver.stdout.split()[2]} on 0xTomDaniel/octo-feather-realcase, "
        f"{dt.datetime.now(dt.UTC).date()}: {about}; recorded by the scenario's own run "
        f"(tests/gate/kit/testkit/recorder.py), scrubbed by capture.py's filter, "
        f"replaced: {replaced}"
    )
    path = HERE / "recordings" / tape
    whole: dict[str, object] = json.loads(path.read_text()) if path.exists() else {}
    whole[name] = [r | {"source": src} for r in recs]
    capture.checked(whole, "gh-tape.schema.json", f"recordings/{tape} (to write)")
    path.write_text(json.dumps(whole, indent=1, ensure_ascii=False) + "\n")
    sys.stderr.write(f"recorder: {name}: {len(recs)} calls to recordings/{tape}; {replaced}\n")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit("usage: recorder.py TAPE GROUP LOG ABOUT")
    sys.exit(write(sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]))
