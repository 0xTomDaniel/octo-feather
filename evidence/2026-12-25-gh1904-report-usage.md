# gh1904: the factory report shows the week's usage bar from the brake

Change: `octo-feather-lane report` (scripts/lane_reporting.py) prints, after its headline, the Claude account's weekly
use as the lane start's brake reads it now, through the brake's one call for the report (scripts/lane_brake.py
`reported`): a fresh reading taken and stored as a start's, said with the start's bar and figures (Pace.said), never
refused, no setting logged; not read now, the bar of the week's last stored reading, not carried, at its time, and
`usage` under `unread:`; no reading this week, no bar; the brake switched off, until when; a box file that cannot be
used, or a failed brake, said in that line, the rest of the report printed. What it prints: `octo-feather-lane --help`
(report). The verify skill's factory-report feature and drive gain the `usage-read` and `usage-unread` cases. No role
file changes.

Smoke: .agents/skills/verify-octo-feather/features/factory-report.md (the usage-read and usage-unread cases; the drive below follows it)

## verify-octo-feather run factory-report at head e68856b23 (gh1779 eedd05efe, #1903, merged in)

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather run factory-report`: every case PASS, `drive
factory-report PASS`, `run PASS`, exit 0. Evidence records: 20261225T220251Z-0b476c68 (comms#acceptance-report-usage),
20261225T220251Z-66243882 (comms#acceptance-report-usage-unread). The brake's route the testkit provider replaying
tests/gate/kit/fixtures/lane-brake, then a closed port; scratch state, config, kit install and Pi config; no live
Herdr, GitHub or model route. Lines as printed, the scratch kit install shown as <kit>:

- `usage-read` (third line, then the last):

    usage: 7d [=========......|.^................................] (= used, | time, ^ pace line) 19% used, 30.6% of the week elapsed, pace line 34.4% (head start 10%, reserve 10%, usage_head_start from kit default (#lanes-start; none in <kit>/gate-budget.toml), usage_reserve from kit default (#lanes-start; none in <kit>/gate-budget.toml)), 15.4 points of room under it, reset 2026-12-03T03:00:00Z, read at 2026-11-28T06:19:36Z (127.0.0.1:40861)
    unread: Herdr, GitHub (o/r prior)

- `usage-unread` (`env OCTO_FEATHER_NOW=2026-11-28T07:19:36Z octo-feather-lane report`): filled to the last reading's
  19%, not carried; the time's mark, share elapsed, line and room at now (worked by hand in the drive: 31.1%, 34.9%,
  15.9 points):

    clock overridden: OCTO_FEATHER_NOW=2026-11-28T07:19:36Z; usage: not read now (GET 127.0.0.1:33689/v1/models: [Errno 111] Connection refused); last reading at 2026-11-28T06:19:36Z, its use not carried, against the line now: 7d [=========......|.^................................] (= used, | time, ^ pace line) 19% used, 31.1% of the week elapsed, pace line 34.9% (head start 10%, reserve 10%, usage_head_start from kit default (#lanes-start; none in <kit>/gate-budget.toml), usage_reserve from kit default (#lanes-start; none in <kit>/gate-budget.toml)), 15.9 points of room under it, reset 2026-12-03T03:00:00Z
    unread: usage, Herdr, GitHub (o/r prior)

The readings file held the one recorded reading after `usage-read` and after `usage-unread` alike.

The drives that run the report through an archive or a reflection (director-reflection, lane-archive, correction-lane,
correction-intake, spec-pr-merge, parent-resumed) passed at 904e49fdf with a Pi config holding no anthropic route
(pi_without_route: the live reflector's openai provider kept; models.json providers there: google, openai).
