# gh1789: the day's merge digest is an inbox notice; the report's owner queue reads the inbox

Change: `octo-feather-lane digest` (scripts/merge_digest.py), once it makes a digest, raises a lane-less notice in the
owner's inbox (scripts/inbox.py director_notices: its lines in the director log, ids `director-<n>`); the same digest
still open is one notice. `octo-feather-lane report` (scripts/lane_reporting.py) lists each open inbox ask that is no
notice as a pending owner gate, beside the hand-written gate lines. The verify skill's inbox-notice feature drives the
digest notice (new cases digest, digest-listed, digest-again, digest-listed-again); its inbox-merge-ask feature drives
the report's owner queue over the raised merge ask and another lane's spec review gate (new cases report,
report-after; comms#acceptance-report-owner-queue a drive criterion there). No role file changes.

Smoke: .agents/skills/verify-octo-feather/features/inbox-notice.md (the digest cases; the drive below follows it)
Smoke: .agents/skills/verify-octo-feather/features/inbox-merge-ask.md (the report cases; the drive below follows it)
Smoke: .agents/skills/verify-octo-feather/features/factory-report.md (its gotcha now points to the inbox-merge-ask drive; no case changed)
Smoke: .agents/skills/verify-octo-feather/features/README.md (the two features' summaries)

## verify-octo-feather drives, working tree on 2dc26c2e

- `drive inbox-notice`: PASS, every case. `digest`: exit 0, stdout the 2026-12-08 digest of 0xTomDaniel/octo-feather
  ending `sha256 10a39d1a1af9`, stderr `inbox: notice director-1 is in the owner's inbox: merge digest of 2026-12-08
  (0xTomDaniel/octo-feather): 4 merged, sha256 10a39d1a1af9`. `digest-listed`: the question gh98-1, then
  `director-1  notice  0xTomDaniel/octo-feather  nothing to answer  <1m  merge digest of 2026-12-08 ...`.
  `digest-again`: `... director-1 is already in the owner's inbox ...`; the list still two lines.
- `drive inbox-merge-ask`: PASS, every case. `report`: owner queue `lane gh99 gate spec-review asked
  2026-12-10T22:15:52Z (4h0m ago)`, then `lane gh98 gate merge asked 2026-12-11T02:15:5xZ`. `report-after` (gh98-1
  answered merge): lane gh99's line alone.
- `drive merge-tiers`: PASS (its digest, digest-due, digest-sent and digest-none cases read the director log, which now
  also holds the digest's notice line).
