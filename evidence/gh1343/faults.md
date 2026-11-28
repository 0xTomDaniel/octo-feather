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
