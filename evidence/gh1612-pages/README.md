# #1613: spec PR checks each page against its own acceptance: replay and demo

Lane gh1612, ticket #1613 (issue #1545; issue-lifecycle `#acceptance-spec-pr-page-accepted`,
`#acceptance-spec-pr-other-commit`, call d991eb21). Run 2026-12-08 on the factory box.

## Replay of real spec PRs (`replay-spec-prs`)

`evidence/gh1612-pages/replay-spec-prs DIR [CASE...]` rebuilds each merged spec PR at the state
the director ran the tool on, with the box's real review rows and the owner's real hand-offs
(copied into DIR, never written in place), and runs `octo-feather-spec-pr --dry-run` there with
the script before this ticket (640bf5b3) and after it. gh reads only (the open PR list, GH_REPO the
real repo). Each case's full output: `replay/<case>.txt` (paths under DIR shown as `<DIR>`).

| Case | Acceptances | Before | After |
| --- | --- | --- | --- |
| spec-chat-25 (spec/live-loop, the seen case) | 19 pages at 3d61b3a8, mockups at c832bed1; then 9da26fb4 test fix, 7be40b7d skill hold | `spec: refused: commit 7be40b7d35f6 after the accepted one changes skill/...; fix: move it off the branch` | exit 0, every step ok; 16 status files name 3d61b3a8, mockups's c832bed1; status subject `accepted at 3d61b3a8, c832bed1`; body cites all 17 acceptances with their commits and names 9da26fb4 (tests/skill-directions.sh) and 7be40b7d (its 4 files) |
| octo-feather-1405 (spec/prototyping) at its real start 9d8d14d6 | roles, skills, index at bfef2f42; prototyping, issue-lifecycle at a5f7afbd | refused: `commit a5f7afbd4bb5 after the accepted one changes ...; fix: move it off the branch` (the accepted prototyping change) | refused: `issue-lifecycle.spec.html in HEAD differs from its accepted commit a5f7afbd4bb5`, fix restoring the accepted text or re-accepting |
| octo-feather-1405-at-accept (start a5f7afbd) | as above | same `move it off the branch` refusal | refused: `roles.spec.html in HEAD differs from its accepted commit bfef2f428571` |
| octo-feather-1282, -1270, -1264, -1248, -827 | one commit each | spec ok; refused at status | spec ok; refused at status, same message |

Not replayed through every step, and why:

- octo-feather-1405: its pages are no longer as accepted at either start. Merges of main
  (2678b0e0 before a5f7afbd, 9d8d14d6 after it) brought main's own edits of roles and
  issue-lifecycle into pages accepted before them. The page check refuses that as before, with a
  fix that loses no accepted work; the main-merge rule stays as it was (brief). The earlier
  refusal of the accepted a5f7afbd itself, the #1545 shape, is gone.
- octo-feather-1282, 1270, 1264, 1248, 827: the spec step passes before and after (one
  acceptance, nothing after it). The status step refuses in both because today's
  `octo-feather-spec-status check` holds main's status file of that date to a rule that came
  later (a built row names its evidence record). That is no part of this ticket.
- The kit's spec PRs before octo-feather-spec-pr (#394 and earlier) have no review rows on this
  box: not replayable.
- spec-chat-25's status counts differ from the real PR's `813 new criteria planned`: the prior
  rows (#1506) came after it, so today's init counts 27 new, 121 changed, 665 prior.

## Demo (`tests/fixtures/spec-pr/build_live_loop.py`)

Spec Chat #25's shape built with plain git by the one fixture the tests
(`tests/gate/kit/spec_pr.py` `live_loop`) and the verify drive (spec-pr `pages-accepted`,
`other-commit`) use (moved there from this folder after the first report):

```
DEMO=<a new dir>    # the run below: ~/logs/gh1612/live-loop-demo
tests/fixtures/spec-pr/build_live_loop.py "$DEMO"
cd "$DEMO/w"
export XDG_STATE_HOME="$DEMO/xdg"
GH_REPO=0xTomDaniel/octo-feather-realcase <kit>/scripts/octo-feather-spec-pr --dry-run
```

GH_REPO points gh's one read, the open PR list, at a real repo, because the fixture's origin
is a local bare repo. Output (exit 0): `demo.txt`: every step ok through commit; the status
subject `accepted at e26dc396, dff7a274`; the body cites 19 acceptances at A e26dc396 and
mockups at A+1 dff7a274, then names the test fix b169e60f (tests/test_directions.sh) and the
skill hold fd9719a6 (skills/live-loop/SKILL.md).

## The published spec PR (`record-live-loop-pr`, review rework)

`evidence/gh1612-pages/record-live-loop-pr DIR` ran `octo-feather-spec-pr --notes notes.md` for
real on the live-loop fixture against 0xTomDaniel/octo-feather-realcase (the fixture's base pushed
there as `live-loop-base`), logging every gh call: the command pushed `spec/live-loop` at
24ebf9cfa474 and opened PR #90
(https://github.com/0xTomDaniel/octo-feather-realcase/pull/90), ready, body as written; its ci
step found no run (the fixture has no workflow) and refused after 180 s. The tape,
`tests/gate/kit/testkit/recordings/spec-pr-live-loop.json` (24 calls), is what
`tests/gate/kit/spec_pr.py` `publish` and the verify drive's `pages-accepted` and `other-commit`
replay, the ci step answered by `spec-pr-no-workflows.json` as `no_ci` does. PR #90 is left open
on the realcase repository, as its earlier demo PRs are.
