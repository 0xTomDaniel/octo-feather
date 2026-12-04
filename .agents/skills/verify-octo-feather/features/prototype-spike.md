# prototype-spike

Criteria:

- [prototyping#acceptance-disposable-outside](../../../../docs/specs/prototyping.spec.html#acceptance-disposable-outside)

Drive criterion: `prototyping#acceptance-disposable-outside`

Where the checkout lives and why, what start, end and freeze do on a disposable session: `octo-feather-prototype --help`.

## Sub-features

- `help` --help states the disposable start, why its checkout lives where it does, and end.
- `start-spike` `start spike demo --question Q` in the shaper's Herdr pane: its checkout printed, outside every worktree of the target, no remote; the target's branches and worktrees unchanged; its prototyper spawned and briefed (start's --help, The prototyper).
- `freeze-refused` freeze on the spike's session refused, exit 2: it has no candidate.
- `end-spike` `end demo` after the prototyper committed code in the checkout: the prototyper closed, the checkout gone; `git branch -a` and `git worktree list` in the target show main and the shaping branch only; the target holds neither the spike's commit nor its file.
- `throwaway`, `restart-throwaway`, `end-throwaway` the same start for a throwaway prototype, served by restart from its checkout, then end stopping it and removing the checkout.
- `end-again` a second end refused, exit 2: no session.

## How to get to it (user POV)

- The shaper, in its checkout of a target (`spec/<slug>` for a spec being shaped): `octo-feather-prototype start spike <slug> --question <the question>` (or `throwaway`), which spawns and briefs the prototyper at its checkout; once the findings are in the spec or an ADR, `octo-feather-prototype end <slug>`.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-spike`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/prototype-spike/`; the target's worktrees and branches after a case as `<case>.obs.worktrees`, `<case>.obs.branches`.

The target: a scratch copy of `tests/fixtures/prototype-target` under the run's scratch, `main` and `spec/demo` checked out in a second worktree, where every case runs, as the shaper's pane w1:p1 of a testkit Herdr world (`tests/gate/kit/testkit/herdr.py`, its `FAKE_HERDR` dir under the scratch; the systemd user manager stood in by `testkit/systemd.py`), Pi's agent dir and the commit identity scratch. No Spec Chat, network or real pane is needed.

- **Help** (`help`). Exit 0; the disposable start's usage, its `Why there:` and `end` stated.
- **Start a spike** (`start-spike`). Exit 0; the `checkout:` line names a directory that is no worktree of the target and lies inside none; `git remote` there prints nothing; `git branch -a` in the target prints `main`, `spec/demo`; the `prototyper:` pane is Herdr's agent `prototyper-demo` in workspace w1, its cwd the checkout, its `OCTO_FEATHER_PARENT` w1:p1 and role prototyper, and it received one brief naming `Session: spike, slug demo.`, the question and the checkout (`<case>.obs.prototyper`, `.obs.brief`).
- **Freeze refused** (`freeze-refused`). After the drive commits `spike.py` in the checkout: exit 2, stderr naming no candidate.
- **End** (`end-spike`). Exit 0; the prototyper's pane gone from Herdr's agents; the checkout gone; worktrees the target and the shaper's only, branches `main`, `spec/demo`; `git cat-file -e <spike commit>` in the target fails; no commit of any ref touches `spike.py`.
- **Throwaway** (`throwaway`, `restart-throwaway`, `end-throwaway`). Start exit 0 with its checkout outside every worktree and its prototyper spawned and briefed as for the spike (`Session: throwaway`); restart exit 0, `prototype: <address> from <checkout>`, the address answering 200; end exit 0, the checkout gone and the address answering nothing.
- **End again** (`end-again`). Exit 2, stderr `no prototype session demo`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The checkout sits beside the target's main worktree, so the scratch target's parent dir holds it while the session runs; the drive's scratch is that parent.
- end removes the checkout whatever it holds, uncommitted work included: the session's findings go to the spec or an ADR first.
