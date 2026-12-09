# The inbox is the last step to the owner, written by commands and never carried by hand

Every ask of the owner went through the director by hand (ADR 0015): the supervisor sent its merge ask up, the director told the owner in its own pane, read the owner's words there, and carried the answer back with an issue comment, a log line and a relay. Over three days in November 2026 lanes sat about 150 lane-hours on the owner's gates and the factory idled 33 of 68 hours; the director's report printed an empty owner queue while four questions were open; and each of the owner's rulings cost the director a hand-written comment and record, five times on one day in December. So the escalation chain of ADR 0015 stays, and its last step changes: what only the owner can answer is an ask in the owner's inbox, raised by the kit command that makes it, and the owner's answer goes straight to whoever waits. The director is told of both and carries neither. What the inbox is and how an answer is checked: [inbox](../specs/inbox.spec.html#who-raises). Decided by Tom (owner), 2026-12-08. This supersedes ADR [0015](0015-escalations-go-up-the-chain.md) where it has the director carry each owner gate to the owner and the answer back.

## Considered options

- Keep the director as the only voice to the owner and give it better tools. Rejected: the owner ruled the director must never be the daemon, and a step an agent carries by hand is one it can forget or misstate; it did both.
- Let any agent raise anything to the owner. Rejected: ADR 0015's reason still holds for an open question, which a supervisor or the director can often answer from the specs and the owner's rulings; only what is known to be the owner's skips the climb.
- Take the answer only from one place, as Accept spec is taken only from the review page. Rejected by the owner: where an answer comes from decides nothing; that it is the owner's and that the thing asked about has not changed are the two checks.

## Consequences

- A supervisor's words reach the owner in one bounded case: its explanation of its own lane's ask, when the owner asks for more.
- The owner may answer in words, and whoever waits reads them; a wrong reading has already been acted on when the owner sees the notice of it, and is undone as a vetoed merge is.
- The refusal of an answer from an agent's pane is a guard against a mistake, as ADR 0015's was, not a defence against a process on the box.
