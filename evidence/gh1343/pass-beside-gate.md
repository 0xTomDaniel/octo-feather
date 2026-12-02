# Parity pass beside a full gate (#1363)

Two `just check` runs ran back to back under one heavy slot grant (lane gh1343, 17:49:41Z to 19:49:41Z): first
alone, then beside a running parity pass. The gap between them was 2 s, inside the slot queue's 60 s grace. The
script was /home/exedev/measure-1363/run.sh (not committed); its full output is
/home/exedev/measure-1363/out.log. Head: gh1343-1363 at 97adff38. Box: 8 vCPU, 15 GiB.

The pass ran in a scratch clone of this head, started by `octo-feather-lane post-merge` (the routine returned at
once). It ran as a real `systemd-run --user` unit, octo-feather-parity-pass-b251722377cb, at nice 19 and ionice
idle. Each case ran as `tests/parity/lever.py --background CASE` (nice 19, idle IO, SCHED_IDLE, single-process,
no fast-run turn). gh and Herdr were testkit stand-ins and the state dir was a scratch one, so no director was
told.

The scratch clone held three cases (accepted, lane-spend, qc-mise), not all 115: the prep script was run
without its keep-all switch. That does not change what a full gate beside the pass meets: the pass runs one
case at a time, so at any moment a 115-case pass is one lever run, as this one was. accepted was refused at once
(exit 3, e2e family not proved, so unproved). lane-spend's lever run then ran through the whole of the second
`just check`. The unit was active at both ends of that run.

## Results

| | `just check` alone | `just check` beside the pass |
|---|---|---|
| window (UTC) | 17:49:58 to 17:59:31 | 17:59:33 to 18:10:26 |
| result | exit 0: 593 passed, 5 skipped | exit 0: 593 passed, 5 skipped |
| wall | 573.32 s | 652.74 s (+79.4 s, +13.9%) |
| CPU (user + sys) | 2010.03 + 724.89 = 2734.92 s | 2022.48 + 719.74 = 2742.22 s (+7.3 s, +0.3%) |
| load before (1, 5, 15 min) | 12.76, 13.86, 15.11 | 24.28, 25.01, 21.28 |
| load after (1, 5, 15 min) | 24.28, 25.01, 21.28 | 32.88, 31.44, 26.77 |
| #1362 survey | 1 lever run, `--background install-check-box` (SCHED_IDLE), live throughout | the same run, live throughout |
| other load | other lanes' gates and checks (a basedpyright at nice 19 at the start) | other lanes' work, heavier (load +8 to +12) |
| pass unit CPU (CPUUsageNSec) | none running | 0.42 s at start, 109.18 s at end: 108.8 s in 653 s, about 0.17 vCPU |

The heavy slot was held by the run itself in both cases ("heavy slot: held: ... 598 items").

## What the numbers support

- **The gate's own work did not grow.** CPU was within 0.3% (7 s of 2735 s): the pass took no work from the gate,
  only competed for CPU time.
- **The pass's share was small.** 0.17 vCPU over the run. With the box's run queue at about 25 to 33, that is
  under 1% of the demand. It ran at nice 19 and idle IO, and its lever runs at SCHED_IDLE, which the kernel runs
  only when nothing else wants the CPU.
- **The wall time rose 13.9%, but the box's load rose too, from other lanes.** The 1-min load averaged roughly
  18 over the first run and 29 over the second. That change is by far the larger cause; one pair cannot split
  it.
- **Tolerance this one pair supports:**
  - gate CPU time beside a pass within 1% of alone (measured +0.3%);
  - gate wall time within 15% of alone (measured +13.9%, under a load that rose by about 10).
  - A tighter wall tolerance needs repeated pairs to measure the box's own noise between two back-to-back
    `just check` runs with no pass (expected large on this shared box: the same gate alone ran 776 s earlier
    today at load 18 to 34, and 573 s here at load 13 to 24).
  - A tolerance stated on CPU time is the one this box can hold.
- The supervisor owns any spec clarification of 'keeps its time'.

## Earlier attempt, the same day

A first try at 13:09Z had its second run refused (exit 75): the heavy slot had passed to another lane through
the queue's grace in the gap between the runs. Its alone run (776.22 s wall, 2575.85 s CPU, exit 1 on a test
race since fixed, load 17.7 to 33.9) is kept above only as a noise data point.
