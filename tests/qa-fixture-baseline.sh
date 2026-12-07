#!/usr/bin/env bash
# gate: e2e
# criterion: quality#acceptance-eval-fixture-baseline
# Integration test for scripts/check-evals and scripts/octo-feather-qa (factory evals), driven as commands with a stub
# `pi` first on PATH: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py).
# Proves (quality #acceptance-eval-fixture-baseline): the target of tests/fixtures/qa-target-skill in a scratch git
# repo at two commits whose copies of its mapped skill differ; a suite's cases replay it (`self`) at commit two, run
# once with --fixture-baseline <commit one>. Each case shows its result at both commits side by side, the baseline's
# fixture commit named (lines, compare table, result.json, summary.json); each config's skill_read graded against its
# own commit's copy (a case passing at two, failing at one); the analysis as --baseline's, --analyze again. Refused,
# 64 before any run: with --baseline or --kit-ref (naming both flags), a fixture dir case, a commit the repo lacks
# (naming the repo), a kit case beside a self case at a commit only self holds, a ref naming different commits.
# Needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `fixture_baseline` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" fixture_baseline
