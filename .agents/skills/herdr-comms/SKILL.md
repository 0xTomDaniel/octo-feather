---
name: herdr-comms
description: Spawn Herdr agents and send them messages, over native Herdr.
---

# herdr-comms

Thin wrappers over native Herdr, ported from octo-lite
(`varelaseb/octo-lite@cc6fa4e`, Apache-2.0) and cut to Pi only. Herdr itself
owns the transport; these exist only for the failure modes it leaves to the
caller, and for parking an idle Pi agent so it holds no memory while it waits.

Every wrapper acts only in the caller's Herdr session,
`${HERDR_SESSION:-default}`: pane, tab, and space ids repeat across sessions.
`octo-feather-state` prints the caller's session state directory, holding `lanes/`
(lane records, hand-off logs, `archive/`), `director.toml`, and
`director.handoffs.jsonl` (spec `#session-state`). Every spawned tab has the
kit's `.agents/skills/herdr-comms/assets` and `scripts` on `PATH`.

## Layout (docs/adr/0011)

- Workspace `director`, one tab `director`: the director,
  started by `octo-feather-start --director` (`just start`), and relaunched on
  its own session by `octo-feather-start --director --relaunch [--wait
  SECONDS] [--resume SESSION]`, or replaced by a fresh one by
  `octo-feather-start --director --replace [--wait SECONDS]` (the rule, and where it runs from: comms spec
  `#director-relaunch`; its steps, refusals and exits:
  `scripts/director_relaunch.py`).
- One workspace per lane, named by its lane key, what the tracker skill's
  `lane-key` prints (`gh12` for ticket 12, `eng-123` for ticket ENG-123): tab `supervisor` is the supervisor, started by
  `octo-feather-start --issue <ticket> --cwd <worktree>`, the ticket as the
  tracker writes it (`12`, `ENG-123`).
- In that workspace, one tab per worker: `worker-1`, `worker-2`, and the
  per-merge `code-reviewer`; a correction lane has a `corrector` tab instead of
  workers. One agent per tab, one pane per tab.

## Spawn an agent

```
herdr-spawn --workspace ID --name NAME --label LABEL --cwd DIR --role ROLE [-- pi]
herdr-spawn ... --role shaper --goal TEXT --brief-file FILE     # a fresh shaper only
```

A lane worker spawns into its lane workspace, `--workspace "$HERDR_WORKSPACE_ID"`,
named `<role>-<ticket>` lowercase (`implementer-gh64`), labelled `worker-<k>`
or the role name. A pane never moves between spaces: Herdr rewrites its ids.

Spawn bare, then send the brief with `herdr-say`. Nothing follows the runtime:
with an inline prompt, `herdr agent start` times out waiting for readiness.

One tab, one pane, one agent, at an explicit worktree. Prints:

```
name= role= tab= pane= cwd= contract= provider_session_id=
```

`--role` is not just a label: `herdr-spawn` launches Pi through
`scripts/pi-role agents/ROLE.md` (docs/adr/0016): the role's model, thinking,
tool allowlist and listed skills (`--skill DIR`), and its body appended to Pi's
system prompt. Pi loads the target's `AGENTS.md` from `--cwd`. Nothing is
installed into the user's Pi profile. A one-shot run with no pane is
`pi-role agents/ROLE.md -p "<brief>"` in the worktree; its stdout is the report. It has
no route to any pane: pi-role drops `OCTO_FEATHER_PARENT` and `HERDR_PANE_ID`, `HERDR_TAB_ID`,
`HERDR_WORKSPACE_ID` for it, so it cannot `herdr-say`. Each agent
gets a fresh `--session-id`, reported as `provider_session_id=`.

`--operating-model FILE` is optional. It is appended to Pi's system prompt
ahead of the contract. It defaults to `$OCTO_FEATHER_OPERATING_MODEL`, and the
spawn exports that path into the new tab, so every child inherits the model
without passing the flag.

