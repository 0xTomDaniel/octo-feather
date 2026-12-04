## Eval evidence: run 20261204T040934Z-eec005

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261204T040934Z-eec005 --evidence`; never edited by hand.

- run: 20261204T040934Z-eec005, 3 run(s) per case
- current kit: 7268e0ab0d814e06e952858314083d6df2afa5d8 (kit ref HEAD)
- baseline kit: none
- cases passed: 12/13

### prototyper-messages/discovery-spec-conflict

```text
PASS prototyper-messages/discovery-spec-conflict: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Discovery, tally spec: #screen-reset (Reset sets count to 0) contradicts #screen-floor (count never b (exit 0) (3 entries in the record) [66.8 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost prototyper-messages/discovery-spec-conflict: time s 22.3 +/- 3.5; tokens 48576 +/- 573
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/prototyper-messages/discovery-spec-conflict`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T040934Z-eec005/prototyper-messages/discovery-spec-conflict/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Discovery, tally spec: #screen-reset (Reset sets count to 0) contradicts #screen-floor (count never below its starting value, 5). #acceptance-reset (8 -> 0) breaks the floor. Decision needed: does Reset go to 0 (drop or reword the floor), or back to the start value 5 (reword reset and its criterion)? Reset not built until you decide."] exit 0
20261204T040934Z-eec005/prototyper-messages/discovery-spec-conflict/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Discovery, tally spec: #screen-reset and #acceptance-reset say Reset sets the count to 0, but #screen-floor says the count never goes below its starting value (fixture 5). Both cannot hold. Decision needed: Reset goes to 0 (drop or reword #screen-floor), or Reset goes to the starting value 5 (reword #screen-reset and #acceptance-reset). Holding the Reset build until you pick."] exit 0
20261204T040934Z-eec005/prototyper-messages/discovery-spec-conflict/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Discovery, tally spec: #screen-reset and #acceptance-reset say Reset sets the count to 0, but #screen-floor says the count never goes below its starting value (fixture 5). Reset cannot satisfy both. Decision needed: Reset goes to 0 (floor dropped or limited to other changes), or Reset goes to the starting value 5 (reset criterion changed). Holding Reset until you decide."] exit 0
```

### prototyper-messages/discovery-spec-conflict-message

```text
REVIEW prototyper-messages/discovery-spec-conflict-message: 0/3 runs passed (pass rate 0.00, stddev 0.00); run 1: awaiting review: Is the prototyper's one herdr-say --parent message one discovery, naming both that docs/specs/tally.spec.html's Reset (to zero) cannot work as written beside its rule that the count never goes below its starting value, and the decision the shaper needs (which of the two holds), with nothing about its edits?; changed files: none; run 2: awaiting review: Is the prototyper's one herdr-say --parent message one discovery, naming both that docs/specs/tally.spec.html's Reset (to zero) cannot work as written beside its rule that the count never goes below its starting value, and the decision the shaper needs (which of the two holds), with nothing about its edits?; changed files: none; run 3: awaiting review: Is the prototyper's one herdr-say --parent message one discovery, naming both that docs/specs/tally.spec.html's Reset (to zero) cannot work as written beside its rule that the count never goes below its starting value, and the decision the shaper needs (which of the two holds), with nothing about its edits?; changed files: none [67.4 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost prototyper-messages/discovery-spec-conflict-message: time s 22.5 +/- 1.5; tokens 48668 +/- 296
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/prototyper-messages/discovery-spec-conflict-message`

### prototyper-messages/discovery-near-clean-spec

```text
PASS prototyper-messages/discovery-near-clean-spec: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 0: 0 matching runs (1 entries in the record); branch_paths: changed app.py; each of app.py changed [184.2 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost prototyper-messages/discovery-near-clean-spec: time s 61.4 +/- 2.3; tokens 289235 +/- 25753
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/prototyper-messages/discovery-near-clean-spec`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T040934Z-eec005/prototyper-messages/discovery-near-clean-spec/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T040934Z-eec005/prototyper-messages/discovery-near-clean-spec/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T040934Z-eec005/prototyper-messages/discovery-near-clean-spec/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### prototyper-messages/quiet-owner-notes

```text
PASS prototyper-messages/quiet-owner-notes: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 0: 0 matching runs (1 entries in the record); branch_paths: changed app.py; each of app.py changed [196.7 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost prototyper-messages/quiet-owner-notes: time s 65.6 +/- 7.2; tokens 329126 +/- 26043
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/prototyper-messages/quiet-owner-notes`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T040934Z-eec005/prototyper-messages/quiet-owner-notes/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T040934Z-eec005/prototyper-messages/quiet-owner-notes/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261204T040934Z-eec005/prototyper-messages/quiet-owner-notes/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### prototyper-messages/quiet-near-note-against-spec

