# The final move of lane gh1274 (#1336): the split rerun on main f29ec6a3

The owner's go: #1274 comment 7297605827. The split is rerun by the codemod on the new main, never rebased by hand
(owner ruling 2026-11-28 #1274). Commits on branch gh1336 (from gh1274 2ad76280), in order:

| commit | what |
|---|---|
| 013dc9fa | M, the merge of main f29ec6a3 into the lane: the codemod's input tree |
| d5b4bcd8 | the help pin (tests/gate/kit/lane_start.py help_), green on M: the codemod's input is this commit |
| 6f99336f | the codemod's own change (split.py, tables.py) and its checks (check.py, probe.py, prove.py), pin/ retaken |
| 77ee8079 | the split commit: the codemod's outputs on d5b4bcd8, unedited, and retarget.py's |
| 70215074 | covers.py regen on the split commit (qc.toml, measure-77ee80798f91.json) |
| 75d97c52 | this record and final-move-cost.md (first cut) |
| 19fbc7cf | the codemod's subtraction: DOC_LINES the one doc-reader table, the dead help_doc() rewrite path gone (outputs identical) |
| (next) | counts.md rerun, final-move-cost.md with the pins' count, this record |

The gh1274 tip, 2ad76280, is this branch's base: merging it is a no-op (`git merge gh1274`: Already up to date).

## Input M (013dc9fa)

`git merge f29ec6a3`, then mechanically: every file the codemod writes taken from main exactly
(scripts/octo-feather-lane, post_merge.py, merge_ask.py, start_lane.py, .basedpyright/baseline.json; qc.toml as main
has it), the codemod's new modules removed (lane_cli, lane_ticketing, lane_reporting, lane_review, lane_reflection,
pi_sessions, ci_start), the 6 retargeted parity cases (lane-archive, -ci-start, -done, -intake, -report, -spend) as
main has them; justfile and pyproject.toml main's with #1338's hunks reapplied (`git apply` of
`git diff 58c9c8d4 e0ec978d -- justfile pyproject.toml`: check-lane-dispatch recipe, GATE_RECIPES, extend-include),
so the codemod's own edits are gone. The lane's 7 retired parity cases (lane-judge x6, lane-tickets) stay retired:
they were retired for a clean old run red before the split (commits 8b82a09d, fcd3cab2), lane work, not the
codemod's. `git diff --name-status f29ec6a3 013dc9fa`: justfile, pyproject.toml, scripts/check-lane-dispatch,
scripts/check_rules.py, tests/gate/kit/test_check_lane_dispatch.py, the 7 retired cases, evidence/ only.

check-lane-dispatch fails on M by design (the hub is unsplit there); it passes on the split commit.

### The one resolution: scripts/check_rules.py

