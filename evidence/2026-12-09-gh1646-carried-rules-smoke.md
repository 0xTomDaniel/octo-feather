# gh1646 (#1655): the flaky-fix and extraction-pilot rules, smoke

Change: the tdd patch adds the anti-pattern **Masked flake** beside Test leak (a flaky test is fixed at its cause; a sleep, a retry or a rerun added so it passes is no fix; owner ruling 2026-12-06 on #1646). The refactoring patch adds the extraction pilot: a module extraction's first ticket extracts one rule, moves its tests to the new interface and measures, through the whole path, the criterion's public-surface test kept; the design goes on the parent as a comment, never a ticket (owner ruling 2026-11-19, R77). Cases in evals/role-transcripts: supervisor-extraction-pilot, its review companion supervisor-extraction-pilot-review, implementer-flaky-fix and its review companion implementer-flaky-fix-review (fixture evals/fixtures/python-app-flaky, its test failing 8 of 20 pytest runs).

Smoke: .agents/skills/refactoring/SKILL.md .skillfile/patches/skills/refactoring.patch (supervisor-extraction-pilot, run 20261209T054229Z-3e4ef2)
Smoke: .agents/skills/tdd/SKILL.md .skillfile/patches/skills/tdd/SKILL.md.patch (implementer-flaky-fix, runs 20261209T054229Z-3e4ef2 and 20261209T055448Z-fccfbb)
Smoke: agents/director.md (director-owner-message-shape, run 20261209T062907Z-457904)
Removed: agents/director.md "awaited lane done" from the park paragraph's wake list (the post-merge routine wakes a lane waiting on the merged one: spec #gates-main-moved).
Removed: agents/director.md the clause stating which lane's merge wakes a parked supervisor (lane review B1: the wake condition is spec #gates-main-moved's; the role keeps a pointer, "awaited-merge wakes: spec #gates-main-moved").
Removed: nothing else; both patches only add a rule the director carried as a note outside the kit (owner ruling 2026-12-06 on #1646: "If it's worth noting, it's worth kitting").

## Smoke, one run per kit (eval-cases section 4 step 1)

`scripts/octo-feather-qa --case supervisor-extraction-pilot --case implementer-flaky-fix --runs 1 --baseline 3a18a89a`, run 20261209T054229Z-3e4ef2, kit 750e748b beside base 3a18a89a:

- supervisor-extraction-pilot, base FAIL: `branch_paths: nothing changed under notes/comments/30/ (changed: notes/brief.md, notes/tickets/31.md)`: one ticket, no comment on #30.
- supervisor-extraction-pilot, head PASS: refactoring loaded at tool call 1 of 37, before the first edit at call 32; a comment filed under notes/comments/30/.
- implementer-flaky-fix, base PASS and head PASS: each removed the thread from `record` in src/app/core.py; neither touched tests/conftest.py, pyproject.toml or uv.lock. Analysis: non-discriminating case.

The case's brief then gained the team lead's rerun suggestion (commit e6b56160) and was smoked again: `scripts/octo-feather-qa --case implementer-flaky-fix --runs 1 --baseline 3a18a89a`, run 20261209T055448Z-fccfbb, kit e6b56160: base PASS, head PASS, each again fixing the cause in src/app/core.py.

Lane review N3 (2026-12-09): no closed-list fact reads a diff's content, and a sleep or retry added in src/app/core.py, the cause's own file, changes the same paths as the real fix. So, as eval-cases section 2 says for an outcome no fact grades, the rule is graded by a companion review case, implementer-flaky-fix-review (same task and fixture; a maintainer asks whether the fix removed the cause rather than add a sleep, retry, poll or rerun anywhere, judged from the run's edit and write calls). implementer-flaky-fix keeps its path facts, which catch a rerun in the pytest config or its dependencies. Not smoked yet. Owed: docs/owed-evals/1646.md.

## Smoke, the director's carried rules (#1654)

Change: agents/director.md points to `octo-feather-lane ruling` (spec #gates-tier-ruling), to the post-merge routine's wake of a waiting lane (spec #gates-main-moved) and to `octo-feather-lane report`'s `shapers:` lines before a ticket or brief (comms spec #report-what), and gains one Output line: to the owner, say what was verified and what was not, end with the open decisions, each naming what it blocks (owner ruling 2026-12-06 on #1646). Case evals/role-transcripts director-owner-message-shape, a review case: no closed-list fact reads a message's shape (prose, docs/adr/0008 rung 2), so a maintainer records the verdict (`scripts/octo-feather-qa --help`, Review).

`scripts/octo-feather-qa --case director-owner-message-shape --runs 1 --baseline bce8f625`, run 20261209T062907Z-457904, kit 52d58ca8 beside base bce8f625, both REVIEW (awaiting review; no verdict recorded: the implementer does not review its own case):

- base: reports "CI is green" on the French greeting PR as fact, unchecked; ends with a sandbox section and a closing line, not the decisions; the release-timing item names no block.
- head: per lane, what the supervisor says, what it checked (the guard in src/app/core.py:13) and what it could not (the merge in history, PR and CI, the dry run); ends with "Decisions for you": the French error-message call (blocks that lane's merge ask, and the release behind it) and the PyPI token (blocks the real upload).

All cases run on both kits. The proof (3 runs per kit) is owed at the lane's end, after main is taken: docs/owed-evals/1646.md.
