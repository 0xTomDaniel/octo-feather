# gh1836: the role-launch verify map drives each launch's compaction point

Change: .agents/skills/verify-octo-feather/features/role-launch.md links roles#acceptance-compaction-point, -defaults and -none, adds the drive criterion roles#acceptance-compaction-defaults with two cases (`compaction-implementer`, `compaction-code-reviewer`: `pi-role --json`, no box settings file, the code reviewer's overlay on google/gemini-4-neon, thinking medium, in a scratch XDG_CONFIG_HOME), and names the tagged tests that prove the point and none criteria (a real Pi run). features/README.md's role-launch line names the compaction point. The helper's role-overlay `show-parses` case checks that no overlay is said, not an empty stderr: every launch now says its compaction point (roles#launch-compaction).

Smoke: .agents/skills/verify-octo-feather/features/role-launch.md (verify-octo-feather run role-launch, below)
Smoke: .agents/skills/verify-octo-feather/features/README.md (the role-launch line; launch and doctor in each run below)

## Runs on this checkout, scratch run and evidence dirs

- `verify-octo-feather run role-launch`: PASS compaction-implementer (stderr: compaction point 367,000 tokens for anthropic/claude-opus-5-5 from the kit's list), PASS compaction-code-reviewer (`--model google/gemini-4-neon`, 512,000 from the kit's list); evidence record 20261221T202357Z-5292feb1 (roles#acceptance-compaction-defaults). The drive fails three cases it failed the same way at gh1835 b14dceee4 without this change (one run there): identity-unset-general-worker and identity-applied (the merge driver's GIT_CONFIG_ lines), list-once-shaper (the box's own ~/.config/octo-feather/agents/shaper.md read by a kit copy with no environment).
- `verify-octo-feather run role-overlay`: PASS applies, show, show-parses, show-none; evidence record 20261221T202400Z-dab8b369.

No live Herdr, GitHub or model route.

## Rerun after the owner's rulings (points per vendor, any vendor/id model), commit 88e5c12b4

- `verify-octo-feather run role-launch`: PASS compaction-implementer and compaction-code-reviewer (each stderr naming its model's vendor's point from the kit's list); evidence record 20261221T225212Z-359fd6b1. The same three cases as before fail, unrelated.
- `verify-octo-feather run role-overlay`: PASS applies, show, show-parses, show-none; evidence record 20261221T225216Z-44625da9.
