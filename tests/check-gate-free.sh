#!/usr/bin/env bash
# Integration test for the gate-free guard (quality #acceptance-gate-no-model): in a
# throwaway git copy of the kit's tracked files, each justfile change that makes a check
# or check-* recipe reach the qc or qa recipe through just's dependency edges makes `just check`
# fail saying it stays deterministic and free, before any recipe runs (no qa output); a body,
# default, argument or script that runs qa or octo-feather-qc is refused at run time, and a body that
# only names them (echo qa) passes and runs.
# Run by `just check`.
set -euo pipefail
shopt -u patsub_replacement 2>/dev/null || true  # bash 5.2: a literal & in ${x/a/b} replacements
# A planted form the guard misses would reach check-tests in the copy and rerun this test: stop there.
[[ -z "${CHECK_GATE_FREE_TEST_COPY:-}" ]] || { echo "check-gate-free test: nested run in a copy (a planted form passed the guard)" >&2; exit 1; }
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
J="$(command -v just)"
t="$(mktemp -d)"; trap 'rm -rf "$t" "$t.bin" "$t.pi" "$t.after" "$t.late"' EXIT
(cd "$kit" && git ls-files -z | tar --null -T - -cf - 2>/dev/null) | tar -xf - -C "$t"
g() { git -C "$t" -c user.name=t -c user.email=t@t "$@"; }
g init -q; g add -A; g commit -qm base
orig="$(cat "$t/justfile")"; checkline="$(grep '^check:' "$t/justfile")"
msg='just check stays deterministic and free'
# The words just prints when a recipe it ran fails, asked of this just (a recipe made to fail), never remembered:
# the "no recipe ran" checks below look for them, and a run whose recipe did run shows them (below).
f="$t.fail"; mkdir -p "$f"; printf 'zz-fail:\n    @exit 3\n' > "$f/justfile"
failed="$(cd "$f" && "$J" zz-fail 2>&1 || true)"; rm -rf "$f"; failed="${failed%%zz-fail*}"
[[ -n "$failed" && "$failed" != *$'\n'* ]] || { echo "check-gate-free test: just named no failed recipe: $failed" >&2; exit 1; }
# Ordinary runs (outside a check run, so not under this test's own) are unaffected: qa runs (its --help, no case), qc resolves (dry run, no judge).
# Every just run evaluates the guard first, so these also show the clean copy passes it (allow's check-lane-dispatch, a gate recipe, runs green).
set +e; out="$(cd "$t" && env -u OCTO_FEATHER_CHECK_RUN just qa --help 2>&1)"; rc=$?; set -e
[[ "$rc" == 0 ]] && grep -qF 'octo-feather-qa [--suite NAME]' <<<"$out" || { echo "check-gate-free test: plain just qa changed" >&2; echo "$out" >&2; exit 1; }
out="$(cd "$t" && just --dry-run qc x 1 a 2>&1)" && grep -qF 'octo-feather-qc' <<<"$out" || { echo "check-gate-free test: plain just qc blocked" >&2; echo "$out" >&2; exit 1; }
# plant NEWCHECK EXTRA: the justfile with its check line replaced by NEWCHECK and EXTRA appended.
plant() { printf '%s\n\n%s\n' "${orig/"$checkline"/$1}" "$2" > "$t/justfile"; }
# expect NEWCHECK EXTRA: `just check` fails with the message, before any recipe runs.
expect() {
  plant "$1" "$2"
  set +e; out="$(cd "$t" && env -u CI CHECK_GATE_FREE_TEST_COPY=1 just check 2>&1)"; rc=$?; set -e
  printf '%s\n' "$orig" > "$t/justfile"
  [[ "$rc" != 0 ]] || { echo "check-gate-free test: passed just check: $1 / $2" >&2; exit 1; }
  grep -qF "$msg" <<<"$out" || { echo "check-gate-free test: no deterministic-and-free message: $1 / $2" >&2; echo "$out" >&2; exit 1; }
  ! grep -qE 'qa: run |python: ok' <<<"$out" && ! grep -qF "$failed" <<<"$out" || { echo "check-gate-free test: a recipe ran before the guard: $1 / $2" >&2; echo "$out" >&2; exit 1; }
}
# allow EXTRA: appending EXTRA (wired into check) keeps the guard green.
allow() {
  plant "${checkline/check:/check: check-zz}" "$1"
  set +e; out="$(cd "$t" && just check-lane-dispatch 2>&1)"; rc=$?; set -e
  printf '%s\n' "$orig" > "$t/justfile"
  [[ "$rc" == 0 ]] || { echo "check-gate-free test: harmless recipe failed: $1" >&2; echo "$out" >&2; exit 1; }
}
c="$checkline"; z="${c/check:/check: check-zz}"
# The "no recipe ran" check fails when one did: a gate recipe that runs and fails shows just's words.
plant "${c/check:/check: zz-fail}" $'zz-fail:\n    @exit 3'
set +e; out="$(cd "$t" && env -u CI CHECK_GATE_FREE_TEST_COPY=1 just check 2>&1)"; set -e
printf '%s\n' "$orig" > "$t/justfile"
grep -qF "$failed" <<<"$out" || { echo "check-gate-free test: a recipe that ran and failed did not show: $failed" >&2; echo "$out" >&2; exit 1; }
# Dependency forms: the QC repro, after &&, with arguments, transitive, a check-* outside check.
expect "${c/check:/check: qa}" ""
expect "$c && qa" ""
expect "${c/check:/check: (qc \"x\" \"1\" \"a\")}" ""
expect "$z" $'check-zz: helper-zz\nhelper-zz: qa'
expect "$c" $'check-zz: helper-zz\nhelper-zz: deeper-zz\ndeeper-zz: (qc "x" "1" "a")'
# Harmless forms pass the static guard: words that only resemble or name a recipe.
allow $'check-zz:\n    echo quality aqua qcow2 jevons octo-feather-qcx'
# A word is not a run (review of 2e1a0da, class proxy-check): naming qa or qc in a body reaches nothing.
allow $'check-zz:\n    echo qa qc'
allow $'check-zz a="qa":\n    echo {{a}}'
allow $'check-zz: helper-zz\nhelper-zz:\n    echo QAZ'
# From another working directory (backticks run there; the guard is the published command on PATH).
w="$t.bin"; mkdir -p "$w"
out="$(cd "$w" && PATH="$t/scripts:$PATH" just --justfile "$t/justfile" --working-directory "$w" --dry-run qc x 1 a 2>&1)" \
  && out="$(cd "$w" && PATH="$t/scripts:$PATH" just --justfile "$t/justfile" --working-directory "$w" check-lane-dispatch 2>&1)" \
  || { echo "check-gate-free test: clean justfile failed from another working directory" >&2; echo "$out" >&2; exit 1; }
