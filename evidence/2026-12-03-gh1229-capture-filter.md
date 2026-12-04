# gh1229 homepaths: octo-feather-qa --capture-filter home, driven

Smoke: .agents/skills/verify-octo-feather/features/qa-runs.md (the helper's live run on the box, by the implementer: `verify-octo-feather drive qa-runs` at 2c70e21a, section Smoke below)

## Change

- `octo-feather-qa --capture-filter home` (its `--help`): a fact case's record written with each home dir as `~`, named in result.json and summary.json `capture_filter`.
- `features/qa-runs.md`: sub-feature `capture-filter`; the helper's qa-runs drive runs it.

## Smoke

Not a role run: the implementer ran the helper on the box (no Pi process; the qa-runs drive's stub `pi`, no model), `launch` then `drive qa-runs` at 2c70e21a, kit under test `<worktree>`:

```
PASS alternating, PASS every-run, PASS bad-runs, PASS capture-filter
verify-octo-feather: drive qa-runs PASS
verify-octo-feather: evidence record 20261203T013003Z-64fb9be5
```

`capture-filter`: `octo-feather-qa --evals <scratch>/evals --case steady --runs 2 --capture-filter home`, exit 0; `capture-filter.obs.paths`: every file of the run's record `kit:False`, each run's sandbox.json, transcript.jsonl, grading.json and result.json, the case's result.json and summary.json `tilde:True` (the kit's path written `~/src/octo-feather-gh1229-homepaths`).
