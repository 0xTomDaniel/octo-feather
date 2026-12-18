# gh1791: the owner approves or denies a call on its ask

Change (commit ce87f568): `octo-feather-inbox answer <ask> approve|deny` on a call ask posts the comment on the
lane's issue with the call as logged, records the answer and wakes the supervisor; an approval is linked from the
call's line as its ruling, and `octo-feather-lane merge-ask` reads that call tier 2 while it reads as approved. The
verify skill's inbox-call feature gains the Answers cases (deny, the denial acted on, approve, the approved tier). No
role file changes.

Smoke: .agents/skills/verify-octo-feather/features/inbox-call.md .agents/skills/verify-octo-feather/scripts/verify-octo-feather (the drives below run them)

## verify-octo-feather drives at head 336a58ca (clean; its tree is ce87f568's, only the message reworded)

- `drive inbox-call`: PASS, 23 cases. Records: call-ask-denied 20261217T102550Z-430e0fe3, call-denied
  20261217T102550Z-ac54bf08, call-approved-tier 20261217T102551Z-2b83803f (and call-weakens
  20261217T102547Z-b240c6d5, -adds-asked 20261217T102548Z-436c7fd1, -ruled-no-ask 20261217T102548Z-b4c6fe0d, -many
  20261217T102549Z-34c67220, -ask-replaced 20261217T102549Z-c00212d7).
  - `deny`: `inbox: answer to gh98-1 recorded: deny`, `comment: .../issues/98#issuecomment-7802127177`, `lane gh98's
    supervisor woken (zs1:p1)`.
  - `denied-calls`: `1. weakens DENIED (2026-12-11T00:20:00Z: the owner denied): ..., lane gh98, role supervisor, ...`.
  - `approved-tier`: `Tier: 2`, `- spec call demo 2026-12-17T09:00:00Z adds acceptance-c: approved by the owner on its
    ask, https://github.com/0xTomDaniel/octo-feather-realcase/issues/98#issuecomment-7802194709`, `Waits for: nobody`.
- `drive inbox-merge-ask`: PASS (answer merge unchanged). `drive inbox-words`, `drive inbox-stale`: PASS.
- `drive merge-tiers`: PASS, 61 cases.
