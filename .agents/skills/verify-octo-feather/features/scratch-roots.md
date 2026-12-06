# scratch-roots

Criteria:

- [quality#acceptance-verify-map-current](../../../../docs/specs/quality.spec.html#acceptance-verify-map-current) (the rule: owner ruling 2026-12-06 on #694, a factory run removes the scratch it made and the next run removes what a killed run left, telling its own by marker; issue #1511; and a run below its measured disk need refuses, naming the df line and what holds the space; issue #1513; each agent's TMPDIR its own root, issue #1514)

Drive criterion: `quality#acceptance-verify-map-current`

## Sub-features

- `list` `octo-feather-scratch list` with one live run and one run SIGKILLed with its process group: both roots listed with kind, owner, age, size, the live one `live`, the killed one `stale`; a dir without the marker not listed.
- `sweep` `octo-feather-scratch sweep`: the stale root removed, one line naming it and its size; the live root and the unmarked dir left.
- `after` `octo-feather-scratch list` once the live run ended (SIGTERM): no root left.
- `need` `octo-feather-scratch need gate`: the df line, the free space, and the need: the live run's recorded peak plus 25%, naming that run; exit 0.
- `need-short` `octo-feather-scratch need gate` with a gate peak no filesystem holds recorded: exit 75, the need naming that run, `short:` and the holders.
- `agent` `herdr-spawn` of an implementer: its tab's TMPDIR a new root in the factory dir.
- `agent-list` `octo-feather-scratch list` while a Pi stand-in runs with that TMPDIR: the root listed kind `agent`, owner naming its pane, `live`.
- `agent-close` `herdr-close` of its tab: the root removed, one stderr line naming it, its size and its pane.
- `agent-after` `octo-feather-scratch list`: no root left.

## How to get to it (user POV)

- Every agent `herdr-spawn` starts has a root of kind `agent`: herdr-comms SKILL.md, Spawn an agent.
- Every `just check` (`just check-tests`) runs under `octo-feather-scratch run gate`: its scratch in one root, removed at its end, and a killed run's root swept, named, as it starts (the justfile's check-tests recipe).
- Every `just qc` runs under `octo-feather-scratch run qc`. Each run refuses at once (exit 75) below its kind's measured need, else records its peak.
- Anyone on the box runs `octo-feather-scratch` (list) to see the factory's roots, `octo-feather-scratch sweep` to remove the stale ones, and `octo-feather-scratch need gate` (or `qc`) to see the free space against a run's need. Its rules, files, liveness and Space: `octo-feather-scratch --help`.

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive scratch-roots`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/scratch-roots/`.

The drive's factory dir and state dir are scratch (`OCTO_FEATHER_SCRATCH` under `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/scratch-roots/factory`, `XDG_STATE_HOME` its `state` beside it), holding an unmarked `gate.unmarked`; two runs, `octo-feather-scratch run gate -- sh -c '...; exec sleep 300'`, each in a process group of its own, one then SIGKILLed with its group; both roots' markers then dated an hour back (the age `list` shows and the sweep's minimum reads: `octo-feather-scratch --help`).

- **List** (`list`). Observe exit 0, a header, the killed run's root `stale` and the live one's `live`, both kind `gate`, and no `gate.unmarked` line.
- **Sweep** (`sweep`). Observe exit 0, one stderr line `octo-feather-scratch: removed <killed root> (<size>, gate; stale: ...)`, and the factory dir left holding `gate.unmarked` and the live root.
- **After** (`after`). The live run stopped by SIGTERM to its group; observe `no factory scratch roots in <factory>`.
- **Need** (`need`). Observe exit 0, df's header and line, `free: ...`, `need: ... (peak ... + 25% margin; the largest of 1 gate run in the last 7 days: started <time> in <drive dir>, exit 143; ...)` and `enough: ...`.
- **Need short** (`need-short`). A gate line with a peak of 2^60 bytes appended to the state dir's `octo-feather/scratch-peaks.jsonl`; observe exit 75, the need naming that run (`/elsewhere`), `short: ...` and the holders (`factory roots: none in <factory>`, `largest beside it in <drive dir>:`).
- **Agent** (`agent`, `agent-list`, `agent-close`, `agent-after`). A testkit Herdr world (`tests/gate/kit/testkit/herdr.py`, FAKE_HERDR; systemd stood in) with its own factory dir; the drive spawns `implementer-gh8` as supervisor w1:p1, starts a Pi stand-in with the tab's TMPDIR and session, lists, closes the tab, lists. Observe the root under the factory dir, listed `agent ... (pane <pane>) ... live`, gone after the close, and `no factory scratch roots in <factory>`.

## Gotchas

- Never drive it without `OCTO_FEATHER_SCRATCH` and a scratch `XDG_STATE_HOME`: the box's peaks set every real run's need, and the default factory dir is the box's, where real gate runs keep their roots.
