# gh1787: a tier 3 merge goes on the owner's inbox answer; the verify skill's merge-tiers drive follows it

Change: `octo-feather-lane merge` (scripts/post_merge.py merge_allowed) allows a tier 3 ask only on the owner's answer
merge to its merge ask, read from the inbox record (scripts/inbox.py merge_answers); no director relay stands in. The
verify skill's merge-tiers feature drives that route: the owner answers with `octo-feather-inbox answer <ask> merge`
in his terminal (cases answer-head, answer-merge, answer-carry), new cases relay-owner-tier3 and merge-owner-answer,
and merge-owner, merge-owner-after, merge-head, merge-carry now expect the owner's answer. No role file changes.

Smoke: .agents/skills/verify-octo-feather/features/merge-tiers.md (the owner's answer cases and the rewritten #36 merge cases; the drive below follows it)

## verify-octo-feather drive merge-tiers at head 0f63e21e

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive merge-tiers`: 55 cases PASS, 0 FAIL, 0
UNREACHABLE, `drive merge-tiers PASS`, exit 0. Evidence records: merge-guard-owner 20261216T172845Z-08bce3de,
merge-guard-owner-answer 20261216T172845Z-da1e24dc, merge-guard-qc-status 20261216T172846Z-766d31bc, merge-digest
20261216T172847Z-7a23429a, merge-digest-veto 20261216T172848Z-4068204b, tier-interface-call
20261216T172849Z-05128292. The testkit's gh and Herdr first on PATH, recorded tapes of
tests/gate/kit/testkit/recordings/merge-guard-1266.json, the owner's one answer from gh's store.

- `merge-owner`: #36 at R, tier 3, no answer: exit 1, `its merge waits for the owner, and no answer merge of the
  owner's is on record for it`, no `pr merge`. PASS.
- `relay-owner-tier3` then `merge-owner-after`: the director's relay of R recorded; the merge still refused the same
  way, PR open. PASS.
- `answer-merge` then `merge-owner-answer`: the owner answers ask gh1255-1266-owner-1 merge at M2 (`inbox: answer to
  gh1255-1266-owner-1 recorded: merge`); `merge 36 M2` merges, stderr `allowed: PR #36 at 16dc9236b3d0 on the
  owner's answer merge (ask gh1255-1266-owner-1) of that head, its merge ask (Tier: 3; ...)`, no relay on record. PASS.
- `answer-head`, `relay-head` then `merge-head`: the owner's answer at R, a relay of R too, the fix F after it: exit 1,
  `the owner's answer merge (ask gh1255-1266-owner-1) on record allows head d44992873d63, the merge was given head
  7f7e09c5147b`, PR open. PASS.
- `answer-carry` then `merge-carry`: the owner's answer at F, M2 a clean merge of the base after it: merged, stdout
  `owner carried: the owner's answer merge (ask gh1255-1266-owner-1) of PR #36 at 7f7e09c5147b carries to
  16dc9236b3d0: ... clean merge of main 16dc9236b3d0: lane hunks identical`. PASS.
- Every other case (tiers, tier 1/2 merges and relays, qc status, digest, veto) PASS unchanged.

## Rerun after review round 1 (a raised, unanswered ask in the refusals; the answer bound to its repo), head 0d4e0ce2

Smoke: .agents/skills/verify-octo-feather/features/merge-tiers.md (the merge-owner cases now over a raised, unanswered ask; owner-ask-open; the rules pointed to, not restated)

`verify-octo-feather drive merge-tiers` at 0d4e0ce2: 56 cases PASS, 0 FAIL, 0 UNREACHABLE, `drive merge-tiers PASS`,
exit 0. Evidence records: merge-guard-owner 20261216T193222Z-1ca5693b, merge-guard-owner-answer
20261216T193222Z-a52500c2, merge-guard-qc-status 20261216T193223Z-44edb1d2, merge-digest 20261216T193224Z-1b337f53,
merge-digest-veto 20261216T193225Z-71fcdc91, tier-interface-call 20261216T193225Z-eb58c4cc.

- `merge-owner`: lane gh1255-1266-owner's merge ask for #36 at R raised in the owner's inbox, unanswered: exit 1,
  `its merge waits for the owner, and no answer merge of the owner's is on record for it in
  0xTomDaniel/octo-feather-realcase`, no `pr merge`. PASS.
- `relay-owner-tier3` then `merge-owner-after`: the director's relay of R recorded beside the open ask: refused the
  same way. PASS. `owner-ask-open`: `octo-feather-inbox show gh1255-1266-owner-1` first line `ask
  gh1255-1266-owner-1: approval, open`. PASS.
- `merge-owner-answer`, `merge-head`, `merge-carry` as above, PASS; every other case PASS unchanged.
