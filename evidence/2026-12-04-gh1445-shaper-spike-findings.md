# gh1445: the shaper shows a spike's findings and writes what the owner agreed into the spec

Smoke: agents/shaper.md (step 6, Explore, a spike's or a throwaway's answer): `scripts/pi-role --json agents/shaper.md` from an empty dir launches it (model anthropic/claude-opus-5-5, thinking high, its skills unchanged); `scripts/check-roles` ok (9 role files); `scripts/check-evals` ok with evals/shaper-spike-findings (6 cases); the four lines it shows parse as field lines by `octo-feather-lane fields`, the parser field_lines grades with. No shaper model run: the director's go is pending for any model run.
Smoke: agents/prototyper.md (Messages to your parent, a spike's answer in the shaper's four lines): `scripts/pi-role --json agents/prototyper.md` launches it, skills unchanged; no model run (go pending).

Removed: nothing; the shaper's "take each message it sends you to the owner and the spec" gains the findings' form and when they reach the spec, and the prototyper's "as prototype captures it" gains a pointer to them.

Behaviour proof owed: evals/shaper-spike-findings (docs/owed-evals/1445.md), not run yet: eval runs wait for the director's go.
