# An ask is an A2A task with a constrained shape, and every client is an adapter

The owner wants one inbox across his factories and agents, answered from a terminal now, from Telegram meanwhile, and from Exosurface once it speaks A2A, with octo-feather and Exomachina factories reading the same to it. So a factory keeps its own asks, and offers them at one endpoint per factory that speaks the A2A protocol, version 1.0: an open ask is a task waiting for input, an answer is a message to that task, and the inbox is a client's merged list over the endpoints it follows, holding nothing of its own. An ask has one constrained shape, declared as an extension in the factory's Agent Card, so a client draws any ask without knowing the factory; its expected answer takes the flat form shape the Model Context Protocol gives a request for a person's input. The ask on the wire carries no interface description. Clients off the box authenticate with a bearer token the kit issues. What the shape and the endpoint are: [inbox](../specs/inbox.spec.html#wire). Decided by Tom (owner), 2026-12-08.

## Considered options

- One inbox service with its own store that every factory posts to. Rejected: a second place holding the truth of an ask, and a service that must be up for anything to be answered; the terminal reads the factory's records with nothing running.
- The Model Context Protocol as the protocol. Rejected: its request for a person's input exists only inside a request the client started, and its tasks cannot be listed, while a factory raises asks unprompted, keeps them for days and must be listed. Its form shape for the expected answer is kept.
- A2UI as the content of an ask. Rejected for the ask itself: it is open ended, and the ask must decide what can be answered whatever draws it. A presentation may later ride beside an ask for a client that draws pages, each of its buttons carrying one of the ask's offered answers.
- A hosted or third-party approval service. Rejected: the kit works with no third party; Telegram is an optional client.
- The provider's login for the endpoint. Rejected: the kit names no hosting provider; how the endpoint is reached from outside the box is box setup's.

## Consequences

- The endpoint is a service the kit runs, and the A2A protocol's Python library is a dependency of it; the terminal needs neither.
- Offered answers and the other ask fields are the kit's own extension of the protocol: a client that does not know it shows the ask's text and answers in words.
- A factory and Exosurface's own list of what needs the person converge on this shape, or one of them carries a mapping.
