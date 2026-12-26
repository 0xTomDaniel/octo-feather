# gh1903: the head start a box setting, usage_head_start

Change: `octo-feather-lane start` (scripts/lane_brake.py) reads the head start as the reserve is read, usage_head_start
from the box file over the kit's gate-budget.toml (now holding 0.1) over the spec's 0.1; the pace line is drawn from it,
and the usage line names the source of each, `usage_head_start from <source>, usage_reserve from <source>`. A head start
of the wrong kind or range is refused as the reserve is; the two together not under 1 refuses the start naming both
values, each one's source and the fix; a changed value is logged once to the director log. box.template.toml and
schemas/box-settings.schema.json list it. In passing (review notes on #1902): usage()'s docstring no longer says
"projection"; a refusal whose latest wait is another window's line, not the reset, says `wait until <time>`. The verify
skill's lane-start feature and drive follow, and gain the `settings-head-start-bad` and `settings-head-start` cases.
No role file changes.

Smoke: .agents/skills/verify-octo-feather/features/lane-start.md (each usage line's sources, the settings-head-start-bad and settings-head-start cases; the drive below follows it)

## verify-octo-feather run lane-start at head 316f75a98

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather run lane-start`: all 33 cases PASS, `run PASS`, exit 0.
Evidence record of the new criterion: 20261225T212455Z-128a1c55 (acceptance-lane-start-settings-head-start). Testkit
Herdr, systemd and fake gh first on PATH, the brake's route the testkit provider replaying
tests/gate/kit/fixtures/lane-brake, scratch HOME, state, config, Pi config and target; no live Herdr, GitHub or model
route. Lines as printed, the scratch dir shown as <scratch>:

- `settings-head-start-bad` (box file `usage_head_start = 0.95`), stderr:

    octo-feather-lane start: refused (settings): usage_head_start 0.95 from box file <scratch>/config/octo-feather/box.toml and usage_reserve 0.1 from kit default <scratch>/kit-install/gate-budget.toml leave no pace line, the two together under 1; nothing made: set usage_head_start under 0.9 or usage_reserve under 0.05 in <scratch>/config/octo-feather/box.toml, then rerun (the settings, their defaults and meanings: <scratch>/kit-install/box.template.toml)

- `settings-head-start` (box file `usage_head_start = 0.2`), stdout, then refused as existing (lane gh914):

    setting changed: usage_head_start 0.1 -> 0.2 (box file <scratch>/config/octo-feather/box.toml), logged in <scratch>/home/.local/state/octo-feather/director.handoffs.jsonl
    room: 8 of 10 lanes working, 7 parked (lane_limit from kit default <scratch>/kit-install/gate-budget.toml)
    usage: 7d [=========......|....^.............................] (= used, | time, ^ pace line) 19% used, 30.6% of the week elapsed, pace line 41.4% (head start 20%, reserve 10%, usage_head_start from box file <scratch>/config/octo-feather/box.toml, usage_reserve from kit default <scratch>/kit-install/gate-budget.toml), 22.4 points of room under it, reset 2026-12-03T03:00:00Z, read at 2026-11-28T06:19:36Z (127.0.0.1:44365); usage brake off until 2026-12-13T12:00:00Z (usage_brake_off_until from kit default <scratch>/kit-install/gate-budget.toml)

  The director log's setting lines after it: usage_reserve 0.2 and lane_limit 12 (the settings-file case), then one
  `{"kind": "setting", "key": "usage_head_start", "value": 0.2, "previous": 0.1, ...}`.

- `settings-template` (the kit's gate-budget.toml, box.template.toml copied unchanged): `... pace line 34.4% (head start
  10%, reserve 10%, usage_head_start from kit default <scratch>/kit-install/gate-budget.toml, usage_reserve from kit
  default <scratch>/kit-install/gate-budget.toml) ...`, the lane started, nothing logged.

## The wait over two windows (review note on #1902), lane_brake.wait called directly

A 7d window 95% used (over 1 less the reserve, its reset 2026-11-29T00:00Z) beside a 7d_opus window 60% used, reset
2026-12-04T00:00Z, read 2026-11-28T06:19:36Z: the opus line reaches 60% at (0.6 - 0.1) / 0.8 = 0.625 of its week,
2026-12-01T09:00Z, later than the 7d reset. Printed: `...; no lane started, nothing made: wait until
2026-12-01T09:00:00Z, or change usage_reserve in /x/box.toml` (before: `wait for the reset at 2026-12-01T09:00:00Z`,
no reset). The 7d window alone still says `wait for the reset at 2026-11-29T00:00:00Z`.
