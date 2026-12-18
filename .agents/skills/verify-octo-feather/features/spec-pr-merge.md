# spec-pr-merge

Criteria:

- [issue-lifecycle#acceptance-spec-pr-merges-on-accept](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-merges-on-accept)
- [issue-lifecycle#acceptance-spec-pr-unaccepted-refused](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-unaccepted-refused)
- [issue-lifecycle#acceptance-spec-pr-check-refused](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-check-refused)
- [issue-lifecycle#acceptance-spec-pr-run-twice](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-run-twice)
- [issue-lifecycle#acceptance-spec-pr-post-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-post-merge)
- [issue-lifecycle#acceptance-spec-pr-digest](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-digest)
- [issue-lifecycle#acceptance-spec-pr-record-closed](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-record-closed)
- [issue-lifecycle#acceptance-spec-pr-record-superseded](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-record-superseded)

Drive criterion: `issue-lifecycle#acceptance-spec-pr-merges-on-accept`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-unaccepted-refused`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-check-refused`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-run-twice`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-post-merge`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-digest`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-record-closed`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-record-superseded`

Who runs it, its steps, the spec checks, the merge, the routine and the notice: `octo-feather-spec-pr --help`. The record and its end states: `lane_cli.SpecPrs`. How the routine treats a spec PR: `octo-feather-lane --help` (post-merge step 7 and step 8); how the digest lists it: `octo-feather-lane --help` (digest).

## Sub-features

- `unaccepted` a second page never accepted: refused at accepted naming it, nothing pushed.
- `merged` spec gh1826-accept: PR #118 opened, each spec check ok, merged at its head with no merge ask, the post-merge ask `Tier: spec, owner accepted`, the routine ended, the inbox notice.
- `again` the command again: already merged, no gh call.
- `digest` the digest of that day lists `#118 ... (tier spec, owner accepted, ...)`.
- `held`, `closed` spec gh1826-closed, whose accepted commit adds realcase/app/held.py: PR #122 opened, refused at holds naming that file; #122 closed on GitHub, the command refuses naming it closed unmerged and archives its record.
- `newer-first`, `newer` spec gh1826-replaced: PR #123 opened, refused at validator; #123 closed and #124 opened by hand; the command archives #123's record superseded by #124 and merges only #124.

## How to get to it (user POV)

- The shaper, once the owner pressed Accept spec on every page, in the shaping worktree `spec/<slug>`: `octo-feather-spec-pr [SPEC...] [--notes notes.md]`; a refusal names its fix, then the same command again.
- The owner reads the notice in the inbox (`octo-feather-inbox`); the director reads `octo-feather-lane digest`.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; Spec Chat's pin cached (`just vendored-fetch`).

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr-merge`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/spec-pr-merge/`; cases observe the gh calls (`<case>.obs.gh-calls`), Herdr's delivered prompts (`.obs.told`), the spec PR records and their end (`.obs.records`), the post-merge ask (`.obs.ask`) and the director's checkout (`.obs.checkout`).

Offline: the testkit's gh first on PATH answers only real gh's recordings, `tests/gate/kit/testkit/recordings/spec-pr-merge-accept.json` and `spec-pr-merge-ends.json` (one list per phase; `evidence/gh1612-accept/record-spec-pr-accept` recorded them on 0xTomDaniel/octo-feather-realcase); the merge commit GitHub made is fetched first into the director's checkout from `spec-pr-merge-<case>-merged.bundle`. Worlds: `tests/fixtures/spec-pr/build_main_spec.py` (realcase main from `spec-pr-merge-<case>.bundle`), one per spec, its state dir holding director w9:p99 and lane gh8 (supervisor zt2:p1); the testkit's Herdr stand-in under the kit's herdr-say; Spec Chat at the kit's pin linked at the worktree's `.agents/skills/spec-chat-shape`; git's dates the recording's.

- **Unaccepted** (`unaccepted`). A commit adds `extra.spec.html`, never reviewed: exit 1, the last line `accepted: refused: not accepted: SPEC_PATH docs/specs/gh1826-accept/extra.spec.html ...`; no spec branch on origin, no record, no post-merge ask; gh asked only the overlap's read.
- **Merged** (`merged`). That commit dropped: exit 0, each of accepted, spec, status, commit, push, pr, holds, validator and anchors (does not apply: realcase has no index) ok, `merge: ok #118 merged at its head <h12> as <m12>, no merge ask`, no `pr edit`; the post-merge ask tier `Tier: spec, owner accepted`, allowed `accepted`; every routine step ok (5 skipped), main CI's push run green on the merge commit, gh8's supervisor told from the post-merge routine of spec PR gh1826-accept, the record archived merged, the director told the end once, the checkout at the merge commit; the last line `inbox: notice director-1 is in the owner's inbox: spec gh1826-accept merged: PR #118 (...), merge <m12>`; the gh calls the recorded ones.
- **Again** (`again`). Origin's main at the merge commit (as GitHub left it): exit 0, one line `merged: ok already: HEAD <h12> is in origin/main (PR #118 ..., its record archived at <path>); nothing done`, no gh call.
- **Digest** (`digest`). `octo-feather-lane digest 2026-12-18 --repo <realcase>` in the director's pane: exit 0, `#118 spec: gh1826-accept (tier spec, owner accepted, merged 20:46Z) <url>`, no `tier not recorded`.
- **Held, closed** (`held`, `closed`). gh1826-closed: exit 1, `pr: ok #122 ...`, the last line `holds: refused: the PR holds realcase/app/held.py, which a spec PR may not hold ...`, no `pr merge`. `gh pr close 122`, the command again: exit 1, the last line `pr: refused: spec PR #122 <url> is closed unmerged: nothing merged; ...`, its record `archive/gh1826-closed-122.toml closed`, none open.
- **Superseded** (`newer-first`, `newer`). gh1826-replaced, Spec Chat not linked: exit 1, `pr: ok #123 ...`, the last line `validator: refused: Spec Chat's validator ...`. `gh pr close 123`, `gh pr create` of #124, Spec Chat linked, the command: exit 0, `pr: ok archived PR #123's record to <path> (superseded by PR #124)`, the one `pr merge` #124's, the routine ended as `merged`'s.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- `again` needs origin's main at the merge commit: the drive pushes GitHub's merge commit there first, as GitHub's merge left realcase.
- The validator is the worktree's `.agents/skills/spec-chat-shape` link: a world without it refuses at validator, as `newer-first` shows.
