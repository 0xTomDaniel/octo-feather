#!/usr/bin/env bash
# Integration test for scripts/check-roles and pi-role's refusal of a bad role file, each fault in its own run: a role
# listing codemode (#175, roles#fm-tools), a role file not in ROLES (#829), an extension that is no file name in
# extensions/ (roles#fm-extensions), a key pi-role does not honour (roles#acceptance-unknown-key), the code reviewer
# in the implementer's model family (roles#acceptance-family-guard), a skill the kit does not hold
# (roles#acceptance-unresolved-skill), a model not named vendor/id (roles#acceptance-unknown-model); these four
# through the gate's own check-roles recipe (the kit's justfile; `just check` failing on them: tests/gate-faults.sh). Moved out of
# tests/pi-role.sh (#1323: each item under the per-test CPU budget). Run by `just check`.
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
git init -q "$t/gh1"   # the target pi-role launches from, as in tests/pi-role.sh
# #175 (roles#fm-tools).
# A fixture kit: the real scripts and skills, a director whose tools list codemode; the role overlay schema, which holds
# check-roles' model form and thinking levels.
mkdir -p "$t/kit/scripts" "$t/kit/.agents" "$t/kit/schemas"
cp "$kit/schemas/role-overlay.schema.json" "$t/kit/schemas/"
cp "$kit/scripts/check-roles" "$kit/scripts/pi-role" "$kit/scripts/box_config.py" "$kit/scripts/kit_env.py" "$kit/scripts/correction_lanes.py" "$kit/scripts/handoff_log.py" "$kit/scripts/tracker_calls.py" "$t/kit/scripts/"; cp -r "$kit/agents" "$t/kit/"; cp "$kit/web-mcp.json" "$t/kit/"; cp -r "$kit/extensions" "$t/kit/"
ln -s "$kit/.agents/skills" "$t/kit/.agents/skills"
sed -i 's/^tools: .*/tools: read, grep, find, ls, bash, codemode/' "$t/kit/agents/director.md"
if "$t/kit/scripts/check-roles" >/dev/null 2>"$t/cr"; then echo "check-roles test: check-roles passed a role listing codemode" >&2; exit 1; fi
grep -q 'agents/director.md: .*`codemode`.*pi-role adds it' "$t/cr" || { echo "check-roles test: check-roles did not name the file and codemode: $(cat "$t/cr")" >&2; exit 1; }
# #829: check-roles counts general-worker among its roles, and still refuses a role file not in ROLES.
cp "$kit/agents/director.md" "$t/kit/agents/director.md"
out="$("$t/kit/scripts/check-roles" 2>"$t/cr")" || { echo "check-roles test: check-roles refused the kit's roles: $(cat "$t/cr")" >&2; exit 1; }
[[ "$out" == "roles: ok (9 role files"* ]] || { echo "check-roles test: check-roles did not count 9 roles: $out" >&2; exit 1; }
sed 's/^name: .*/name: stray/' "$kit/agents/general-worker.md" > "$t/kit/agents/stray.md"
if "$t/kit/scripts/check-roles" >/dev/null 2>"$t/cr"; then echo "check-roles test: check-roles passed a role file not in ROLES" >&2; exit 1; fi
grep -qF "agents/: role files ['stray'] are not in ROLES" "$t/cr" || { echo "check-roles test: check-roles did not name the stray role file: $(cat "$t/cr")" >&2; exit 1; }
rm "$t/kit/agents/stray.md"
# check-roles refuses an extension that is no file name in extensions/ (missing, or a path), naming file and name; a
# key pi-role does not honour stays refused (roles#acceptance-unknown-key); pi-role refuses the launch too.
for bad in missing.ts ../extensions/results-on-wake.ts; do
  sed "s|^extensions: .*|extensions: $bad|" "$kit/agents/supervisor.md" > "$t/kit/agents/supervisor.md"
  if "$t/kit/scripts/check-roles" >/dev/null 2>"$t/cr"; then echo "check-roles test: check-roles passed extensions: $bad" >&2; exit 1; fi
  grep -qF "agents/supervisor.md: extension \`$bad\` is no file name in extensions/" "$t/cr" || { echo "check-roles test: check-roles did not name supervisor.md and $bad: $(cat "$t/cr")" >&2; exit 1; }
  if (cd "$t/gh1" && XDG_CONFIG_HOME="$t" "$t/kit/scripts/pi-role" --json "$t/kit/agents/supervisor.md" >/dev/null 2>"$t/pr"); then echo "check-roles test: pi-role launched with extensions: $bad" >&2; exit 1; fi
  grep -qF "extension '$bad' is no file in" "$t/pr" || { echo "check-roles test: pi-role did not name $bad: $(cat "$t/pr")" >&2; exit 1; }
done
cp "$kit/agents/supervisor.md" "$t/kit/agents/supervisor.md"
# The gate's check-roles recipe on the fixture kit: the kit's justfile (its root the fixture kit), and the gate-free
# guard every just run evaluates first; called from outside that root (no mise lookup: the justfile's caller_path).
ln -s "$kit/justfile" "$t/kit/justfile"; ln -s "$kit/scripts/check-gate-free" "$t/kit/scripts/check-gate-free"
# fault ROLE SED WANT: ROLE's file changed by SED fails `just check-roles`, its message WANT naming the file and the
# fault; the file is restored after.
fault() {
  sed "$2" "$kit/agents/$1.md" > "$t/kit/agents/$1.md"
  set +e; out="$(cd "$t" && just --justfile "$t/kit/justfile" check-roles 2>&1)"; rc=$?; set -e
  cp "$kit/agents/$1.md" "$t/kit/agents/$1.md"
  [[ "$rc" != 0 ]] || { echo "check-roles test: just check-roles passed agents/$1.md with $2" >&2; exit 1; }
  grep -qF -- "$3" <<<"$out" || { echo "check-roles test: just check-roles did not report: $3" >&2; echo "$out" >&2; exit 1; }
}
# roles#acceptance-unknown-key: a key pi-role does not honour.
fault supervisor 's/^extensions: .*/extensions: results-on-wake.ts\nbogus: x/' 'agents/supervisor.md: field `bogus` is not one pi-role honours'
# roles#acceptance-family-guard: the code reviewer on a model of the implementer's family (anthropic).
fault code-reviewer 's|^model: .*|model: anthropic/claude-sonnet-5-5|' \
  "agents/code-reviewer.md: model family equals implementer's; the reviewer must use a different family"
# roles#acceptance-unresolved-skill: a skill no folder under .agents/skills/ holds.
fault reflector 's/^skills: .*/skills: reflect, no-such-skill/' 'agents/reflector.md: skill `no-such-skill` not found under .agents/skills/'
# roles#acceptance-unknown-model: a model not named as a vendor and an id.
fault reflector 's|^model: .*|model: gpt-0-unnamed|' 'agents/reflector.md: model `gpt-0-unnamed` is not named as a vendor and an id'
echo "check-roles: ok (#175 roles#fm-tools: a role listing codemode refused; #829 check-roles counts general-worker and refuses a stray role file; roles#fm-extensions: a missing or path extension refused by check-roles and pi-role; just check-roles refuses an unknown key, the reviewer in the implementer's family, an unresolved skill, a model not named vendor/id)"
