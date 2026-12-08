# Agents hand off through Herdr, with no workflow engine

The director, supervisors and workers are Pi sessions in Herdr panes that message each other through `herdr-comms` (`herdr-spawn`, `herdr-say`, `herdr-close`, `herdr-wake`); there is no daemon, scheduler or tracker-driven state machine. Decided by Tom, 2026-10-18.

The no-daemon clause above is amended in place by the 2026-12-06 owner ruling (issue #1534): it meant the director's ad-hoc daemons, not the kit's. The kit may have a long-running process, timer or receiver where its design calls for one; the director's own rule against ad-hoc daemons is owned by [agents/director.md](../../agents/director.md) (Rules). "No workflow engine" holds until the owner declares octo-feather v1.0 (docs/future.md, A workflow engine after v1.0).

## Considered options

- A prior factory's orchestrator plus Linear control plane. Rejected: too many moving parts for one person.
- A2A between agents. Deferred (docs/future.md).