plant "${c/check:/check: qa}" ""
set +e; out="$(cd "$w" && PATH="$t/scripts:$PATH" CHECK_GATE_FREE_TEST_COPY=1 just --justfile "$t/justfile" --working-directory "$w" check 2>&1)"; rc=$?; set -e
printf '%s\n' "$orig" > "$t/justfile"; rm -rf "$w"
[[ "$rc" != 0 ]] && grep -qF "$msg" <<<"$out" && ! grep -qF 'qa: run ' <<<"$out" || { echo "check-gate-free test: check: qa passed from another working directory" >&2; echo "$out" >&2; exit 1; }
# Script forms: a repo script a gate recipe runs reaches qa or the judge at run time, through just or directly.
# The kit's Pi stand-in first on the check run's PATH (the justfile keeps the caller's PATH ahead of ~/.local/bin) logs any launch under STUB_LAUNCHED.
sb="$t.pi"; mkdir -p "$sb/home"; sp="$kit/tests/fixtures/classify-stub"
# script_form PROBE BODY [BODY2]: `just check`, whose first dependency runs PROBE, scripts/quality-probe (BODY), fails with the message; no stub, no pi.
# With BODY2, the justfile also has check-probe, which runs PROBE2, scripts/quality-probe2 (BODY2).
# PROBE is the script relative ($rel) or through the exported "$root" ($abs, #61's convention); each family of bodies below takes both.
# The test's own boundary: the copy's check run starts outside the kit's (marker cleared), so its refusal stops the copy's just only.
rel=scripts/quality-probe; abs='"$root"/scripts/quality-probe'
script_form() {
  local extra="" probe="$1"; shift
  printf '#!/usr/bin/env bash\n%s\n' "$1" > "$t/scripts/quality-probe"; chmod +x "$t/scripts/quality-probe"
  if [[ -n "${2:-}" ]]; then
    printf '#!/usr/bin/env bash\n%s\n' "$2" > "$t/scripts/quality-probe2"; chmod +x "$t/scripts/quality-probe2"
    extra=$'\ncheck-probe:\n    @'"${probe}2"
  fi
  plant "${c/check:/check: probe zz-after}" $'probe:\n    @'"$probe$extra"$'\nzz-after:\n    @touch "'"$t"'.after"; exit 3'
  set +e; out="$(cd "$t" && env -u CI -u OCTO_FEATHER_CHECK_RUN HOME="$sb/home" PATH="$sp:$PATH" STUB_LAUNCHED="$sb/launched" CHECK_GATE_FREE_TEST_COPY=1 just check 2>&1)"; rc=$?; set -e
  printf '%s\n' "$orig" > "$t/justfile"; rm -f "$t/scripts/quality-probe" "$t/scripts/quality-probe2"
  [[ "$rc" != 0 ]] || { echo "check-gate-free test: passed just check: $probe: script $1" >&2; echo "$out" >&2; exit 1; }
  grep -qF "$msg" <<<"$out" || { echo "check-gate-free test: no deterministic-and-free message: $probe: script $1" >&2; echo "$out" >&2; exit 1; }
  ! grep -qE 'qa: run |just check: ok' <<<"$out" && [[ ! -e "$sb/launched" ]] || { echo "check-gate-free test: the stub or judge ran: $probe: script $1" >&2; echo "$out" >&2; exit 1; }
  # The refusal stops the outermost check run: no recipe after probe (zz-after, whose run leaves $t.after) runs.
  [[ ! -e "$t.after" ]] || { rm -f "$t.after"; echo "check-gate-free test: the check run went on after the refusal: $probe: script $1 / ${2:-}" >&2; echo "$out" >&2; exit 1; }
  # Nor does anything of the run go on once just has returned: a child the probe left running (it leaves $t.late; it
  # holds the output, so $(...) above waits for it) is stopped with the run.
  [[ ! -e "$t.late" ]] || { rm -f "$t.late"; echo "check-gate-free test: the check run's processes went on after the refusal: $probe: script $1" >&2; echo "$out" >&2; exit 1; }
}
# Body forms: a gate recipe whose body, parameter default or dependency argument runs qa or the judge
# is refused at run time, where the launch happens (no static word scan, docs/adr/0008, #118).
# body_form RECIPE EXTRA: the justfile plus EXTRA; `just RECIPE` fails with the message; no stub, no pi.
body_form() {
  plant "$c" "$2"
  set +e; out="$(cd "$t" && env -u CI -u OCTO_FEATHER_CHECK_RUN HOME="$sb/home" PATH="$sp:$PATH" STUB_LAUNCHED="$sb/launched" CHECK_GATE_FREE_TEST_COPY=1 just "$1" 2>&1)"; rc=$?; set -e
  printf '%s\n' "$orig" > "$t/justfile"
  [[ "$rc" != 0 ]] || { echo "check-gate-free test: passed just $1: $2" >&2; echo "$out" >&2; exit 1; }
  grep -qF "$msg" <<<"$out" || { echo "check-gate-free test: no deterministic-and-free message: just $1: $2" >&2; echo "$out" >&2; exit 1; }
  ! grep -qF 'qa: run ' <<<"$out" && [[ ! -e "$sb/launched" ]] || { echo "check-gate-free test: the stub or judge ran: just $1: $2" >&2; echo "$out" >&2; exit 1; }
}
body_form check-zz $'check-zz:\n    @just --justfile "{{justfile()}}" qa --all'
body_form check-zz $'check-zz: helper-zz\nhelper-zz:\n    @echo hi; just qa'
body_form check-zz $'check-zz:\n    octo-feather-qc x 1 a'
body_form check-zz $'check-zz:\n    "$root"/scripts/octo-feather-qc x 1 a'
body_form check-zz $'check-zz:\n    just q\'\'a'
body_form check-zz $'check-zz:\n    just "q"c x 1 a'
body_form check-zz $'check-zz:\n    just {{ "q" + "a" }}'
body_form check-zz $'zz_judge := "octo-feather-" + "qc"\ncheck-zz:\n    {{zz_judge}} x 1 a'
body_form check-zz $'check-zz a=`just qa`:\n    echo {{a}}'
body_form check-zz $'check-zz: (helper-zz `just qa`)\nhelper-zz b:\n    echo {{b}}'
body_form check-yy $'check-zz:\n    echo quality aqua\ncheck-yy:\n    just qa'
# Fails closed at run time (review r3, gate-marker-fail-open): `just -q check` runs check, but just cannot
# dry-run -q, so it cannot say so; it counts as a check run and the refusal in check's first dependency stops it.
plant "${c/check:/check: probe}" $'probe:\n    @check-gate-free --refuse probe && { touch "'"$t"'.refused-not"; exit 1; }'
set +e; out="$(cd "$t" && env -u CI -u OCTO_FEATHER_CHECK_RUN CHECK_GATE_FREE_TEST_COPY=1 just -q check 2>&1)"; rc=$?; set -e
printf '%s\n' "$orig" > "$t/justfile"
[[ "$rc" != 0 && ! -e "$t.refused-not" ]] || { echo "check-gate-free test: just -q check ran past the refusal (rc $rc)" >&2; echo "$out" >&2; rm -f "$t.refused-not"; exit 1; }
# Fails closed on an answer it cannot read (#240, CI's just 1.59 fail-open): a just whose dry run exits 0 naming
# no recipe (another wording) is no "runs no recipe"; `just check` counts as a check run and the refusal stops it.
plant "${c/check:/check: probe}" $'probe:\n    @check-gate-free --refuse probe && { touch "'"$t"'.refused-not"; exit 1; }'
b="$t.bin"; mkdir -p "$b"
printf '#!/bin/sh\n[ "$1" = --dry-run ] && { "%s" "$@" >/dev/null 2>&1; exit 0; }\nexec "%s" "$@"\n' "$J" "$J" >"$b/just"; chmod +x "$b/just"
set +e; out="$(cd "$t" && env -u CI -u OCTO_FEATHER_CHECK_RUN PATH="$b:$PATH" CHECK_GATE_FREE_TEST_COPY=1 "$J" check 2>&1)"; rc=$?; set -e
printf '%s\n' "$orig" > "$t/justfile"; rm -rf "$b"
[[ "$rc" != 0 && ! -e "$t.refused-not" ]] && grep -qF 'just cannot say what its command line runs (its dry run named no recipe' <<<"$out" \
  || { echo "check-gate-free test: a dry run naming no recipe read as no check run (rc $rc)" >&2; echo "$out" >&2; rm -f "$t.refused-not"; exit 1; }