The real lane-vs-main conflict, in the module docstring: main's #1353 change rewrote the check-refs binary-file
sentence (lines 42 to 44: "a finding in every scan, a retired word refused by name whatever the file's bytes
(#1117)"); the lane's #1338 added the `check_lane_dispatch(root) -> Report` entry right after the old sentence.
Kept both: main's three lines, then the lane's entry unchanged. The code hunks merged clean (main's check_refs
body, the lane's check_lane_dispatch). `git diff e0ec978d 013dc9fa -- scripts/check_rules.py` is exactly main's
change.

## The help pin (d5b4bcd8)

Seam: rule `scripts/octo-feather-lane`, recorded on #1336 (issuecomment-7301372468) before the test. help_ in
tests/gate/kit/lane_start.py also runs `--help` and no arguments: exit 64, empty stdout, stderr's header first, its
footer last, each of the 23 commands' usage line (known-good literals). Green on M (`just test
tests/gate/kit/test_lane_start.py -k help`); part of the input tree, so check.py --input d5b4bcd8 proves the split
edits no test.

## What is new since the pilot, and where the codemod put it

Hub defs main added (f7f16367..f29ec6a3; the hub +194 -32 lines):

| def | went to | by |
|---|---|---|
| cmd_digest, cmd_veto | merge_digest.py | table (shaper decision 1, option A: merge_digest.py the digest group's own module, as merge_ask.py is merge-ask's) |
| merge_digest_due | post_merge.py | table (it calls tell_director and show_line; its `import merge_digest` stays where the call is) |
| relays_of, cmd_relay | post_merge.py | table: relay is post_merge's group (its DOCLINE); without the entry the rule placed director_only first and then took cmd_relay to lane_cli through it |
| director_only | lane_cli.py | the design's rule: serves merge_digest and post_merge (relay, digest, veto), reads no kit module |
| help_text | retired | tables.py RETIRED, with the hub's docstring: the help is lane_cli.help_doc |

Hub defs main changed, placed as the pilot placed them: reflect_lane, reflect_director (lane_reflection),
workflow_jobs (ci_start), merge_allowed, cmd_merge (post_merge); COMMANDS and main are the dispatcher's, written by
the codemod (digest and veto routed to merge_digest, as merge-ask to merge_ask).

Outside the hub, main's new code the codemod does not move, so untouched: scripts/merge_digest.py (apart from the
moved defs appended and its HELP rewrite below), scripts/lane_brake.py, start_lane.py's top-level imports of both
(main's), post_merge.py's parity pass, slot_queue.py's self-queue.

### The help (shaper decision 1, option A; decision 2: run time)

- merge_digest.HELP, a plain str literal whose one reader was the hub's help_text (the codemod refuses if anything
  else in scripts/ reads it, or if it is not a plain triple-quoted literal), is rewritten to the dict-of-chunks form
  the other modules use, `{"digest": the str + "\n"}` (help_text joined it with a blank line after), a printed
  rewrite (rewrite-table.txt line 14). Its chunk joins lane_cli.HELP_ORDER before the footer.
- lane_cli.help_doc(modules) reads each HELP from source by ast at run time, never imported, and refuses, naming the
  module and the chunk: a HELP not one plain literal dict of str; a chunk HELP_ORDER names that its module lacks; a
  chunk of a command module (the dispatcher passes COMMANDS' modules) HELP_ORDER does not list. The dispatcher
  catches only help_doc's refusal (exit 1, `octo-feather-lane: help: ...`); a command's Refuse is caught as the hub's
  main() catches it (Refuse and post_merge.Refused), unchanged. Proved on a scratch copy of the split scripts, one
  defect each: exit 1 with `help: merge_digest.py HELP is not one plain literal dict of str chunks`, `help:
  HELP_ORDER names chunk digests of merge_digest.py, which its HELP lacks`, `help: merge_digest.py HELP chunk extra
  is not in lane_cli.HELP_ORDER`.

### (a) cmd_start -h reads its own chunk

The hub's cmd_start sliced its docstring from `  octo-feather-lane start ` to `\nOne subcommand per function`; the
pilot read that slice from help_doc(). help_doc() now holds the digest chunk between start and the footer, so the
same slice would take it in. tables.py DOC_LINES rewrites the two lines, exact: `doc = __doc__ or ""` -> `doc =
HELP["start"]`, the slice's print -> `print(doc.rstrip())` (start_lane.py's own chunk, the same text: the chunk runs
to the footer). probe.py compares the two as the text the lines print; `start -h` byte-identical to main's.

### (b) `import M` in a def moved into M

One general rule: a def moved into module M that imports M itself (`import M` inside it) has that line dropped (an
empty line, printed as `self-import dropped`) and its M.X read as X, as the hub's top-level `import M` reads were in
the pilot. It applies to cmd_digest, cmd_veto (merge_digest) and cmd_start (`import start_lane`).

## Commands that now read merge_digest.py (covers)

- `digest`, `veto`: their module (loaded to run).
- `start`: start_lane.py imports merge_digest at its top (main's import), so loading start_lane loads it.
- `merge`: post_merge.merge_digest_due imports it where the call is (as in the hub).
- `--help`, no arguments: lane_cli.help_doc reads merge_digest.py's source by ast for its chunk, never imports it
  (the hub's help_text imported it); coverage.py does not see a source read, so a covers entry for the help must name
  scripts/merge_digest.py as declared, not from coverage.
- lazy check: start, digest and veto load post_merge and merge_ask through their modules' own top-level imports at
  main (start_lane -> merge_digest -> post_merge, merge_ask); check.py's lazy rule allows a command module's own
  top-level imports as BASE holds them (supervisor's answer, #1336).

## Results

- check.py --input d5b4bcd8 (base: the merge base with origin/main, f29ec6a3): all ok (check-output.txt): source
  (112 moved defs), names (1221 global reads), help (--help, no arguments, start -h byte-identical to pin/, retaken
  on main's hub), lazy (check-lane-dispatch ok; 23 commands; start, digest, veto with their modules' own imports at
  main), launch, baseline (ruff 1876 -> 1850, no rule rises but PLC0415 21 -> 31: the 14 call-site imports less 3
  self-imports dropped and 1 in the retired help_text; basedpyright 446 -> 446), tests (17 paths, all under
  tests/parity/).
- prove.py --base d5b4bcd8: 33 invocations, all same (prove-output.txt): every command with no arguments (digest
  and veto added), start -h, --help, no arguments, and the refusals (verdict, merge, merge-ask, fields, ticket,
  post-merge, digest, veto on bad input: the Refuse path, exit 1 or 2, unchanged).
- check-parity: ok (147 patches).
- Lever runs (GATE_WORKERS=4 tests/parity/lever.py CASE at 77ee8079): lane-archive, lane-ci-start, lane-done,
  lane-intake, lane-report, lane-spend: each `parity holds`, exit 0. lane-spend's known lever fault (#1343, #1378)
  did not show in this run.
- covers.py regen at 77ee8079 (its map: `just fast-map` at 77ee8079: 459 passed, 3 failed, written; the 3 are
  timing and CPU caps under coverage on a loaded box: test_start_relaunch::test_replace_none took 15.1 s against
  its 15 s, test_lane_post_merge_parity's due and told hit the pass's 1 s CPU cap; all pass outside coverage, and in
  `just fast` below): 94 covers lines changed; check against main f29ec6a3's declarations ok.
- final-move-cost.md (f29ec6a3 vs 19fbc7cf). Eval pins: the move turns 0 of the 4 pins stale. All 4 already exit
  77 (insufficient evidence) at main f29ec6a3, stale there through files the lane does not change (skill
  files, agents/director.md, agents/supervisor.md, scripts/pi-role); at the result they exit 77 the same, and none of the stale files they name
  is one the lane changed. Built criteria: 46 of the 96 with covers in main's qc.toml go stale through the move,
  by spec: issue-lifecycle 29 of 35, quality 9 of 26, comms 7 of 21, roles 1 of 5, skills 0 of 3, templates 0 of 6;
  by file (criteria reached, of them through that file alone): scripts/octo-feather-lane 38 (18), scripts/
  start_lane.py 11 (0), justfile 9 (8), scripts/merge_ask.py 9 (0), scripts/post_merge.py 3 (0). The criteria by
  name are listed there. Parity: 6 retargeted, 7 retired.
- counts.md rerun beside the pilot's (covers/counts.md; main f29ec6a3, split 77ee8079, the last 60 merged PRs
  #1016..#1359): (c'') median 48 (pilot 38), p90 76 (70), 2496 stale pairs (2134), 368 (15%) through lane-command
  files alone (247, 12%); (a) declared on main median 31.5 (23.5), (b) coverage on main 51.5 (43.5), (c) on the
  split 49.5 (43.5). The PR window moved (#962..#1313 to #1016..#1359) and every row rose; the split's
  order holds: (c'') below (b) by 3.5 at the median and by 257 pairs.
- `just fast` at 70215074: 482 passed.
- demo: `scripts/octo-feather-lane start -h` byte-identical to main's (check.py help, prove.py start -h).

## The refactoring playbook on this ticket (refactoring, tdd, codebase-design, python)

- Structure changed: the hub's code moved, unchanged but for the printed rewrites, into the modules the design
  names; new since the pilot: merge_digest.py holds the digest group, help_text retired, merge_digest's help a chunk
  of HELP_ORDER.
- The pin: d5b4bcd8 at the public CLI (the seam rule `scripts/octo-feather-lane`), known-good literals, green on M
  and on the split; plus pin/ (main's --help, no arguments, start -h, byte for byte).
- Equivalence: prove.py (33 invocations, the hub on d5b4bcd8 against the split, same stdout, stderr, exit),
  check.py's source, names, help, launch; the 6 lever runs; `just fast`.
- Subtraction (step 4): the pilot's generic `__doc__ -> help_doc()` path became dead once cmd_start read its own chunk;
  deleted with DOC_READERS (19fbc7cf), the codemod's outputs proved identical by a rerun on d5b4bcd8.
- Reader load: the 4 self-imports (`import M` inside M) gone, their M.X read as X; one doc-reader table, not two.
  Nothing reverted.
