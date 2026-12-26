# factory-report

Criteria:

- [comms#acceptance-report-reflection](../../../../docs/specs/comms.spec.html#acceptance-report-reflection)
- [comms#acceptance-report-gate-budget](../../../../docs/specs/comms.spec.html#acceptance-report-gate-budget)
- [comms#acceptance-report-owner-caught-headline](../../../../docs/specs/comms.spec.html#acceptance-report-owner-caught-headline)
- [comms#acceptance-report-skill-reach](../../../../docs/specs/comms.spec.html#acceptance-report-skill-reach)
- [comms#acceptance-report-memory](../../../../docs/specs/comms.spec.html#acceptance-report-memory)
- [comms#acceptance-report-scratch](../../../../docs/specs/comms.spec.html#acceptance-report-scratch) (#1892: the report prints `octo-feather-scratch memory`'s lines as is, so its scratch held in memory is driven in [scratch-roots](./scratch-roots.md) `memory-held`)
- [comms#acceptance-report-usage](../../../../docs/specs/comms.spec.html#acceptance-report-usage)
- [comms#acceptance-report-usage-unread](../../../../docs/specs/comms.spec.html#acceptance-report-usage-unread)

Drive criterion: `comms#acceptance-report-reflection`
Drive criterion: `comms#acceptance-report-gate-budget`
Drive criterion: `comms#acceptance-report-owner-caught-headline`
Drive criterion: `comms#acceptance-report-skill-reach`
Drive criterion: `comms#acceptance-report-memory`
Drive criterion: `comms#acceptance-report-usage`
Drive criterion: `comms#acceptance-report-usage-unread`

## Sub-features

- `reflection-never` the report over a director log with no reflection line: says the director reflection never ran.
- `reflection-two-days` the report over a director log whose latest reflection line is two days old: shows that time, the log unchanged.
- `gate-budget-over` the report with one open lane on o/r whose latest passed full gate run is over o/r's gate-time budget and grown past its share: shows that repository's block flagged `OVER BUDGET` and `GROWN`, with the trend and slowest items, the trend file unchanged.
- `owner-caught-headline` the report over a director log with owner-caught findings two days and nine days ago: its line after the first, before any lane, counts each week.
- `skill-reach` the report over scratch Pi session files: per role, each skill's sessions read/offered (a codemode batch's read counted from the nestedCalls Pi recorded; a session started nine days ago with a read today counted, its read nine days ago not; a sed script or grep naming a SKILL.md, and a batch whose source names tracker/SKILL.md aborted before reading it, no read), a read of a skill the role was not offered counted apart, a session wholly nine days old left out, the session files unchanged.
- `usage-read` the report with the brake's route the testkit provider replaying the real route's recording: its line after the headline is the lane start's bar and figures for that reading, the reading stored.
- `usage-unread` the report with the route down, the same week (OCTO_FEATHER_NOW): the bar filled to the last reading, not carried, against the line now, its time, `not read now`, and `usage` under unread:.
- `memory-admission` the report over a stood-in kernel with a gate run just started and an implementer spawn waiting for memory: its memory admission block shows the available memory, the gate's reservation, and the waiting spawn with its need and how long it has waited.

## How to get to it (user POV)

- The director runs `octo-feather-lane report` before each status answer to the owner. What it shows and its output lines: `octo-feather-lane --help` (report).

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive factory-report`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/factory-report/`.

The drive seeds a scratch state (`XDG_STATE_HOME` under `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/factory-report/state`) with no open lane for the reflection cases, so they call no `gh`; `HERDR_SOCKET_PATH` points at no server; `PI_CODING_AGENT_DIR` is a scratch folder, so no case reads the box's own Pi sessions. The gate-budget case adds one lane record on `o/r` with no PR and reads GitHub through the kit's fake gh (`tests/fixtures/lane-report/gh`, through a scratch `bin/gh` wrapper first on PATH, `FAKE_GH_PRS` a scratch store holding o/r's default-branch commits and `gate-budget.toml`), never the network.

- **Never ran** (`reflection-never`). The director log holds one note line. Run `octo-feather-lane report`. Observe exit 0 and one `director reflection:` line, `never ran (director.handoffs.jsonl)`.
- **Gate budget over** (`gate-budget-over`). Seed `check-runs.jsonl` with three passed full runs on o/r's main commits (200, 220, 210 s), then one at 330 s and a later subset run; o/r's `gate-budget.toml`: 300 s, share 0.2, 3 trend runs. Run `octo-feather-lane report`. Observe exit 0 and the block `gate budget o/r: ...`, `full gate: 330s ...: OVER BUDGET by 30s (budget 300s)`, `growth: +57.1% over the trend's median 210s (the 3 passed full runs before it); set share 20%: GROWN`, the trend line (the subset run left out) and `slowest: tests/slow.sh 270s, tests/mid.sh 40s, check-lint 2.5s`.
- **Two days ago** (`reflection-two-days`). Append an older reflection line, then one two days old. Run `octo-feather-lane report`. Observe exit 0 and one `director reflection: last ran <the latter's at> (2d0h<m>m ago)` line, the director log unchanged.

- **Headline** (`owner-caught-headline`). Append owner-caught findings: two two days ago, one nine days ago. Run `octo-feather-lane report`. Observe exit 0 and the report's second line `owner-caught (headline, director.handoffs.jsonl): 2 in the last 7 days, 1 in the 7 days before`.
- **Skill reach** (`skill-reach`). Write scratch Pi session files, every line timestamped, each tool call followed by its result (a codemode batch's carrying `nestedCalls`, as Pi records them): implementers offered commit and tdd, one whose batch's nested calls read tdd, one reading commit, one started nine days ago reading commit then and tdd today, one reading none (a sed script naming `a/SKILL.md`, a batch grepping tdd's, a batch whose source names `tracker/SKILL.md` but whose nested calls stop at a failed read before it), and one wholly nine days old reading tdd; a code reviewer offered code-review reading tdd. Run `octo-feather-lane report`. Observe exit 0, the block `skill reach (...)`, `  code reviewer (1 session): code-review 0/1; read, not offered: tdd 1`, `  implementer (4 sessions): commit 1/4, tdd 2/4` (no skill `a`, no tracker), and the session files' hashes unchanged.

- **Usage read** (`usage-read`). The brake on the drive's own ground: `OCTO_FEATHER_KIT_INSTALL` an empty scratch dir (no kit settings), `XDG_CONFIG_HOME` a scratch dir (no box file), the readings under the scratch state, and `$PI_CODING_AGENT_DIR/models.json` routing `providers.anthropic` to `tests/gate/kit/testkit/provider.py --replay tests/gate/kit/fixtures/lane-brake` with a dummy key; never the box's route. Run `octo-feather-lane report`. Observe exit 0, the third line `usage: 7d [=========......|.^...] (= used, | time, ^ pace line) 19% used, 30.6% of the week elapsed, pace line 34.4% (...), 15.4 points of room under it, reset 2026-12-03T03:00:00Z, read at 2026-11-28T06:19:36Z (<host>)`, the lane start's line for that reading (worked by hand in `tests/gate/kit/lane_start.py` CLEAR), and the one reading in `usage-readings.jsonl`; the key nowhere.
- **Usage unread** (`usage-unread`). The route at a closed port; run `env OCTO_FEATHER_NOW=2026-11-28T07:19:36Z octo-feather-lane report`. Observe exit 0, the third line `clock overridden: ...; usage: not read now (GET <host>/v1/models: [Errno 111] Connection refused); last reading at 2026-11-28T06:19:36Z, its use not carried, against the line now: 7d [...] 19% used, 31.1% of the week elapsed, pace line 34.9% (...), 15.9 points of room under it, reset 2026-12-03T03:00:00Z` (filled to the last reading's use, not carried; the marks, share elapsed, line and room at now), the readings unchanged, and the last line `unread: usage, ...`. The route is removed after, so the memory case reads none.

- **Memory admission** (`memory-admission`). The kernel stood in under the drive's scratch: a `meminfo` of MemAvailable 1200 MiB and a cgroup tree holding `user.slice/octo-feather-run-gate-0123abcd.scope` at 100 MiB and `session-1.scope` at 1 GiB, each bound over `/proc/meminfo` and `/sys/fs/cgroup` in a user, mount and cgroup namespace of the command's own (`unshare -UrmC`), so the command reads no box memory and sits inside no run. The drive's peaks file gets a gate run's line with a memory peak of 400 MiB and an implementer agent line with one of 2^50 bytes; `OCTO_FEATHER_SCRATCH` is a scratch factory dir. The kit's `octo-feather-scratch agent s-5 --pane w2:p5 --role implementer`, started over that kernel, waits for memory (its wait logged in the drive's `scratch-memory.log`, nobody told: no director pane there); while it waits, run `octo-feather-lane report` over the same kernel, then the spawn is killed. Observe exit 0 and the block `memory admission (octo-feather-scratch memory):`, `  available: 800.0 MB = MemAvailable (/proc/meminfo) 1.2 GB - 400.0 MB reserved by 1 kit scope ...`, the line `     400.0 MB  run gate: need 500.0 MB, memory.current 100.0 MB; run: reserves for its life; octo-feather-run-gate-0123abcd.scope`, `  waiting for memory (<log>: ...)` and `    a spawn of role implementer (session s-5, pane w2:p5, pid <its pid>): need 1310720.0 GB, waiting since <at> (<n>s)`.

## Gotchas

- Herdr unreachable prints `Herdr` under the report's last line, `unread:`: expected, the drive reaches no Herdr. Every case but `usage-read` has no brake route, so `usage` is there too.
- The owner queue over an ask in the owner's inbox raised by `merge-ask`: the inbox-merge-ask drive (`report`, `report-after`). The lane fields and the owner-caught block by class are proven by `tests/gate/kit/lane_report.py` with the testkit's gh and Herdr; this drive covers the reflection line, the gate budget block, the owner-caught headline and the skill reach block. What counts as offered and as a read: `octo-feather-lane --help` (report).
- Which trend lines count toward the gate budget, and the budget file's form: `octo-feather-lane --help` (report).
- The other cases' memory admission block reads the box's own memory, read only; only `memory-admission` asserts on it. How the reckoning is made and which starts count as waiting: `octo-feather-scratch --help` (memory, Memory admission).
