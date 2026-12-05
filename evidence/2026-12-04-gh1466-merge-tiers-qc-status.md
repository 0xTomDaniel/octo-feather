# gh1466: merge-tiers map and drive cover the relay carry across qc status commits

Change: the verify skill's merge-tiers feature (`features/merge-tiers.md`, its `features/README.md` index line, `scripts/verify-octo-feather drive merge-tiers`) lists `issue-lifecycle#acceptance-merge-guard-qc-status` as a drive criterion and adds three cases on PR #63's rebuilt commits: `relay-qc-carried`, `relay-qc-other-message`, `relay-qc-other-path`. An agent following the map now drives the relay carry across qc's status-only commits. Not behaviour-neutral: the map's drive instructions changed.

Smoke: .agents/skills/verify-octo-feather/features/merge-tiers.md (the cases, world and gotcha the drive below follows)
Smoke: .agents/skills/verify-octo-feather/features/README.md (merge-tiers index line; its drive below)
Smoke: .agents/skills/verify-octo-feather/scripts/verify-octo-feather (drive merge-tiers, the qc status cases)

## Drive at 3939c763, clean tree, no model run

`verify-octo-feather launch`, then `verify-octo-feather drive merge-tiers`, exit 1 (47 PASS, 1 FAIL):

- Record `20261204T182053Z-eddd980b` (criterion issue-lifecycle#acceptance-merge-guard-qc-status, revision 3939c763, dirty false): the implementer's drive, kept.
- Record `20261204T200733Z-b95e0d1f` (same criterion, revision 3939c763, dirty false): this rework's drive again.

The three qc status cases PASS in both:

- `relay-qc-carried` exit 0: `relayed: PR #63 at head 745ec92e6a97 (lane gh1466)`, then `carried: 60d1d8d08737 to 745ec92e6a97: qc status commits 745ec92e6a97 change only docs/specs/demo.status.json; clean merge of main f344f3096f8a: lane hunks identical`. One relay line on record; `tape-head` equals `head` (745ec92e6a97).
- `relay-qc-other-message` exit 1: `commit 8a6338c81de2 'chore: tidy status' ... is not a qc: built ... commit`, nothing more recorded; `tape-head` equals `head`.
- `relay-qc-other-path` exit 1: `commit 613f17a4a533 'qc: built acceptance-a ...' ... changes app.py, not only the status file`, nothing more recorded; `tape-head` equals `head`.

The one FAIL, `tier-owner-decision-section`, is pre-existing: it fails the same at base c0854a3a (PR #1184's head now reads made-stale items with no qc result), outside this change.

Removed: nothing; the change adds cases and lines only.
