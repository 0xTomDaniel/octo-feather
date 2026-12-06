#!/usr/bin/env bash
# gate: e2e
# Integration test for scripts/octo-feather-qa's sent fact (eval-cases schema.md, Facts, Sent), driven as a command
# with a stub `pi` and a herdr-say stand-in: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py, sent).
# One section of the factory-evals test per gate item (#506): tests/qa.sh and each tests/qa-*.sh.
# Proves: sent: stored run 20261204T084119Z-d3d518's real herdr-say --parent messages (tests/fixtures/qa-sent) pass;
# a missing call, a second call, a missing label, an empty part, a missing cite and a message not in argv each fail
# naming it; the sandbox records the program a sent fact names (prototyping spec #acceptance-shaper-discovery, #1479).
# Run by `just check`; needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `sent` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" sent
