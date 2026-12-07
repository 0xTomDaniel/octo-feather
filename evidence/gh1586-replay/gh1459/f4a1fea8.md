## 2026-12-04T20:23:00Z code-reviewer-gh1459 (code-reviewer)

Verdict: blocking
Range: 16884eaef1c636cd0b0958c29bd4c84ede828a25..26cfb4a8e172f1a372e059a3ee5b1763a3fae8fd

block | class: prose-duty | agents/supervisor.md:60 adds “the pilot starts with `octo-feather-lane promote <slug>`”. ADR 0008 Duties requires mechanical when/how in a triggered command or skill, not role prose without an exception rationale. This leaves the required first commit dependent on the supervisor remembering a command. Put promotion's when/how in a skill (role names it), or hook the pilot-start event; retain the release/prototype distinction.

note | class: incomplete-role-smoke | evidence/2026-12-04-gh1459-1461-prototype-promotion.md:12 proves the promotion command, not a supervisor following its changed instructions. The owed eval acknowledges that gap; do not present this as observed supervisor compliance.

note | class: duplicated-rule | Removing-commit shape repeated in code help/docstrings listed below; non-blocking under Verdict's code-comment exception.

Checked: all 25 changed files, including bundle refs/history, tapes, scenarios, verify drives, role changes and evidence. AGENTS.md, ADRs 0008/0032, specified criteria/boundaries, ticket and worker report read. Production decisions are general, not realcase-keyed. Existing accepted_commit exception extended using candidate ancestry and exact withdrawal trees; no independent acceptance/store mechanism. Strip recognition shared with promotion and restricted to the candidate's direct, exact-tree removal. Tests enter public commands, use real git and recorded gh responses; expectations come from recordings/spec examples, not production helpers. All three seam checks passed before fe4af8a7.

Validation: five named pilot tests passed. Additional scratch CLI runs proved behind-main, dirty-tree, conflict and already-promoted refusals preserve HEAD and tracked state. Live PR #62 is merged with spec/status only; draft #65's first commit matches the tape. No full gate, QC or eval run. Repository clean.

Check: scripts/check-owner-field: Owner presence with accepted-history exceptions (ADR 0008; accepted-commit ruling) | reads: messages, status accepted_commit, git ancestry/trees | class: exact
Check: scripts/octo-feather-spec-pr: accepted spec and exact removing/status commits (prototyping#to-main-strip) | reads: acceptance, git commits/trees | class: exact
Check: scripts/lane_promote.py: first promotion and refusal conditions (prototyping#boundary-promotion) | reads: git history, trailers, branch/index/tree | class: exact
Owner: scripts/octo-feather-spec-pr: removing-commit shape | restated: scripts/lane_promote.py:53, scripts/lane_promote.py:189, tests/gate/kit/spec_pr.py:843
Owner: scripts/check-owner-field: accepted prototype-history exception | restated: tests/gate/kit/owner_field.py:235
Owner: scripts/lane_promote.py: promotion command interface | restated: none
Prior art: existing Git 2.43.0 verified locally | released: not rechecked | activity: not rechecked | adoption: established system tool | license: GPL-2.0 | reason: invokes existing real git; stdlib parsing follows AGENTS.md; no new dependency or replacement infrastructure


<!-- gh1586 replay: the reviewer's findings as Finding lines (gh1459.labels.json) -->
Finding: block | class: prose-duty | kind: rule | at: agents/supervisor.md:60 | breaks: docs/adr/0008 Duties
