# gh1902: lane start decided on the pace line, the week shown as one bar

Change: `octo-feather-lane start` (scripts/lane_brake.py) sets each weekly window's use against its pace line,
head start + (1 - usage_reserve - head start) x the share of the week elapsed (head start 0.1), the window with the
least room deciding, and no longer projects a course to the reset; every start with a reading shows the week as one
bar (filled to the use, marks at the time and the line) and the figures beside it; a refusal names the time the line
reaches the use, or the reset when the use is over 1 less the reserve; a carried reading is carried to now, not to the
reset. What it prints: `octo-feather-lane start --help`. The verify skill's lane-start feature and drive follow, and
gain the `busy-hour` (in `start`), `head-start` and `head-start-beyond` cases. No role file changes.

Smoke: .agents/skills/verify-octo-feather/features/lane-start.md (each brake case's expected lines, the busy-hour, head-start and head-start-beyond cases; the drive below follows it)

## verify-octo-feather run lane-start at head d6e9ede72

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather run lane-start`: every case PASS, `drive lane-start
PASS`, `run PASS`, exit 0. Evidence records: 20261225T204710Z-c15c7e7f (acceptance-lane-start-clear),
20261225T204711Z-7fdd25a3 (-usage), 20261225T204711Z-d56e2711 (-carried), 20261225T204712Z-e341ef30 (-usage-off),
20261225T204713Z-45377e12 (-usage-off-ended), 20261225T204713Z-9c6fc88e (-usage-off-no-time),
20261225T204713Z-f0831d49 (-busy-hour), 20261225T204714Z-5119096d (-head-start), 20261225T204714Z-a3bb9fed
(-settings-file), 20261225T204715Z-06b38694 (-settings-template). Testkit Herdr, systemd and fake gh first on PATH,
the brake's route the testkit provider replaying tests/gate/kit/fixtures/lane-brake (`--header` for the head-start
cases), scratch HOME, state, config, Pi config and target; no live Herdr, GitHub or model route. Lines as printed,
the scratch dir shown as <scratch>:

- `start`:

    usage: 7d [=========......|.^................................] (= used, | time, ^ pace line) 19% used, 30.6% of the week elapsed, pace line 34.4% (head start 10%, reserve 10%, usage_reserve from kit default (#lanes-start; none in <scratch>)), 15.4 points of room under it, reset 2026-12-03T03:00:00Z, read at 2026-11-28T06:19:36Z (127.0.0.1:34083)

- `usage`:

    refused (usage): 7d [========^......|..................................] (= used, | time, ^ pace line) 19% used, 30.6% of the week elapsed, pace line 16.1% (head start 10%, reserve 70%, usage_reserve from kit default <scratch>), 2.9 points over it, reset 2026-12-03T03:00:00Z, read at 2026-11-28T06:19:36Z (127.0.0.1:33313); the pace line reaches the use at 2026-11-29T06:36:00Z; no lane started, nothing made: wait until then, or change usage_reserve in <scratch>

- `carried`:

    clock overridden: OCTO_FEATHER_NOW=2026-11-28T07:19:36Z; refused (usage, carried): usage not read now (GET 127.0.0.1:51045/v1/models: [Errno 111] Connection refused); last reading 7d 19% at 2026-11-28T06:19:36Z, carried to now at its burn 0.37%/h (week average 0.37%/h, last 6h none): 7d [========^......|..................................] (= used, | time, ^ pace line) 19.4% used, 31.1% of the week elapsed, pace line 16.2% (head start 10%, reserve 70%, usage_reserve from kit default <scratch>), 3.1 points over it, reset 2026-12-03T03:00:00Z; the pace line reaches the use at 2026-11-29T09:42:34Z; no lane started, nothing made: wait until then, or change usage_reserve in <scratch>

- `brake-off`:

    usage: 7d [========^......|..................................] (= used, | time, ^ pace line) 19% used, 30.6% of the week elapsed, pace line 16.1% (head start 10%, reserve 70%, usage_reserve from kit default <scratch>), 2.9 points over it, reset 2026-12-03T03:00:00Z, read at 2026-11-28T06:19:36Z (127.0.0.1:34305); usage brake off until 2026-12-10T03:00:00Z (usage_brake_off_until from kit default <scratch>)

- `head-start`:

    usage: 7d [=====|=..^........................................] (= used, | time, ^ pace line) 15% used, 10% of the week elapsed, pace line 18% (head start 10%, reserve 10%, usage_reserve from kit default (#lanes-start; none in <scratch>)), 3 points of room under it, reset 2026-12-04T13:31:36Z, read at 2026-11-28T06:19:36Z (127.0.0.1:45179)

- `head-start-beyond`:

    refused (usage): 7d [=====|===^=====================================...] (= used, | time, ^ pace line) 95% used, 10% of the week elapsed, pace line 18% (head start 10%, reserve 10%, usage_reserve from kit default (#lanes-start; none in <scratch>)), 77 points over it, reset 2026-12-04T13:31:36Z, read at 2026-11-28T06:19:36Z (127.0.0.1:33941); the use is over 90% (1 less the reserve), which no pace line reaches before the reset; no lane started, nothing made: wait for the reset at 2026-12-04T13:31:36Z, or change usage_reserve in <scratch>

