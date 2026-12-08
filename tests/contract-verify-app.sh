#!/usr/bin/env bash
# Integration test for octo-feather-contract's TypeScript driver (quality spec #qc-contract): the TypeScript
# template's verify-app drives what its qc.toml declares: a changed value and setup are followed with no helper edit.
# Split from tests/contract.sh (its CPU budget, #1555). Run by `just check`.
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
t="$(cd "$t" && pwd -P)"
fail() { echo "contract-verify-app test: $*" >&2; exit 1; }
cmd="$kit/scripts/octo-feather-contract"

# run DIR-OR-FILE: sets out and rc
run() { set +e; out="$("$cmd" "$@" 2>&1)"; rc=$?; set -e; }

# The TypeScript template's verify-app invokes only what qc.toml declares: its setup (here a marker)
# and its entry, driven with the contract's value. It reads qc.toml with the TOML package smol-toml:
# with the repo's packages not installed, launch fails naming it and `just setup`, before any setup;
# then the packages are copied from the run's one offline install of the template from the pnpm store
# (tests/lib/prepared.py), as `just setup` installs them.
repo="$t/ts-app"; mkdir -p "$repo"
(cd "$kit/templates/typescript" && git ls-files -z | xargs -0 cp --parents -t "$repo")
git -C "$repo" init -q && git -C "$repo" -c user.name=t -c user.email=t@t commit -qm init --allow-empty
sed -i -e 's/^setup = .*/setup = "echo declared > \\"$QC_REPO\/setup-ran\\""/' "$repo/qc.toml"
set +e; vout="$(VERIFY_APP_RUN_DIR="$t/va0/run" VERIFY_APP_EVIDENCE_DIR="$t/va0/evidence" "$repo/.agents/skills/verify-app/scripts/verify-app" launch 2>&1)"; rc=$?; set -e
[[ "$rc" == 1 ]] && grep -qF 'cannot load the TOML reader smol-toml' <<<"$vout" && grep -qF 'just setup' <<<"$vout" && [[ ! -e "$repo/setup-ran" ]] \
  || fail "launch with the packages not installed did not fail naming smol-toml and just setup (exit $rc): $vout"
p="$(python3 "$kit/tests/lib/prepared.py" typescript "$t")" && cp -a "$p/node_modules" "$repo/" \
  || fail "pnpm install --offline failed: fill the pnpm store first (pnpm fetch in templates/typescript)"
sed -i -e 's/^name = "Ada"/name = "Grace"/' -e 's/^greeting = .*/greeting = "Hello, Grace"/' "$repo/qc.toml"
run "$repo"; [[ "$rc" == 0 ]] || fail "edited ts contract not ok: $out"
# Its drive appends an evidence record: to a throwaway store, never the box's.
export VERIFY_APP_RUN_DIR="$t/va/run" VERIFY_APP_EVIDENCE_DIR="$t/va/evidence" XDG_STATE_HOME="$t/state" PATH="$kit/scripts:$PATH"
set +e; vout="$("$repo/.agents/skills/verify-app/scripts/verify-app" run 2>&1)"; rc=$?; set -e
[[ "$rc" == 0 ]] || fail "verify-app run on the edited contract failed (exit $rc): $vout"
[[ "$(cat "$repo/setup-ran")" == declared ]] || fail "verify-app did not run the declared setup"
[[ "$(cat "$VERIFY_APP_EVIDENCE_DIR/hello/json.stdout")" == '{"name":"Grace","text":"Hello, Grace"}' ]] \
  || fail "drive did not follow values.name and values.greeting: $(cat "$VERIFY_APP_EVIDENCE_DIR/hello/json.stdout")"
# A contract declaring a service this CLI helper cannot start: launch refuses, naming it, before setup.
rm "$repo/setup-ran"; printf '[services.web]\ncommand = "true"\n' >>"$repo/qc.toml"
sed -i '/^\[services\]$/d' "$repo/qc.toml"
set +e; vout="$("$repo/.agents/skills/verify-app/scripts/verify-app" launch 2>&1)"; rc=$?; set -e
[[ "$rc" != 0 ]] && grep -qF 'qc.toml declares services (web)' <<<"$vout" && [[ ! -e "$repo/setup-ran" ]] \
  || fail "a declared service was not refused before setup (exit $rc): $vout"
echo "contract-verify-app: ok (ts verify-app names the missing install, then follows qc.toml's setup and values)"
