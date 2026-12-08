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
