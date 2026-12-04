# gh1424: verify-octo-feather drives after built needs paths and a record

Change (ticket #1424, lane gh1410): `just qc` gives insufficient evidence to a pass whose contract declares no covered
path (quality #acceptance-built-needs-paths), and `octo-feather-spec-status check` fails on a built row naming no
evidence record (issue-lifecycle #acceptance-status-record). The one-execution drives' scratch qc.toml now declares
covered paths (format 2) for each passing criterion; the spec-revision-init drive builds b with a fallback's link.

Smoke: .agents/skills/verify-octo-feather/features/one-execution.md .agents/skills/verify-octo-feather/features/one-execution-incomplete.md .agents/skills/verify-octo-feather/features/spec-revision-init.md .agents/skills/verify-octo-feather/scripts/verify-octo-feather (runs below)
Removed: nothing.

Runs at b8baf24e, each as `just qc` runs a kit demo: `scripts/octo-feather-qc-sandbox -- .agents/skills/verify-octo-feather/scripts/verify-octo-feather run --unreachable-exit 77 <feature>`, with the kit justfile's environment (its PATH and MISE_* values, `just --evaluate`).

- one-execution: exit 0, `drive one-execution PASS`, `run PASS`; qc printed `PASS acceptance-a` and `PASS acceptance-c` from the gate's records. Evidence record 20261203T071112Z-8f3d5d89 (quality#acceptance-one-execution).
- one-execution-incomplete: exit 0, `drive one-execution-incomplete PASS`. Evidence record 20261203T071121Z-bee0bbee (quality#acceptance-one-execution-incomplete).
- spec-revision-init: exit 0, `drive spec-revision-init PASS`. Evidence records 20261203T071124Z-c51a6fa5, 20261203T071125Z-a8895070, 20261203T071125Z-9fb1334d, 20261203T071126Z-dcf91762 (issue-lifecycle#acceptance-revision-preserve, -remove, -repeat, -invalid).
