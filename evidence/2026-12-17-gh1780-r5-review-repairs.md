# gh1780 r5: review round 5 repairs, refusal first

Code review round 5 on lane gh1780 (verdict 45f3bc10, range c832dce6..d14a59f5) blocked on stale-ask (twice), unbound-approval and duplicated-code. By the owner's ruling of 2026-12-07 (#1586, a precondition before recovery machinery) and the director's for this lane, each recurring class is refused at the one place every entry point passes (branch gh1780-r5: fix e1fc20f5, drives 7d24ec58; the director's ruling through the same check b63b1e22). No role file changes.

- stale-ask: scripts/inbox.py `_subject` (one live check of an open merge or call ask's subject) and `_holds` (its refusal), passed by answer (pick, words, more info), show (`current`), read, explain, reply and the director's ruling (answer_ruling: checked before it posts, its own head check deleted); list reads its mark, the merge raise's takeover its replacement. Deleted: head_moved, _moved, _call_moved, _call_holds, _call_check, _record's second head check, _record_call's withdraw.
- unbound-approval: scripts/merge_ask.py Calls.approvals keyed by the call (log and line), storage and retrieval.
- duplicated-code: raise_merge and _raise raise through _raise_line; raise_merge reads _effects.

Smoke: .agents/skills/verify-octo-feather/: `verify-octo-feather drive` at b63b1e22, each PASS: inbox-call (new case show-changed; changed-call refusals naming the new ask), inbox-merge-ask, inbox-stale (answer-stale's refusal names both heads and the merge-ask rerun; new cases words-stale, show-stale, ruling-stale), inbox-words (its tape holds the head read once per command on the open ask), inbox-ruling (its tape holds the head read the ruling's check makes), merge-tiers (owner-ask-open and qc-fix-shown read the PR's head first). Records: inbox-call 20261217T165851Z-1b0658eb, inbox-merge-ask 20261217T165905Z-e55b1038, inbox-stale 20261217T165832Z-66f50303, inbox-words 20261217T165915Z-0306c43f, inbox-ruling 20261217T165920Z-439973e8, merge-tiers 20261217T170023Z-a627de13. (The first drives, at 7d24ec58: inbox-call 20261217T163531Z-21c567b5, inbox-merge-ask 20261217T163547Z-63100cf1, inbox-stale 20261217T163600Z-d6ff55c7, inbox-words 20261217T163609Z-93f9cb96, inbox-ruling 20261217T163615Z-4a8b8ae3, merge-tiers 20261217T163718Z-edf95105.)

The demo, inbox-stale's answer-stale case (stderr, exit 1, nothing recorded, no comment, the supervisor not woken):

```text
octo-feather-inbox answer: ask gh98-1: PR #99's head moved since the ask (asked at 773f03e22235, now 11ab7afcf27d); ask gh98-1 is withdrawn (head moved): a fresh ask: rerun octo-feather-lane merge-ask 99 at the PR's head; nothing recorded
```
