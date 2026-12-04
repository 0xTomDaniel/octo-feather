#!/usr/bin/env bash
# criterion: issue-lifecycle#acceptance-status-record
# Integration test for the status check on a built row with no evidence record (issue-lifecycle #spec-status-file,
# #acceptance-status-record), through `octo-feather-spec-status check` (what `just check-spec-status` runs) on fixture
# status files: tests/fixtures/spec-status/no-record (acceptance-a built with its record, acceptance-b built with
# none) fails naming the status file and acceptance-b, never acceptance-a; the good fixture (its built row linked)
# passes. Each in a throwaway git repo whose accepted_commit is real.
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
S="$kit/scripts/octo-feather-spec-status"; F="$kit/tests/fixtures/spec-status"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
fail() { echo "spec-status-record test: $*" >&2; exit 1; }
# repo FIXTURE: a git repo holding FIXTURE's files in docs/specs, committed; each 0123abc names that commit.
repo() {
  local r="$t/$1"; mkdir -p "$r/docs/specs"; cp "$F/$1"/* "$r/docs/specs/"
  git init -q "$r"; git -C "$r" add -A; git -C "$r" commit -qm accepted
  local sha; sha="$(git -C "$r" rev-parse --short HEAD)"
  perl -pi -e "s/0123abc/$sha/g" "$r"/docs/specs/*.status.json; git -C "$r" commit -qam status
}
repo no-record
set +e; out="$("$S" check "$t/no-record/docs/specs" 2>&1)"; rc=$?; set -e
[[ "$rc" == 1 ]] || fail "a built row with no record: exit $rc, want 1: $out"
grep -qF "$t/no-record/docs/specs/demo.status.json: acceptance-b: " <<<"$out" || fail "did not name the file and acceptance-b: $out"
grep -qF "evidence record" <<<"$out" || fail "did not name the missing evidence record: $out"
! grep -qF "acceptance-a" <<<"$out" || fail "named acceptance-a, built with its record: $out"
repo good
"$S" check "$t/good/docs/specs" >/dev/null || fail "the good fixture, its built row linked, failed"
echo "spec-status-record: ok"
