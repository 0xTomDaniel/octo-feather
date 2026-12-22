#!/usr/bin/env bash
# criterion: issue-lifecycle#acceptance-status-check
# criterion: issue-lifecycle#acceptance-call-guard
# criterion: issue-lifecycle#acceptance-call-evidence
# criterion: roles#acceptance-unknown-key
# criterion: roles#acceptance-family-guard
# criterion: roles#acceptance-unresolved-skill
# criterion: roles#acceptance-unknown-model
# Command test: `just check` fails on spec-status and role faults, each named in its output. In a throwaway git copy
# of the kit's tracked files, its docs/specs replaced by scratch specs (the spec-status fixtures, tests/fixtures/
# spec-status/good), `just check` runs with every fault planted, once per recipe: a status file missing an id, with an extra id,
# with a built criterion and no PR, one with a duplicated id; a spec changed since its accepted commit with no call; a
# call with an empty evidence field and one with none; a role file with a key pi-role does not honour, the code
# reviewer in the implementer's model family, a skill the kit does not hold, a model not named vendor/id. Each
# fault's rules, one per run: tests/spec-status.sh, tests/check-roles.sh. One kit copy for all (a copy costs about 4 s CPU, the
# per-test budget 10 s). Run by `just check`.
set -euo pipefail
# The `just check` in the copy keeps only this test of tests/*.sh: stop there, nested.
[[ -z "${GATE_FAULTS_TEST_COPY:-}" ]] || { echo "gate-faults test: nested run in a copy (a planted fault passed the gate)" >&2; exit 1; }
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t" "$t.home"' EXIT
(cd "$kit" && git ls-files -z | tar --null -T - -cf - 2>/dev/null) | tar -xf - -C "$t"
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
g() { git -C "$t" "$@"; }
# The copy's gate runs no other test, no kit test module, and installs no packages (as tests/check-refs.sh).
find "$t/tests" -maxdepth 1 -name '*.sh' ! -name gate-faults.sh -delete
find "$t/tests/gate" -name 'test_*.py' ! -path "$t/tests/gate/test_gate.py" -delete
"$kit/tests/lib/no-packages.py" "$t"
# Scratch specs, each a copy of the good fixture, accepted at the copy's first commit.
s="$t/docs/specs"; F="$kit/tests/fixtures/spec-status/good"
rm -f "$s"/*.status.json "$s"/*.calls.jsonl
for n in st dup guard ev; do cp "$F/demo.spec.html" "$s/$n.spec.html"; sed "s/demo\.spec\.html/$n.spec.html/" "$F/demo.status.json" > "$s/$n.status.json"; done
g init -q; g add -A; g commit -qm base
perl -pi -e "s/0123abc/$(g rev-parse --short HEAD)/" "$s"/*.status.json; g commit -qam accepted
# issue-lifecycle#acceptance-status-check: st.status.json misses acceptance-b, has an extra acceptance-z, and marks
# acceptance-a built with no PR; dup.status.json holds acceptance-b twice.
perl -0pi -e 's/"pr": 12,/"pr": null,/; s/"acceptance-b": \{/"acceptance-z": {/' "$s/st.status.json"
perl -0pi -e 's/("acceptance-b": \{[^}]*\})/$1, $1/' "$s/dup.status.json"
# issue-lifecycle#acceptance-call-guard: guard.spec.html's acceptance-a changed, no call logged.
perl -pi -e 's/then it prints ok\.(<\/span><\/p>)$/then it prints done.$1/ if /acceptance-a/' "$s/guard.spec.html"
# issue-lifecycle#acceptance-call-evidence: ev.calls.jsonl's call on lane gh77 has an empty evidence, gh78's none.
call='{"at": "2026-10-21T10:00:00Z", "lane": "gh77", "role": "supervisor", "kind": "clarifies", "anchors": ["acceptance-a"], "criteria": ["acceptance-a"], "what": "w", "why": "y", "passes_as_written": false, "evidence": ""}'
printf '%s\n%s\n' "$call" "$(sed 's/gh77/gh78/; s/, "evidence": ""//' <<<"$call")" > "$s/ev.calls.jsonl"
# roles: an unknown key, the reviewer in the implementer's family (anthropic), an unresolved skill, a model not named vendor/id.
a="$t/agents"
perl -pi -e 's/^(extensions: .*)$/$1\nbogus: x/' "$a/supervisor.md"
perl -pi -e 's|^model: .*|model: anthropic/claude-sonnet-5-5|' "$a/code-reviewer.md"
perl -pi -e 's/^skills: .*/skills: reflect, no-such-skill/' "$a/reflector.md"
perl -pi -e 's|^model: .*|model: gpt-0-unnamed|' "$a/shaper.md"
g add -A
# gate RECIPE WANT...: `just check` with only RECIPE's item selected (PYTEST_ADDOPTS -k, pytest's own selection, as
# tests/check-refs.sh; a nested gate stops at its first failure, so one recipe per run) fails that item, naming each
# WANT. A recipe the gate does not run is no item: nothing fails.
gate() {
  local r="$1"; shift
  set +e; out="$(cd "$t" && env -u CI GATE_FAULTS_TEST_COPY=1 XDG_STATE_HOME="$t.home" PYTEST_ADDOPTS="--color=no -k 'test_recipe and $r'" just check 2>&1)"; rc=$?; set -e
  [[ "$rc" != 0 ]] || { echo "gate-faults test: just check passed the planted faults ($r)" >&2; echo "$out" >&2; exit 1; }
  for w in "FAILED tests/gate/test_gate.py::test_recipe[$r]" "$@"; do
    grep -qF -- "$w" <<<"$out" || { echo "gate-faults test: just check did not report: $w" >&2; echo "$out" >&2; exit 1; }
  done
  grep -qE '^=+ 1 failed(, [0-9]+ deselected)? in ' <<<"$out" || { echo "gate-faults test: just check ran other items ($r)" >&2; echo "$out" >&2; exit 1; }
}
gate check-spec-status \
  "st.status.json: missing criterion acceptance-b" "st.status.json: extra criterion acceptance-z" \
  "st.status.json: acceptance-a: a built criterion names the PR" "dup.status.json: duplicate key 'acceptance-b'" \
  "guard.spec.html: anchor acceptance-a changed since accepted_commit" \
  "ev.calls.jsonl:1: call (lane gh77; anchors acceptance-a): missing or empty field evidence" \
  "ev.calls.jsonl:2: call (lane gh78; anchors acceptance-a): missing or empty field evidence"
gate check-roles \
  'agents/supervisor.md: field `bogus` is not one pi-role honours' \
  "agents/code-reviewer.md: model family equals implementer's; the reviewer must use a different family" \
  'agents/reflector.md: skill `no-such-skill` not found under .agents/skills/' \
  'agents/shaper.md: model `gpt-0-unnamed` is not named as a vendor and an id'
echo "gate-faults: ok (just check fails naming each planted status, call-log, spec-change and role fault)"
