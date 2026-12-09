# #1567: herdr-close --park over a Pi that rewrote its argv (#1543)

Pi 1.3.0 rewrites its process title to `pi`, so the `--session-id S` park read from the pane's
foreground argv is gone and park exited 65 on every supervisor (#1543). Park now takes S from that
same process's own environ (`OCTO_FEATHER_SESSION_ID`) when its argv is `pi` only; its refusal names
what it looked for, each foreground process found and the fix.

Smoke: .agents/skills/herdr-comms/SKILL.md, the command its Park paragraph routes to
(`herdr-close --park PANE`), run 2026-12-07 on this box through the scenarios of
tests/gate/kit/agent_scope.py: the real herdr-close, the box's real systemd user manager, a real
process with /proc cmdline `pi\0` and OCTO_FEATHER_SESSION_ID=S1 in its own environ as the pane's
Pi, a foreign process tagged w1:p1 (OCTO_FEATHER_SESSION_ID=foreign) beside it; Herdr is the
testkit stand-in, which reads argv from /proc as Herdr does. No live supervisor pane was parked:
none on the box shows a rewritten argv today (all `herdr pane process-info` answers read, none
`["pi"]`), and parking a peer is not an implementer's to do.

```
$ python3 tests/gate/kit/agent_scope.py park_rewritten
herdr-close --park w1:p1 (argv: pi): {"at": "2026-12-07T08:41:39Z", "kind": "parked", "pane": "w1:p1", "name": "implementer-gh1", "role": "implementer", "cwd": "/tmp/park_rewritten-jqaefl8y/wt", "session": "S1", "label": "gh1", "parent": "w1:p9"}; tab=w1:t1 tab_close_rc=0 killed=0 unowned=w1:p1
park_rewritten: ok
$ python3 tests/gate/kit/agent_scope.py park_refused
herdr-close --park w1:p1 (working, session S1): exit 75: herdr-close: w1:p1 is not idle; not parked
herdr-close --park w1:p1 (idle, session none): exit 65: herdr-close: no herdr-spawn Pi session in w1:p1; not parked: looked for its own Pi process (argv `--session-id S`, or argv `pi` as Pi rewrites it) with OCTO_FEATHER_SESSION_ID=S in that process's own environment; found pid 1306012 argv: python3 -c import time; time.sleep(300) (OCTO_FEATHER_SESSION_ID unset). Fix: start the agent with herdr-spawn, or leave it running or close it with herdr-close
herdr-close --park w1:p1 (rewritten, session none): exit 65: herdr-close: no herdr-spawn Pi session in w1:p1; not parked: looked for its own Pi process (argv `--session-id S`, or argv `pi` as Pi rewrites it) with OCTO_FEATHER_SESSION_ID=S in that process's own environment; found pid 1306013 argv: pi (OCTO_FEATHER_SESSION_ID unset). Fix: start the agent with herdr-spawn, or leave it running or close it with herdr-close
park_refused: ok
```

Red on base 3e5bba78 (the tests' commit 63c12a62 alone, herdr_scope.py unchanged):
`just test tests/gate/kit/test_agent_scope.py -k "rewritten or refused"`: 2 failed,
`herdr-close --park w1:p1: exit 65, want 0` / `herdr-close: no herdr-spawn Pi session in w1:p1; not
parked` (no found line). Green at 9160a85c: `just test tests/gate/kit/test_agent_scope.py`: 11
passed.

Whether a supervisor reads the paragraph and parks: the owed eval, docs/owed-evals/1567.md.
