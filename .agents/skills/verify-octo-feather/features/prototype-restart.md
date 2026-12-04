# prototype-restart

Criteria:

- [prototyping#acceptance-fixture-write](../../../../docs/specs/prototyping.spec.html#acceptance-fixture-write)

Drive criterion: `prototyping#acceptance-fixture-write`

What restart does, where the prototype runs from and what the session's record keeps: `octo-feather-prototype --help`. What the fixture target is and why it is kit-only: `tests/fixtures/prototype-target/AGENTS.md`.

## Sub-features

- `start` the shaper's session start in the shaping checkout: the prototyper's checkout, the Spec Chat row.
- `restart-first` a first restart serving the screen from the prototyper's checkout; the owner sees the fixture's value through Spec Chat, saves a new one and sees it.
- `restart-again` restart after the save: the same address, the screen showing the fixture's value again.
- `stop` the live prototype stopped; its address answers nothing.

## How to get to it (user POV)

- The prototyper (or the shaper for it), in any checkout of the target with a started session: `octo-feather-prototype restart <slug>`. It prints `prototype: <address> from <checkout>`.
- The owner opens the screen through the session's review row (Spec Chat's prototype origin); a save is the screen's own form.
- `octo-feather-prototype stop <slug>` stops it.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; `just vendored-fetch` has cached the Spec Chat pins (`check-vendored --extract` reads them offline).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-restart`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/prototype-restart/`; the screen as the owner sees it as `<case>.obs.screen` (`<HTTP status> <value>`), the save's status as `restart-first.obs.save`.

Scratch: a copy of the fixture target as a git repo under the run state, `spec/screen` in a shaper's worktree beside it, the pinned Spec Chat extracted there (`SPEC_CHAT_CLONE`), its state in a scratch `XDG_STATE_HOME`, on loopback only.

- **Start** (`start`). Observe exit 0, the `checkout:` line naming `target-prototype-screen`, a `prototyper:` pane, a review link.
- **First restart** (`restart-first`). Observe `prototype: <address> from <checkout>`; the screen through Spec Chat `200 fixture value`; the save `303`; then the screen `200 owner saved this`.
- **Restart again** (`restart-again`). Observe the same line as the first; the screen `200 fixture value`.
- **Stop** (`stop`). Observe `stopped: <address> (<checkout>)`; a request to the address gets no answer.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; review-host stopped at the end.

## Gotchas

- The save goes to the address restart printed, not through Spec Chat: at its pin, Spec Chat's prototype origin answers a POST 405 (only reads are carried).
- The screen HTML-escapes the value; read it with an HTML parser, not by string match on the raw page.
- A port another process takes between stop and start gives restart a new address, and it points the row at it; the drive's `restart-again` check expects the same address on a quiet box.
