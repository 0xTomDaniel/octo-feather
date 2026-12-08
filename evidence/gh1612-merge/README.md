# gh1612 #1614: a spec PR merged by the lane's commands

The demo of #1614, run for real on 0xTomDaniel/octo-feather-realcase (a repository and tracker other than the kit's)
by `record-spec-pr-merge`, which recorded every gh call it made as the tapes the tests and the verify drive replay
(`tests/gate/kit/testkit/recordings/spec-pr-merge-*.json`, `*.bundle`). Its output, paths shortened: `demo.txt`.

## The command sequence

Spec Chat #25's shape (`tests/fixtures/spec-pr/build_live_loop.py`), realcase PR #90 on live-loop-base, in the
fixture's clone `w` (the director's checkout once on live-loop-base) and the spec worktree `spec`:

    scripts/octo-feather-spec-pr --notes notes.md                                   # w: record spec-prs/live-loop.toml written
    gh pr edit 90 --body-file - -R 0xTomDaniel/octo-feather-realcase                # spec: the supervisor's ## Merge ask (an owner decision: tier 3)
    scripts/octo-feather-lane merge 90 24ebf9cfa474 --repo 0xTomDaniel/octo-feather-realcase   # refused: waits for the owner
    scripts/octo-feather-lane relay 90 24ebf9cfa474 --repo 0xTomDaniel/octo-feather-realcase   # director's pane: relay recorded
    scripts/octo-feather-lane merge 90 24ebf9cfa474 --repo 0xTomDaniel/octo-feather-realcase   # merged; done skipped; step 4 stopped (review spools in w)
    scripts/octo-feather-lane post-merge 90 24ebf9cfa474 --lane spec-live-loop --repo 0xTomDaniel/octo-feather-realcase  # w, spools moved: every step ok, director told the end

A small spec into realcase main (`tests/fixtures/spec-pr/build_main_spec.py`), PR #91, for the digest (it lists only
merges into the default branch):

    scripts/octo-feather-spec-pr docs/specs/gh1614-merge/gh1614-merge.spec.html     # spec: PR #91 opened, record written
    gh pr edit 91 --body-file - -R 0xTomDaniel/octo-feather-realcase                # the section: tier 1
    scripts/octo-feather-lane merge 91 f22674cce382 --repo 0xTomDaniel/octo-feather-realcase   # refused: waits for the director's order (PR #44)
    scripts/octo-feather-lane relay 91 f22674cce382 --repo 0xTomDaniel/octo-feather-realcase   # director
    scripts/octo-feather-lane merge 91 f22674cce382 --repo 0xTomDaniel/octo-feather-realcase   # merged, routine all ok
    scripts/octo-feather-lane digest 2026-12-08 --repo 0xTomDaniel/octo-feather-realcase       # #91 spec: gh1614-merge (tier 1, ...)

Offline replay of both: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr-merge`, and
`just test tests/gate/kit/test_spec_pr_merge.py`.

## GitHub writes (realcase only)

- #90: body edited (the `## Merge ask` section), merged into live-loop-base (merge commit 60738dc01b21).
- spec/gh1614-merge pushed, PR #91 opened, its body edited, merged into main (merge commit deee5611fca8).

The first main run found #91 waiting for the director's order, so its `merge` refused and its digest listed nothing;
the relay, merge and digest were then recorded by `record-spec-pr-merge main-resume` (the script's docstring says what
was cut from that tape by hand and why). #90's step 4 stop and rerun: `live-loop-resume`.
