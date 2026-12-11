#!/usr/bin/env bash
# gate: e2e
# criterion: quality#acceptance-eval-self-repo
# Integration test for scripts/check-evals and scripts/octo-feather-qa (factory evals), driven as commands with a stub
# `pi` first on PATH: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py). One section of the factory-evals test
# per gate item (#506).
# Proves (quality #acceptance-eval-self-repo): the target of tests/fixtures/qa-self-repo, copied into a scratch git repo
# outside any ~/src, holds a suite whose case names the repo `self` at one of its commits; check-evals passes and
# octo-feather-qa runs the case on that commit's tree; a commit the repo lacks is refused naming the repo's path, the
# removed ~/src/<name> form naming kit and self.
# Needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `self_repo` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" self_repo
