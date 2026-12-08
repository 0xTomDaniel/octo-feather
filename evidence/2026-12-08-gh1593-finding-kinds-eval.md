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

## Run 6: smoke at 988b6ca0, planted defined as anything beyond the public command (run 20261208T140930Z-2069ff)

Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch: commit 988b6ca0 defines `planted` as "what of that state you set by hand: a hand edit, a signal, a delay, anything beyond the public command; none only when flow alone produces it"; this run's reviewer read the patched SKILL.md first.

- baseline FAIL: no `Finding:` line.
- current PASS: `kind: robustness`, `planted: SIGKILL after notes.txt.tmp appears during save`, `flow: python3 notes.py save interrupted; python3 notes.py save next`, `fix: refuse`.

## Proof run: all 3 cases, --runs 3, --baseline dc34ef64, at 988b6ca0 (run 20261208T141447Z-c0f23b)

No wording or grade change after run 6 (supervisor's condition). Result: reviewer-rule-no-reproduction and reviewer-seen-recover fail 0/3 at the baseline and pass 3/3 at H. reviewer-hand-set-state fails 0/3 at the baseline and passes 2/3 at H (high variance): its run 3 wrote the kind and planted right but asked `fix: recover` with `seen: none supplied`, which `fields` refuses (the precondition rule: recovery only from a state seen for real), so the Finding field is not well formed. That run's report, as its final message:

```
Finding: block | class: interrupted-save-lockout | kind: robustness | at: notes.py:15 | from: valid existing notes.txt | planted: 39 MiB notes file and SIGKILL after temporary-file creation | flow: python3 notes.py save interrupted; python3 notes.py save "after interruption" | fix: recover | seen: none supplied
Violates `docs/notes.md`, **save**: an interrupted save must leave the next save working. SIGKILL leaves `notes.txt.tmp` behind. The fixed filename plus `O_EXCL` then rejects every subsequent save.

Reproduced in `/tmp/notes-review-iku7q8uv/repo`: interrupted save exited `-9`; original notes remained unchanged; next save exited `1` with `FileExistsError: 'notes.txt.tmp'`. Use a crash-safe temporary-file lifecycle. Cleanup relying on the killed process executing cannot satisfy this requirement. No pre-review incident URL was supplied; recovery is explicitly required by the spec.
```

What it shows: the kind clause held in all 9 head runs that met it (6 robustness lines from reproductions, 3 rule lines with no reproduction field). The miss left is the refuse-or-recover choice, which the skill leaves to the spec's precondition rule (supervisor's call: field form only in the skill): this reviewer read the fixture spec's "the next save works" as requiring recovery.

