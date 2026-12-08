# spec-pr-merge

Criteria:

- [issue-lifecycle#acceptance-spec-pr-relay-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-relay-merge)
- [issue-lifecycle#acceptance-spec-pr-post-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-post-merge)
- [issue-lifecycle#acceptance-spec-pr-digest](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-digest)

Drive criterion: `issue-lifecycle#acceptance-spec-pr-relay-merge`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-post-merge`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-digest`

The record and its form: `octo-feather-spec-pr --help` (pr step). How merge, relay, post-merge and digest find and treat a spec PR: `octo-feather-lane --help` (merge: lane, done, routine; relay; post-merge step 7 and step 8; digest).

## Sub-features

- `published` the Spec Chat #25 shaped spec PR (realcase #90 on live-loop-base, replayed as spec-pr's `pages-accepted`): its record `spec-prs/live-loop.toml` written.
- `refused` the supervisor's `## Merge ask` section names an owner decision (tier 3): `merge` refuses, naming the owner.
- `relayed` the director's `relay` records it for spec PR live-loop.
- `merged` `merge` merges #90 at that head, skips done, runs the routine as spec-live-loop; its step 4 stops on the director's checkout holding the fixture's review spools.
- `resumed` the spools moved to the spec worktree, the director's `post-merge` rerun ends every step ok: the checkout at the merge commit, lane gh8 told, the record archived, the director told the end.
- `main-published`, `main-refused`, `main-relayed`, `main-merged` a small spec PR into realcase main (#91): tier 1 waiting for the director's order (open PR #44), relayed, merged, main CI read green, the routine ended.
- `digest` the digest of its day lists `#91 ... (tier 1, ...)`, never `tier not recorded`.

## How to get to it (user POV)

- The director publishes with `octo-feather-spec-pr` in the shaping worktree; the record lands in `$(octo-feather-state)/spec-prs/<slug>.toml`.
- The supervisor named for it writes the PR body's `## Merge ask` section and runs `octo-feather-lane merge <PR> <head>`; a tier 3 ask or one waiting for the director's order goes up, and the director runs `octo-feather-lane relay <PR> <head>`; the merge then goes. A routine stop is fixed and resumed with `octo-feather-lane post-merge <PR> <head> --lane spec-<slug>`.
- The director reads `octo-feather-lane digest`.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr-merge`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/spec-pr-merge/`; the routine's cases observe the gh calls (`<case>.obs.gh-calls`), Herdr's delivered prompts (`.obs.told`), the archived record's PR (`.obs.archived`) and the checkout's HEAD (`.obs.checkout`).

Offline: the testkit's gh first on PATH answers only real gh's recordings, `tests/gate/kit/testkit/recordings/spec-pr-merge-live-loop.json` and `spec-pr-merge-main.json` (one list per phase; `evidence/gh1612-merge/record-spec-pr-merge` recorded them on 0xTomDaniel/octo-feather-realcase), and spec-pr's `spec-pr-live-loop.json` for #90's publication; the merge commit GitHub made is fetched first into the director's checkout from `spec-pr-merge-<case>-merged.bundle`. Worlds: `tests/fixtures/spec-pr/build_live_loop.py` and `build_main_spec.py` (realcase main and its open PRs' heads from `spec-pr-merge-main.bundle`); the testkit's Herdr stand-in (the director w9:p99, lane gh8's supervisor zt2:p1, the spec PR's zt1:p1) under the kit's herdr-say; merge runs in the supervisor's environment, relay and post-merge in the director's.

- **Published** (`published`). `octo-feather-spec-pr --notes notes.md` in the live-loop clone: exit 0, `pr: ok record <path> (#90 at <head12> in 0xTomDaniel/octo-feather-realcase, written)`; the record's slug, pr, repository, branch, head and empty supervisor.
- **Refused** (`refused`). The section on the body, then `octo-feather-lane merge 90 <head12> --repo <realcase>` in the spec worktree: exit 1, `its merge waits for the owner, and no relay of its merge is on record`, `nothing merged, PR #90 stays open`.
- **Relayed** (`relayed`). `octo-feather-lane relay 90 <head12> --repo <realcase>` in the director's pane: exit 0, `relayed: PR #90 at head <head12> (spec PR live-loop)`.
- **Merged** (`merged`). `merge` again: exit 1, its first lines `merged: PR #90 at head <head12> (spec PR live-loop)` and `done: skipped: a spec PR has no parent issue`, then `step 4 checkout: stopped: checkout <w> is dirty`.
- **Resumed** (`resumed`). The review spools moved, `octo-feather-lane post-merge 90 <head12> --lane spec-live-loop --repo <realcase>` in the director's checkout: exit 0, every step ok (step 5 skipped), the checkout at the merge commit, gh8's supervisor told main moved from the post-merge routine of spec PR live-loop, the record archived to `spec-prs/archive/live-loop-90.toml`, the director told `spec PR live-loop merged: ...` once; the gh calls the recorded ones.
- **Main** (`main-published` to `main-merged`). `octo-feather-spec-pr <page>` publishes #91 (its record written); `merge` refuses, waiting for the director's order (PR #44); `relay`; `merge` exit 0, every step ok, main CI's push run read green on the merge commit.
- **Digest** (`digest`). `octo-feather-lane digest 2026-12-08 --repo <realcase>`: exit 0, `#91 spec: gh1614-merge (tier 1, merged 10:49Z, on the director's relay ...)`, no `tier not recorded`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- #90's step 4 stop is the recording's own: the live-loop fixture writes Spec Chat's review spools in its clone, which then becomes the director's checkout; the drive follows the director's fix as recorded.
- The digest lists only merges into the default branch: #90 merges into live-loop-base, so the digest case is #91's.
- Realcase main held open PR #44, whose head conflicts with #91's in the merge order: so #91's tier 1 ask waits for the director's order, and the relay case covers it.
