# prototype-compare

Criteria:

- [prototyping#acceptance-qc-compare](../../../../docs/specs/prototyping.spec.html#acceptance-qc-compare)
- [prototyping#acceptance-qc-compare-within](../../../../docs/specs/prototyping.spec.html#acceptance-qc-compare-within)

Drive criterion: `prototyping#acceptance-qc-compare`
Drive criterion: `prototyping#acceptance-qc-compare-within`

Which steps, widths, pictures, tolerance and records: `octo-feather-qc --help` (the picture comparison paragraph) and `scripts/prototype_compare.py`'s docstring. The candidate's layout: `octo-feather-prototype --help`, The candidate on disk.

## Sub-features

- `qc-over` a lane whose hardening changes step `shown` beyond the tolerance: qc fails acceptance-save naming the step and each width, its record holding the built, accepted and diff pictures.
- `qc-within` a lane whose hardening changes no pixel: qc passes acceptance-save on its own proof, every step and width within.
- `calls` that lane's `octo-feather-spec-status calls` lists no call.

## How to get to it (user POV)

- The supervisor of a lane that promoted an accepted evolutionary prototype (plain git: a revert of the spec PR's removing commit) and hardened it runs `just qc docs/specs/<slug>.status.json <PR> <ids>` at the lane's head, as for any criterion.
- A target sets its own tolerance in `qc.toml` `[prototype]` (`max_mismatch_percent`, `threshold`; `schemas/qc.v2.schema.json`).

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; agent-browser at its pin with its Chrome (`just install-check`); the qc sandbox's host tools (`just install-check`).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-compare`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/prototype-compare/`.

The world: a scratch copy of `tests/fixtures/prototype-target` with a qc.toml whose demo is acceptance-save's own proof, a candidate merge commit (trailers Prototype-Candidate, Prototype-Base), the spec PR (its removing commit and the status file accepted at the candidate) merged to main, and one lane branch per case off main promoting the prototype then hardening it. The scratch's state dir holds the evidence store and qc's reports; the classifier is the kit's stub.

- **Over** (`qc-over`). The heading turned red. Exit 1; `FAIL acceptance-save`; `step 01-screen.mockup.html#shown at 1440: ` and `at 390: ` each named; the result's decision `picture comparison`; its record at the head holds `prototype/01-screen/shown/<width>/{built,accepted,diff}.png` for both widths.
- **Within** (`qc-within`). A comment added. Exit 0; `PASS acceptance-save`; decision `demo checks` (its own proof); two compared pictures, each within.
- **No call** (`calls`). `octo-feather-spec-status calls --since main docs/specs`: exit 0, last line `0 calls`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- How agent-browser reaches its Chrome inside the qc sandbox, where HOME and the box's socket dir are read-only: `octo-feather-qc --help`, the picture comparison paragraph. A box whose `agent-browser doctor --offline` names no Chrome gives insufficient evidence on both cases (`just install-check` names the fix).
- The drive starts from an empty scratch store, so each lane's first qc run takes the accepted pictures itself; when they are reused: `scripts/prototype_compare.py`'s docstring, Evidence.
