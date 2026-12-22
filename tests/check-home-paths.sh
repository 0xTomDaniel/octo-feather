#!/usr/bin/env bash
# Command test for the check-home-paths gate (#237; the rule and its cases, in-process:
# tests/gate/kit/test_check_home_paths.py). In a throwaway git copy of the kit's tracked files, the clean
# copy passes `just check-home-paths` and one planted home path fails it, naming the file, the line and the
# placeholders; one case runs `just check` to prove the gate includes check-home-paths.
# Run by `just check`.
set -euo pipefail
# The one `just check` case in the copy runs this test there too (its tests/*.sh step): stop there, nested.
[[ -z "${CHECK_HOME_PATHS_TEST_COPY:-}" ]] || { echo "check-home-paths test: nested run in a copy (a planted file passed check-home-paths)" >&2; exit 1; }
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t" "$t.home"' EXIT
(cd "$kit" && git ls-files -z | tar --null -T - -cf - 2>/dev/null) | tar -xf - -C "$t"
g() { git -C "$t" -c user.name=t -c user.email=t@t "$@"; }
g init -q; g add -A; g commit -qm base
(cd "$t" && just check-home-paths >/dev/null 2>&1) || { echo "check-home-paths test: clean copy is not green" >&2; (cd "$t" && just check-home-paths) >&2; exit 1; }
# The home root, split so this file stays clean under the check it tests; alice a made-up user.
h="/ho""me"
fix='write $(octo-feather-state)/... for octo-feather state, <worktree>/... for a kit clone or worktree, ~/... for any other home path'
# One planted home path fails `just check-home-paths`, naming the file, the line and the fix; the copy is restored after.
mkdir -p "$t/docs/notes"; printf 'intro\n%s\n' "See $h/alice/src/x.py for it." > "$t/docs/notes/y.md"; g add -f docs/notes/y.md
set +e; out="$(cd "$t" && just check-home-paths 2>&1)"; rc=$?; set -e
g rm -qf --cached docs/notes/y.md; rm -rf "$t/docs/notes"
[[ "$rc" == 1 ]] || { echo "check-home-paths test: docs/notes/y.md with a home path: just check-home-paths exited $rc, not 1" >&2; echo "$out" >&2; exit 1; }
grep -qxF "docs/notes/y.md:2:See $h/alice/src/x.py for it." <<<"$out" && grep -qF "$fix" <<<"$out" || { echo "check-home-paths test: docs/notes/y.md:2 not reported: $fix" >&2; echo "$out" >&2; exit 1; }
[[ -z "$(g status --porcelain)" ]] || { echo "check-home-paths test: cleanup left changes in the copy" >&2; g status --short >&2; exit 1; }
# The gate includes check-home-paths: `just check` in the copy fails on a planted home path, naming the fix and
# the file. The copy keeps only this test of tests/*.sh, so the gate there starts no other test, and the guard
# above stops this one if the planted path ever got past check-home-paths.
# It selects only its own recipe item (PYTEST_ADDOPTS -k, pytest's own selection, #507), so no recipe before it runs.
find "$t/tests" -maxdepth 1 -name '*.sh' ! -name check-home-paths.sh -delete
# Nor any kit test module, nor the kit's packages: none is needed there (tests/lib/no-packages.py).
find "$t/tests/gate" -name 'test_*.py' ! -path "$t/tests/gate/test_gate.py" -delete
"$kit/tests/lib/no-packages.py" "$t"; g add -A
printf '%s\n' "Logs in $h/alice/.cache/x." > "$t/docs/gate.md"; g add -f docs/gate.md
set +e; out="$(cd "$t" && env -u CI CHECK_HOME_PATHS_TEST_COPY=1 XDG_STATE_HOME="$t.home" PYTEST_ADDOPTS="--color=no -k 'test_recipe and check-home-paths'" just check 2>&1)"; rc=$?; set -e
[[ "$rc" != 0 ]] || { echo "check-home-paths test: docs/gate.md with a home path passed just check" >&2; exit 1; }
grep -qF "$fix" <<<"$out" && grep -qF "docs/gate.md:1:" <<<"$out" || { echo "check-home-paths test: just check did not report docs/gate.md: $fix" >&2; echo "$out" >&2; exit 1; }
# Only its own item ran (#507): pytest's own selection, through the real `just check`.
grep -qF "FAILED tests/gate/test_gate.py::test_recipe[check-home-paths]" <<<"$out" && grep -qE '^=+ 1 failed(, [0-9]+ deselected)? in ' <<<"$out" \
  || { echo "check-home-paths test: just check ran more than its own item" >&2; echo "$out" >&2; exit 1; }
echo "check-home-paths: ok (clean copy passes, a planted home path fails just check-home-paths and just check)"
