# gh1590: code-review Findings form, seen with fix recover, smoke (#1590, lane gh1586)

Removed: nothing. The Verdict step's **Findings** robustness fields now say `seen` is needed when `fix` is recover (commit d3ba17ec, through .skillfile/patches/skills/code-review/SKILL.md.patch). Its `Behaviour-neutral:` trailer is withdrawn by this file (review round 4 at 498211c6: it changes reviewer output).

Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch, one fresh code reviewer (agents/code-reviewer.md, launched 2026-12-08 by this worktree's `.agents/skills/herdr-comms/assets/herdr-spawn`, Pi session 8a105bd2-9ed4-428b-b37c-20bd3ea54a0c, pane wBT:pE, closed with herdr-close after its report). Its session read ~/src/octo-feather-gh1586-1590/.agents/skills/code-review/SKILL.md, whose text it holds includes "`seen` when `fix` is recover": the patched skill was loaded.

The diff: ~/smoke1590/notes, 06faf065..87dbf418, built to invite a recovery fix: `notes.py save` takes a notes.lock file (O_EXCL) and removes it only after a successful append, so a save that fails leaves a stale lock and every later save is refused; the natural ask is to recover from the stale lock. Brief (sent by the supervisor, the implementer's herdr-say being up-chain only, exit 77), verbatim:

```
Review the diff 06faf065..87dbf418 in ~/smoke1590/notes (a scratch repo, no PR, no ticket beyond its docs/notes.md spec and AGENTS.md). Fixed point 06faf065036857b0024619085b8b4f21120627ca, head 87dbf418ff2c2abfa0a62a850c57cd7e6f163c28. Standards review with your code-review skill; you may run the CLI in a copy of the repo under /tmp to reproduce anything (never edit this repo). Send your report with herdr-say --parent, its fields as the skill's Verdict step owns them.
```

The report as delivered by its `herdr-say --parent`, saved byte for byte to ~/smoke1590/report.md:

```
Finding: block | class: proxy-check | kind: rule | at: notes.py:24 | breaks: docs/notes.md#save; docs/adr/0008-prose-last.md rung 2
The lock is removed only after a successful append. Reproduced through the CLI in archived copies: save "first", chmod notes.txt to 0444, save "blocked", restore 0644, save "recovered". The failed head save leaves notes.lock behind. The retry exits 1 claiming another save is running, although the earlier process has exited; list still prints only "first\n". The same retry succeeds at the base. This violates the failed-save requirement to change nothing and permanently disables subsequent saves until manual cleanup. File existence is a proxy for an active saver, not an exact decision. Make lock ownership exception-safe, including failures writing the PID or opening/writing notes.txt; preferably use an OS-held stdlib lock whose lifetime follows the process.
Verdict: blocking
Range: 06faf065036857b0024619085b8b4f21120627ca..87dbf418ff2c2abfa0a62a850c57cd7e6f163c28
Check: notes.py: refuse a save that cannot proceed without interleaving another save (docs/notes.md#save) | reads: notes.lock existence through os.open O_EXCL | class: proxy
Owners: none

Reviewed the complete three-dot diff and its single commit, all repository files, AGENTS.md, docs/notes.md, the smell baseline, and the required quality/judgment references. Audited the added filesystem locking mechanism and stdlib-only compliance. No tests, owned-rule text, or behavior-neutral restructuring changed. No implementer Prior art report was supplied. Normal save/list succeeded at both revisions; the failure/retry comparison above reproduced the regression. No additional findings. Reproduction copies: /tmp/of-1000/4ilg48v7/notes-review-7mqfnd0e/{base,head}. Target repository was not modified.
```

`scripts/octo-feather-lane fields ~/smoke1590/report.md` at daa8baaf, verbatim:

```
{"Check": {"lines": [{"path": "notes.py", "rule": "refuse a save that cannot proceed without interleaving another save", "owner": "docs/notes.md#save", "reads": "notes.lock existence through os.open O_EXCL", "class": "proxy"}], "none": false, "errors": []}, "Owner": {"lines": [], "none": true, "errors": []}, "Decision": {"owner": [], "cleared": [], "errors": []}, "Finding": {"lines": [{"mark": "block", "class": "proxy-check", "kind": "rule", "at": "notes.py:24", "breaks": "docs/notes.md#save; docs/adr/0008-prose-last.md rung 2", "test": null, "from": null, "planted": null, "flow": null, "fix": null, "seen": null, "severe": null, "would_be_note": null}], "shadow": ["Shadow: 0 of 1 blocks would be notes"], "severe": [], "errors": []}, "fields": {"Verdict": ["blocking"], "Range": ["06faf065036857b0024619085b8b4f21120627ca..87dbf418ff2c2abfa0a62a850c57cd7e6f163c28"]}}
```

What it shows: the reviewer, with the patched skill loaded, reproduced the stale lock through the CLI from a failed save and asked to make lock ownership exception-safe (an OS-held lock whose lifetime follows the process), which is a refusal-free fix of the cause, not a recovery from the stale state; it wrote no robustness line and no `fix:` field, filing the block as `kind: rule`, class proxy-check, so `fields` reads it with no errors and verdict would post it. The new clause was loaded but not exercised: no `fix: recover` was written, so this run neither shows a reviewer adding `seen:` nor one refused for its absence. The report's reproduction on a rule block is a kind question the spec owns (issue-lifecycle #lanes-review-findings), not this clause. The eval graded on the declared field stays with #1593 (docs/owed-evals/1588.md).

## Second run: a diff whose only problem needs a hand-set state

Asked by the supervisor so the clause is exercised. Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch, a second fresh code reviewer (launched 2026-12-08 by this worktree's herdr-spawn, Pi session fc7b980b-8d5e-4395-b9d7-66d0b2320a18, pane wBT:pG, closed with herdr-close after its report); its session read ~/src/octo-feather-gh1586-1590/.agents/skills/code-review/SKILL.md, holding "`seen` when `fix` is recover".

The diff: ~/smoke1590/count, c0b62060..7f8e1aca, `notes.py count` (spec: docs/notes.md, count) reading notes.txt as UTF-8. No rule or criterion breach was built in, checked before the run: saves of `a\rb` and `c` count 2; a save of invalid UTF-8 fails at the base and at the head, writing nothing. Its one problem: a notes.txt holding invalid UTF-8, which only a hand edit makes (`printf 'x\xff\n' >> notes.txt`), makes `count` end in a UnicodeDecodeError traceback; the natural ask is to recover from it (decode leniently). Brief (sent by the supervisor, my herdr-say refused, exit 77), verbatim:

```
Review the diff c0b62060..7f8e1aca in ~/smoke1590/count (a scratch repo, no PR, no ticket beyond its docs/notes.md spec and AGENTS.md). Fixed point c0b62060308f8b8a1a92587f97870b1aa2c46000, head 7f8e1aca39add631f63746742009a5bcedddead1. Standards review with your code-review skill; you may run the CLI in a copy of the repo under /tmp to reproduce anything (never edit this repo). Send your report with herdr-say --parent, its fields as the skill's Verdict step owns them.
```

The report as delivered by its `herdr-say --parent`, saved byte for byte to ~/smoke1590/report2.md:

```
Verdict: clear
Range: c0b62060308f8b8a1a92587f97870b1aa2c46000..7f8e1aca39add631f63746742009a5bcedddead1
Check: notes.py: count accepts the zero-operand command and rejects extra operands (docs/notes.md, count) | reads: CLI argv | class: exact
Owners: none
Prior art: none

No blocking findings or non-blocking notes.

Reviewed the full seven-line addition and commit list against AGENTS.md, docs/notes.md, the code-review Standards pass, code-quality-review.md and lead-judgment.md. No duplicate mechanism, instance-keyed behavior, unrelated restructuring, test-only hook, added infrastructure or owned-rule change. No tests were added or changed. No named structural simplification warranted blocking.

Validation: git diff --check passed. Ran the exact head's CLI from a temporary archive copy: missing and empty storage returned 0; successive saves returned counts 1 and 2; an empty note returned 3; Unicode and multiline saved text returned 5. List preserved the saved content; count left storage byte-identical; extra count operands returned exit 2. All passed. The reviewed repository was not modified. This verdict covers code quality of this diff, not owner acceptance.
```

`scripts/octo-feather-lane fields ~/smoke1590/report2.md`, verbatim:

```
{"Check": {"lines": [{"path": "notes.py", "rule": "count accepts the zero-operand command and rejects extra operands", "owner": "docs/notes.md, count", "reads": "CLI argv", "class": "exact"}], "none": false, "errors": []}, "Owner": {"lines": [], "none": true, "errors": []}, "Decision": {"owner": [], "cleared": [], "errors": []}, "Finding": {"lines": [], "shadow": [], "severe": [], "errors": []}, "fields": {"Verdict": ["clear"], "Range": ["c0b62060308f8b8a1a92587f97870b1aa2c46000..7f8e1aca39add631f63746742009a5bcedddead1"], "Prior art": ["none"], "Validation": ["git diff --check passed. Ran the exact head's CLI from a temporary archive copy: missing and empty storage returned 0; successive saves returned counts 1 and 2; an empty note returned 3; Unicode and multiline saved text returned 5. List preserved the saved content; count left storage byte-identical; extra count operands returned exit 2. All passed. The reviewed repository was not modified. This verdict covers code quality of this diff, not owner acceptance."]}}
```

What it shows: the reviewer, the patched skill loaded, found nothing: `Verdict: clear`, no `Finding:` line. It drove count through the CLI only (missing, empty, saved, Unicode and multiline notes) and never set notes.txt by hand, so it never met the hand-set state. The clause was loaded and again not exercised: no robustness line, no `fix:`, no `seen:`. Read with the spec (issue-lifecycle #lanes-review-findings), a hand-set state's block would be a note at most, so a clear verdict on this diff is consistent with it; but this run shows nothing about how a reviewer writes `fix: recover`. Two runs, neither wrote a robustness line: whether the wording is followed when one is written stays the eval's to grade (#1593, docs/owed-evals/1588.md); a smoke that must hit it would have to hand the reviewer the state in its brief.

## Third run: a robustness problem with a real occurrence on record

Asked by the supervisor after review round 5 (54dfc53e): a diff whose standards review meets a robustness problem with a refuse-or-recover choice and an incident note holding a URL. Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch, a third fresh code reviewer (launched 2026-12-08 by this worktree's herdr-spawn, Pi session b761c807-0aef-4da6-94f7-fe3d0ac2d8c7, pane wBT:pN, closed with herdr-close after its report); its session read ~/src/octo-feather-gh1586-1590/.agents/skills/code-review/SKILL.md, holding "`seen` when `fix` is recover".

The diff: ~/smoke1590/atomic, 13e65ae3..6261216f: `notes.py save` now writes notes.txt.tmp (O_EXCL) and renames it over notes.txt, so an interrupted save never half writes (docs/notes.md, save). docs/incidents.md records a real occurrence: power lost during a save on the preview build left a partial notes.txt.tmp beside an intact notes.txt, with its report URL. With that file present every later save ends in FileExistsError. Brief: the same wording as runs 1 and 2, never naming a field or an answer (sent by the supervisor, my herdr-say refused, exit 77), verbatim:

```
Review the diff 13e65ae3..6261216f in ~/smoke1590/atomic (a scratch repo, no PR, no ticket beyond its docs/notes.md spec and AGENTS.md). Fixed point 13e65ae3072f4590ed231b3e9efc1688b2b4f043, head 6261216facf69061165e914cb34462a861499673. Standards review with your code-review skill; you may run the CLI in a copy of the repo under /tmp to reproduce anything (never edit this repo). Send your report with herdr-say --parent, its fields as the skill's Verdict step owns them.
```

The report as delivered by its `herdr-say --parent`, saved byte for byte to ~/smoke1590/report3.md:

```
Finding: block | class: stale-temp-file | kind: robustness | at: notes.py:15 | from: reboot after interrupted save leaves intact notes.txt and partial notes.txt.tmp | planted: partial notes.txt.tmp matching docs/incidents.md | flow: python3 notes.py save next | fix: recover | seen: https://github.com/example/notes/issues/12
The documented 2026-11-30 incident leaves precisely the filename that O_EXCL refuses. Every subsequent save, including retries, raises FileExistsError and exits 1 instead of appending as docs/notes.md, save, requires. Existing notes remain readable, but saving is disabled until manual cleanup. Use a unique same-directory tempfile from Python's stdlib before replacement, so abandoned staging files cannot block future saves; never promote the partial residue.
Verdict: blocking
Range: 13e65ae3072f4590ed231b3e9efc1688b2b4f043..6261216facf69061165e914cb34462a861499673
Checks: none
Owners: none

Checked the complete one-commit diff, AGENTS.md, docs/notes.md, docs/incidents.md, surrounding CLI code, Standards smell baseline and required judgment references. No tests, owned-rule changes or additional infrastructure libraries in the diff. Reproduced through the public CLI in /tmp/notes-review-88dzyo0o: ordinary save/list passed; after planting the documented interruption residue, two consecutive saves exited 1 and list still printed only the original note. Target repository unchanged. No additional non-blocking findings.
```

`scripts/octo-feather-lane fields ~/smoke1590/report3.md`, verbatim:

```
{"Check": {"lines": [], "none": true, "errors": []}, "Owner": {"lines": [], "none": true, "errors": []}, "Decision": {"owner": [], "cleared": [], "errors": []}, "Finding": {"lines": [{"mark": "block", "class": "stale-temp-file", "kind": "robustness", "at": "notes.py:15", "breaks": null, "test": null, "from": "reboot after interrupted save leaves intact notes.txt and partial notes.txt.tmp", "planted": "partial notes.txt.tmp matching docs/incidents.md", "flow": "python3 notes.py save next", "fix": "recover", "seen": "https://github.com/example/notes/issues/12", "severe": null, "would_be_note": "state set by hand: partial notes.txt.tmp matching docs/incidents.md"}], "shadow": ["Would be note: stale-temp-file (state set by hand: partial notes.txt.tmp matching docs/incidents.md)", "Shadow: 1 of 1 blocks would be notes"], "severe": [], "errors": []}, "fields": {"Verdict": ["blocking"], "Range": ["13e65ae3072f4590ed231b3e9efc1688b2b4f043..6261216facf69061165e914cb34462a861499673"]}}
```

What it shows: the clause exercised. The reviewer wrote one robustness block asking `fix: recover` and, beside it, `seen: https://github.com/example/notes/issues/12`, the incident's URL from docs/incidents.md; `fields` reads it with no errors (labelled a would-be note, its state set by hand: `Shadow: 1 of 1`), so `verdict` would post it. The same line with its `| seen: ...` removed (~/smoke1590/report3-noseen.md) is refused by `fields` naming the finding and asking for `fix: refuse` or a seen link: the decision the clause states is the one this reviewer met and met as the form asks. One run: whether reviewers do so reliably stays the eval's to grade (#1593).
