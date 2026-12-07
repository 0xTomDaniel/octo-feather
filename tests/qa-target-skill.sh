#!/usr/bin/env bash
# gate: e2e
# criterion: quality#acceptance-eval-target-skill
# criterion: quality#acceptance-eval-target-skill-graded
# Integration test for scripts/check-evals, scripts/octo-feather-qa and scripts/pi-role (factory evals), driven as
# commands with a stub `pi` first on PATH: no model, no live Herdr (tests/gate/kit/testkit/qa_box.py).
# Proves (quality #acceptance-eval-target-skill, #acceptance-eval-target-skill-graded): the target of
# tests/fixtures/qa-target-skill keeps its skill spec-chat-review at skill/review-spec, in a scratch git repo at two
# commits whose copies differ; its suite's skills map names the dir. A case at each commit (`self`): the launch
# offers the role exactly the case repo's copy, the stand-in reads it there, and both pass skill_read, each against
# its own commit's copy; a mirror case reading the other commit's copy fails. check-evals passes on a kit with no
# copy of the skill, and fails naming the dir and commit when the mapped dir lacks SKILL.md or its name differs.
# Needs unprivileged user namespaces (`unshare -rm`), as tests/qc.sh does.
# Its scenario `target_skill` in tests/gate/kit/qa_sections.py.
exec python3 "$(dirname "$0")/gate/kit/qa_sections.py" target_skill
