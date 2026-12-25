# gh1892: the scratch-roots verify map drives the scratch of each lane, and the scratch held in memory

Change: .agents/skills/verify-octo-feather/features/scratch-roots.md links comms#acceptance-scratch-by-lane and #acceptance-report-scratch and adds two cases (`list-lanes`, `memory-held`; the helper's `drive_scratch_lanes`): parked agents' roots of lane gh1 in the default Herdr session and of a lane gh1 of session other on the same pane id, and one root no hand-off log names; `list` totals each apart and the box; the same roots in a dir under /dev/shm, `memory` names the scratch held in memory and each lane's share. features/factory-report.md links #acceptance-report-scratch, pointing at `memory-held` (the report prints `memory`'s lines as is).

Smoke: .agents/skills/verify-octo-feather/features/scratch-roots.md (verify-octo-feather drive scratch-roots, below)
Smoke: .agents/skills/verify-octo-feather/features/factory-report.md (its #acceptance-report-scratch line names the scratch-roots case driven below)

## Runs on this checkout, scratch run and evidence dirs

- `verify-octo-feather drive scratch-roots` at 62a172c70: PASS every case, list-lanes (`default gh1 1 2.0 MB 2.0 MB`, `other gh1 1 1.0 MB 1.0 MB`, `- (unattributed) 1 1.0 MB 1.0 MB`, `box: 3 roots, 4.0 MB, 4.0 MB of it parked agents'; ... on ext4 (disk)`) and memory-held (`scratch held in memory: 4.0 MB in 3 roots, ... on tmpfs; ...` and the three shares); evidence record 20261225T081658Z-3510feab (quality#acceptance-verify-map-current). /dev/shm empty after.

No live Herdr, GitHub or model route.
