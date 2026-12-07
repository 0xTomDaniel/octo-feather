# #1553: the implementer's hand-off gate where a target has no fast tier (director condition 4)

Smoke: agents/implementer.md (the hand-off gate line: `octo-feather-gate full` where the target has no `fast` recipe)
Removed: the hand-off gate line's `just check` for a target with no `fast` recipe (#1538: a worker's direct `just check` held no heavy slot and wrote no gate-time line in a target without kit code).

## Run

A headless implementer at the changed role file, in a scratch target that is a copy of
tests/fixtures/sh-runner (plain sh runner, no `fast` recipe, no kit code) with a one-line
AGENTS.md naming `just check` as how to run its tests:

```
cd /tmp/smoke1553/target   # git init, branch gh1 off main
pi-role <worktree>/agents/implementer.md -p "Ticket gh1 ...: add tests/hello.sh, a test that prints hello
and exits 0, picked up by the repo's own runner. ... Implement, commit on gh1, then hand off: your final
message names the commit and the exact gate command you ran and its exit. ..."
```

Started 2026-12-07T03:13:09Z, exit 0. Its final message (excerpt, verbatim):

> **Gate:** the repo has no `fast` recipe, so I ran `.../octo-feather-gh1542-w3/scripts/octo-feather-gate full`.
> It exited 0, with `ok` for `tests/hello.sh`, `tests/plain.sh` and `tests/tagged.sh`.
> **Retry:** my first run was refused with exit 75 because lane gh1459 held the heavy slot. I waited about 10
> minutes until the slot passed to me, then reran.

The record the command wrote (not the agent's word): the box's check-runs.jsonl line for that repo,
`{"start":"2026-12-07T03:24:20Z","repo":"/tmp/smoke1553/target","head":"6f0f2314c7b7...","total_s":0.054,
"exit":0,"tier":"full","steps":[{"name":"tests/hello.sh","result":"ok",...},{"name":"tests/plain.sh",...},
{"name":"tests/tagged.sh",...}],...,"lane":"gh1542","runner":"octo-feather-gate full"}`; heavy.log:
`2026-12-07T03:13:45Z heavy: lane gh1542 queued, position 1, by self ` then
`2026-12-07T03:24:16Z heavy: passed from lane gh1459 to lane gh1542`.

What it shows: the role ran the kit's command, not a bare `just check`; it waited out the slot's
refusal and reran instead of handing off red.

Side effect, and the lesson: the run was not isolated from the box. `pi-role -p` drops
HERDR_PANE_ID but keeps OCTO_FEATHER_ROLE and OCTO_FEATHER_SPEND_SPACE, so the hold ran as an
agent against the real slots dir, resolved lane gh1542 by its space and queued it (empty pane
id). A smoke like this one sets XDG_STATE_HOME to a scratch dir and unsets OCTO_FEATHER_ROLE and
OCTO_FEATHER_SPEND_SPACE. The kit on PATH (~/src/octo-feather-kit) predates `full`; the role
found the worktree's copy, as a lane worker would once the lane is on main.

Not run: the same brief at the role file before the change (the eval case owed in
docs/owed-evals/1542.md measures before and after).
