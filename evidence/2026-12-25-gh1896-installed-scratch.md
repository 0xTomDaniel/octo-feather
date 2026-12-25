# gh1896: a worktree's gate uses the installed kit for the factory's scratch folder; every removal logged

Rule: quality spec #recipes-installed-scratch, #acceptance-gate-installed-scratch, #acceptance-scratch-removal-logged (#1895, #1896).

Smoke: .agents/skills/verify-octo-feather/features/scratch-roots.md driven live from this worktree at 104dd0d52:
`verify-octo-feather launch` (ready), then `verify-octo-feather drive scratch-roots`: PASS, every step, evidence record
20261225T101856Z-e38f7799 (criterion quality#acceptance-verify-map-current). The drive's own roots went through the
installed copy (`verify-octo-feather: scratch by ~/src/octo-feather-kit/scripts/octo-feather-scratch (the
installed kit's) in /tmp/of-1000`); its new steps: `sweep` (the killed root's line in the drive's scratch log, rule,
owner and copy) and `copy` (this checkout's copy, `a folder of its own`).

The red before (drive record 20261225T095149Z-373c7b95 at a WIP head since rewritten, the admit-refused observation
unfiltered): FAIL admit-refused, the drive's state dir log now holding removal lines beside the memory lines; fixed by
reading its memory lines only.