# The reviewer's repro runs: echo only, exit 0.
plant "$c" $'check-zz:\n    echo qa'
out="$(cd "$t" && env -u OCTO_FEATHER_CHECK_RUN just check-zz 2>&1)" && grep -qx qa <<<"$out" \
  || { echo "check-gate-free test: echo qa in a check recipe did not run: $out" >&2; printf '%s\n' "$orig" > "$t/justfile"; exit 1; }
printf '%s\n' "$orig" > "$t/justfile"
script_form "$rel" 'exec just qa'
script_form "$abs" 'just qc x 1 a'
script_form "$rel" 'just --justfile "$(dirname "$0")/../justfile" qa'
script_form "$abs" '"$(dirname "$0")/octo-feather-qc" x 1 a'
script_form "$rel" 'PATH="$(dirname "$(command -v pi)"):$PATH" octo-feather-qc x 1 a'
# A script that swallows the refusal still fails the gate.
# So does a gate recipe line whose failure just ignores (a `-` line): the refusal still stops the check run.
late="(sleep 1; touch '$t.late') &"
script_form "-$rel" "$late just qa; wait"
script_form "-$abs" "$late octo-feather-qc x 1 a; wait"
script_form "$rel" "$late just qa; wait"
script_form "$abs" 'just qa || true; octo-feather-qc x 1 a || true; exit 0'
# A nested just asking for a check-* recipe keeps the outer check run's marker: the refusal deep inside fails the outer just check.
script_form "$rel" 'just check-probe || true' 'just qa || true'
script_form "$abs" 'just check-probe || true' 'octo-feather-qc x 1 a || true'
# Under the marker the judge refuses whatever pi it would launch: one the check run never saw, on PATH or in OCTO_FEATHER_QC_PATH.
script_form "$rel" 'd="$(mktemp -d)"; cp "$(command -v pi)" "$d/pi"; PATH="$d:$PATH" octo-feather-qc x 1 a || true; rm -rf "$d"'
script_form "$abs" 'd="$(mktemp -d)"; cp "$(command -v pi)" "$d/pi"; OCTO_FEATHER_QC_PATH="$d" octo-feather-qc x 1 a || true; rm -rf "$d"'
rm -rf "$sb"
# Fails closed: a broken just (error exit, bad JSON) or a silent guard interpreter never reads as ok.
# stub NAME BODY: an executable NAME first on the PATH the guard runs with; the outer just is the real one.
stub() {
  local b="$t.bin"; mkdir -p "$b"; printf '#!/bin/sh\n%s\n' "$2" > "$b/$1"; chmod +x "$b/$1"
  set +e; out="$(cd "$t" && PATH="$b:$PATH" CHECK_GATE_FREE_TEST_COPY=1 "$J" check 2>&1)"; rc=$?; set -e
  rm -rf "$b"
  [[ "$rc" != 0 ]] || { echo "check-gate-free test: stub $1 ($2) passed just check" >&2; exit 1; }
  grep -qF "$3" <<<"$out" || { echo "check-gate-free test: stub $1 ($2) did not report: $3" >&2; echo "$out" >&2; exit 1; }
  ! grep -qE 'python: ok|just check: ok' <<<"$out" || { echo "check-gate-free test: stub $1 let a recipe run" >&2; exit 1; }
}
stub just 'echo "just: broken (test stub)" >&2; exit 2' 'check-gate-free: error: just --dump exited 2'
stub just 'echo "{}"' 'check-gate-free: error: unexpected just --dump JSON'
stub just 'echo "not json"' 'check-gate-free: error: unexpected just --dump JSON'
stub python3 'exit 0' "$msg"
[[ "$(cat "$t/justfile")" == "$orig" && -z "$(g status --porcelain)" ]] || { echo "check-gate-free test: cleanup left changes in the copy" >&2; g status --short >&2; exit 1; }
echo "check-gate-free: ok (dependency, transitive, after-&& and argument forms statically; body, default and argument runs refused at run time; a named word reaches nothing; mixed inputs; script, nested check-* and any-pi forms; fails closed)"
