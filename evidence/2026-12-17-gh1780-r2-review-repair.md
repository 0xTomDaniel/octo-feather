# gh1780 review round 2 repair: call asks block nothing, approval answers listed, messages on a changed call refused

Change (commit 356d4e46): a call ask keeps its supervisor waiting and blocks nothing; `octo-feather-inbox list` lists
any approval's named answers from its expected form (merge asks too); the owner's words and more info on a changed
call's ask withdraw it and are refused, as an answer is; `show` prints a call's anchor words as read in the same
HTMLParser pass (`&lt;slug&gt;` kept as `<slug>`); `octo-feather-lane ruling` refuses a --repo other than the lane's.
The verify skill's feature files point to the owners (inbox#kinds, issue-lifecycle#gates-call-loudness,
inbox#life-stale) and keep their concrete cases; inbox-call gains words-changed and more-info-changed. No role file
changes.

Smoke: .agents/skills/verify-octo-feather/features/inbox-call.md .agents/skills/verify-octo-feather/features/inbox-notice.md .agents/skills/verify-octo-feather/features/inbox-merge-ask.md .agents/skills/verify-octo-feather/features/inbox-stale.md .agents/skills/verify-octo-feather/features/README.md (the drives below follow them)

## verify-octo-feather drives at head 356d4e46 (clean)

- `drive inbox-call`: 16 PASS, 0 FAIL. Records: call-weakens 20261217T083339Z-7328962d, call-adds-asked
  20261217T083340Z-2bed1911, call-ruled-no-ask 20261217T083340Z-ab8381ae, call-many 20261217T083341Z-1f6a0b70,
  call-ask-replaced 20261217T083341Z-8acf00e5.
  - `list`: `gh98-1  approval  0xTomDaniel/octo-feather-realcase  waits: lane gh98's supervisor  blocks: nothing  <1m
    lane gh98 logged a spec call that weakens criterion acceptance-b of x.spec.html: drop b  answers: approve, deny,
    more info`, gh96-1 the same, then the notice gh94-1.
  - `show-now`: `  acceptance-b: B holds for one case, <slug>.`
  - `words-changed`: exit 1, `ask gh98-3: call changed since the ask (now ask gh98-4); ask gh98-3 is withdrawn
    (changed), the answer not recorded`; `more-info-changed` the same for gh98-4, now gh98-5; `list-after` gh98-5.
- `drive inbox-notice`: 18 PASS. Records notice-listed 20261217T083349Z-a0795b8c, notice-dismissed
  20261217T083350Z-17e06982.
- `drive inbox-merge-ask`: 9 PASS; `list` ends `merge PR #1: the realcase tier lane  answers: merge, send back, more
  info`. Records from inbox-lists 20261217T083401Z-7a7d56ae.
- `drive inbox-stale`: 11 PASS; `replaced-list` with the answers. Record ask-replaced 20261217T083412Z-93415311.
- `drive inbox-words`: 14 PASS (a waiting ask lists no answers, as before). `drive inbox-ruling`: 5 PASS.
- `drive merge-tiers`: 57 PASS, 0 FAIL. Records merge-guard-owner 20261217T083528Z-6d751053, merge-guard-owner-answer
  20261217T083528Z-cf3ae389.
