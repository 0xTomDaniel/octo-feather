# gh1536 ci-wait: the kit's one CI wait (#1533, #1536)

Removed: the "a CI watch" wording that left supervisors and the director to improvise `gh run watch` (3 s polls, ~4,000 core calls an hour each, #1533 comment 7461498364); post-merge's own `gh run watch`.

Smoke: .agents/skills/github-pr/SKILL.md .agents/skills/herdr-comms/SKILL.md, the command the wording routes to, run live on this box (gh 2.102.0, 0xTomDaniel/octo-feather, 2026-12-06 17:37Z): the first wait refreshed the box's shared answer (2 core calls, `gh api rate_limit` used 105 to 107), the second read it (0 core calls, 0.6 s):

```
$ scripts/octo-feather-lane ci-wait 1512
CI on PR #1512's head d092e920457d:
- check success https://github.com/0xTomDaniel/octo-feather/actions/runs/47668482111
$ scripts/octo-feather-lane ci-wait 1512 --repo 0xTomDaniel/octo-feather
CI on PR #1512's head d092e920457d:
- check success https://github.com/0xTomDaniel/octo-feather/actions/runs/47668482111
$ ls ~/.local/state/octo-feather/ci-wait/
0xTomDaniel__octo-feather.json  0xTomDaniel__octo-feather.lock
```

Whether a supervisor reads the skill and runs it: the owed eval, docs/owed-evals/1536.md.

Rate limit, red on base 2b23aaad, green at the head (docs/adr/0024): `just test tests/gate/kit/test_lane_post_merge.py -k main_ci`, the head's tests over the base's `scripts/` (2026-12-06). Red as the test stands: base reads its commit's runs and runs `gh run watch` (`runs not read from the shared list of o/r: [... 'run watch 11 --exit-status -R o/r' ...]`). Red with those two assertions set aside, the rate-limit part alone: base stops at the first refusal:

```
step 2 main CI: stopped: gh run list --commit failed (failed to get runs: HTTP 403: API rate limit exceeded for user ID 1. ...): check gh auth status and the repo of PR #7, then rerun
AssertionError: .../octo-feather-lane post-merge 7 1234567890abcdef1234567890abcdef12345678 --lane gh7: exit 1, want 3
```

Green at the head: `just test tests/gate/kit/test_lane_post_merge.py`: 10 passed; the wait tells `gh rate-limited: core 0 of 5000 left until 2026-12-06T17:11:04Z (gh api rate_limit)` and goes on to `step 2 main CI: ok: 2 push runs on ... concluded success`.
