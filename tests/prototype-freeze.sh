#!/usr/bin/env bash
# gate: e2e
# criterion: prototyping#acceptance-freeze
# criterion: prototyping#acceptance-freeze-open-note
# End-to-end test of scripts/octo-feather-prototype (issue #1440) through its CLI, in a scratch copy of the fixture
# target tests/fixtures/prototype-target (its AGENTS.md says why it is kit-only), with the real Spec Chat at its pin
# on loopback (`check-vendored --extract spec-chat`, as tests/review-host.sh; never the box's clone), its state in a
# temp XDG_STATE_HOME. The test plays the shaper (start, freeze), the prototyper (commits on prototype/screen) and the
# owner (notes posted to the service's /api/events, as the page posts them; the agent's acknowledgement written by
# Spec Chat's own emit-reply.sh). Open note: freeze with an acknowledged note refuses naming it, makes no candidate,
# leaves spec/screen unmoved. Settled: freeze prints the candidate, a review link and the screen's page; fetched
# through Spec Chat, the page's answer names the candidate (X-Spec-Chat-Commit) and the screen at the lane's prototype
# origin is the candidate's (a title only its tree holds), served from a clean detached checkout at it. Candidate
# invariant: after a first and a second freeze, the prototype adding, changing, deleting and renaming files and the
# shaper changing the spec between them, `git revert -m 1` of each candidate leaves the spec-only tree, rebuilt
# independently on a side branch; a fresh clone finds the newest candidate as --help says. Every process it starts is
# stopped (octo-feather-prototype stop, review-host stop).
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd -P)"
t="$(mktemp -d)"; t="$(cd "$t" && pwd -P)"
for e in spec-chat spec-chat-installer; do   # review-serve.py loads the clone's scripts/design-set-sync
  "$kit/scripts/check-vendored" --extract "$e" "$t/sc" > /dev/null || { rm -rf "$t"; echo "prototype-freeze test: no pinned $e (message above)" >&2; exit 1; }
done
export SPEC_CHAT_CLONE="$t/sc" XDG_STATE_HOME="$t/xdg" SPEC_CHAT_APPROVED_INGRESS_PORTS=""   # loopback, any free port
unset HERDR_SESSION
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
P="$kit/scripts/octo-feather-prototype"
cleanup() {
  [[ ! -d "$t/shape" ]] || (cd "$t/shape" && "$P" stop screen >/dev/null 2>&1) || true
  "$kit/scripts/review-host" stop >/dev/null 2>&1 || true
  rm -rf "$t"
}
trap cleanup EXIT
fail() { echo "prototype-freeze test: $*" >&2; exit 1; }
g() { git -c init.defaultBranch=main "$@"; }

# The target: the fixture with Spec Chat's runtime, two more files the prototype will delete and rename, on main;
# spec/screen with one spec-only commit, checked out in the shaper's worktree.
cp -r "$kit/tests/fixtures/prototype-target" "$t/target"
cp -r "$t/sc/skill/review-spec/assets/viz" "$t/target/docs/specs/.viz"
cd "$t/target"
echo "legacy" > legacy.txt; echo "body { color: black }" > style.css
g init -q; g add -A; g commit -qm main
g worktree add -q -b spec/screen "$t/shape"
cd "$t/shape"
edit_spec() { sed -i "s|<h1 data-anchor=\"title\">[^<]*</h1>|<h1 data-anchor=\"title\">$1</h1>|" docs/specs/screen.spec.html; }
edit_spec "Saved value, shaped"; g commit -qam "spec: shaped"
expect="$(git rev-parse HEAD)"   # the spec-only state a first candidate's revert must leave

# --help states the candidate on disk and how a clone finds it.
help="$("$P" --help)"
for w in "First parent" "Second parent" "Prototype-Candidate: SLUG" "Prototype-Base:" "Prototype-Withdrawn:" \
  "git revert -m 1" "fresh clone" "--first-parent" "<git common dir>/octo-feather/prototype/SLUG.json"; do
  [[ "$help" == *"$w"* ]] || fail "--help does not state '$w'"
done

