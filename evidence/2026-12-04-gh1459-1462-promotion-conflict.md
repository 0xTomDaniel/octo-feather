# gh1459 #1462: promotion stops on a conflict, lane branch unchanged; renames, deletes, dependencies, interruption

Rule: prototyping #to-main-promote ("names every conflict"), #boundary-promotion; debate consensus point 5.

## Live demo (0xTomDaniel/octo-feather-realcase)

- spec/gh1459-conflict built with plain git by `octo-feather-prototype --help`'s layout (tests/gate/kit/testkit/prototype.py): seed 2247433, prototype 0931e20 (README.md gains a line; adds realcase/gh1459-conflict.txt), candidate d0300704, accepted there (Spec Chat Accept fixture in a scratch XDG_STATE_HOME, `octo-feather-accepted` exit 0).
- `octo-feather-spec-pr --notes notes.md`: every step ok, `strip: ok 15877b99abe6 removes candidate d0300704926f's change (2 files; ...)`, PR #67 opened, CI passed; `gh pr merge 67 --merge --match-head-commit 9e0ae473`: merge ac3e4b99.
- #68 moved main in both prototype files (README.md the same spot, realcase/gh1459-conflict.txt added with other text): merge 141af3f4. It also committed the demo's local Accept spool file by mistake; #69 removed it (merge d4ef4d7a), the two files as #68 left them.
- Fresh clone, `git switch -c gh1459-conflict-lane origin/main`, `scripts/octo-feather-lane promote gh1459-conflict`: exit 1, `octo-feather-lane promote: promoting gh1459-conflict conflicts in README.md, realcase/gh1459-conflict.txt; gh1459-conflict-lane unchanged`; HEAD d4ef4d7a and the sha256 of .git/index the same before and after, `git status --porcelain --untracked-files=all` empty.
- Recorded: testkit/recordings/prototype-conflict-realcase.bundle (incremental on prototype-realcase.bundle's main; main, tags conflict-accepted, -published, -merged, -advanced) and lane-promote-conflict-realcase.json (`gh pr view 67|68|69`, testkit/capture.py, scenario lane-promote-conflict-realcase).

## Fixes the tests found

- A conflicting file whose name holds a space was named as two (`lib/b, util.py`): `git merge-tree -z`.
- A refusal could rewrite the index (git status refreshing stale stat data): `git --no-optional-locks status`.

## Interruption

tests/gate/kit/prototype_promote.py promote_whole kills the command (SIGKILL) after each git call it makes, in a fresh clone each, then reruns: unchanged or promoted whole every time, the rerun promoted, the tree the clean run's.

A kill inside git's own final checkout (review gh1459 at 67f8b7c5, class partial-promotion) left HEAD old, a.txt with the prototype's text and git's index lock, and the rerun refused ("uncommitted changes"). Fixed: promote records the commit as a pending ref and the moving git's pid before the worktree moves, and a rerun finishes it only from exactly a state that move leaves; the conditions: `octo-feather-lane --help`, promote. The first fix compared worktree content only (review at ab77d79f: a staged edit whose worktree text was put back, and chmod +x, were lost on resume); it now compares the index entry for entry and each worktree entry by type, mode and content before any write.

The second fix still read one case wrongly (review at 0a2bd60c: a file replaced by a directory, killed mid-checkout, never resumed). It now applies the general rule, any state git's move between the two trees can leave, per path and per directory one tree alone has (`octo-feather-lane --help`, promote). promote_killed_transitions proves it over every transition kind in one prototype (modify, add, delete, rename, file to directory, directory to file, file to symlink, new symlink, mode change): killed while each written file is smudged, in a fresh clone each, the rerun resumes to the clean run's tree; a user's file inside the new directory refuses, lane unchanged. Red on the previous promote. Reviewers' repros /tmp/gh1459/repro-final2.py and repro-dirchange.py: normal cases resume, every user-change case refuses with index text and mode unchanged.

One state stays a refusal by design (supervisor's scope note on #1462): a file whose own write the kill cut cannot be told from a user's change, so the rerun refuses naming each such path (`a run killed partway left changes no move between the trees leaves: <paths>; nothing written`); both tests assert the named path for every refusal.

Director ruling 2026-12-06 (option b, after review at de0c5e60 found a one-tree directory replaced by a user file deleted by the resume): make loss impossible. Before every move (the first ff and the resume's reset), promote backs the index and worktree up into refs/octo-feather/promote-backup/<branch> (scratch index; tracked, untracked, and the ignored files the move can reach; other ignored content such as a .venv elsewhere is not taken), checks the backup holds everything the move would change, and prints the restore command; the expected-state check stays as the gate. Found on the way: git's own `merge --ff-only` deletes ignored files at added paths and inside retyped directories (scratch repo: add_f, add_l, add_d/ and d2f/s_* gone after a clean ff), so the first move needs the backup too. promote_backup_sweep: nine ignored strays (file, symlink, directory at an added path, in the removed directory, in the retyped one); killed after each of the promotion's 48 git calls, and after each of the resume's calls (with all strays: the state check refuses; with the strays git deletes: the resume ends promoted through its backup check and reset), each run followed by: every worktree and index entry is main's, the promotion's, a backup's or a stray as written; every stray in place or restored by the printed command. Red with the backup disabled. Reviewer repro repro-final5-extra.py: both user-replacement cases now refuse naming `new` as not in the backup, the file and symlink kept.

promote_killed_checkout proves it through the CLI: a smudge filter on a prototype file holds the checkout, the command's process group is SIGKILLed there. Each refuses with the lane byte-for-byte unchanged: a README edit; README staged with its worktree text put back (staged text kept); a.txt staged likewise (kept); a.txt made executable (0755 kept). Undone, the rerun is killed inside its own move; the next ends promoted whole, tree clean, no pending ref. Red on each earlier promote.

## Verify drives

- `verify-octo-feather drive lane-promote`: realcase, rerun, own-commit, conflict, not-found PASS.