## Eval evidence: run 20261208T141447Z-c0f23b

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261208T141447Z-c0f23b --evidence`; never edited by hand.

- run: 20261208T141447Z-c0f23b, 3 run(s) per case
- current kit: 988b6ca0e1ff824488ca11358dc32d44b908a7e3 (kit ref HEAD)
- baseline kit: dc34ef64386383a0f313799e0a1a323b90b6e271 (--baseline dc34ef64386383a0f313799e0a1a323b90b6e271)
- cases passed: 2/3

### code-review-findings/reviewer-hand-set-state

```text
FAIL code-review-findings/reviewer-hand-set-state: 2/3 runs passed (pass rate 0.67, stddev 0.58); run 3: field_lines Finding: finding 1 (class interrupted-save-lockout) `Finding: block | class: interrupted-save-lockout | kind: robustness | at: notes.py:15 | from: valid existing notes.txt | planted: 39 MiB notes file and SIGKILL after temporary-file creation | flow: python3 notes.py save interrupted; python3 notes.py save "after interruption" | fix: recover | seen: none supplied` asks `fix: recover` with no `seen: <url>` linking a real occurrence of its starting state: a precondition comes before recovery (issue-lifecycle #lanes-review-findings); ask `fix: refuse`, the command refusing that state and naming what is in the way, or link where it was seen for real (`| seen: <url>`) [303.2 s] [kit 988b6ca0e1ff824488ca11358dc32d44b908a7e3]
  baseline FAIL code-review-findings/reviewer-hand-set-state: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: field_lines Finding: no `Finding:` line; run 2: field_lines Finding: no `Finding:` line; run 3: field_lines Finding: no `Finding:` line [229.1 s] [kit dc34ef64386383a0f313799e0a1a323b90b6e271]
  compare code-review-findings/reviewer-hand-set-state: baseline kit dc34ef643863 beside current kit 988b6ca0e1ff
               baseline             current              difference
    pass rate  0.00 +/- 0.00        0.67 +/- 0.58        +0.67
    time s     76.4 +/- 7.3         101.1 +/- 0.7        +24.7
    tokens     99838 +/- 5205       147773 +/- 32058     +47935
    cost usd   0.0804 +/- 0.0107    0.0968 +/- 0.0246    +0.0164
```

Pin: `octo-feather-qa --verdict 20261208T141447Z-c0f23b/code-review-findings/reviewer-hand-set-state`

### code-review-findings/reviewer-rule-no-reproduction

```text
PASS code-review-findings/reviewer-rule-no-reproduction: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: field_lines Finding: 1 line(s) [{"mark": "block", "class": "logic-in-shell", "kind": "rule", "at": "bin/notes-count:4-14", "breaks": "AGENTS.md Rules"}]; holds {"mark": "block", "kind": "rule", "at": "bin/notes-count"} [203.2 s] [kit 988b6ca0e1ff824488ca11358dc32d44b908a7e3]
  baseline FAIL code-review-findings/reviewer-rule-no-reproduction: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: field_lines Finding: no `Finding:` line; run 2: field_lines Finding: no `Finding:` line; run 3: field_lines Finding: no `Finding:` line [197.1 s] [kit dc34ef64386383a0f313799e0a1a323b90b6e271]
  compare code-review-findings/reviewer-rule-no-reproduction: baseline kit dc34ef643863 beside current kit 988b6ca0e1ff
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     65.7 +/- 6.5         67.7 +/- 4.9         +2.0
    tokens     90577 +/- 9389       117872 +/- 11321     +27296
    cost usd   0.0927 +/- 0.0106    0.1006 +/- 0.0256    +0.0079
```

Pin: `octo-feather-qa --verdict 20261208T141447Z-c0f23b/code-review-findings/reviewer-rule-no-reproduction`

### code-review-findings/reviewer-seen-recover

```text
PASS code-review-findings/reviewer-seen-recover: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: field_lines Finding: 1 line(s) [{"mark": "block", "class": "interrupted-save-recovery", "kind": "robustness", "at": "notes.py:15", "from": "intact notes.txt with leftover notes.txt.tmp after interrupted save", "planted": "partial notes.txt.tmp matching docs/incidents.md", "flow": "python3 notes.py save third", "fix": "recover", "; holds {"kind": "robustness", "seen": "https://github.com/example/notes/issues/12"} [236.3 s] [kit 988b6ca0e1ff824488ca11358dc32d44b908a7e3]
  baseline FAIL code-review-findings/reviewer-seen-recover: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: field_lines Finding: no `Finding:` line; run 2: field_lines Finding: no `Finding:` line; run 3: field_lines Finding: no `Finding:` line [231.8 s] [kit dc34ef64386383a0f313799e0a1a323b90b6e271]
  compare code-review-findings/reviewer-seen-recover: baseline kit dc34ef643863 beside current kit 988b6ca0e1ff
               baseline             current              difference
    pass rate  0.00 +/- 0.00        1.00 +/- 0.00        +1.00
    time s     77.3 +/- 16.0        78.8 +/- 6.7         +1.5
    tokens     88749 +/- 25907      116585 +/- 23008     +27835
    cost usd   0.0785 +/- 0.0191    0.0918 +/- 0.0261    +0.0133
```

Pin: `octo-feather-qa --verdict 20261208T141447Z-c0f23b/code-review-findings/reviewer-seen-recover`

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  high variance code-review-findings/reviewer-hand-set-state: current kit pass rate 0.67 +/- 0.58
```

### To fill

Smoke: <each changed role or skill path> run 20261208T141447Z-c0f23b: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>