# start: the prototyper's branch and checkout off spec/screen, the session's row.
out="$("$P" start screen docs/specs/screen.spec.html --owner w1:p1)" || fail "start: $out"
proto="$t/target-prototype-screen"
[[ "$out" == *"checkout: $proto"* && "$(git -C "$proto" rev-parse HEAD)" == "$expect" ]] || fail "start: $out"
[[ "$(git -C "$proto" symbolic-ref --short HEAD)" == prototype/screen ]] || fail "prototyper's branch not prototype/screen"
review="$(sed -n 's/^review: //p' <<<"$out")"; [[ "$review" == http://127.0.0.1:*/screen/docs/specs/screen.spec.html ]] || fail "start link: $out"
service="${review%%/screen/*}"; port="${service##*:}"
mockup="/screen/docs/specs/mockups/screen/01-screen.mockup.html"

# The prototyper's first change: the screen's title (a value only the candidate's tree holds) and a new file.
sed -i 's/^TITLE = .*/TITLE = "Candidate one"/' "$proto/app.py"; echo widget > "$proto/widget.txt"
g -C "$proto" add -A; g -C "$proto" commit -qm "prototype: one"

# The owner's note on the prototype mockup, handed off (pending), then acknowledged by the agent: still not settled.
post() { # $1: spool (served path + .review), $2: event JSON; posted as the page posts the owner's event
  local id ev; id="$(jq -r .id <<<"$2")"; ev="$(jq -r .event <<<"$2")"
  curl -fsS -o /dev/null -X POST -H 'Content-Type: application/json' --data "$2" \
    "$service/api/events?dir=$1&name=$(date +%s%N)-$ev-$id.json" || fail "post $ev $id to $1"
}
at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
post "$mockup.review" '{"id":"u1","event":"comment","anchorId":"value","target":null,"quote":null,"text":"Make the title say Candidate one","createdAt":"'"$at"'","schemaVersion":1}'
post "$mockup.review" '{"id":"h1","event":"handoff","events":["u1"],"anchorId":"","target":null,"text":"","createdAt":"'"$at"'","schemaVersion":1}'
spool="$t/shape/docs/specs/mockups/screen/01-screen.mockup.html.review"
sh "$t/sc/skill/review-spec/scripts/emit-reply.sh" "$spool" u1 value null acknowledged "title changed" "Done: the title reads Candidate one" \
  >/dev/null || fail "emit-reply"

# prototyping#acceptance-freeze-open-note: refused, naming u1, no candidate, spec/screen unmoved.
before="$(git rev-parse spec/screen)"
set +e; out="$("$P" freeze screen 2>&1)"; rc=$?; set -e
[[ "$rc" == 2 ]] || fail "freeze with an acknowledged note exited $rc: $out"
[[ "$out" == *"01-screen.mockup.html: note u1 on #value is acknowledged"*"Make the title say Candidate one"* ]] \
  || fail "refusal does not name note u1 as acknowledged: $out"
[[ "$(git rev-parse spec/screen)" == "$before" ]] || fail "spec/screen moved on a refusal"
[[ -z "$(git log --all --format='%(trailers:key=Prototype-Candidate,valueonly)' | tr -d '\n')" ]] || fail "a candidate was made on a refusal"
[[ ! -e "$t/target-frozen-screen" ]] || fail "a frozen checkout was made on a refusal"

# The owner resolves it: settled.
post "$mockup.review" '{"id":"s1","event":"status","respondsTo":"u1","status":"resolved","createdAt":"'"$at"'","schemaVersion":1}'

# prototyping#acceptance-freeze: the candidate, the review link, the screen served from its clean checkout.
check_freeze() { # $1: expected title; sets c (the candidate)
  out="$("$P" freeze screen 2>&1)" || fail "freeze: $out"
  c="$(sed -n 's/^candidate: //p' <<<"$out")"
  [[ "$c" =~ ^[0-9a-f]{40}$ && "$(git rev-parse spec/screen)" == "$c" ]] || fail "freeze printed no candidate at spec/screen: $out"
  [[ "$(git rev-parse "$c^2")" == "$(git -C "$proto" rev-parse HEAD)" ]] || fail "candidate's second parent is not the prototyper's commit"
  [[ "$(sed -n 's/^review: //p' <<<"$out")" == "$review" ]] || fail "freeze review link moved: $out"
  [[ "$out" == *"screen: $service$mockup"* ]] || fail "freeze printed no screen link: $out"
  [[ $'\n'"$(git worktree list --porcelain)"$'\n' == *$'\n'"worktree $t/target-frozen-screen"$'\n'* ]] || fail "no frozen checkout"
  [[ "$(git -C "$t/target-frozen-screen" rev-parse HEAD)" == "$c" && -z "$(git -C "$t/target-frozen-screen" status --porcelain)" ]] \
    || fail "frozen checkout is not clean at the candidate"
  curl -fsS -D "$t/head" -o /dev/null "$service$mockup" || fail "screen page did not answer"
  grep -qix "X-Spec-Chat-Commit: $c"$'\r' "$t/head" || fail "the screen page does not name the candidate $c: $(cat "$t/head")"
  grep -qix "X-Spec-Chat-Prototype: http://screen-prototype.localhost:$port/"$'\r' "$t/head" || fail "no prototype origin: $(cat "$t/head")"
  body="$(curl -fsS -H "Host: screen-prototype.localhost:$port" "$service/")" || fail "the screen did not answer through Spec Chat"
  [[ "$body" == *"<h1>$1</h1>"* && "$body" == *'<p id="value">fixture value</p>'* ]] || fail "the screen is not the candidate's: $body"
}
check_freeze "Candidate one"; c1="$c"
# The prototyper's checkout moving on, uncommitted, changes nothing served.
sed -i 's/^TITLE = .*/TITLE = "Live edit"/' "$proto/app.py"
body="$(curl -fsS -H "Host: screen-prototype.localhost:$port" "$service/")"; [[ "$body" == *"<h1>Candidate one</h1>"* ]] || fail "served from the live checkout"
g -C "$proto" checkout -q -- app.py

# Candidate invariant: the revert of the candidate against its first parent leaves the spec-only tree.
reverts_to() { # $1: candidate, $2: the spec-only commit built independently
  local w="$t/revert"; git worktree add -q --detach "$w" "$1"
  g -C "$w" revert -m 1 --no-edit "$1" >/dev/null || fail "git revert -m 1 $1 failed"
  [[ "$(git -C "$w" rev-parse 'HEAD^{tree}')" == "$(git rev-parse "$2^{tree}")" ]] \
    || fail "revert -m 1 $1 does not leave the spec-only tree: $(git diff --stat "$2" "$(git -C "$w" rev-parse HEAD)")"
  git worktree remove --force "$w"
}
reverts_to "$c1" "$expect"

# A second round: the shaper changes the spec on spec/screen (now at the candidate); the prototyper changes, deletes
# and renames. The spec-only state rebuilt independently: main's tree with both spec edits, on a side branch.
edit_spec "Saved value, shaped again"; g commit -qam "spec: shaped again"
g worktree add -q -b expect2 "$t/expect" "$expect"
(cd "$t/expect" && edit_spec "Saved value, shaped again" && g commit -qam "expected spec-only")
sed -i 's/^TITLE = .*/TITLE = "Candidate two"/' "$proto/app.py"
g -C "$proto" rm -q legacy.txt; g -C "$proto" mv style.css screen.css
g -C "$proto" add -A; g -C "$proto" commit -qm "prototype: two"
check_freeze "Candidate two"; c2="$c"
[[ "$c2" != "$c1" ]] || fail "second freeze made no new candidate"
[[ "$(git log -1 --format='%(trailers:key=Prototype-Withdrawn,valueonly)' "$c2^1" | tr -d '\n')" == "$c1" ]] \
  || fail "the second candidate's first parent does not withdraw the first"
reverts_to "$c2" expect2
[[ "$(git rev-parse "$c2^1^{tree}")" == "$(git rev-parse "expect2^{tree}")" ]] || fail "second candidate's first parent is not spec-only"
files="$(git ls-tree -r --name-only "$c2")"
[[ "$files" == *widget.txt* && "$files" == *screen.css* && "$files" != *style.css* && "$files" != *legacy.txt* ]] \
  || fail "second candidate does not hold the prototype's whole change: $files"
[[ "$(git show "$c2:docs/specs/screen.spec.html")" == *"Saved value, shaped again"* ]] || fail "second candidate lost the spec edit"

# A fresh clone finds the newest candidate as --help says.
g clone -q "$t/target" "$t/clone"
found="$(git -C "$t/clone" log --first-parent --format='%H %(trailers:key=Prototype-Candidate,valueonly)' origin/spec/screen \
  | awk '$2 == "screen" && !f {print $1; f=1}')"
[[ "$found" == "$c2" ]] || fail "a fresh clone finds $found, not the newest candidate $c2"

# stop: the frozen prototype stops; Spec Chat then answers Prototype not running.
"$P" stop screen >/dev/null || fail "stop"
code="$(curl -s -o /dev/null -w '%{http_code}' -H "Host: screen-prototype.localhost:$port" "$service/")"
[[ "$code" == 502 ]] || fail "after stop the prototype origin answered $code"
echo "prototype-freeze: ok (help states the candidate; acknowledged note refused by name, nothing made; candidate served from its clean checkout and named by the page; revert -m 1 leaves the spec-only tree after a first and a second freeze with add, change, delete and rename; fresh clone finds it; stop)"