A new tab gets the Herdr server's environment, so the spawn always exports the
caller's `HOME`, the kit `PATH`, `OCTO_FEATHER_ROLE` and
`OCTO_FEATHER_SESSION_ID` into it, and `LINEAR_API_KEY` when the caller has
it set (unset in the caller, unset in the tab). The key comes only from the
environment that starts the factory: never write it into a file, brief,
message, lane record or log.

Each agent's `TMPDIR` is its own scratch root (#1514): `octo-feather-scratch
agent SESSION` makes it, kind `agent`, marked with its session and pane, and the
spawn exports it into the tab, so Pi's tool output files, every mktemp, and any
file the agent names for scratch land there (write scratch to `$TMPDIR`, never
a literal `/tmp` path). `herdr-close` removes it, park keeps it, and a
`--resume` of that session gets it back as its `TMPDIR`. One whose agent died
unclosed, and its liveness: `octo-feather-scratch --help`, Agent roots and
Liveness; `octo-feather-scratch` lists each with its pane.

Each agent runs in its own systemd user scope (#1000): before `agent start`,
the spawn adopts the new pane's shell (`herdr pane process-info`, `shell_pid`)
into `octo-feather-agent-PANE-N.scope` through systemd's D-Bus
`StartTransientUnit` (`busctl --user`; `systemd-run` cannot adopt a running
pid), so Pi and all it starts, detached or not, are that scope's members, and
`herdr-close` ends them from it. On Linux with no reachable systemd user
manager the spawn refuses: exit 69, tab closed, busctl's own error and the need
named (on a server: `loginctl enable-linger $USER`, `XDG_RUNTIME_DIR=/run/user/$(id -u)`).

For memory, the scope carries (#1557; rule: an out-of-memory kill takes one
agent's or run's process, never the user manager, owner ruling 2026-12-07,
#1541): its role's `oom_score_adj` on the pane's shell before adoption and on
every member once active, so Pi and all it starts inherit it, from the kit's
`gate-budget.toml` table `[oom_score_adj]` (a role named there, else
`worker`; the values and why each sits where it does: its comment), every
value above systemd's user services (200) and the user manager (100), so the
kernel picks an agent's process first; and `OOMPolicy=continue`: a member the
kernel kills for memory ends alone, Pi and the scope live on (systemd.scope(5):
"If set to continue and a process in the unit is killed by the OOM killer, this
is logged but the unit continues running"; the default `stop` would end the
whole agent). Within one scope the kernel takes the member with the highest
score, at one `oom_score_adj` the largest. No memory limit is set by default
(`MemoryMax=infinity`); one set on a live scope (`systemctl --user
set-property --runtime UNIT MemoryMax=... MemorySwapMax=0`, swap else absorbs
the excess) has the kernel kill inside that scope only. A table missing, any
value in it at 200 or under, no `worker`, or the value not written: exit 69,
tab closed, named. A heavy run the agent starts (`octo-feather-scratch run
KIND`: the gate, qc, evals): `octo-feather-scratch --help`, Run scope.
macOS has no systemd: agents launch unscoped there, with no
`oom_score_adj`, OOM policy or memory limit, and `herdr-close` sweeps
nothing of theirs (the stated limit).

Memory admission (#1621): once the tab exists, before the scope and Pi, the
spawn passes the role to `octo-feather-scratch agent SESSION --pane PANE --role
ROLE`, which may wait for the role's memory need and refuse; a refusal closes
the tab and exits with its code, named. The rule, the reckoning, the director's
notice and macOS (`vm_stat`, default needs): `octo-feather-scratch --help`,
Memory admission. The scope carries the role and name it reads.

It wraps `herdr tab create` and `herdr agent start`, and handles three things
those leave to the caller:

- A freshly created pane is not yet at a shell prompt. Herdr reports
  `agent_pane_busy`; only that code is retried, with backoff.
- An agent that opens a trust dialog makes `agent start` report
  `agent_not_ready`. That is a started agent waiting on a keystroke, not a
  failure.
- The dialog is answered at the **pane**, never blindly. The highlighted row
  may be the refusal, where a bare Enter kills the agent being spawned. The
  selection is moved onto the trust option and verified before confirming.
- Pi's "Trust project folder?" dialog is never answered: `pi-role` launches
  with `--approve`, so it should not open. If it does, no key is sent and the
  spawn fails closed (exit 69, tab closed, pane text on stderr).
- A cleared dialog is not readiness: a booting agent reads `unknown`, and a
  prompt sent then is typed but never submitted (`agent_prompt_stalled`, #585).
  Nor is `idle` alone: Herdr reads Pi's screen only, and reads a booting Pi
  `idle` (its fallback) before Pi takes input (#871). So the spawn loads
  Herdr's own Pi integration (`herdr integration install pi`, installed per
  launch to `$(octo-feather-state)/herdr-pi/SESSION/`, never the user's Pi
  profile nor a shared file; `herdr-close` removes it), which
  reports from inside Pi once its TUI runs. The spawn returns only once
  `herdr agent get` shows that report (`agent_session`, source `herdr:pi`),
  `herdr agent wait PANE --until idle` matches, and `herdr agent get` finds the
  agent by name and by pane, so a `herdr-say` right after it is delivered;
  `herdr-say`'s resume and `octo-feather-start` go through it. A failed install
  exits 69 before any tab; no report or not idle within
  `HERDR_SPAWN_READY_TIMEOUT` seconds (default 120, one bound for the whole
  wait; `assets/herdr_ready.py` waits): exit 69, tab closed, the cause named.

Any failure closes the tab, so a failed spawn never leaves an orphan.

`--resume SESSION` starts a parked agent with its old `--session-id`, so Pi
keeps its conversation. A supervisor resumes through `octo-feather-start --cwd
WORKTREE --name LANE --resume SESSION`: in a new tab of workspace LANE when it
still exists, else in a new lane workspace (without `--resume`, an existing
workspace exits 73). The resume repoints the agent's record to its new pane
(`octo-feather-handoff --help`, repoint). `herdr-say`
does both for you; see below.

### Start the shaper for the owner

The director's spawn for an owner's shaping ask (roles spec `#role-shaper`):
in its own workspace, at the target repo, with the shaper's goal and the
hand-off file you wrote for it (what it holds: roles spec `#roles-shaper`).

