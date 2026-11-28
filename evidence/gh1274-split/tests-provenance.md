# check.py's tests check: the codemod's input tree against its output (review round 8, instance-keyed-check)

The rule: check.py's docstring, `tests`. It compares the tree the codemod ran on (`--input REV`, default the merge
base with origin/main) with the working tree, staged, unstaged and untracked files alike, and names every path under
tests/ that differs outside tests/parity/. No commit message is read.

The codemod's input for this lane: f7f16367 (the merge base) carrying the lane's other change to tests/, #1338. That
is the tree #1336's rerun starts from: main with the lane's non-codemod work. Built here as a scratch commit (objects
only, no ref moved):

    git worktree add --detach /tmp/in1335 f7f16367
    cd /tmp/in1335 && git cherry-pick c1739ada cb60e8bf      # #1338 -> afd3b515 here

## On today's tree (gh1274-1335-ev)

    check.py --only tests                  # input f7f16367, which lacks #1338's test
    tests: FAIL: under tests/, outside tests/parity/, the working tree differs from the codemod's input f7f163676186: tests/gate/kit/test_check_lane_dispatch.py
    check.py --input afd3b515 --only tests # input carrying #1338
    tests: ok: 33 paths under tests/ differ from the codemod's input afd3b515e933, all under tests/parity/

The full run with --input afd3b515: check-output.txt, every check ok.

## On a scratch run of the codemod

In /tmp/in1335 (afd3b515), with this branch's evidence/gh1274-split copied in:

    python evidence/gh1274-split/split.py --no-baselines     # exit 0: the split written, nothing committed
    check.py --input afd3b515 --only tests
    tests: ok: 0 paths under tests/ differ from the codemod's input afd3b515e933, all under tests/parity/
    echo "# stray edit" >> tests/gate/kit/test_lane_report.py
    check.py --input afd3b515 --only tests                   # exit 1
    tests: FAIL: under tests/, outside tests/parity/, the working tree differs from the codemod's input afd3b515e933: tests/gate/kit/test_lane_report.py
    printf 'x\n' > tests/gate/kit/stray_new.py               # untracked
    check.py --input afd3b515 --only tests                   # exit 1
    tests: FAIL: under tests/, outside tests/parity/, the working tree differs from the codemod's input afd3b515e933: tests/gate/kit/stray_new.py, tests/gate/kit/test_lane_report.py
