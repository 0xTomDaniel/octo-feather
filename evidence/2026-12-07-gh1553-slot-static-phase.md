# #1553: slot-seconds a hold through the kit's static checks would add (director condition 3)

Question: if `octo-feather-gate full` held the heavy slot around the kit's whole full gate, how many
slot-seconds would the static phase (the GATE_RECIPES items, run first: quality #recipes-static-first)
add, against the whole hold?

Source: the box's own records, no run of my own needed.

- `~/.local/state/octo-feather/slots/heavy.log`: `TIME heavy: lane L granted at once, by self PANE`
  is written by the plain ask (tests/gate/heavy_slot.py) of a run whose lane held no grant: that ask
  comes only after the last static check reported, green. So TIME is the end of that run's static
  phase.
- `~/.local/state/octo-feather/check-runs.jsonl`: the same run's line (repo the lane's worktree
  `octo-feather-<lane>...`, tier full, at least 600 steps, start within 300 s before TIME): `start` is
  the pytest session start, `total_s` its wall.
- static phase = TIME - start (it includes collection); share = static phase / total_s. The wrapper's
  hold would be longer still: it would start before `just check` (just's own start, check-gate-free)
  and end after it, so the shares below are a lower bound.

Matched: 75 kit full gates, 2026-11-28 to 2026-12-07.

| | min | median | mean | max |
|---|---|---|---|---|
| static phase, s | 16 | 35 | 34.7 | 78 |
| share of the run's wall | 3.6% | 5.2% | 5.2% | 7.4% |

Summed: 2606 slot-s of 50808 s, 5.1%. Cross-check from the steps alone: the longest static step
(check-types) is 24 to 49 s on the last 15 kit full runs, 3.0% to 6.5% of their wall.

Choice: over a few percent, so the kit's pytest path keeps its early ask (static checks first,
`--if-granted`, then the plain ask). The kit's gate-budget.toml declares `gate_asks_slot = true`, and
`octo-feather-gate full` takes no slot of its own around a gate that declares it (its --help, full).
Every other target's full gate is held whole by the command.

Script (run from the kit root):

```python
import json, re, datetime as dt, statistics as st
P = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
runs = [d for d in map(json.loads, open(STATE + "/check-runs.jsonl"))
        if "octo-feather" in d.get("repo", "") and len(d.get("steps") or []) >= 600 and d.get("tier") == "full"]
for l in open(STATE + "/slots/heavy.log"):
    m = re.match(r"(\S+) heavy: lane (\S+) granted at once", l)
    # the run of that lane whose start is 0..300 s before m.group(1): lag = TIME - start, share = lag / total_s
```
