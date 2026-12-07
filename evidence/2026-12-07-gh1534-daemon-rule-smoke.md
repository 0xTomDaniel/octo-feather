# gh1534 / #1599: daemon, tracker and workflow-engine rule, demo smoke

Date: 2026-12-07. Worktree gh1534-1599, uncommitted text changes (AGENTS.md, agents/director.md, docs/adr/0003, docs/adr/0023, docs/future.md) in place.

Smoke: agents/director.md (the rule moved to its owner; this run reads it through ADR 0003's pointer, not the director role itself)
Removed: AGENTS.md "No workflow engine, no tracker, no daemon."; ADR 0023 "a daemon (AGENTS.md: no daemon)"

Command:

```
scripts/pi-role agents/supervisor.md -p "Per this kit's rules, may a kit design add a long-running process or timer, and until when does the no-workflow-engine rule hold? Cite the file you read."
```

Exit 0. Output:

```
[pi-exe-dev] missing pricing for 13 integration models; pi usage cost will be reported as zero
Yes, a kit design may add a long-running process, timer or receiver, as long as the design calls for one. The no-workflow-engine rule holds until the owner declares octo-feather v1.0.

Source: `docs/adr/0003-herdr-handoffs-no-workflow-engine.md`

- **Original decision (Tom, 2026-10-18):** agents hand off through Herdr (`herdr-spawn`, `herdr-say`, `herdr-close`, `herdr-wake`), with no daemon, scheduler or tracker-driven state machine.
- **Amendment (owner ruling 2026-12-06, issue #1534):** the "no daemon" clause only ever meant the director's ad-hoc daemons, not the kit's. That is why the kit may now have one. The director's rule against ad-hoc daemons still stands; the ADR says `agents/director.md` (Rules) owns it, but I didn't open that file.
- **No workflow engine:** the ADR points to `docs/future.md`, under "A workflow engine after v1.0". `AGENTS.md` (Rules) says the same and cites the same ADR.
```
