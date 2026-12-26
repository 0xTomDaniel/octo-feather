"""A gate's tests keep their state out of the caller's logs (quality #recipes-tests-own-state,
#acceptance-gate-tests-own-logs; #1907), through `octo-feather-gate full` and a nested `just
check` in a throwaway git copy of the kit (tests/gate/kit/gate_recipes_first.py's, its
octo-feather-slot the kit's own, on the scenario's state folder, never the box's slot files) whose
one static check is check-probe and whose one test item, tests/a.sh, is careless: it sets no state
folder and runs `octo-feather-gate full` in a repo of its own and `octo-feather-scratch run`, as
tests/integrate.sh does, then a pytest of its own there, a repo without the kit's plugins. The
caller's state folder (XDG_STATE_HOME, the scenario's) holds a check log (check-runs.jsonl), a
scratch peaks log (scratch-peaks.jsonl) and a scratch memory log (scratch-memory.log), each seeded
with a line. The run is outside any Herdr agent, as a gate item
is (no HERDR_* or OCTO_FEATHER_* variable: no slot needed).

full: `octo-feather-gate full` in the copy passes; the careless test ran its three commands green;
the check log gained one line, the gate run's own (repo the copy, runner octo-feather-gate full);
the peaks log gained the run's own lines only (cwd the copy, a gate run's among them); no log
gained a line naming the careless test's repo; each seeded line is kept as it was.
nested: `just check` in the copy as a gate item runs a copy's gate (GATE_NESTED, sequential, no
xdist: the run's items run in its own process; OCTO_FEATHER_SCRATCH_ROOT set, so no run of its
own), the same, its own line the conftest's trend line (repo the copy), no peaks line.
again: that nested run, its per-test CPU budget 0.01 s and tests/a.sh changed on a branch (main
the default branch), so conftest.py measures it again alone after the run (over twice: the run
fails, naming both CPU times): the careless test ran twice, and neither run's lines reached the
caller's logs; the run's own trend line is its one new line.
Each log is printed before and after (the demo).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from typing import TYPE_CHECKING, NamedTuple

from gate_recipes_first import UNREAD, gate_env, kit_copy, no_pnpm
from testkit import ROOT, Scratch, get, main, maybe, obj, unroute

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
printf 'def test_ok():\n    pass\n' > test_ok.py
python -m pytest -q -p no:cacheprovider test_ok.py
echo "careless pytest ok" >> "$PROBE"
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


class Line(NamedTuple):
    """A check log or peaks line, the fields read here: where it ran (repo, or a peak's cwd), and a
    trend line's runner or a peak's kind (None: none)."""

    where: str
    what: str | None


def parsed(raw: str, log: str) -> Line:
    d = obj(json.loads(raw), f"{log} line")
    if log == "check-runs.jsonl":
        return Line(get(d, "repo", str, log), maybe(d, "runner", log))
    return Line(get(d, "cwd", str, log), get(d, "kind", str, log))


def again(s: Scratch, k: Path) -> None:
    """K's gate-budget.toml a 0.01 s per-test CPU budget, committed on main, then tests/a.sh changed
    on a branch of its own, so a gate in K measures it again alone (tests/gate/conftest.py)."""
    budget = k / "gate-budget.toml"
    cap = re.compile(r"^test_cpu_seconds = .*$", re.MULTILINE)
    budget.write_text(cap.sub("test_cpu_seconds = 0.01", budget.read_text(), count=1))
    s.git(k, "commit", "-qam", "budget")
    s.git(k, "checkout", "-qb", "work")
    a = k / "tests" / "a.sh"
    a.write_text(a.read_text() + "# changed on work\n")
    s.git(k, "commit", "-qam", "changed")


def careless(ran: list[str], runs: int, said: str) -> list[str]:
    """The repos of the careless test's RUNS runs, as PROBE's lines RAN name them, each run's three
    commands green."""
    repos = [ln.split(" ", 2)[2] for ln in ran if ln.startswith("careless repo ")]
    assert len(repos) == runs, f"want the careless test run {runs} times: {said}"
    assert ran.count("careless gate full ok") == runs, f"the careless test's gate failed: {said}"
    assert ran.count("careless scratch run ok") == runs, f"its scratch run failed: {said}"
    assert ran.count("careless pytest ok") == runs, f"its pytest failed: {said}"
    return repos


def logs(state: Path) -> dict[str, list[str]]:
    d = state / "octo-feather"
    return {n: (d / n).read_text().splitlines() if (d / n).exists() else [] for n in LOGS}


def show(when: str, got: dict[str, list[str]]) -> None:
    for n, lines in got.items():
        print(f"--- {when}: {n} ({len(lines)} lines)")  # noqa: T201
        print("\n".join(lines))  # noqa: T201


def own_logs(s: Scratch, how: str) -> None:
    """HOW: full (`octo-feather-gate full`), nested (`just check` under GATE_NESTED) or again (that
    nested run, tests/a.sh changed and over its CPU budget, so run again alone)."""
    unroute(s)
    (s.root / "user-mise").mkdir()
    k = copy(s)
    if how == "again":
        again(s, k)
    state = s.root / "state"
    (state / "octo-feather").mkdir(parents=True)
    for n, line in SEED.items():
        (state / "octo-feather" / n).write_text(line)
    before = logs(state)
    show("before", before)
    probe = s.root / "probe"
    probe.write_text("")
    env = gate_env(s, probe)
    if how != "full":
        env |= {"GATE_NESTED": "1", "OCTO_FEATHER_SCRATCH_ROOT": str(s.root / "tmp")}
    if how == "again":  # octo-feather-gate changed, which the CPU budget asks, the copy's own
        env["PATH"] = f"{k / 'scripts'}{os.pathsep}{env['PATH']}"
    gate = [str(k / "scripts" / "octo-feather-gate"), "full"]
    cmd = gate if how == "full" else ["just", "check"]
    pipe, out = subprocess.PIPE, subprocess.STDOUT
    p = subprocess.run(cmd, cwd=k, env=env, stdout=pipe, stderr=out, text=True, check=False)
    after = logs(state)
    show("after", after)
    ran = probe.read_text().splitlines()
    said = f"{' '.join(cmd)} ({how}): exit {p.returncode}\nprobe: {ran}\n{p.stdout}"
    repos = careless(ran, 2 if how == "again" else 1, said)  # again: once more, alone
    if how == "again":  # over twice: the run fails, naming both CPU times
        assert p.returncode != 0, said
        twice = re.compile(r"^OVER CPU BUDGET: .*a\.sh\].*, alone again ", re.MULTILINE)
        assert twice.search(p.stdout), said
    else:
        assert p.returncode == 0, said
    for n in LOGS:
        assert after[n][: len(before[n])] == before[n], f"{n}: a line before the run changed"
        leaked = [ln for ln in after[n] if any(r in ln for r in repos)]
        assert not leaked, f"{n} gained the careless test's lines: {leaked}\n{said}"
    new = {n: after[n][len(before[n]) :] for n in LOGS}
    trend = [parsed(ln, "check-runs.jsonl") for ln in new["check-runs.jsonl"]]
    runner = "octo-feather-gate full" if how == "full" else None
    assert trend == [Line(str(k), runner)], f"want the run's own trend line only: {trend}"
    peaks = [parsed(ln, "scratch-peaks.jsonl") for ln in new["scratch-peaks.jsonl"]]
    assert all(x.where == str(k) for x in peaks), f"want the run's own peak lines only: {peaks}"
    kinds = sorted(str(x.what) for x in peaks)
    assert ("gate" in kinds) == (how == "full"), f"peak lines of kinds {kinds} for {how}"
    memory = new["scratch-memory.log"]
    assert all(str(k) in ln for ln in memory), f"want the run's own memory lines only: {memory}"


if __name__ == "__main__":
    main(own_logs)
