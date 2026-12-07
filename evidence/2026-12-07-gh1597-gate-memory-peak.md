# #1597: a full gate's memory peak on the factory box

The run scope's first full-gate measurement (`octo-feather-scratch --help`, Run scope): `just check` at
4762413b (branch gh1596-1597), run from an implementer's agent scope (octo-feather-agent-wBV:p3-1d296d50.scope),
started 2026-12-07T19:54:24Z with 12232 MB available (`free -m`) on the 8-vCPU, 16 GB box, its heavy slot granted.
The gate ran again under `octo-feather-scratch run gate` (justfile check-tests), so in one run scope
octo-feather-run-gate-<hex>.scope at oom_score_adj 900, bound to that agent scope, for all of it: 759 passed, 5
skipped (the install-check items, exit 77), in 871.7 s.

Its line in the scratch peaks file (`$(octo-feather-state)/scratch-peaks.jsonl`), as written but for its cwd (the worktree, written `<worktree>`):

```json
{"kind":"gate","start":"2026-12-07T19:54:24Z","end":1796674140.6243472,"cwd":"<worktree>","pid":974123,"exit":0,"peak":1759678464,"memory_peak":4658491392,"samples":74,"parent":null}
```

- memory peak: 4658491392 bytes (4.34 GiB, the run scope's cgroup v2 memory.peak as the gate ended: the gate's
  pytest workers and every nested run inside it).
- disk peak: 1759678464 bytes (1.64 GiB, du -skx of the gate's root and the roots of runs inside it).

The demo, `scripts/octo-feather-scratch run probe -- python3 -c "bytearray(300 << 20)"` from the same agent scope:
exit 0, its line `"kind":"probe", ... "exit":0,"peak":8192,"memory_peak":319279104` (304.5 MiB).

The relaunch own-scope scenario inside the qc sandbox (`scripts/octo-feather-qc-sandbox -- python3
tests/gate/kit/start_relaunch.py relaunch_own_scope`, under `scratch run qc`: a run scope bound to that agent scope,
no user manager inside): exit 0, refused 64 naming `octo-feather-agent-wBV:p3-1d296d50.scope`, found through the run
scope's recorded binding.
