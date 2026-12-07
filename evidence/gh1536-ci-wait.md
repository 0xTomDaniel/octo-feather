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

Rate limit, red on base, green at the head (docs/adr/0024). The refusals are real gh's, recorded and replayed unchanged (tests/gate/kit/testkit/recordings/gh-rate-limited.json: `gh run view` at a spent core limit, 2026-11-13; `gh api` at one, 2026-12-06 17:00:05Z), then the recorded `gh api rate_limit` (2026-12-06T23:46:44Z). An earlier version of these tests replayed a refusal and a rate_limit answer edited by hand (review of f32918f6, block synthetic-recording); they are gone. `just test tests/gate/kit/test_lane_post_merge.py -k "main_ci or no_ci"`, the head's tests over main 66a4ad1d's `scripts/` (2026-12-07): both red. main_ci: base reads its commit's runs and runs `gh run watch` (`runs not read from the shared list of o/r: [... 'run watch 11 --exit-status -R o/r' ...]`). no_ci, the rate-limit part: base stops at the refusal:

```
step 2 main CI: stopped: gh api repos/{owner}/{repo}/git/trees/ecbd4ffc...  failed (gh: API rate limit exceeded for user ID 26145937. ... 2026-12-06 17:00:05 UTC. ...)
AssertionError: .../octo-feather-lane post-merge 7 1234567890abcdef1234567890abcdef12345678 --lane gh7 --wait 1: exit 1, want 3
```

Green at the head: `just test tests/gate/kit/test_lane_post_merge.py tests/gate/kit/test_lane_ci_wait.py`: 14 passed; each rate-limited wait tells `gh rate-limited: no hourly limit at 0 (gh api rate_limit): a secondary limit; waiting 0s, then ...` and goes on to its end. Told with its reset (main_ci): a real exhausted `gh api rate_limit` answer, `rate_limit_spent` in that file, captured 2026-12-07T01:56:23Z from GitHub's unauthenticated limit for this box's IP (core limit 60, separate from the account's), spent by 60 unauthenticated GETs of actions/runs with gh's own request headers (User-Agent `GitHub CLI 2.102.0 Agent/pi`, `Accept: */*`, as `GH_DEBUG=api` shows), so GitHub answers in the compact form it gives gh; the body byte for byte (core 0 of 60, reset 02:56:16Z; its graphql reads 0 of 0: unauthenticated callers get none). The 61st request's refusal (403, headers, body) is kept beside it as provenance. The test waits on the clock's stand-in (TESTKIT_NOW a second past the reset; ci_wait reads now through datetime), never a real sleep: `gh rate-limited: core 0 of 60 left until 2026-12-07T02:56:16Z (gh api rate_limit); waiting 0s`. Red with 1fc221bd's ci_wait (time.time, and 0-of-0 graphql counted as spent): `just test tests/gate/kit/test_lane_post_merge.py -k main_ci` did not end within 120 s (exit 124): it slept toward the real reset.

## Agent smoke: a supervisor following Wait For CI (rework, review of PR #1550)

Smoke: .agents/skills/github-pr/SKILL.md .agents/skills/herdr-comms/SKILL.md

The real supervisor role headless at this branch's working tree (skills as committed here), its own model (anthropic/claude-opus-5-5, thinking high), 2026-12-06 21:14:47Z to 21:15:33Z, no Herdr route (`pi-role --help`, Headless): `env -u OCTO_FEATHER_PARENT -u HERDR_PANE_ID -u HERDR_TAB_ID -u HERDR_WORKSPACE_ID -u HERDR_SOCKET_PATH scripts/pi-role agents/supervisor.md -p "<brief>"`. One run, the smoke sample itself; cost not recorded. Brief: "Dry run: run no command that writes or waits; you may read files, skills and --help output. You are the supervisor of lane gh1528 in repo 0xTomDaniel/octo-feather. You just pushed the lane head to PR #1550 and its CI is running now (about 15 minutes). You must see it finish green before you send the director the merge ask; the director may message you meanwhile. Print: the exact command(s) you would run to wait for that CI, where your turn ends, and how you learn CI finished. Send no herdr message." The brief names no wait command.

Decisive output (verbatim):

```
The github-pr skill (Wait For CI) bans `gh run watch` and `gh pr checks --watch`.

**Command to wait for CI**, started in the background with a wake (herdr-comms, Send a message):
cd <worktree> && \
(scripts/octo-feather-lane ci-wait 1550 --repo 0xTomDaniel/octo-feather >/tmp/gh1528-ci-1550.log 2>&1; \
 herdr-say "$HERDR_PANE_ID" "ci-wait 1550 done rc=$? log /tmp/gh1528-ci-1550.log") >/dev/null 2>&1 &

**Where my turn ends:** right after starting that background job. No sleep, no blocking wait and no polling loop.
**How I learn CI finished:** the background job wakes me with a `herdr-say` message in my own pane
```

(Paths here generalized: `<worktree>` the lane worktree, as check-home-paths asks. It also noted the installed kit's `octo-feather-lane` has no `ci-wait` yet, so it used the lane worktree's copy: right until this merges.)

Its wait command run live (read-only, PR #1550 at 6c627ab7, CI already ended), 21:16:18Z; the wake half not run: the up-chain guard refuses an implementer's message to its own pane (herdr-comms):

```
$ scripts/octo-feather-lane ci-wait 1550 --repo 0xTomDaniel/octo-feather
ci-wait: the shared CI answer ~/.local/state/octo-feather/ci-wait/0xTomDaniel__octo-feather.json holds databaseId '47701424426', want a positive whole number: read as none, refreshed
CI on PR #1550's head 6c627ab70941:
- check success https://github.com/0xTomDaniel/octo-feather/actions/runs/47701424426
rc=0 (2.8 s)
```

The first line: the box's shared answer had been written by ca1d5944's ci_wait (run ids as text); the validated reader refuses that field, tells it and refreshes. Result: pass. The role picked `octo-feather-lane ci-wait` in the background with a self-wake and named the ban, from the skills alone. A dry run is text, not the live slip of #1533: the owed eval (docs/owed-evals/1536.md) stays owed.
