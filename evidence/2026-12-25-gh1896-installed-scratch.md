# gh1896: a worktree's gate uses the installed kit for the factory's scratch folder; every removal logged

Rule: quality spec #recipes-installed-scratch, #acceptance-gate-installed-scratch, #acceptance-scratch-removal-logged (#1895, #1896).

Smoke: .agents/skills/verify-octo-feather/features/scratch-roots.md driven live from this worktree at 4644df0ad:
`verify-octo-feather launch` (ready), then `verify-octo-feather drive scratch-roots`: PASS, every step, evidence record
20261225T113001Z-29fd4857 (criterion quality#acceptance-verify-map-current). The drive's own roots went through the
installed copy (`verify-octo-feather: scratch by ~/src/octo-feather-kit/scripts/octo-feather-scratch (the
installed kit's) in /tmp/of-1000`); its new steps: `sweep` (the killed root's line in the drive's scratch log, rule,
owner and copy) and `copy` (this checkout's copy, `a folder of its own`).

The red before (drive record 20261225T095149Z-373c7b95 at a WIP head since rewritten, the admit-refused observation
unfiltered): FAIL admit-refused, the drive's state dir log now holding removal lines beside the memory lines; fixed by
reading its memory lines only.

Final review fix (installed-copy-bypass, unread-log-lines) at 82fd1311b: `verify-octo-feather drive scratch-roots` PASS,
evidence record 20261225T135335Z-993d1b99. tests/gate/kit/gate_installed_scratch.py shapes, run as its items: each asker
(the install, a clone on main, a lane's worktree, a detached and a mid-rebase one, an edited clone, a clone with an edited
handoff_log.py, a lone copy) under each PATH shape (herdr-spawn's, no kit, a justfile's, uv's, twice, last, git
failing): `copy` names the first copy on PATH that proves it, else the asker when it does, else no installed copy
found; `sweep` on the factory's folder runs only where the asker is that copy, else exit 77. Red at the review head's
code: every draft asker's sweep exited 0 in the herdr-spawn and no-kit shapes. `just fast` at 82fd1311b: 827 passed;
the box's scratch log gained no removal of a root of /tmp/of-1000 by this worktree's copy.
