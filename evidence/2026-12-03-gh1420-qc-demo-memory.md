# gh1420: peak memory per qc sandbox, and the qc_demo_runs default

Change: `just qc` runs each distinct demo command once, however many criteria declare it, and runs distinct commands in parallel qc sandboxes, at most `qc_demo_runs` (gate-budget.toml) at once (quality #qc-reprove, #acceptance-reprove-once; #1420). This file is the measurement the default stands on (owner's direction relayed 2026-12-02).

## The box

The factory box, 2026-12-03: 8 vCPU (`nproc`), MemTotal 16363656 kB (15.6 GiB, `/proc/meminfo`), swap 3 GiB; `free -m` at the time of measurement: 12136 MiB available (other lanes' panes and Pis running). Kernel 6.12, cgroup v2 with the memory controller.

## How

Each run in its own systemd user scope (`systemd-run --user --scope -p MemoryAccounting=yes`), its peak read from the scope's cgroup v2 `memory.peak` before the scope ends. That counts every process of the run (qc, the qc sandbox, the demo's whole tree and anything it spawns), anonymous memory plus the page cache charged to the scope: an upper bound on what a run needs.

- Inside: a throwaway clone of the lane at 55f187ea (`pnpm install --frozen-lockfile --offline`, `uv sync --locked --offline`), `scripts/octo-feather-qc docs/specs/<spec>.status.json 99999 <id>`, one id per run, so one demo sandbox per run plus the advisory's (a stub `pi` that exits 2: no model call), XDG_STATE_HOME scratch.
- Outside: the same clone, the demo command run directly (`sh -c "<command>"`), no qc and no sandbox: what the demo itself needs.

Inside, five of the seven demos failed early in the qc sandbox (the mise `just` shim, which #1419's implementer is fixing: "11 reproved demos fail inside the qc sandbox"), so their inside peaks understate a full run. The outside runs all passed; they give each demo's own need, and the inside run of a demo that passes in both (correction-intake) gives qc's and the sandbox's share.

## Results (MiB)

| demo command (verify-octo-feather run ...) | criterion run inside | inside peak (exit) | outside peak (exit, wall) |
| --- | --- | --- | --- |
| template-tiers | templates#acceptance-fresh-fast | 162.5 (demo failed) | 809.1 (0, 231 s) |
| starter-acceptance | templates#acceptance-starter-acceptance-test | 157.3 (demo failed) | **817.1** (0, 56 s) |
| template-edge | templates#acceptance-edge-rejects | 157.2 (demo failed) | 236.2 (0, 14 s) |
| gate-tiers | quality#acceptance-fast-affected | 406.4 (demo failed) | 250.2 (0, 43 s) |
| merge-ask-proof | issue-lifecycle#acceptance-merge-ask-gate-budget | 159.5 (demo failed) | 69.8 (0, 13 s) |
| correction-intake | comms#acceptance-correction-intake | 159.0 (pass) | 70.3 (0, 10 s) |
| spec-revision-init | issue-lifecycle#acceptance-revision-preserve | 154.9 (pass) | not run |

qc's and the sandbox's share: correction-intake inside 159.0 less outside 70.3, about 89 MiB (qc itself, one demo sandbox and the advisory sandbox). The worst demo with its sandbox: 817.1 + 89, about 906 MiB, rounded up to 1 GB a sandbox.

## The default: 4

qc's demo runs should leave the box most of its memory for what runs beside them (fast_runs = 2 fast gates, a heavy-slot full gate, the lanes' Pis). Budget: a third of the 12.1 GiB available, about 4.0 GiB. At about 0.9 GiB a sandbox at worst, four fit (3.6 GiB) and five do not (4.5 GiB). Four is also half the 8 vCPUs, so demos that run gates of their own (template-tiers, gate-tiers) do not take the whole box's CPU. A box with less memory lowers it; 1 runs them one by one.

## Parallel and one by one, observed

A scratch target (tests/gate/kit/testkit/qc.py target) whose two criteria declare two distinct demos, each `date +start=%s.%N; sleep 5; date +end=%s.%N` (the second with `; true`), `octo-feather-qc docs/specs/demo.status.json 5 acceptance-a acceptance-b` at this change, the report's results' output:

- qc_demo_runs = 4: acceptance-a start 1796272157.32, end 1796272162.33; acceptance-b start 1796272157.47, end 1796272162.48: run at once, two runs named (`qc-cd9ea6678348-23030f-d0`, `-d1`).
- qc_demo_runs = 1: acceptance-a start 1796272170.16, end 1796272175.17; acceptance-b start 1796272177.48 (after a's end), end 1796272182.48: one by one.

qc killed while two demos ran at once (`sleep 61`, `sleep 62`, bound 4, SIGTERM after 10 s): qc exit 143, both demo processes gone a second later (0 left), the status file not modified.

## One run shared

`tests/gate/kit/qc_reprove.py shared` (quality #acceptance-reprove-once): two criteria declaring one command that prints a random token, both made stale by one lane commit: one `qc: demo demo#acceptance-a, demo#acceptance-b: $ ...` line, both records holding the same token, the report's `runs` one entry naming both, each result's `run` that entry. Red before the change (two tokens), green after.
