#!/usr/bin/env bash
# criterion: quality#acceptance-capture-route-refused
# Integration test for octo-feather-contract's capture route (quality spec #qc-contract, #qc-capture): run as a
# command on copies of the python template's qc.toml. `tags` without [capture] fails naming the capture route;
# with it, ok; a [capture] name that is no variable name, or a half route, fails naming the key. Run by `just check`.
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
fail() { echo "contract-capture test: $*" >&2; exit 1; }
run() { set +e; out="$("$kit/scripts/octo-feather-contract" "$@" 2>&1)"; rc=$?; set -e; }
bad() { run "$t/$1"; [[ "$rc" == 1 ]] && grep -qF -- "$2" <<<"$out" || fail "$1: want exit 1 naming '$2', got exit $rc: $out"; }
variant() { mkdir -p "$t/$1"; sed -e "$2" "$kit/templates/python/qc.toml" >"$t/$1/qc.toml"; }

variant tags-no-capture 's/^setup = /tags = "sh scripts\/test-tags"\nsetup = /; /^\[capture\]/,/^results_env/d'
bad tags-no-capture 'qc.toml: tags needs [capture]: missing; The capture route of the tagged tests'
variant tags-capture 's/^setup = /tags = "sh scripts\/test-tags"\nsetup = /'
run "$t/tags-capture"; [[ "$rc" == 0 ]] || fail "tags with [capture] not ok (exit $rc): $out"
variant capture-lower 's/^prefix_env = .*/prefix_env = "wrap"/'
bad capture-lower 'qc.toml: capture.prefix_env must match ^[A-Z_][A-Z0-9_]*$'
variant capture-half '/^results_env = /d'
bad capture-half 'qc.toml: capture: missing results_env'
echo "contract-capture: ok (tags without [capture] fails naming the capture route; tags with it ok; a lowercase or missing [capture] name fails naming the key)"
