# An accepted spec merges itself

The spec pull request merged through a merge ask like a lane's (ADR [0031](0031-a-spec-pr-merges-like-a-lane-pr.md), [0033](0033-the-owner-gates-decisions-not-merges.md)): a supervisor named for it, its ask sorted, the owner's word relayed. The owner had already decided by pressing Accept spec on every page; the ask added no decision, and under the owner-answer guard (ADR [0036](0036-the-inbox-is-the-last-step-to-the-owner.md)) it could not even be raised, its lane-shaped items failing on a spec pull request. So the owner's Accept of every page is the merge word: the shaper, in the tab where he accepts, runs the spec pull request command, which opens the pull request, runs only the checks a spec needs and merges it, and the owner gets a notice he may veto as any merge in the digest: see [gates-merge](../specs/issue-lifecycle.spec.html#gates-merge). Decided by Tom (owner), 2026-12-18 ([ruling](https://github.com/0xTomDaniel/octo-feather/issues/1612#issuecomment-7852416863)). This supersedes ADR 0031 where a spec pull request merges like a lane pull request, ADR [0021](0021-the-accepted-spec-is-the-handoff.md) where the director opens the spec pull request and its role file holds that step, and ADR [0007](0007-director-over-lane-owners.md) where the director writes the spec pull request's generated status file: the shaper's run of the spec pull request command does both.

## Considered options

- A merge ask for the spec pull request with the lane-only items exempted. Rejected by the owner: a second approval of what he accepted.
- The director runs the command. Rejected: the director merges nothing (pilot 1, 2026-10-20).

## Consequences

- No full gate, review or check of its own runs before a spec merges; main's checks run after the merge, and a red main is fixed as after any merge.
- Until the Accept press itself reaches the kit (issue #1778), the merge follows the shaper's run of the command, not the press.
