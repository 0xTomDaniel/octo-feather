#!/usr/bin/env bash
# gate: e2e
# criterion: quality#acceptance-eval-no-host-skill
# Integration test for scripts/octo-feather-qa (factory evals), driven as a command with a stub `pi` first on PATH: no
# model, no live Herdr (tests/gate/kit/testkit/qa_box.py). One section of the factory-evals test per gate item (#506).
# Proves (quality #acceptance-eval-no-host-skill): on the suite of tests/fixtures/qa-host-skill, run from a kit copy,
# copies of its target's skill planted in HOME's agent skill folders and untracked in the kit's .agents/skills each
# fail to read, the case repo's reads; the clean run's proof shows the sweep (allowed places, each exception with its
# reason, 0 outside them); a copy in a folder no mask names fails the run, naming that file; a git worktree made
# under HOME's src (the folder holding the kit) while a run is held after its setup is unreadable, its sweep 0
# outside, exit 0 (#1784).
# Needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `host_skill` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" host_skill
