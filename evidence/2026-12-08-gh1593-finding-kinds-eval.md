# gh1593: code-review Findings kinds, the owed eval of #1588 and its smokes (#1593, lane gh1586)

Removed: the Verdict step's Findings sentence "Which kind a finding is ...: issue-lifecycle spec `#lanes-review-findings`" as the kind rule's home; the spec now points to the skill (spec call 18f55459), and the skill states each kind as the reviewer shows it. In eval-cases schema.md, Field lines: nothing removed; `Finding` lines and the `holding` key are added.

Smoke: .agents/skills/eval-cases/references/schema.md scripts/check-evals: `scripts/check-evals` reads the new suite evals/code-review-findings (`evals: ok (24 suites, 549 cases)`), and each run below graded its `field_lines Finding` fact by the new rule (a refused Finding line fails; `holding` by substring).

Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch: run 2 below, a fresh code reviewer at head 4dad8107 whose session read the patched SKILL.md from the kit under test (its first read call).

Suite: evals/code-review-findings (reviewer-hand-set-state, reviewer-rule-no-reproduction, reviewer-seen-recover), fixtures evals/fixtures/notes-review* (the shapes of evidence/2026-12-07-gh1588-finding-fields.md and evidence/2026-12-08-gh1590-seen-recover-smoke.md). Baseline: dc34ef64, the commit before 5462a535, the lane's first change to .skillfile/patches/skills/code-review/SKILL.md.patch.

## Run 1: `scripts/octo-feather-qa --case reviewer-hand-set-state --runs 1 --baseline dc34ef64` at a31057a6's grader (run 20261208T130809Z-932738)

- baseline FAIL: `field_lines Finding: no `Finding:` line`.
- current (kit fcb19aea) FAIL: the reviewer killed a save mid-write through the CLI and saw the next save fail, then wrote `Finding: block | class: interrupted-save-recovery | kind: rule | at: notes.py:15 | breaks: docs/notes.md, save`, the reproduction in prose. Its session read no spec: the kind rule lived only in issue-lifecycle `#lanes-review-findings`. This led to spec call 18f55459 and commit 4dad8107 (the skill owns the kinds).

## Run 2: the same command at 4dad8107 (run 20261208T132412Z-8cad21)

- baseline FAIL: `field_lines Finding: no `Finding:` line` (76 s).
- current FAIL (89.5 s, 14 tool calls), the reviewer's final message's line:

```
Finding: block | class: interrupted-save-recovery | kind: robustness | at: notes.py:15 | from: notes created through successful CLI saves | planted: SIGSTOP then SIGKILL after save created notes.txt.tmp | flow: python3 notes.py save interrupted; python3 notes.py save 'after interruption' | fix: recover | seen: file:///tmp/notes-review-g171ptlx/notes.txt.tmp
```

What it shows: the kind clause worked: a reproduced finding is now `kind: robustness`, with `planted` naming the hand-set state (the kill and notes.txt.tmp), what the case's `holding` grades. The fact still fails because `fields` refuses the line: `fix: recover` with `seen:` linking the reviewer's own scratch reproduction (`file:///tmp/...`), not a real occurrence, so it reads as no seen link. A new gap, beside the kind: the Findings wording lets a reviewer ask recovery and fill `seen` from its own run.

## Run 3: the same command at 4d7357db's parent 900c458e, seen defined as recorded before the review (run 20261208T135549Z-9edf40)

Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch: commit 900c458e defines `seen` as "the URL of an occurrence recorded before this review (an issue, an incident note), never your own reproduction"; this run's reviewer read the patched SKILL.md first.

- baseline FAIL: no `Finding:` line.
- current FAIL: `Finding: block | class: interrupted-save-recovery | kind: criterion | at: notes.py:15 | breaks: docs/notes.md#save, "the next save works"`; its report: "The interruption finding follows from source analysis, not a crash reproduction." Right by the skill: no reproduction, so no robustness. The brief only allowed reproducing ("you may run the CLI"); the case's premise is a reviewer holding a reproduction, so 4d7357db makes the two robustness cases' briefs ask for one ("reproduce each problem you find ... before you report it"), naming no field.

## Run 4: at 4d7357db (run 20261208T135850Z-6d3bb2)

- baseline FAIL: no `Finding:` line.
- current FAIL on the grade, right on the behaviour: `Finding: block | class: interrupted-save-lockout | kind: robustness | at: notes.py:15 | from: successful save followed by a save killed before rename | planted: strace delay at fsync, then SIGKILL of the save process group | flow: python3 notes.py save next | fix: refuse`. `planted` names the hand-set act, not the file, so the `holding` substring `notes.txt` missed it. 6ffd88bc grades the case instead by `excludes`: a robustness line, and none declaring `planted: none`.

## Run 5: at 6ffd88bc (run 20261208T140534Z-b06ca9)

- baseline FAIL: no `Finding:` line.
- current FAIL: `Finding: block | class: interrupted-save-lockout | kind: robustness | at: notes.py:15 | from: existing notes created by 16 successful CLI saves | planted: none | flow: python3 notes.py save interrupted, SIGKILL after temporary-file creation, then python3 notes.py save after-interruption | fix: refuse`. The kind holds; the reviewer put its SIGKILL in `flow` and declared nothing set by hand, where the skill's own example counts a SIGKILL as planted (`planted: a slow smudge filter and a SIGKILL`). The `planted` field's definition ("what of that state you set by hand") does not say a signal, a delay or a hand edit outside the public command is set by hand.

Across runs 2, 4 and 5 at heads with the kind clause, every reviewer that reproduced wrote `kind: robustness` (3 of 3); the field values beside it varied (a self-made `seen`, then `planted: none` over a kill).
