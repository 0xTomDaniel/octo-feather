# #1621: memory admission, live smoke of the changed skill paths

Smoke: .agents/skills/verify-octo-feather/features/scratch-roots.md (`verify-octo-feather drive scratch-roots` on this worktree, no state prepared; and a refused drive from a kit copy, before and after)
Smoke: .agents/skills/herdr-comms/SKILL.md (Spawn an agent, Memory admission: `herdr-spawn --role implementer` refused for memory against the testkit Herdr; `octo-feather-scratch need --role implementer` on the box)

Owed evals: docs/owed-evals/1621.md.

## 1. A verify drive's own admission state (scratch-roots.md, Gotchas)

Kit copy in $W/kit, $W the worktree's ignored `tmp/logs/smokeA` (the command, `octo-feather-state`, `herdr_scope.py`, the
verify helper, the kit's gate-budget.toml with `memory_wait_seconds = 2`); the caller's state dir a scratch one holding
`director.toml` (`pane = "w1:p9"`) and a verify line with a memory peak of 2^50 bytes; a recording `herdr-say` first on
PATH; the drive started in a plain systemd user scope (inside no run):

```
env PATH=$W/bin:$PATH XDG_STATE_HOME=$W/caller HERDR_SESSION= OCTO_FEATHER_SCRATCH=$W/factory \
  VERIFY_OCTO_FEATHER_RUN_DIR=$W/run VERIFY_OCTO_FEATHER_EVIDENCE_DIR=$W/evidence \
  systemd-run --user --scope --quiet --collect --unit octo-feather-smoke-<hex>.scope \
  python3 $W/kit/.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive scratch-roots
```

Before (the helper at cdb169e4): exit 75 after 2 s, `octo-feather-scratch: told w1:p9`; the stand-in recorded
`--timeout 60 w1:p9 octo-feather-scratch: a verify run in ... waits for memory, up to 2 s, then is refused: need
1310720.0 GB ...`, and the caller's state gained `scratch-memory.log`.

After (this change): exit 75 after 2 s, the need still the caller's measured one (`memory: 1310720.0 GB for a verify
run ... line 1 of $W/evidence/admission-state/octo-feather/scratch-peaks.jsonl`, that file a link to the caller's),
`octo-feather-scratch: not told: no director pane: $W/evidence/admission-state/octo-feather/director.toml: ...`; the
stand-in recorded nothing; the caller's state dir still only `director.toml` and `scratch-peaks.jsonl`; the notice
logged in `$W/evidence/admission-state/octo-feather/scratch-memory.log`.

Live, on this worktree in the agent's own shell (no `XDG_STATE_HOME`, no state prepared):
`verify-octo-feather launch`, then `verify-octo-feather drive scratch-roots`: exit 0, 18 cases PASS (`admit-refused`
included), `evidence record 20261208T082122Z-b3980100`. The run was admitted at once against the box (`need verify`:
110.1 MB, measured, available 10.6 GB); its peak line went to the box's peaks file through the link
(`{"kind":"verify",...,"memory_peak":89886720,...}`); the box's `scratch-memory.log` mtime unchanged
(1796714175 before and after); `admission-state/octo-feather/` holds only the link.

## 2. A spawn refused for memory (herdr-comms SKILL.md, Spawn an agent)

`python3 tests/gate/kit/scratch_admission.py spawn_refused`: the kit's `herdr-spawn --workspace w1 --name
implementer-a --role implementer` against the testkit Herdr, outside any run, an implementer's peak of 2^50 bytes
recorded in the scenario's state, a 1 s bound: exit 75,

```
octo-feather-scratch: a spawn of role implementer (session ..., pane w1:p1): waits for memory, up to 1 s (gate-budget.toml memory_wait_seconds)
octo-feather-scratch: not told: no director pane: .../director.toml: [Errno 2] ...
octo-feather-scratch: a spawn of role implementer (...): refused after 1 s: its memory need exceeds the available memory; not started
memory: 1310720.0 GB for a spawn of role implementer (...) (memory peak 1048576.0 GB + 25% margin; ...)
available: 10.3 GB = MemAvailable (/proc/meminfo) 10.3 GB - 0 B reserved by 0 kit scopes starting or running (...)
short: 1310709.7 GB more available memory needed
holders, the kit's scopes by memory.current: ...
```

then `herdr-spawn: not started: octo-feather-scratch agent refused it, exit 75 (reason above); closing tab w1:tN`;
no `agent start` in the Herdr log, no scratch root left.

The ticket's demo on the box, read only: `scripts/octo-feather-scratch need --role implementer`, exit 0:

```
memory: 607.7 MB for role implementer (the seeded default of its class worker, gate-budget.toml [memory_need] worker, its floor; over the recorded 242.5 MB (...))
available: 10.5 GB = MemAvailable (/proc/meminfo) 10.5 GB - 0 B reserved by 0 kit scopes starting or running (each max(0, its need - its memory.current))
  reserve nothing, no role written (adopted before #1621): agent ...
admitted: the available memory covers the need; a spawn of role implementer would start now
```
