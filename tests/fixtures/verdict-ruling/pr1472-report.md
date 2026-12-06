## 2026-12-04T21:17:22Z code-reviewer-gh1458 (code-reviewer)

Verdict: clear
Range: 16884eaef1c636cd0b0958c29bd4c84ede828a25..a5d91906277e04982c666a196ce08cb8ec5dd339

No blocking findings.

Note [class: duplicated-rule]: repository-wide, the qc status-only definition still has a legacy copy in scripts/check-owner-field:54,116. It predates this diff and deliberately checks the entire field-less message for its historical exemption. This diff extracts head_proof's existing predicate, then reuses it in relay_left; relay and merge share relay_proof. No new competing mechanism. scripts/ci_start.py:142 points to merge-ask; test_merge_ask.py:298 asserts an expected refusal, not another executable definition.

Resolved [class: stale-feature-map]: merge-tiers.md now names acceptance-merge-guard-qc-status, its Drive criterion and all three cases. The helper drives the public relay CLI, checking the carry and both refusals. The smoke record and owed eval cover this map change. No further map change required. Known tier-owner-decision-section failure remains outside this diff (#1473).

Rulings: issue-lifecycle.calls.jsonl's last adds call is covered by #1458's earlier quoted owner ruling that qc status commits carry approval, including the negative cases that bound status-only. quality.calls.jsonl's last adds call is covered by issuecomment-7418122097: labelled fields plus exact facts, no standing reader verdict, irreducible cases flagged. The replaced part 2 is absent from the final diff.

Checked: full three-dot diff and commit history; AGENTS.md, ADR 0008 and relevant skills/specs; owned-rule searches; recordings, scenarios, qc.toml, map, drive and smoke. New assertions have independent specified outcomes, with Git deriving fixture identities, not the expected decisions. Seam command passed for #1466 before 7df17fba. Standalone qc_status and changed left scenario passed; six other guard scenarios passed. Broader rerun incomplete: direct pytest requires GATE_RECIPES; a subsequent scenario loop timed out. No full-gate claim. git diff --check passed; tracked tree unchanged.

Owner decision: qc status-only commits carry relay approval; agent-output criteria use factual proof, in the two spec edits, covered by the linked owner rulings.
Check: scripts/merge_ask.py: relay carries across qc status-only commits and proved clean main merges (issue-lifecycle#gates-merge-guard) | reads: commit subjects, parents, paths and merge/diff facts | class: exact
Check: scripts/post_merge.py: list noncarrying commits, excluding qc status-only commits (issue-lifecycle#acceptance-merge-guard-qc-status) | reads: commit facts and resolution verdicts | class: exact
Owner: scripts/merge_ask.py: qc status-only predicate | restated: scripts/check-owner-field:19, scripts/check-owner-field:54
Owner: docs/specs/issue-lifecycle.spec.html#gates-merge-guard: qc status-only commits carry relay approval | restated: scripts/post_merge.py:3807, scripts/post_merge.py:3843
Owner: docs/specs/quality.spec.html#qc-results: agent-output criteria use labelled fields and exact facts | restated: none
Prior art: none

