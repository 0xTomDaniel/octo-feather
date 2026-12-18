# gh1780 r8: the owner's answer from its real recording, never the gh store

Code review round 8 on lane gh1780 (range c832dce6..07c26590) blocked on synthetic-recording (tests/gate/kit/testkit/owner_answer.py:57 aliased the fake gh and wrote its store for `octo-feather-inbox answer`; lane_merge_guard.py's show checks passed on a missing read; verify merge-tiers wrote PR and issue state for answer and show) and unlisted-mock (SKILL.md :8, :70 missed inbox-notice's and inbox-call's recorded gh, merge-tiers' Herdr). Fix 931095d2: the owner's answer at PR #36's head M2 recorded for real on 0xTomDaniel/octo-feather-realcase (pr view 36, comment https://github.com/0xTomDaniel/octo-feather-realcase/issues/32#issuecomment-7818487336, merge-guard-1266.json group answer) and replayed with the clock at its minute; answers at heads a PR no longer has given as input, their `answered` line as the inbox writes it.

Smoke: .agents/skills/verify-octo-feather/SKILL.md .agents/skills/verify-octo-feather/features/merge-tiers.md: `verify-octo-feather run` at 931095d2, each PASS: merge-tiers (56 cases; records 20261217T194734Z-c7e8a722 owner-answer, 20261217T194734Z-6682e290 owner, 20261217T194735Z-38103a8f qc-status), inbox-notice (17), inbox-call (37), inbox-merge-ask (8).

The demo, merge-tiers' `answer-merge` then `merge-owner-answer`: `octo-feather-inbox answer gh1255-1266-owner-1 merge` (the owner's terminal, gh replaying the recording) printed `comment: https://github.com/0xTomDaniel/octo-feather-realcase/issues/32#issuecomment-7818487336`; then `octo-feather-lane merge 36 16dc9236b3d0... --repo 0xTomDaniel/octo-feather-realcase`, exit 0:

```text
merged: PR #36 at head 16dc9236b3d0 (lane gh1255-1266-owner)
allowed: PR #36 at 16dc9236b3d0 on the owner's answer merge (ask gh1255-1266-owner-1) of that head, its merge ask (Tier: 3; - failed criterion demo#acceptance-c: repair ticket #99 (recorded case); Waits for: the owner)
```

Cases removed: `answer-head`, `answer-carry`, `qc-answer-fix`, `qc-answer` (their answers now input, no command), `owner-ask-open` (its fact, the ask still open, observed on `merge-owner-after`: the lane log's `raised` line alone).
