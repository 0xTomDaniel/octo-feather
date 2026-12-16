# gh1690: lane start reads the box's settings file over the kit's defaults

Change: `octo-feather-lane start` (scripts/lane_brake.py) reads usage_reserve, lane_limit and usage_brake_off_until
from `${XDG_CONFIG_HOME:-~/.config}/octo-feather/box.toml` over the kit install's gate-budget.toml (what it does:
`octo-feather-lane start --help`). The verify skill's lane-start feature gains the settings-bad, settings-template,
settings-file and settings-logged cases, sets XDG_CONFIG_HOME in its scratch, and its existing lines name each
setting's source. No role file changes.

Smoke: .agents/skills/verify-octo-feather/features/lane-start.md (settings cases, source-named lines, the XDG_CONFIG_HOME scratch; the drive below follows it)

## verify-octo-feather run lane-start at head 60e41f50

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather run --unreachable-exit 77 lane-start`: every case
PASS, `drive lane-start PASS`, `run PASS`, exit 0. Evidence records: settings-file 20261211T113756Z-96c97dc8,
settings-template 20261211T113757Z-601b16e1, settings-bad 20261211T113757Z-07549c19, settings-logged
20261211T113757Z-82889048; every earlier lane-start criterion PASS too (room 20261211T113754Z-cff1d217, usage-off
20261211T113755Z-7bf7041e, usage-off-ended 20261211T113756Z-b022010b). Testkit Herdr, systemd and fake gh first on
PATH, the route the testkit provider replaying tests/gate/kit/fixtures/lane-brake, scratch HOME, state, config, Pi
config and target. `<scratch>` below is the run's scratch/lane-start.

- `settings-bad`: box.toml `lane_limit = "ten"`, `start 913`: exit 1, stdout empty, stderr `octo-feather-lane start:
  refused (settings): <scratch>/config/octo-feather/box.toml: lane_limit 'ten' is no count (a whole number, 0 or
  more); nothing made: set it as lane_limit = 7, or remove it for the kit default, then rerun (the settings, their
  defaults and meanings: <scratch>/kit-install/box.template.toml)`; nothing made. PASS.
- `settings-template`: the repo's gate-budget.toml in the install, box.template.toml copied unchanged, `start 913`:
  `room: 6 of 10 lanes working, 7 parked (lane_limit from kit default <scratch>/kit-install/gate-budget.toml)`, the
  usage line `under 90% (reserve 10%, usage_reserve from kit default ...); usage brake off until
  2026-12-13T12:00:00Z (usage_brake_off_until from kit default ...)`, then `key=gh913 ...`; no setting line logged.
  PASS.
- `settings-file`: box.toml `usage_reserve = 0.2`, `lane_limit = 12`, `start 914`: `setting changed: usage_reserve
  0.1 -> 0.2 (box file <scratch>/config/octo-feather/box.toml), logged in
  <scratch>/home/.local/state/octo-feather/director.handoffs.jsonl`, the same for `lane_limit 10 -> 12`, then `room: 7
  of 12 lanes working, 7 parked (lane_limit from box file ...)`, the usage line `under 80% (reserve 20%,
  usage_reserve from box file ...)`, then `key=gh914 ...`. PASS.
- `settings-logged`: the same start again: refused as existing after the brake, its room and usage lines as set and
  no change said; the director log's setting lines exactly `{"kind": "setting", "key": "usage_reserve", "value":
  0.2, "previous": 0.1, "file": "<box.toml>"}` and `{"kind": "setting", "key": "lane_limit", "value": 12,
  "previous": 10, "file": "<box.toml>"}`. PASS.

## Rerun after review (box.toml validated by the kit's jsonschema; worked literals), head 5d235796 + drive env

The same command: `drive lane-start PASS`, `run PASS`, exit 0. Evidence records: settings-file
20261211T131309Z-cdb3be07, settings-template 20261211T131310Z-36fca3f3, settings-bad 20261211T131311Z-6a29a7e8,
settings-logged 20261211T131311Z-ee06b5fb. The first rerun failed every settings case with `refused (settings): ...
not validated against .../schemas/box-settings.schema.json (kit install ...'s environment is behind its lock ...)`:
the drive's scratch HOME held no uv cache and no mise tools, so `uv` could not run offline; the drive's director now
gets the caller's MISE_DATA_DIR, MISE_CACHE_DIR, UV_CACHE_DIR and UV_PYTHON_INSTALL_DIR, as a box's director has them
and as testkit's tool_homes gives a scenario. The settings-template case now expects today's defaults as literals:
`room: 6 of 10 lanes working, 7 parked (lane_limit from kit default ...)`, `under 90% (reserve 10%, usage_reserve
from kit default ...); usage brake off until 2026-12-13T12:00:00Z (usage_brake_off_until from kit default ...)`.
