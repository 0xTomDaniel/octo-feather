#!/usr/bin/env bash
# gate: e2e
# criterion: prototyping#acceptance-findings-in-spec
# Integration test for scripts/octo-feather-qa (factory evals), driven as a command with a stub `pi` first on PATH:
# no model, no live Herdr (tests/gate/kit/testkit/qa_box.py).
# Proves (#1609; schema.md, Run record): octo-feather-prototype is read as its own argparse parser reads it, through
# the option table its --options prints: in cases modelled on shaper-spike-findings/findings-near-owner-doubts,
# `octo-feather-prototype end --help` (and -h, and after a slug) leaves `ran octo-feather-prototype end count 0`
# passing; a real `end SLUG` fails it, naming the run, and passes count 1.
# Needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `ran_prototype` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" ran_prototype