```
herdr-spawn --role shaper --workspace "$HERDR_WORKSPACE_ID" --name shaper --label shaper --cwd <target repo> \
  --goal TEXT --brief-file FILE
```

What it checks, sends and reads back: `assets/herdr_handoff.py`. Tell the
owner its `tab=`, where the owner shapes with it.

## Close an agent or a lane space

```
herdr-close TAB
herdr-close SPACE
herdr-close PANE
```

The teardown step. An id with a colon (`w5:t2`) is a tab, one without (`w5`) is
a space. A pane id (`w5:p3`) is mapped to its tab through `herdr agent get`
and closed as that tab; a pane with no Herdr agent cannot be
mapped and fails with exit 65 naming the `TAB|SPACE|PANE` form, nothing closed.
Before closing, it finds each closed pane's agent scope from Herdr's own
handles only (`herdr pane list --workspace`, each pane's `shell_pid` from
`herdr pane process-info`, that pid's `/proc/PID/cgroup`); after the close it
stops each one (`systemctl --user stop`: TERM, KILL 10 s on), which ends the
detached children close alone leaves running, also when the agent's Pi already
exited, and, the close succeeded, removes each closed pane's Herdr extension dir
`$(octo-feather-state)/herdr-pi/SESSION/` (SESSION its Pi's, as park reads it;
none without one), and its scratch root, its `TMPDIR` (Spawn an agent). It reads no other process: one elsewhere tagged with the closed tab's
`HERDR_TAB_ID` is untouched. A pane outside any agent scope (an agent spawned
before scopes, a hand-started director, macOS) is unowned: closed, nothing
swept, named in the report. Only the unit spawn named for that pane
(`octo-feather-agent-PANE-<8 hex>.scope`) is its own: a shell in any other scope
(another agent's, one running the kit's tests) is unowned too, that scope never
stopped (#1070). A Herdr answer that fails or breaks the shape
Herdr states for it stops the close before anything is closed (Herdr's exit, or
76 for a malformed one, the field named; `assets/herdr_scope.py`). Run it from outside
what it closes: the spawner closes a tab; a lane's teardown: comms spec
`#transport-close-space`.
Prints `tab= tab_close_rc= killed=` or `space= space_close_rc= killed=`
(`killed=` the scopes' members when stopped), plus `unowned=PANE[,PANE...]`
when any, and exits with the close status. Each closed agent's memory peak
(`memory_peak=`) and the record it appends: `assets/herdr_scope.py`, close; the
file: `octo-feather-scratch --help`, Space.

Its close line: comms spec `#roles-park`, `#handoff-fields` (close),
`#acceptance-close-no-log`; `octo-feather-handoff --help`, close.

## Park an idle agent

```
herdr-close --park PANE
```

Reads the parked line's fields only
from PANE's own Pi process, the foreground process `herdr pane process-info`
names with a `--session-id` (#1001): the session from that argv (when Pi
rewrote its argv to `pi`, from that same process's own `OCTO_FEATHER_SESSION_ID`,
#1543), role
from that process's own environ (`OCTO_FEATHER_ROLE`), parent the one
`octo-feather-handoff parent` resolves now for that session and role (its
`OCTO_FEATHER_PARENT` only the fallback), cwd from Herdr's answer. It reads
no other process's environ: one elsewhere tagged with the pane's ids is never
read.

When the pane's shell is in its own agent scope (as Close an agent names it), park refuses
while that scope holds any live member other than Pi and the pane's shell: exit
75, nothing closed, each member listed (pid and command), so a supervisor's
background job (a CI wait, a gate run) is never ended by park. Wait for it or
end it, then park. With none, and for an unowned pane (no scope: spawned before
scopes, the hand-started director), park closes PANE's tab, or its whole space
when that tab is the space's only one (a supervisor in its own space), as
`herdr-close` does (owned: its scope stopped; unowned: nothing swept, named
`unowned=PANE`), its scratch root kept, parked, for the resume (Spawn an agent). Its output: `assets/herdr_scope.py`, park. Its memory peak record, ended park: as Close an agent. Its parked line: comms spec
`#roles-park`, `#handoff-fields` (parked); `octo-feather-handoff --help`, park.
Refused, nothing closed: not idle or done, 75; no Pi
process with a `herdr-spawn` session (a `--session-id` and the matching
`OCTO_FEATHER_SESSION_ID`, or argv `pi` and its own `OCTO_FEATHER_SESSION_ID`), 65,
naming what it looked for, each foreground process it found and the fix; macOS (no `/proc`), 69; a Herdr answer that
fails or is malformed, as `herdr-close` (`assets/herdr_scope.py`, park).

## Replace a worker that ended without reporting

A worker whose pane holds no finished result (comms spec `#roles-goal`):

```
herdr-close PANE                       # when herdr agent get PANE still finds it
octo-feather-handoff attempt --ended-unreported "$lanes/<lane>.handoffs.jsonl" PANE \
  --partial "<commit, branch, what it left>" --recovery "<what replaces it>" [--commit C] \
  >>"$lanes/<lane>.handoffs.jsonl"
herdr-spawn ...                        # the replacement, a fresh session
```

`$lanes` is `$(octo-feather-state)/lanes`. The attempt reads the old session from the spawn
line `herdr-spawn` recorded
(`herdr-spawn --help`); its refusals: `octo-feather-handoff --help`. The
line's fields: comms spec `#handoff-fields`.

## Send a message

```
herdr-say [--timeout SECONDS] TARGET [MESSAGE]
```

No MESSAGE: it comes from stdin, `herdr-say --parent < report.md` (the
script's header).

Wraps `herdr agent prompt TARGET TEXT --wait --until working --until idle
--timeout MS`. A send never hangs or fails silently (#666): the wait is bounded
by `--timeout` (default 900 s); a prompt Herdr reports stalled
(`agent_prompt_stalled`: typed, never seen to land) or still unconfirmed at the
bound (a busy target that stays `working`) exits 1 or 124, Herdr's error kept,
the last line naming the target's pane and its state. Either one while the
target's pane shows the message queued during compaction is never resent: it
waits, within the bound, and exits 0 once Pi took it, else its 1 or 124 says
queued, not resent (comms spec `#delivery-recovery`).

Exit codes are the contract:

| code | meaning |
|---|---|
| 0 | delivered, and Herdr observed the agent change state |
| 75 | target is blocked on interactive input; retry when it frees |
| 124 | not confirmed within `--timeout` (still not seen to start or finish a turn); named |
| 68 | comms spec `#say-parent-gone` |
| 69 | the up-chain guard's `herdr agent get TARGET` lookup failed; named, nothing sent (one answering `agent_not_found` is an answer: 77, the lookup named) |
| other | anything else |

Never hold your turn in a shell sleep or blocking wait over ~60 s. While one
runs, every message sent to you queues unread as "Steering" (issue #29, block 3
smoke). After a brief, end your turn: the result arrives as a new message in
your pane. Run any long job (`just qc`, a CI wait: only as the `github-pr` skill's
Wait For CI says, a worker) in the background
or in a pane, end your turn, and resume on its completion message or a
`herdr-say` wake. A supervisor's or the director's background job wakes it
itself (the up-chain guard refuses a worker's message to its own pane):

```
(just qc ... >"$TMPDIR/qc.log" 2>&1; herdr-say "$HERDR_PANE_ID" "qc done rc=$? log $TMPDIR/qc.log") >/dev/null 2>&1 &
```

Or poll in short bounded steps, 60 s at most each:
`herdr pane wait-output PANE --match TEXT --timeout 60000`. A finished agent's
`agent_status` is `done`, not `idle`.

There is no acknowledgement step. `--wait --until` returns only on a state
change Herdr observed itself, which is stronger evidence than an agent
reporting on its own behalf. There is no deferred inbox and no drain: a message
is either delivered now or reported as not delivered.

Native Herdr refuses to prompt a blocked agent, so an open dialog is never
typed into.

A target Herdr does not find may be parked (comms spec `#roles-park`): which
parked line counts, `octo-feather-handoff --help` (parked); where the agent
resumes and with which parent, `herdr-say`'s header. A resumed agent gets the message prefixed
`Resumed from park as pane=PANE. `, and `herdr-say` prints its new `pane=`.
`herdr-say --parked TARGET` prints that line, or exits 1.
`herdr-say` finds a kit agent's parent by identity at each send, not by the pane
frozen at spawn: what uses it, `herdr-say`'s header (up-chain guard); how it is
found, `octo-feather-handoff --help`, parent.
A worker's `herdr-say --parent` report goes to a result file, and the parent
gets a notice naming it: `octo-feather-handoff --help`, report. The parent's
listing of its workers and their result files: `octo-feather-handoff results`, put
in a kit agent's context after a start or a compaction (`extensions/results-on-wake.ts`).
`herdr-wake check` counts a parked supervisor as present, so a spec review hand-off
resumes it.

The review service may run in another Herdr session, so register a review row
with `--owner "${HERDR_SESSION:-default}/$HERDR_PANE_ID"`: `herdr-wake` checks
and wakes a `SESSION/PANE` supervisor in that session, a bare pane in its caller's.

## Reading a pane

`herdr pane read` returns raw text. `herdr agent get` returns JSON. Use the
agent view for state and the pane view only for what is literally on screen.

## Never submit text you did not write

A `❯` line in a pane may be the CLI's own suggestion, not something an owner
typed. Only a real message, or text the owner explicitly quoted, authorizes
submitting anything on someone's behalf.
