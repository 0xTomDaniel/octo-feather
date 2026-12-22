# gh1614: verify-octo-feather spec-pr-merge drives a spec PR through relay, merge, post-merge and digest

Change: a new feature map file, `.agents/skills/verify-octo-feather/features/spec-pr-merge.md`, and its line in the
map's README, for issue-lifecycle#acceptance-spec-pr-relay-merge, #acceptance-spec-pr-post-merge and
#acceptance-spec-pr-digest; the drive `drive_spec_pr_merge` replays realcase PRs #90 and #91
(evidence/gh1612-merge/README.md). The commands' rules: `octo-feather-lane --help` (merge, relay, post-merge, digest),
`scripts/octo-feather-spec-pr --help` (pr step).

Smoke: .agents/skills/verify-octo-feather/features/spec-pr-merge.md .agents/skills/verify-octo-feather/features/README.md (the recipe and index the drive below follows; no model run)

## The drive

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr-merge` on gh1612-1614 at 8db53aed: PASS,
10 cases: published, refused, relayed, merged, resumed (#90, Spec Chat #25's shape), main-published, main-refused,
main-relayed, main-merged, digest (#91 into realcase main). Evidence records 20261208T113037Z-e7f2c83d
(spec-pr-relay-merge), 20261208T113038Z-7e978ad6 (spec-pr-post-merge), 20261208T113038Z-20b9cb35 (spec-pr-digest).
