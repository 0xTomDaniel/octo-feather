#!/usr/bin/env bash
# criterion: quality#acceptance-gate-no-model
# Command test for the gate-free guard, the criterion's cases only (every form the guard knows, and its run-time
# refusals: tests/check-gate-free.sh, over the per-test CPU budget, so it carries no tag). In a scratch root holding
# a copy of the kit's justfile and its scripts: the clean justfile passes the guard; a justfile change making a recipe
# inside `just check` reach the factory evals (qa) or, transitively, the product judge (qc) makes `just check` fail
# saying it stays deterministic and free, before any recipe runs. Run by `just check`.
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
ln -s "$kit/scripts" "$t/scripts"
orig="$(cat "$kit/justfile")"; checkline="$(grep '^check:' "$kit/justfile")"
msg='just check stays deterministic and free'
# The words just prints when a recipe it ran fails, asked of this just (a recipe made to fail), never remembered.
printf 'zz-fail:\n    @exit 3\n' > "$t/justfile"
failed="$(cd "$t" && just zz-fail 2>&1 || true)"; failed="${failed%%zz-fail*}"
[[ -n "$failed" && "$failed" != *$'\n'* ]] || { echo "gate-no-model test: just named no failed recipe: $failed" >&2; exit 1; }
# The clean justfile passes the guard (its value, as just evaluates it).
printf '%s\n' "$orig" > "$t/justfile"
out="$(cd "$t" && just --evaluate gate_free 2>&1)" && [[ "$out" == ok ]] \
  || { echo "gate-no-model test: the clean justfile did not pass the guard" >&2; echo "$out" >&2; exit 1; }
# expect NEWCHECK EXTRA: the justfile with its check line replaced by NEWCHECK and EXTRA appended makes `just check`
# fail with the message, and no recipe runs.
expect() {
  printf '%s\n\n%s\n' "${orig/"$checkline"/$1}" "$2" > "$t/justfile"
  set +e; out="$(cd "$t" && env -u CI just check 2>&1)"; rc=$?; set -e
  [[ "$rc" != 0 ]] || { echo "gate-no-model test: passed just check: $1 / $2" >&2; exit 1; }
  grep -qF "$msg" <<<"$out" || { echo "gate-no-model test: no deterministic-and-free message: $1 / $2" >&2; echo "$out" >&2; exit 1; }
  ! grep -qF 'qa: run ' <<<"$out" && ! grep -qF "$failed" <<<"$out" || { echo "gate-no-model test: a recipe ran before the guard: $1 / $2" >&2; echo "$out" >&2; exit 1; }
}
# The "no recipe ran" check fails when one did: a gate recipe that runs and fails shows just's words.
printf '%s\n\n%s\n' "${orig/"$checkline"/${checkline/check:/check: zz-fail}}" $'zz-fail:\n    @exit 3' > "$t/justfile"
set +e; out="$(cd "$t" && env -u CI just check 2>&1)"; set -e
grep -qF "$failed" <<<"$out" || { echo "gate-no-model test: a recipe that ran and failed did not show: $failed" >&2; echo "$out" >&2; exit 1; }
# The factory evals: check depends on qa.
expect "${checkline/check:/check: qa}" ""
# The product judge, through a check-* recipe check depends on, two edges down.
expect "${checkline/check:/check: check-zz}" $'check-zz: helper-zz\nhelper-zz: (qc "x" "1" "a")'
echo "gate-no-model: ok (a recipe inside just check reaching qa, or qc transitively, fails just check before any recipe runs, saying it stays deterministic and free)"
