# gh1476: option-table parsing and --options JSON in one Python helper

Why: full-lane review of 386c250d, finding 3 (class shell-logic): the option-table parsing and the --options JSON of octo-feather-integrate and herdr-say were bash (AGENTS.md: logic, parsing and rules go in Python). Director: one Python helper both scripts call, CLIs unchanged, herdr-say byte-identity re-proven.

## What moved

- scripts/option_table.py: the only reader of a command's table (its `OPTIONS` entries and the two policies, still stated once in each script). `parse` returns the argv's items in order as NUL-terminated tokens (`o` option, `v` its value, `a` operand, `u` refused, `x` past an exit option, `e` end); `json` prints the --options line.
- The two scripts keep the table and a `case` over the items: each option's action, the refusal message and the exit codes they had. No loop over the table, no table reader, no JSON printer left in bash.
- scripts/eval_grading.py unchanged: it still reads only `--options`. Tried and dropped: its `operands()` parsing with the helper's `parse`. The import broke tests/qa-baseline.sh and tests/qa-kit-ref.sh (the judge never started: an older kit under test gets only the grading module and spec_anchors.py bound by scripts/octo-feather-qa, out of this ticket's scope), and the grader does not need the helper.

## --options: byte-identical to da7aaf02

`cmp` of `<tool> --options` at da7aaf02 and at this branch: no difference, both tools, exit 0.

## The parse: old vs new on every short argv

Harness: each script cut after its parse (`set -- ...` line), the rest replaced by a print of the operands and the option state (`bound`, `to_parent` for herdr-say; `opts` for integrate), `parked()` stubbed to a print; the da7aaf02 copy and this branch's copy run on every argv of length 0 to 3 over herdr-say tokens `-h --help --options --kind --artifact --timeout --parked --parent -- -x 5 0 w1:p1 hi "" - --full` and integrate tokens `--full --options -- -x 12 w1 "" - --fullx`. 6040 argvs, 0 differ in (exit, stdout, stderr).

## herdr-say output for every invocation the gate drives

Recorder and comparer as evidence/2026-12-04-gh1476-integrate-ran-repin.md, with a raw (unmasked) count added; herdr-say at da7aaf02 (sha e677123790e8) vs this branch's (sha bf4707b0f49b), each over `just test -k "not test_recipe"`.

Masked (the comparer's mask), calls matched as a multiset on (argv, exit, stdout, stderr):
- before 192 calls, after 195; 191 identical.
- The only differences: (a) `herdr-say --options` asked 9 times before, 12 after (the grader asks once per process), each time the same table bytes, exit 0; (b) one call whose caller's message (an argv, not herdr-say output) names a pid of 5 digits in one run and 7 in the other (the mask takes hex of 7 to 40 digits): `--timeout 20 zt1:p1 'post-merge gh12 PR #12 stopped: ... heavy run pid N ...'`, exit 0, empty stdout and stderr on both sides.
- So every call other than `--options`, 183 of 183 on each side, is identical in exit, stdout and stderr; 182 of them also in masked argv.
Raw (unmasked): 109 of the calls identical; the rest differ only in each run's own scratch paths, stamps, shas and pids.
Exits covered (before): 0 (156), 1 (9), 64 (4), 68 (6), 69 (1), 75 (3), 77 (10), 124 (3); after the same, 0 (159) with the 3 extra `--options`.

The gate items that failed in these two runs, besides the recorder's own: tests/languages.sh (the temporary `.impl` file, both runs); test_qc_open_record::test_watcher, tests/qa-baseline.sh, tests/qa-kit-ref.sh (both runs; the dropped grader import, above; green after it was dropped); test_lane_post_merge_parity::test_post_merge_pass_heavy_slot (after run only; green on rerun, a wall-cap timing flake).

## octo-feather-integrate

- The 5 argvs of test_integrate_parse_as_graded: green (the parse and the grader's statuses on them unchanged).
- `just test -k test_qa_grading`: 24 passed. `just test -k "qa-baseline or qa-kit-ref or test_qc_open_record or qa-ran or qa-sent"`: 9 passed.
