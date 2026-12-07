#!/usr/bin/env bash
# gate: e2e
# criterion: quality#acceptance-eval-fixture-overlay
# Integration test for scripts/check-evals and scripts/octo-feather-qa (factory evals), driven as commands with a stub
# `pi` first on PATH: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py).
# Proves (quality #acceptance-eval-fixture-overlay): the target of tests/fixtures/qa-overlay, which ignores *.review/,
# in a scratch git repo; its case replays it (`self`) at its commit with an overlay mapping tree paths to fixture
# dirs: a skill copy the tree tracks at the root, a spool file at spec.review/, which the tree ignores (no committed
# path carries .review). The role sees the ignored file untracked and the tracked one committed, and is offered and
# graded on the overlaid skill; check-evals refuses the string form, a path outside the tree, a missing dir naming
# it, an overlay on head or branches, and a mapped skill the overlay replaces whose name is wrong, naming the overlay.
# Needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `overlay` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" overlay
