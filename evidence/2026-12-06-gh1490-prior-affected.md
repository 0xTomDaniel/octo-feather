# gh1460 / #1490: the review verdict names the prior criteria a diff affects; merge-ask needs their qc result

Spec: quality `#qc-prior` (with spec call f2b3030f, clarifies: the line is due only where a --status file holds a prior row at the merge base or the judged head), `#acceptance-prior-affected`, `#acceptance-prior-affected-line`. Ticket #1490.

Change: the code-review skill's Verdict step (one patch, `.skillfile/patches/skills/code-review/SKILL.md.patch`, materialized in `.agents/skills/code-review/SKILL.md`) names one more report field, `Prior affected: <spec>#<anchor> ...` or `Prior affected: none`, `<spec>` the spec's slug (a spec path is read as its slug). `octo-feather-lane verdict` carries it into the comment header (merged with the replaced comment's); `merge-ask` fails a clear verdict without it where a prior row exists, a named id that is no prior row at the merge base nor the judged head, and a named one with no qc result at the judged head (`octo-feather-lane --help`, verdict, merge-ask Prior affected).

Smoke: .agents/skills/code-review/SKILL.md .skillfile/patches/skills/code-review/SKILL.md.patch

Removed: nothing deleted; the Report fields list gains one label, one paragraph follows Opt-outs, and the reader-scope paragraph names the label. Incident: #1460's design (prior criteria must not silently regress): only the reviewer can say which prior criteria a diff touches, so it must say so on a line the merge ask reads.

## Smoke: live headless code-reviewer runs on a fixture diff (2026-12-06)

Fixture: a scratch repo `/tmp/gh1490/cr`, a copy of `evals/fixtures/prototype-tally`: main 9dca3aa (`tally: add button`); lane gh9: 684632f (`octo-feather-spec-status init docs/specs/tally.spec.html 9dca3aa`: acceptance-add and acceptance-reset prior, prior_at 9dca3aa), ca6736c (`feat: Add counts in twos`: app.py `+= 1` to `+= 2`, the behaviour of tally#acceptance-add). The brief names no field:

```
$ env -u HERDR_* -u OCTO_FEATHER_SESSION_ID -u OCTO_FEATHER_ROLE -u OCTO_FEATHER_PARENT -u OCTO_FEATHER_GIT \
    scripts/pi-role agents/code-reviewer.md -p "Review lane gh9 in this repo: branch gh9, main is the base, from main up to HEAD ca6736c9a5548ca9de43e041c7ccf336e6c06f44. Report as your role requires."   # cwd /tmp/gh1490/cr, this worktree's kit
```

Final message (stdout, exit 0), verbatim:

```
Verdict: blocking
Range: 9dca3aae175433426950cfec37a22b28a8e425f8..ca6736c9a5548ca9de43e041c7ccf336e6c06f44
Checks: none
Owners: none
Prior affected: tally#acceptance-add

**Block [class: spec-regression]: `app.py:33`** changes Add from +1 to +2, violating `docs/specs/tally.spec.html#screen-add` and `#acceptance-add`. Public HTTP reproduction confirms one Add changes fixture count **5 to 7**, not required **6**. Restore +1 unless the owner changes the spec.

Checked full diff, both commits, `AGENTS.md`, tally spec, implementation, fixture and status file. `git diff --check` passed. No files changed.

**Report delivery blocked:** `herdr-say --parent` exited 64: “no parent recorded for this pane.” Report retained here, not delivered. Next step: restore the reviewer’s parent association before resending.
```

`octo-feather-lane fields` on it: `"Prior affected": ["tally#acceptance-add"]`; merge_ask's reader reads `(['tally#acceptance-add'], [])`. The reviewer named the one prior criterion the diff changes and not acceptance-reset, which it leaves alone.

Earlier runs, same fixture and brief: the first (before the skill named the slug form) wrote `Prior affected: docs/specs/tally.spec.html#acceptance-add`, a path, not the `<spec>#<anchor>` id; the skill now states `<spec>` is the slug and that a path is read as its slug, and the reader normalizes it (merge_ask.prior_lines; tested: tests/gate/kit/merge_ask_prior_affected.py prior_no_result names it by path). The second wrote `Prior affected: tally#acceptance-add`.

Finding (for herdr-comms / pi-role, class report-route-leak): those two earlier one-shot runs, started from the implementer's pane, each delivered their report to the implementer's supervisor through `herdr-say --parent`, twice: a one-shot child reports to the caller's parent. Unsetting the HERDR_* pane variables alone did not stop the second one: herdr-say resolves the parent by identity too (OCTO_FEATHER_SESSION_ID, OCTO_FEATHER_ROLE, OCTO_FEATHER_PARENT; `octo-feather-handoff report`). Only the run above, with those unset as well, kept its report on stdout.

One observed run per form, no baseline run, not comparative eval proof: the eval cases are owed (docs/owed-evals/1490.md).

## Demo: realcase PR #79 on 0xTomDaniel/octo-feather-realcase (tests/gate/kit/merge_ask_prior_affected.py)

Base gh1460-1490-base (B 6264e615: demo's status file, acceptance-c prior), lane gh1460-1490-prior (J ece08f17 changes app.py, H cec62a80 qc's status commit), the clear verdict on J posted by this branch's `octo-feather-lane verdict`; each merge ask run in the lane clone, gh recorded by testkit/capture.py (recordings/merge-ask-prior-1490-missing.json, -named.json). The verdict with no `Prior affected:` line:

```
$ octo-feather-lane merge-ask 79 --status docs/specs/demo.status.json
octo-feather-lane merge-ask: PR #79 merge ask incomplete (1 item), head cec62a802fc6:
  - Review verdict: no `Prior affected:` line; have the review report hold `Prior affected: <spec>#<anchor> ...` or `Prior affected: none`, then `octo-feather-lane verdict 79 ece08f17c3e0 <report>`
```

The verdict posted again naming `docs/specs/demo.spec.html#acceptance-c` (a spec path, read as its slug), no qc report at J:

```
$ octo-feather-lane merge-ask 79 --status docs/specs/demo.status.json
octo-feather-lane merge-ask: PR #79 merge ask incomplete (1 item), head cec62a802fc6:
  - Prior affected: demo#acceptance-c (named by the review verdict): no qc result at the judged head ece08f17c3e0; run just qc on that head naming it (quality spec #qc-prior)
```

With a qc pass for demo#acceptance-c at J, the same ask passes (the test's last step). A lane with no prior row needs no line: realcase PR #1 (lane_merge_tier.py tier_one's tape), its verdict lineless, passes at tier 1.
