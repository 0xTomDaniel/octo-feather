# gh1572: install-check judges gh by the active account (#1521)

Change: `just install-check` asks `gh auth status --json hosts` and judges each host's active account; another failing saved account is a WARNING naming `gh auth logout -h HOST -u LOGIN`. The verify skill's install-check map and drive follow: offline, the active account cannot reach GitHub, so the drive's `offline` case now expects `gh FAILED <login> on <host>, the active account gh acts as: <gh's error>; re-authenticate it: gh auth refresh -h <host>` (or `gh NOT authenticated (gh auth login)` with no saved account). Not behaviour-neutral: the map's observed line and the drive's check changed.

Smoke: .agents/skills/verify-octo-feather/features/install-check.md (the offline case's gh line and the gotchas the drive below follows)
Smoke: .agents/skills/verify-octo-feather/scripts/verify-octo-feather (drive install-check, the offline case's gh line check)

## Drive at b226f2c4, clean tree, no model run

`verify-octo-feather launch`, then `verify-octo-feather drive install-check`: PASS offline, PASS models-offline.

- Record `20261207T124340Z-4c3d2946` (criterion remote#acceptance-install-browser, revision b226f2c4).
- Record `20261207T124340Z-960854be` (criterion remote#acceptance-install-agent-browser, revision b226f2c4).

`offline` gh line: `gh     FAILED 0xTomDaniel on github.com, the active account gh acts as: Get "https://api.github.com/": dial tcp: lookup api.github.com on 169.254.169.254:53: dial udp 169.254.169.254:53: connect: network is unreachable; re-authenticate it: gh auth refresh -h github.com` (gh's own words offline: its plain `gh auth status --active` there prints the same refresh fix).
