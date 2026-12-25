# gh1783 (#1882): a shaper spawn takes its goal and hand-off, run live

Smoke: .agents/skills/herdr-comms/ (SKILL.md "Spawn an agent", "Start the shaper for the owner"; assets/herdr-spawn, assets/herdr_handoff.py), run live on this box, 2026-12-25 ~01:45Z, Herdr workspace wE8, the worktree's own herdr-spawn (its herdr-spawn and herdr_handoff.py as committed on branch gh1783-1882), target a scratch git repo `$TMPDIR/shaper-smoke-target`, a real Pi shaper (openai/gpt-6.3-astra by the box's role overlay).

## 1. Refused without the goal and the hand-off, no tab

```
$ .agents/skills/herdr-comms/assets/herdr-spawn --role shaper --workspace "$HERDR_WORKSPACE_ID" --name shaper-smoke --label shaper-smoke --cwd "$TMPDIR/shaper-smoke-target"
herdr-spawn: a shaper starts with its goal and the director's hand-off (roles spec #roles-shaper): no --goal; no --brief-file; not started, no tab opened
rc=64
```

`herdr tab list --workspace wE8` before and after: the same two tabs (`supervisor`, `worker-1`).

## 2. A failed send closes the tab

Run from this implementer's pane as it is (OCTO_FEATHER_ROLE=implementer), with both flags: herdr-say's up-chain guard refused the goal, and the spawn closed the tab it opened.

```
herdr-spawn: the shaper's step goal: herdr-say wE8:p4 exit 77 (herdr-say: implementer may message only up its chain (its parent wE8:p2; docs/adr/0015), not wE8:p4)
herdr-spawn: closing tab wE8:t4
rc=69
```

`herdr tab list` after: no `wE8:t4`.

## 3. Goal and hand-off landed before tab= printed

Run as the director runs it (`env OCTO_FEATHER_ROLE=director`, a caller herdr-say does not limit), hand-off file:

```
# Hand-off: shaper smoke (ticket #1882)

The owner's ask, his words: "send it the damn brief always" (#1783).
This is a smoke of herdr-spawn's shaper hand-off only. Do not read files, run tools or shape anything.
Open question: none. Reply with the single word READY and stop.
```

```
$ env OCTO_FEATHER_ROLE=director .agents/skills/herdr-comms/assets/herdr-spawn --role shaper --workspace "$HERDR_WORKSPACE_ID" --name shaper-smoke --label shaper-smoke --cwd "$TMPDIR/shaper-smoke-target" --goal "smoke the shaper hand-off: reply READY and stop" --brief-file "$TMPDIR/shaper-smoke-handoff.md"
name=shaper-smoke role=shaper tab=wE8:t5 pane=wE8:p5 cwd=/tmp/of-1000/6iajumq1/shaper-smoke-target contract=pi-role provider_session_id=957238b0-1c09-4d21-b220-2c507a5d32fd
rc=0 (6.9 s)
```

The line printed only after herdr_handoff.py read both back in wE8:p5 (it returns 0 only then). `herdr pane read wE8:p5 --source recent-unwrapped` right after, blank lines dropped:

```
 /goal smoke the shaper hand-off: reply READY and stop
 READY
 Hand-off: shaper smoke (ticket #1882)
 The owner's ask, his words: "send it the damn brief always" (#1783).
 This is a smoke of herdr-spawn's shaper hand-off only. Do not read files, run tools or shape anything.
 Open question: none. Reply with the single word READY and stop.
 READY
```

Pi renders the hand-off's Markdown (`# Hand-off` shows as `Hand-off`), which is why the read-back compares letters and digits only. The smoke tab was closed after: `herdr-close wE8:t5` -> `tab=wE8:t5 tab_close_rc=0 killed=0`.

Owed eval: docs/owed-evals/1783.md.

## Verify skill feature map

Smoke: .agents/skills/verify-octo-feather/features/shape.md (its "How to get to it" names the director's start with --goal and --brief-file, pointing to herdr-comms "Start the shaper for the owner"), driven at 7e8c1bccd, 2026-12-25 02:00Z: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive shape`, `drive shape PASS`, exit 0, evidence record 20261225T020053Z-76701c0b (criterion roles#acceptance-shaper-launch). The director's tab start itself is driven by the live smoke above.
