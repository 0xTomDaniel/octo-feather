# gh1343: parity case faults, one section per case

## herdr-spawn (#1375)

Cause: the spawn's own stderr (old tests/herdr-spawn.sh at old_at 44a2045f, fixtures restored from it, on
the kit at gh1343 8469ddc2, under `bwrap --unshare-net`, `$t/ok/err` printed before the first grep):
herdr-spawn now asks Herdr `pane process-info` to adopt the pane's shell into its agent user scope before
`agent start`; the old fake herdr (tests/fixtures/herdr-spawn/herdr at 44a2045f, line 42) answers any
unknown verb `unhandled`, exit 2, so the spawn closes the tab and exits 2 and no `start-argv` is written.
Not #1140 (the Pi extension install): the spawn stops before it.

Evidence:

```
RC=2
--- ERR
herdr-spawn: fake herdr: unhandled: pane process-info --pane w9:p1; not started
herdr-spawn: closing tab w9:t1
grep: /tmp/tmp.ZoDIg5bN3y/ok/start-argv: No such file or directory
herdr-spawn test: agent start argv lacks --approve:
```

Changed on purpose: b0791400 "feat(herdr-comms): agents run in their own user scope; herdr-close ends
only owned scopes (#1000)", PR #1023 ("Fakes answer pane process-info"): the input contract of the old
test's fake herdr.

Outcome: retired by rule (lever.py --help, Re-anchoring: input contract changed on purpose); the case
dir deleted.

## qa-analyst (#1375, #1272)

Cause: lever log /tmp/parity-qa-analyst-pmmscmjz/none.old.log (`tests/parity/lever.py --background
qa-analyst`, gh1343 8469ddc2): the old tests/qa-analyst.sh (old_at 3e8c414) builds its throwaway kit
from the kit's tracked files only (`git ls-files | tar`), so it has no node_modules; the qc sandbox now
runs on srt pinned in the kit's package.json and proves it is installed in that kit, so every case run
fails its sandbox proof (exit 66) and the analysis reads "every run on both kits failed". At old_at the
sandbox was `unshare -rm` (scripts/octo-feather-qc at 3e8c414, line 36), needing nothing installed. Not
the SQLITE_CANTOPEN of #1272: the lever refuses on (a) because no case run reaches grading.

Evidence:

```
qa test: analysis: want
  non-discriminating case an/same: every run on both kits failed
qc sandbox: FAIL srt (@anthropic-ai/sandbox-runtime 0.0.81, the kit's package.json and pnpm-lock.yaml) not installed in /tmp/gate.fFtmkb/tmp.YZMUAxrLJ5/home/src/kit/node_modules (found: none): run pnpm install --frozen-lockfile --dir /tmp/gate.fFtmkb/tmp.YZMUAxrLJ5/home/src/kit
qc sandbox: proof failed; judge not started (exit 66)
lever: refused: (a) on the clean tree the old test did not run scripts/eval_grading.py (coverage) (exit 1, log /tmp/parity-qa-analyst-pmmscmjz/none.old.log)
```

Changed on purpose: 13cb054f "feat(qc): run the qc sandbox on anthropics/sandbox-runtime (#689)" and
7550ad15 "fix(qc): pin srt in the kit's package.json, not mise; smoke and owed eval (#689)", PR #698:
the kit an eval runs from must hold srt installed, an input the old test's kit lacks.

Outcome: retired by rule (lever.py --help, Re-anchoring: input contract changed on purpose); the case
dir deleted. #1272 is settled by this retirement.
