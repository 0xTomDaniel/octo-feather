## 2026-12-06T11:35:49Z code-reviewer-gh1459 (code-reviewer)

Verdict: blocking
Range: ab77d79f3a1d066d64676b0edeec2e709b5b48df..0a2bd60cef32724a31dca82cea40c0b4d062ba75

block | class: partial-promotion | scripts/lane_promote.py:178-179,205-215: legitimate file-to-directory replacement cannot resume. Actual CLI reproduction at H: base has a.txt; prototype deletes it, adds a.txt/child containing "proto\n", and adds z.txt. Kill promote's process group while z.txt's smudge filter blocks, after a.txt/child exists. No user edits. HEAD remains main, index.lock remains; two reruns exit 1 "uncommitted changes", leaving the partial checkout. worktree_entry(a.txt) returns ("?", "") for the directory; interrupted() compares it against the old file entry or None and refuses. The uninterrupted promotion succeeds cleanly.
Consequence: legitimate interrupted promotion remains stranded, violating #1462 acceptance-promotion's "a rerun ends promoted", HELP promote's recovery promise, and ADR 0008 rung 2's exact-decision rule. Recognize directory/file transitions against both trees while preserving rejection of unrelated user files. Add this literal CLI case.
Evidence: /tmp/gh1459/repro-dirchange.py, /tmp/gh1459/repro-dirchange.json; scratch /tmp/gh1459-dirchange-uvpatmvp/normal.

Previous staged-edit/mode losses resolved: reran /tmp/gh1459/repro-final2.py at H. Normal interruption resumes; unstaged outside/inside edits, staged outside/inside edits, and chmod 0755 each refuse with recorded HEAD/status/index text/mode unchanged. Results: /tmp/gh1459/repro-final3.json.

Untag rechecked: exactly three specified decorators removed historically; no remaining test tag for roles#acceptance-general-worker-no-implementation, no other tag removed. No untag change in this delta.

note | class: duplicated-rule | Recovery conditions remain repeated in docstrings/evidence below; non-blocking.

Checked: complete non-status delta and touched surface, PR head, live #1462, AGENTS.md, standards, assertions/seams, writer report/Prior art, owned-rule search, diff --check. CLI seam recorded before a1489b44. Selected killed_checkout test passed; 16 selected grader cases passed. Full green gate note at H verified (813s); no full gate, QC or eval run. Repository clean, no repository edits. Status-only 854260a7 excluded.
Check: scripts/lane_promote.py: resume compatible pending promotion, refuse unrelated changes (HELP promote, #1462) | reads: Git refs/trailers, HEAD, pid/lock, index/worktree entries | class: exact
Owner: scripts/lane_promote.py: HELP promote recovery conditions | restated: scripts/lane_promote.py:129, scripts/lane_promote.py:189, scripts/lane_promote.py:230, tests/gate/kit/prototype_promote.py:440, tests/gate/kit/prototype_promote.py:511, evidence/2026-12-04-gh1459-1462-promotion-conflict.md:22
Prior art: existing Git 2.43.0 ls-tree/ls-files/diff/hash-object/reset; Python stdlib | reason: real Git tooling, no library added; AGENTS.md permits kit stdlib


<!-- gh1586 replay: the reviewer's findings as Finding lines (gh1459.labels.json) -->
Finding: block | class: partial-promotion | kind: robustness | at: octo-feather-lane promote | from: a promotion replacing file a.txt by directory a.txt/child, killed inside checkout | planted: a blocking smudge filter on z.txt and a kill of the promote process group | fix: recover
