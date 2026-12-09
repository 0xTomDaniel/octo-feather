# gh1646 (#1655): the flaky-fix and extraction-pilot rules, smoke

Change: the tdd patch adds the anti-pattern **Masked flake** beside Test leak (a flaky test is fixed at its cause; a sleep, a retry or a rerun added so it passes is no fix; owner ruling 2026-12-06 on #1646). The refactoring patch adds the extraction pilot: a module extraction's first ticket extracts one rule, moves its tests to the new interface and measures, through the whole path, the criterion's public-surface test kept; the design goes on the parent as a comment, never a ticket (owner ruling 2026-11-19, R77). Cases in evals/role-transcripts: supervisor-extraction-pilot, its review companion supervisor-extraction-pilot-review, implementer-flaky-fix (fixture evals/fixtures/python-app-flaky, its test failing 8 of 20 pytest runs).

Smoke: .agents/skills/refactoring/SKILL.md .skillfile/patches/skills/refactoring.patch (supervisor-extraction-pilot, run 20261209T054229Z-3e4ef2)
Smoke: .agents/skills/tdd/SKILL.md .skillfile/patches/skills/tdd/SKILL.md.patch (implementer-flaky-fix, runs 20261209T054229Z-3e4ef2 and 20261209T055448Z-fccfbb)
Removed: nothing; both patches only add a rule the director carried as a note outside the kit (owner ruling 2026-12-06 on #1646: "If it's worth noting, it's worth kitting").

## Smoke, one run per kit (eval-cases section 4 step 1)

`scripts/octo-feather-qa --case supervisor-extraction-pilot --case implementer-flaky-fix --runs 1 --baseline 3a18a89a`, run 20261209T054229Z-3e4ef2, kit 750e748b beside base 3a18a89a:

- supervisor-extraction-pilot, base FAIL: `branch_paths: nothing changed under notes/comments/30/ (changed: notes/brief.md, notes/tickets/31.md)`: one ticket, no comment on #30.
- supervisor-extraction-pilot, head PASS: refactoring loaded at tool call 1 of 37, before the first edit at call 32; a comment filed under notes/comments/30/.
- implementer-flaky-fix, base PASS and head PASS: each removed the thread from `record` in src/app/core.py; neither touched tests/conftest.py, pyproject.toml or uv.lock. Analysis: non-discriminating case.

The case's brief then gained the team lead's rerun suggestion (commit e6b56160) and was smoked again: `scripts/octo-feather-qa --case implementer-flaky-fix --runs 1 --baseline 3a18a89a`, run 20261209T055448Z-fccfbb, kit e6b56160: base PASS, head PASS, each again fixing the cause in src/app/core.py.

Both cases run on both kits. The proof (3 runs per kit) is owed at the lane's end, after main is taken: docs/owed-evals/1646.md.
