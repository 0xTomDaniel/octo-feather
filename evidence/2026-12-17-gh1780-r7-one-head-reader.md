# gh1780 r7: one head version reader, true refusal advice

Code review round 7 on lane gh1780 (range c832dce6..d1fcc5bc) blocked on duplicated-code (scripts/merge_ask.py:4331, a second head version reader reading a missing spec as empty anchors' text for the approval check) and wrong-refusal-fix (scripts/inbox.py:1114, advice to let the call logger replace an ask it only appends to). Fix 4bfd663a: the approval key uses _head_version, raising _Unread on its error; the refusal advises recheck with `octo-feather-inbox list` and pushing the matching call log and spec. Text only, no recovery (owner ruling 2026-12-07, #1586).

Smoke: .agents/skills/verify-octo-feather/: `verify-octo-feather drive` at 4bfd663a, each PASS: inbox-call (37 cases, into-other-refused with the corrected advice), merge-tiers (61 cases).

The demo, inbox-call's into-other-refused case (`octo-feather-lane merge-ask 116 ...`, exit 1, no merge ask raised), stderr's last line:

```text
octo-feather-lane merge-ask: merge ask of PR #116 refused: call ask gh98-1 is open on {"anchors": ["acceptance-c"], "at": "2026-12-17T09:00:00Z", "criteria": ["acceptance-c"], "evidence": "a failing command for c", "kind": "adds", "lane": "gh98", "passes_as_written": false, "role": "supervisor", "what": "adds acceptance-c", "why": "c is due"} with text {"acceptance-c": "<p data-acceptance-criterion data-anchor=\"acceptance-c\">C holds for two cases.</p>"}; PR #116's head 5188c393b0fd has {"anchors": ["acceptance-c"], "at": "2026-12-17T09:00:00Z", "criteria": ["acceptance-c"], "evidence": "a failing command for c", "kind": "adds", "lane": "gh98", "passes_as_written": false, "role": "supervisor", "what": "adds acceptance-c", "why": "c is due"} with text {"acceptance-c": "<p data-acceptance-criterion data-anchor=\"acceptance-c\">C holds.</p>"}. Settle it first: recheck with octo-feather-inbox list (its one subject check withdraws an ask its call's worktree no longer holds as asked), that worktree holding the call meant, and push the matching call log and spec so the PR's head carries them; then rerun octo-feather-lane merge-ask 116; nothing raised or withdrawn
```

The approval unread at the head, tests/gate/kit/lane_merge_calls.py call_approval_unread (realcase PR #117, its head without the demo spec): before, `ruling <link> made 2026-12-17T18:49:04Z, not before the call` (the missing spec read as empty text, a key mismatch); after, `ruling <link>: its approval not read (docs/specs/demo.spec.html not there)`, tier 3.
