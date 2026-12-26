"""Every removal of a scratch root is first a line in the scratch log (quality
#acceptance-scratch-removal-logged, #recipes-installed-scratch; the rule:
scripts/octo-feather-scratch --help, Removal log), in a factory folder and state folder of the
scenario's own.

The world: three kept roots of kind gate, each made by a real run's `keep`, and a fourth, older,
past the bound of three (its marker the form the command writes, --help Files: whose it was, a run
in ELSEWHERE, pid 4242), holding 1 MiB.

logged: a gate run (`octo-feather-scratch run gate -- true`) whose output is thrown away, by a lone
copy of the script (the kit's other files linked beside it) that sees (testkit.own_box seeing; the
scenario run in_own_box: a run's end in the qc sandbox is blind and leaves its own root, --help
Blind). The old root is gone, and the scratch log names it: its size, kind and owner, the rule
that removed it and the copy that ran it; the run's own root's line follows, its rule its run's
end.
unwritable: the scratch log read-only. The same run leaves the old root and its file, says on stderr
that the scratch log is unwritable and nothing was removed, and the log is as it was.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from typing import TYPE_CHECKING

from run_scope import memory_line
from testkit import ROOT, Scratch, main
from testkit.own_box import REAL, boxed, seeing

if TYPE_CHECKING:
    from pathlib import Path

CMD = str(ROOT / "scripts" / "octo-feather-scratch")
COPY = (ROOT / "scripts" / "octo-feather-scratch").resolve()
MARKER = ".octo-feather-scratch.json"
MIB = 1 << 20


def world(s: Scratch, cmd: str = CMD) -> tuple[Path, Path, Path]:
    """S's factory folder, its old kept root over the bound (its kept roots made by CMD's runs),
    and the scratch log's path."""
    f = s.root / "factory"
    s.env["OCTO_FEATHER_SCRATCH"] = str(f)
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    s.env.pop("HERDR_SESSION", None)  # the default session's state dir (octo-feather-state)
    memory_line(s, "gate", 50 * MIB)  # a small need: no wait on the machine's memory
    for _ in range(3):
        keep = f'mkdir "$TMPDIR/ev" && echo evidence > "$TMPDIR/ev/f" && {cmd} keep "$TMPDIR/ev"'
        s.run([cmd, "run", "gate", "--", "sh", "-c", keep])
    old = f / "oldkept1"
    old.mkdir()
    (old / "ev").write_bytes(b"\0" * MIB)
    mark = {"kind": "gate", "pid": 4242, "cwd": str(s.root / "elsewhere"), "kept": True}
    (old / MARKER).write_text(json.dumps(mark | {"parent": None, "source": "/elsewhere/ev"}))
    then = time.time() - 7200
    os.utime(old / MARKER, (then, then))
    return f, old, s.root / "state" / "octo-feather" / "scratch-memory.log"


def removals(log: Path) -> list[str]:
    return [x for x in log.read_text().splitlines() if " removal: " in x] if log.exists() else []


def logged(s: Scratch) -> None:
    kit = s.root / "kit"
    (kit / "scripts").mkdir(parents=True)
    shutil.copy2(COPY, kit / "scripts" / COPY.name)
    for e in ROOT.iterdir():  # the kit's other files the run reads (its budget, herdr_scope.py)
        if e.name != "scripts":
            (kit / e.name).symlink_to(e)
    seeing(kit)
    cmd, ran = str(kit / "scripts" / COPY.name), (kit / "scripts" / REAL).resolve()
    _, old, log = world(s, cmd)
    before = removals(log)
    p = subprocess.run(
        [cmd, "run", "gate", "--", "true"],
        env=s.env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    assert p.returncode == 0, f"exit {p.returncode}"
    assert not old.exists(), f"{old}: still there"
    new = removals(log)[len(before) :]
    print("\n".join(new))  # noqa: T201  the demo's output: the scratch log's new lines
    want = re.compile(
        rf"\S+Z removal: octo-feather-scratch: removes {re.escape(str(old))} \(1\.0 MB, gate;"
        rf" owner {re.escape(str(s.root / 'elsewhere'))} \(pid 4242\); kept evidence past the"
        rf" newest 3 of kind gate\) by {re.escape(str(ran))}"
    )
    assert len(new) == 2, new  # the old root's, then the run's own root's
    assert want.fullmatch(new[0]), new
    assert new[1].endswith(f"; its gate run ended) by {ran}"), new


def unwritable(s: Scratch) -> None:
    _, old, log = world(s)
    text = log.read_text()
    log.chmod(0o444)
    p = subprocess.run(
        [CMD, "run", "gate", "--", "true"],
        env=s.env,
        capture_output=True,
        text=True,
        check=False,
    )
    print(p.stderr)  # noqa: T201
    assert p.returncode == 0, f"exit {p.returncode}: {p.stderr}"
    assert (old / "ev").stat().st_size == MIB, f"{old}: removed unlogged"
    said = f"the scratch log {log} is unwritable (Permission denied): nothing removed unlogged"
    assert f"{old} (1.0 MB, gate) left: {said}" in p.stderr, p.stderr
    assert log.read_text() == text, "the read-only log changed"


def in_own_box(s: Scratch, name: str) -> None:
    """Scenario NAME run in a box of its own (testkit.own_box boxed), where a seeing copy sees."""
    del s
    boxed(__file__, name)


if __name__ == "__main__":
    main(logged, unwritable, in_own_box)
