#!/usr/bin/env bash
# gate: e2e
# End-to-end test for scripts/octo-feather-qa (factory evals), driven as a command with a stub `pi` and a fake `herdr`
# first on PATH: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py); each run in the real qc sandbox.
# One section of the factory-evals test per gate item (#506): tests/qa.sh and each tests/qa-*.sh.
# Proves --capture-filter home (what it does: octo-feather-qa --help; #1229, #237): a filtered run's record (each run
# dir's files, the case's result.json, summary.json) holds no home path as check-home-paths finds one, its home
# prefixes written `~`, and names the filter (result.json and summary.json `capture_filter`); the same run without the
# flag records the home path as given and no capture_filter; an unknown filter 64; --help.
# Run by `just check`; needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `capture` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" capture
