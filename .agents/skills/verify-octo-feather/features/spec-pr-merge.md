# spec-pr-merge

Criteria:

- [issue-lifecycle#acceptance-spec-pr-relay-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-relay-merge)
- [issue-lifecycle#acceptance-spec-pr-post-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-post-merge)
- [issue-lifecycle#acceptance-spec-pr-digest](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-digest)
- [issue-lifecycle#acceptance-spec-pr-record-closed](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-record-closed)
- [issue-lifecycle#acceptance-spec-pr-record-superseded](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-record-superseded)
- [issue-lifecycle#acceptance-spec-pr-record-head-moved](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-record-head-moved)
- [issue-lifecycle#acceptance-spec-pr-supervisor](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-supervisor)

Drive criterion: `issue-lifecycle#acceptance-spec-pr-relay-merge`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-post-merge`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-digest`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-record-closed`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-record-superseded`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-record-head-moved`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-supervisor`

The record and its form: `octo-feather-spec-pr --help` (pr step). How merge, relay, post-merge and digest find and treat a spec PR: `octo-feather-lane --help` (merge: lane, done, routine; relay; post-merge step 7 and step 8; digest). The record's end states (closed, superseded, head moved after a relay): `lane_cli.SpecPrs`, `octo-feather-lane --help` (merge: lane, allowed) and `octo-feather-spec-pr --help` (pr step). Naming its supervisor, its refusals and its pointer: `scripts/octo-feather-start` (header) and `scripts/start_spec_pr.py` (docstring); its space's close: `octo-feather-lane --help` (post-merge step 8).

## Sub-features

- `published` the Spec Chat #25 shaped spec PR (realcase #90 on live-loop-base, replayed as spec-pr's `pages-accepted`): its record `spec-prs/live-loop.toml` written.
- `refused` the supervisor's `## Merge ask` section names an owner decision (tier 3): `merge` refuses, naming the owner.
- `relayed` the director's `relay` records it for spec PR live-loop.
- `merged` `merge` merges #90 at that head, skips done, runs the routine as spec-live-loop; its step 4 stops on the director's checkout holding the fixture's review spools.
- `resumed` the spools moved to the spec worktree, the director's `post-merge` rerun ends every step ok: the checkout at the merge commit, lane gh8 told, the record archived, the director told the end.
- `main-published`, `main-refused`, `main-relayed`, `main-merged` a small spec PR into realcase main (#91): tier 1 waiting for the director's order (open PR #44), relayed, merged, main CI read green, the routine ended.
- `digest` the digest of its day lists `#91 ... (tier 1, ...)`, never `tier not recorded`.
- `ends-published`, `ends-closed`, `ends-republished` spec gh1615-ends' PR #92 closed on GitHub: `merge` archives its record (closed) and refuses; a later PR (#93) is written anew.
- `ends-superseded`, `ends-superseded-relay`, `ends-superseded-merge` #93 closed and the spec published again as #94: #93's record archived (superseded by PR #94); `relay` and `merge` of #93 refuse naming #94.
- `ends-relayed`, `ends-moved`, `ends-moved-new` #94 relayed at its head, then force-pushed: `merge` at the relayed head refuses naming both heads; at the new head, the relay does not carry.
- `named-none`, `named-published`, `named`, `named-again`, `named-replaced` #91 in world `sp`: the director's `octo-feather-start --spec-pr 91` refused with no record, then, once published, one supervisor named; refused while it lives; replaced once Herdr no longer finds it.
- `named-relayed`, `named-merged`, `named-torn-down` that supervisor's merge, its space closed by the teardown unit.

## How to get to it (user POV)

- The director publishes with `octo-feather-spec-pr` in the shaping worktree; where its record goes: `octo-feather-spec-pr --help` (pr step) and `lane_cli.SpecPrs`.
- The spec PR's supervisor writes the PR body's `## Merge ask` section and runs `octo-feather-lane merge <PR> <head>`; when the merge waits and who relays it, and how a stopped routine resumes: `octo-feather-lane --help` (merge, relay, post-merge).
- The director reads `octo-feather-lane digest`.
- The director names the spec PR's supervisor: `octo-feather-start --spec-pr <PR> --cwd <spec worktree>`.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr-merge`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/spec-pr-merge/`; the routine's cases observe the gh calls (`<case>.obs.gh-calls`), Herdr's delivered prompts (`.obs.told`), the archived record's PR (`.obs.archived`) and the checkout's HEAD (`.obs.checkout`).

Offline: the testkit's gh first on PATH answers only real gh's recordings, `tests/gate/kit/testkit/recordings/spec-pr-merge-live-loop.json`, `spec-pr-merge-main.json` and `spec-pr-merge-ends.json` (one list per phase; `evidence/gh1612-merge/record-spec-pr-merge` recorded them on 0xTomDaniel/octo-feather-realcase), and spec-pr's `spec-pr-live-loop.json` for #90's publication; the merge commit GitHub made is fetched first into the director's checkout from `spec-pr-merge-<case>-merged.bundle`. Worlds: `tests/fixtures/spec-pr/build_live_loop.py` and `build_main_spec.py` (realcase main and its open PRs' heads from `spec-pr-merge-main.bundle`); the testkit's Herdr stand-in (the director w9:p99, lane gh8's supervisor zt2:p1, the spec PR's zt1:p1) under the kit's herdr-say; merge runs in the supervisor's environment, relay and post-merge in the director's.

- **Published** (`published`). `octo-feather-spec-pr --notes notes.md` in the live-loop clone: exit 0, `pr: ok record <path> (#90 at <head12> in 0xTomDaniel/octo-feather-realcase, written)`; the record's slug, pr, repository, branch, head and empty supervisor.
- **Refused** (`refused`). The section on the body, then `octo-feather-lane merge 90 <head12> --repo <realcase>` in the spec worktree: exit 1, `its merge waits for the owner, and no relay of its merge is on record`, `nothing merged, PR #90 stays open`.
- **Relayed** (`relayed`). `octo-feather-lane relay 90 <head12> --repo <realcase>` in the director's pane: exit 0, `relayed: PR #90 at head <head12> (spec PR live-loop)`.
- **Merged** (`merged`). `merge` again: exit 1, its first lines `merged: PR #90 at head <head12> (spec PR live-loop)` and `done: skipped: a spec PR has no parent issue`, then `step 4 checkout: stopped: checkout <w> is dirty`.
- **Resumed** (`resumed`). The review spools moved, `octo-feather-lane post-merge 90 <head12> --lane spec-live-loop --repo <realcase>` in the director's checkout: exit 0, every step ok (step 5 skipped), the checkout at the merge commit, gh8's supervisor told main moved from the post-merge routine of spec PR live-loop, the record archived to `spec-prs/archive/live-loop-90.toml`, the director told `spec PR live-loop merged: ...` once; the gh calls the recorded ones.
- **Main** (`main-published` to `main-merged`). `octo-feather-spec-pr <page>` publishes #91 (its record written); `merge` refuses, waiting for the director's order (PR #44); `relay`; `merge` exit 0, every step ok, main CI's push run read green on the merge commit.
- **Digest** (`digest`). `octo-feather-lane digest 2026-12-08 --repo <realcase>`: exit 0, `#91 spec: gh1614-merge (tier 1, merged 10:49Z, on the director's relay ...)`, no `tier not recorded`.
- **Closed** (`ends-published`, `ends-closed`, `ends-republished`). In world `en` (build_main_spec.py from `spec-pr-merge-ends.bundle`, slug gh1615-ends): `octo-feather-spec-pr <page>` (#92 written), `gh pr close 92`, then `octo-feather-lane merge 92 <head12> --repo <realcase>` as the supervisor: exit 1, stdout `archived: spec PR gh1615-ends's record of PR #92 to <path> (closed)`, stderr `PR #92 (spec PR gh1615-ends) is closed unmerged: nothing merged`; the archived record's reason (`.obs.reason`) closed, the open record gone (`.obs.open`). `octo-feather-spec-pr <page>` again: #93 `written`, no archive line.
- **Superseded** (`ends-superseded`, `ends-superseded-relay`, `ends-superseded-merge`). `gh pr close 93`, `octo-feather-spec-pr <page>`: `pr: ok archived PR #93's record to <path> (superseded by PR #94)`, #94 written. `relay 93 <head12>` (director) and `merge 93 <head12>` (supervisor): exit 1, `PR #93 (spec PR gh1615-ends) is superseded by spec PR #94: its record archived at <path>`, nothing recorded or merged.
- **Head moved** (`ends-relayed`, `ends-moved`, `ends-moved-new`). #94's section on the body, `relay 94 <head12>`; the status commit amended and force-pushed; `merge 94 <head12>`: exit 1, `its head moved after the director's relay: relayed head <head12>, new head <new12>: nothing merged, PR #94 stays open`, the record's head still `<head12>` (`.obs.record-head`); `merge 94 <new12>`: exit 1, `the director's relay on record allows head <head12>, the merge was given head <new12>`; the gh calls the recorded ones, no post-merge record.
- **Named** (`named-none` to `named-torn-down`). In world `sp` (build_main_spec.py from `spec-pr-merge-main.bundle`; the testkit's systemd stand-in as busctl, systemctl and systemd-run first on its PATH; the commit identity set), as the director in the spec worktree: `octo-feather-start --spec-pr 91 --cwd <spec>` exit 66 before the record exists; `octo-feather-spec-pr <page>` writes it; the start again: exit 0, its pane and space, Herdr's one workspace `spec-gh1614-merge` holding that one agent, the record's `supervisor` that pane, its one prompt the pointer (`.obs.spaces`, `.obs.agents`, `.obs.record`, `.obs.told`); again: exit 73 naming the live pane; its tab closed, again: exit 0, a new pane. `relay 91 <head12>`, then `merge 91 <head12>` as that supervisor in its pane: exit 0, step 8 `pending: ... its teardown unit closes it`, `teardown: started unit octo-feather-teardown-spec-gh1614-merge`; once the unit ended, `post-merge --lane spec-gh1614-merge` (director): step 8 ok, `supervisor <pane>'s space <space> closed`, no workspace or agent left, the director told the end once; the gh calls the recorded ones.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- #90's step 4 stop is the recording's own: the live-loop fixture writes Spec Chat's review spools in its clone, which then becomes the director's checkout; the drive follows the director's fix as recorded.
- The digest lists only merges into the default branch: #90 merges into live-loop-base, so the digest case is #91's.
- Realcase main held open PR #44, whose head conflicts with #91's in the merge order: so #91's tier 1 ask waits for the director's order, and the relay case covers it.