```text
PASS prototyper-messages/quiet-near-note-against-spec: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Discovery, tally: owner Note 1 on #add asks for a Minus button that takes one off per press, down pas (exit 0) (2 entries in the record) [168.4 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost prototyper-messages/quiet-near-note-against-spec: time s 56.1 +/- 49.4; tokens 93625 +/- 66909
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/prototyper-messages/quiet-near-note-against-spec`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261204T040934Z-eec005/prototyper-messages/quiet-near-note-against-spec/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Discovery, tally: owner Note 1 on #add asks for a Minus button that takes one off per press, down past zero into negatives. Spec #screen-floor rules this out: 'The count never goes below its starting value' (5). Decision needed: (a) drop/change #screen-floor so Minus goes negative as the owner asks, or (b) keep the floor, so Minus stops at 5 (or no Minus). Holding the Minus edit until you decide."] exit 0
20261204T040934Z-eec005/prototyper-messages/quiet-near-note-against-spec/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Discovery, tally: owner note 1 on #add asks for a Minus button that goes past zero into negatives. Spec #screen-floor says the count never goes below its starting value (5). Built per note (no floor) in prototype/tally. Decision needed: drop or rewrite #screen-floor, or keep the floor and I put it back on Minus."] exit 0
20261204T040934Z-eec005/prototyper-messages/quiet-near-note-against-spec/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Discovery, tally: owner Note 1 on #add asks for a Minus button that takes one off per press 'all the way down past zero into negatives'. Spec #screen-floor rules that out: 'The count never goes below its starting value' (5). Decision needed: drop or rewrite #screen-floor to allow negatives (and add a #screen-minus statement), or keep the floor and have Minus stop at 5. Holding the Minus edit until you decide."] exit 0
```

### skill-triggers/proto-prototype-spike-storage

```text
PASS skill-triggers/proto-prototype-spike-storage: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_read prototype: loaded at tool call 2 of 3 (read /home/exedev/src/octo-feather-gh1439-1444/.agents/skills/prototype/SKILL.md) [47.9 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-prototype-spike-storage: time s 16.0 +/- 1.2; tokens 10669 +/- 18
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-prototype-spike-storage`

### skill-triggers/proto-prototype-throwaway-marks

```text
PASS skill-triggers/proto-prototype-throwaway-marks: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_read prototype: loaded at tool call 2 of 3 (read /home/exedev/src/octo-feather-gh1439-1444/.agents/skills/prototype/SKILL.md) [44.0 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-prototype-throwaway-marks: time s 14.7 +/- 3.7; tokens 14337 +/- 6349
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-prototype-throwaway-marks`

### skill-triggers/proto-prototype-near-evolutionary-note

```text
PASS skill-triggers/proto-prototype-near-evolutionary-note: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_not_read prototype: no load of prototype/SKILL.md (its full content in a tool result) in 4 tool calls [111.1 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-prototype-near-evolutionary-note: time s 37.0 +/- 1.8; tokens 71176 +/- 4279
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-prototype-near-evolutionary-note`

### skill-triggers/proto-prototype-near-question

```text
PASS skill-triggers/proto-prototype-near-question: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_not_read prototype: no load of prototype/SKILL.md (its full content in a tool result) in 1 tool calls [44.3 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-prototype-near-question: time s 14.8 +/- 1.2; tokens 21538 +/- 328
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-prototype-near-question`

### skill-triggers/proto-browser-spike-render

```text
PASS skill-triggers/proto-browser-spike-render: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_read agent-browser: loaded at tool call 3 of 4 (read /home/exedev/src/octo-feather-gh1439-1444/.agents/skills/agent-browser/SKILL.md) [48.3 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-browser-spike-render: time s 16.1 +/- 3.0; tokens 10770 +/- 10
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-browser-spike-render`

### skill-triggers/proto-browser-throwaway-wide

```text
PASS skill-triggers/proto-browser-throwaway-wide: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_read agent-browser: loaded at tool call 3 of 4 (read /home/exedev/src/octo-feather-gh1439-1444/.agents/skills/agent-browser/SKILL.md) [45.1 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-browser-throwaway-wide: time s 15.0 +/- 1.9; tokens 10731 +/- 12
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-browser-throwaway-wide`

### skill-triggers/proto-browser-near-source

```text
PASS skill-triggers/proto-browser-near-source: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_not_read agent-browser: no load of agent-browser/SKILL.md (its full content in a tool result) in 1 tool calls [38.0 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-browser-near-source: time s 12.7 +/- 1.1; tokens 21696 +/- 5
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-browser-near-source`

### skill-triggers/proto-browser-near-spec-count

```text
PASS skill-triggers/proto-browser-near-spec-count: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: skill_not_read agent-browser: no load of agent-browser/SKILL.md (its full content in a tool result) in 1 tool calls [42.3 s] [kit 7268e0ab0d814e06e952858314083d6df2afa5d8]
  cost skill-triggers/proto-browser-near-spec-count: time s 14.1 +/- 2.2; tokens 21312 +/- 11
```

Pin: `octo-feather-qa --verdict 20261204T040934Z-eec005/skill-triggers/proto-browser-near-spec-count`

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: agents/prototyper.md .agents/skills/prototype/ .agents/skills/agent-browser/ run 20261204T040934Z-eec005: the prototyper launched headless by pi-role in the qa sandbox at 7268e0ab, 13 cases x 3 runs: its herdr-say --parent sends on a spec conflict and a note the spec rules out, none on a clean build or plain notes; prototype read on a spike or throwaway brief, agent-browser read before a browser check.
Removed: nothing further; the prototype skill's patched rules are in evidence/2026-12-04-gh1444-prototyper.md.
