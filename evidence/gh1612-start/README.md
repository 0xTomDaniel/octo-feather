# gh1612 #1616: the spec PR's supervisor named by octo-feather-start --spec-pr

The demo of #1616 (issue-lifecycle #acceptance-spec-pr-supervisor), offline: the verify drive's `named-*` cases
(`.agents/skills/verify-octo-feather/features/spec-pr-merge.md`, world `sp`), Herdr the testkit's stand-in
(`tests/gate/kit/testkit/herdr.py`), systemd the testkit's stand-in, gh replaying realcase #91's recordings
(`spec-pr-merge-main.json`). Its output, paths shortened (`<sp>` the world): `demo.txt`.

## The command sequence

In the spec worktree `<sp>/spec`, as the director (HERDR_PANE_ID w9:p99) unless said:

    scripts/octo-feather-start --spec-pr 91 --cwd <sp>/spec       # exit 66: no open spec PR record has pr = 91
    scripts/octo-feather-spec-pr docs/specs/gh1614-merge/gh1614-merge.spec.html   # record spec-prs/gh1614-merge.toml
    scripts/octo-feather-start --spec-pr 91 --cwd <sp>/spec       # exit 0: supervisor w10:p5 in space spec-gh1614-merge (w10)
    scripts/octo-feather-start --spec-pr 91 --cwd <sp>/spec       # exit 73: live supervisor w10:p5 named, nothing started
    herdr-close w10:p5                                              # that supervisor gone from Herdr
    scripts/octo-feather-start --spec-pr 91 --cwd <sp>/spec       # exit 0: w10:p7 replaces it in the record
    scripts/octo-feather-lane relay 91 f22674cce382 --repo 0xTomDaniel/octo-feather-realcase
    scripts/octo-feather-lane merge 91 f22674cce382 --repo 0xTomDaniel/octo-feather-realcase   # as w10:p7: step 8 pending, teardown unit started
    scripts/octo-feather-lane post-merge --lane spec-gh1614-merge   # director's checkout: step 8 ok, space w10 closed

Replay: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr-merge`, and
`just test tests/gate/kit/test_spec_pr_start.py`.
