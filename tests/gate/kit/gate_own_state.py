"""A gate's tests keep their state out of the caller's logs (quality #recipes-tests-own-state,
#acceptance-gate-tests-own-logs; #1907), through `octo-feather-gate full` and a nested `just
check` in a throwaway git copy of the kit (tests/gate/kit/gate_recipes_first.py's, its
octo-feather-slot the kit's own, on the scenario's state folder, never the box's slot files) whose
one static check is check-probe and whose one test item, tests/a.sh, is careless: it sets no state
folder and runs `octo-feather-gate full` in a repo of its own and `octo-feather-scratch run`, as
tests/integrate.sh does. The caller's state folder (XDG_STATE_HOME, the scenario's) holds a check
log (check-runs.jsonl), a scratch peaks log (scratch-peaks.jsonl) and a scratch memory log
(scratch-memory.log), each seeded with a line. The run is outside any Herdr agent, as a gate item
is (no HERDR_* or OCTO_FEATHER_* variable: no slot needed).

full: `octo-feather-gate full` in the copy passes; the careless test ran both its commands green;
the check log gained one line, the gate run's own (repo the copy, runner octo-feather-gate full);
the peaks log gained the run's own lines only (cwd the copy, a gate run's among them); no log
gained a line naming the careless test's repo; each seeded line is kept as it was.
nested: `just check` in the copy as a gate item runs a copy's gate (GATE_NESTED, sequential, no
xdist: the run's items run in its own process; OCTO_FEATHER_SCRATCH_ROOT set, so no run of its
own), the same, its own line the conftest's trend line (repo the copy), no peaks line.
Each log is printed before and after (the demo).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from typing import TYPE_CHECKING

from gate_recipes_first import UNREAD, gate_env, kit_copy, no_pnpm
from testkit import ROOT, Scratch, main, unroute

if TYPE_CHECKING:
    from pathlib import Path

LOGS = ("check-runs.jsonl", "scratch-peaks.jsonl", "scratch-memory.log")
SEED = {
    "check-runs.jsonl": '{"repo": "/seed/repo", "runner": "seed"}\n',
    "scratch-peaks.jsonl": '{"kind": "seed", "cwd": "/seed/repo", "parent": null}\n',
    "scratch-memory.log": "2026-01-01T00:00:00Z memory: seed line\n",
}
# The careless test: no state folder set, HOME the caller's; it logs to PROBE that each command ran.
CARELESS = """#!/usr/bin/env bash
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
g() { git -c user.name=t -c user.email=t@t -c init.defaultBranch=main "$@"; }
cd "$t" && g init -q careless && cd careless
printf 'check:\\n    true\\n' > justfile; g add justfile; g commit -qm base
echo "careless repo $PWD" >> "$PROBE"
"$kit/scripts/octo-feather-gate" full
echo "careless gate full ok" >> "$PROBE"
"$kit/scripts/octo-feather-scratch" run careless -- true
echo "careless scratch run ok" >> "$PROBE"
"""


def copy(s: Scratch) -> Path:
    """S's kit copy: check-probe its one static check, tests/a.sh (CARELESS) its one test item."""
    k = kit_copy(s, leave=UNREAD)
    no_pnpm(s)
    jf = k / "justfile"
    recipes = re.compile(r"^export GATE_RECIPES := .*$", re.MULTILINE)
    jf.write_text(recipes.sub('export GATE_RECIPES := "check-probe"', jf.read_text(), count=1))
    (k / "tests" / "a.sh").write_text(CARELESS)
    (k / "tests" / "b.sh").unlink()
    shutil.copy2(ROOT / "scripts" / "octo-feather-slot", k / "scripts" / "octo-feather-slot")
    s.git(k, "add", "-A")
    s.git(k, "commit", "-qm", "careless")
    return k


def logs(state: Path) -> dict[str, list[str]]:
    d = state / "octo-feather"
    return {n: (d / n).read_text().splitlines() if (d / n).exists() else [] for n in LOGS}


def show(when: str, got: dict[str, list[str]]) -> None:
    for n, lines in got.items():
        print(f"--- {when}: {n} ({len(lines)} lines)")  # noqa: T201
        print("\n".join(lines))  # noqa: T201


def own_logs(s: Scratch, how: str) -> None:
    """HOW: full (`octo-feather-gate full`) or nested (`just check` under GATE_NESTED)."""
    unroute(s)
    (s.root / "user-mise").mkdir()
    k = copy(s)
    state = s.root / "state"
    (state / "octo-feather").mkdir(parents=True)
    for n, line in SEED.items():
        (state / "octo-feather" / n).write_text(line)
    before = logs(state)
    show("before", before)
    probe = s.root / "probe"
    probe.write_text("")
    env = gate_env(s, probe)
    if how == "nested":
        env |= {"GATE_NESTED": "1", "OCTO_FEATHER_SCRATCH_ROOT": str(s.root / "tmp")}
    gate = [str(k / "scripts" / "octo-feather-gate"), "full"]
    cmd = gate if how == "full" else ["just", "check"]
    pipe, out = subprocess.PIPE, subprocess.STDOUT
    p = subprocess.run(cmd, cwd=k, env=env, stdout=pipe, stderr=out, text=True, check=False)
    after = logs(state)
    show("after", after)
    ran = probe.read_text().splitlines()
    said = f"{' '.join(cmd)} ({how}): exit {p.returncode}\nprobe: {ran}\n{p.stdout}"
    assert p.returncode == 0, said
    assert "careless gate full ok" in ran, f"the careless test's gate did not pass: {said}"
    assert "careless scratch run ok" in ran, f"the careless test's scratch run failed: {said}"
    repo = next(ln.split(" ", 2)[2] for ln in ran if ln.startswith("careless repo "))
    for n in LOGS:
        assert after[n][: len(before[n])] == before[n], f"{n}: a line before the run changed"
        leaked = [ln for ln in after[n] if repo in ln]
        assert not leaked, f"{n} gained the careless test's lines: {leaked}\n{said}"
    new = {n: after[n][len(before[n]) :] for n in LOGS}
    trend = [json.loads(ln) for ln in new["check-runs.jsonl"]]
    assert [t["repo"] for t in trend] == [str(k)], f"want the run's own trend line only: {trend}"
    if how == "full":
        assert trend[0].get("runner") == "octo-feather-gate full", f"want the runner's: {trend}"
    peaks = [json.loads(ln) for ln in new["scratch-peaks.jsonl"]]
    assert all(x["cwd"] == str(k) for x in peaks), f"want the run's own peak lines only: {peaks}"
    kinds = sorted(str(x["kind"]) for x in peaks)
    assert ("gate" in kinds) == (how == "full"), f"peak lines of kinds {kinds} for {how}"
    memory = new["scratch-memory.log"]
    assert all(str(k) in ln for ln in memory), f"want the run's own memory lines only: {memory}"


if __name__ == "__main__":
    main(own_logs)
