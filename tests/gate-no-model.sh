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
# The guard's wiring a planted recipe needs to run in a check run, and its tools wiring (the justfile's guard and
# tools wiring comments).
w=$'[env("OCTO_FEATHER_CHECK_RUN", OCTO_FEATHER_CHECK_RUN)]\n[env("PATH", tools_path)]\n'
# expect NEWCHECK EXTRA WHY: the justfile with its check line replaced by NEWCHECK and EXTRA appended makes `just check`
# fail with the message and the guard's reason WHY, and no recipe runs.
expect() {
  printf '%s\n\n%s\n' "${orig/"$checkline"/$1}" "$2" > "$t/justfile"
  set +e; out="$(cd "$t" && env -u CI just check 2>&1)"; rc=$?; set -e
  [[ "$rc" != 0 ]] || { echo "gate-no-model test: passed just check: $1 / $2" >&2; exit 1; }
  grep -qF "$msg" <<<"$out" && grep -qF "$3" <<<"$out" || { echo "gate-no-model test: no deterministic-and-free message, or not for $3: $1 / $2" >&2; echo "$out" >&2; exit 1; }
  ! grep -qF 'qa: run ' <<<"$out" && ! grep -qF "$failed" <<<"$out" || { echo "gate-no-model test: a recipe ran before the guard: $1 / $2" >&2; echo "$out" >&2; exit 1; }
}
# The "no recipe ran" check fails when one did: a gate recipe that runs and fails shows just's words.
printf '%s\n\n%s\n' "${orig/"$checkline"/${checkline/check:/check: zz-fail}}" "$w"$'zz-fail:\n    @exit 3' > "$t/justfile"
set +e; out="$(cd "$t" && env -u CI just check 2>&1)"; set -e
grep -qF "$failed" <<<"$out" || { echo "gate-no-model test: a recipe that ran and failed did not show: $failed" >&2; echo "$out" >&2; exit 1; }
# The factory evals: check depends on qa.
expect "${checkline/check:/check: qa}" "" 'recipe check -> qa reaches `qa`'
# The product judge, through a check-* recipe check depends on, two edges down.
expect "${checkline/check:/check: check-zz}" "$w"$'check-zz: helper-zz\n'"$w"$'helper-zz: (qc "x" "1" "a")' 'helper-zz -> qc reaches `qc`'
# A check-* recipe added without its wiring (the marker's [env] attribute, which evaluates the guard) fails closed,
# wherever it sits: inside check, or beside it, where only another check-* run evaluates the guard.
expect "${checkline/check:/check: check-zz}" $'check-zz:\n    @exit 3' 'recipe check-zz runs without the marker'"'"'s wiring'
expect "$checkline" $'check-zz:\n    @exit 3' 'recipe check-zz runs without the marker'"'"'s wiring'
# So does a recipe a check-* recipe depends on, wired or not itself.
expect "$checkline" "$w"$'check-zz: helper-zz\nhelper-zz:\n    @exit 3' 'recipe check-zz -> helper-zz runs without the marker'"'"'s wiring'
# A recipe that uses no costly value starts no mise and no guard; one that uses the kit's tools gets mise's (the
# pinned ones, before the system dirs), and a dir the caller put earlier still wins. mise is a stand-in answering the
# justfile's own calls, python3 (the guard's interpreter, and mise doctor's reader) a logging wrapper of the real one.
printf '%s\n' "$orig" > "$t/justfile"
mkdir -p "$t/stub" "$t/pinned" "$t/own"
printf '#!/bin/sh\necho "mise $*" >> "%s/calls"\ncase "$1" in bin-paths) echo "%s/pinned" ;; doctor) echo '"'"'{"dirs":{"data":"%s/m","cache":"%s/m","state":"%s/m","config":"%s/m"}}'"'"' ;; esac\n' \
  "$t" "$t" "$t" "$t" "$t" "$t" > "$t/stub/mise"
printf '#!/bin/sh\necho "python3 $*" >> "%s/calls"\nexec "%s" "$@"\n' "$t" "$(command -v python3)" > "$t/stub/python3"
printf '#!/bin/sh\necho pinned uv\n' > "$t/pinned/uv"; printf '#!/bin/sh\necho caller uv\n' > "$t/own/uv"
chmod +x "$t/stub/mise" "$t/stub/python3" "$t/pinned/uv" "$t/own/uv"
printf '*.sh shell\n' > "$t/.gitattributes"; : > "$t/a.sh"; git -C "$t" init -q; git -C "$t" add a.sh .gitattributes
J="$(command -v just)"
bare() { (cd "$t" && env -u MISE_DATA_DIR -u MISE_CACHE_DIR -u MISE_STATE_DIR -u MISE_CONFIG_DIR -u OCTO_FEATHER_CHECK_RUN \
  PATH="$1:$t/stub:/usr/local/bin:/usr/bin:/bin" "$J" "${@:2}" 2>&1); }
rm -f "$t/calls"; out="$(bare "$t/own" shell-files)" && [[ "$out" == a.sh ]] || { echo "gate-no-model test: just shell-files failed" >&2; echo "$out" >&2; exit 1; }
[[ ! -e "$t/calls" ]] || { echo "gate-no-model test: just shell-files started mise or the guard:" >&2; cat "$t/calls" >&2; exit 1; }
out="$(bare "$t/own" python-files)" && [[ "$out" == "caller uv" ]] || { echo "gate-no-model test: python-files ran $out, not the caller's own uv" >&2; exit 1; }
out="$(bare /nonexistent python-files)" && [[ "$out" == "pinned uv" ]] || { echo "gate-no-model test: python-files ran $out, not mise's pinned uv" >&2; exit 1; }
grep -q '^mise bin-paths' "$t/calls" && ! grep -q check-gate-free "$t/calls" || { echo "gate-no-model test: python-files asked no mise, or ran the guard:" >&2; cat "$t/calls" >&2; exit 1; }
echo "gate-no-model: ok (a recipe inside just check reaching qa, or qc transitively, or a check-* recipe without its wiring, fails just check before any recipe runs, saying it stays deterministic and free; just shell-files starts no mise and no guard, a tools recipe gets mise's pinned tool, the caller's own first)"
