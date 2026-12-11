#!/usr/bin/env bash
# criterion: quality#acceptance-qa-cases-checked
# Integration test for scripts/octo-feather-qa (factory evals) and scripts/check-evals (eval case shape),
# driven as commands with a stub `pi` and a fake `herdr` first on PATH: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py).
# One section of the factory-evals test per gate item (#506): tests/qa.sh and each tests/qa-*.sh.
# Proves: the shape check (rules: .agents/skills/eval-cases/references/schema.md) names case and field for
# skill-trigger suites and each fact's fields, the exact leak rule, and octo-feather-qa refuses a malformed suite (2);
# role-transcript fields: tests/qa-shape-rt.sh.
# Run by `just check`; needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `shape` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" shape
