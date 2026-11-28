# Launch cost of scripts/octo-feather-lane: main, split, split+#1335 (#1334, director's additions)

Commands, from the kit root (launch.py's docstring says how each number is taken):

    T="main=<clone at f7f16367> split=. split+1335=<clone at 1ed7fea6>"
    python3 evidence/gh1274-split/covers/launch.py launches $T --n 20
    IDS="tests/gate/kit/test_lane_review_resolution.py tests/gate/kit/test_lane_reflect.py \
      tests/gate/kit/test_lane_merge_order.py tests/gate/test_gate.py::test_script[tests/check-templates.sh] \
      tests/gate/kit/test_lane_tickets.py"
    python3 evidence/gh1274-split/covers/launch.py counts --tree main=... --tree split=. --tree split+1335=... $IDS
    python3 evidence/gh1274-split/covers/launch.py cpu --tree main=... --tree split=. --tree split+1335=... --runs 3 $IDS

The three trees:
- main: a scratch clone at f7f16367.
- split: this branch, whose scripts/ are the gh1274 tip babd1510.
- split+1335: a scratch clone at 1ed7fea6, branch gh1274-1335, which moves merge_ask.py's shared helpers out.

Harness smoke first (fields -, 3 launches per tree), then the full runs below.

Summary:
- #1335 for the four groups that stop loading merge_ask.py. Median CPU per launch, split to split+1335:

  | command | split ms | split+1335 ms |
  |---|---|---|
  | review fields - | 131 | 94 |
  | review verdict refusal | 133 | 104 |
  | tickets | 137 | 92 |
  | report | 129 | 97 |
  | reflect refusal | 140 | 98 |

  That is 29 to 45 ms less a launch, a fifth to a third. seam 1 goes 130 to 81 ms too. merge-ask, which still loads
  merge_ask.py, stays the same (119 to 126 ms). Main for reference: 216 to 264 ms. Floor `python3 -c pass`: 22 ms.
- Help: --help 237 (main), 320 (split), 257 ms (split+1335); no argument 246, 280, 265 ms.
- Launches per test, counted once per invocation by strace itself (-c -P on the kit's script; the earlier regex
  count also took the python3 shebang exec and test_lane_tickets' fixture stub named scripts/octo-feather-lane):
  test_lane_tickets 65, test_lane_reflect 35, test_lane_review_resolution 17, test_lane_merge_order 6,
  check-templates 0. The counts are identical on all three trees.
- The five tests' CPU, mean of 3 interleaved runs:
  - test_lane_tickets 43.8 / 39.2 / 37.9 s (main / split / split+1335).
  - test_lane_reflect 23.0 / 20.6 / 18.6 s.
  - test_lane_review_resolution 10.4 / 9.0 / 9.3 s.
  - test_lane_merge_order 7.1 / 6.9 / 7.2 s.
  - check-templates 7.9 / 8.1 / 8.8 s, though it launches nothing.
  - Run-to-run spread is 2 to 9 s on the big files, so split against split+1335 is within noise here. The launch
    saving predicts about 65 x 40 ms = 2.6 s for tickets and 35 x 40 ms = 1.4 s for reflect.
- Box load (1-minute average) was 11 to 27 on 8 cores during these runs. The runs are interleaved, but p90s and the
  test CPU are noisy.

## Per launch (20 each, interleaved, tree order rotating)

Trees: main f7f163676186 (/tmp/gh1274/main-tree), split 41bf29d01a0a (/home/exedev/src/octo-feather-gh1274-1334), split+1335 1ed7fea6c91f (/tmp/gh1274/t1335). 20 launches per command and tree, interleaved (tree order rotating by round). Interpreter: Python 3.12.3 (/usr/bin/env).
Box load average (1 min) over the run: start 18.6, median 19.8, max 27.3, end 22.1.

| command | tree | exit | CPU median ms | CPU p90 ms | wall median ms | wall p90 ms |
|---|---|---|---|---|---|---|
| --help | main | 64 | 237 | 484 | 291 | 618 |
| --help | split | 64 | 320 | 471 | 353 | 623 |
| --help | split+1335 | 64 | 257 | 464 | 306 | 490 |
| no argument | main | 64 | 246 | 477 | 282 | 563 |
| no argument | split | 64 | 280 | 473 | 309 | 491 |
| no argument | split+1335 | 64 | 265 | 350 | 289 | 464 |
| fields - (review: a 4-line report on stdin) | main | 0 | 216 | 362 | 238 | 432 |
| fields - (review: a 4-line report on stdin) | split | 0 | 131 | 361 | 153 | 411 |
| fields - (review: a 4-line report on stdin) | split+1335 | 0 | 94 | 219 | 100 | 329 |
| verdict x (review: usage refusal) | main | 1 | 237 | 447 | 266 | 624 |
| verdict x (review: usage refusal) | split | 1 | 133 | 309 | 148 | 329 |
| verdict x (review: usage refusal) | split+1335 | 1 | 104 | 252 | 114 | 287 |
| tickets 1 (no spec dir: refused after parsing) | main | 2 | 247 | 410 | 304 | 544 |
| tickets 1 (no spec dir: refused after parsing) | split | 2 | 137 | 269 | 167 | 345 |
| tickets 1 (no spec dir: refused after parsing) | split+1335 | 2 | 92 | 218 | 134 | 233 |
| report (offline: scratch state, gh refusing) | main | 0 | 264 | 472 | 289 | 556 |
| report (offline: scratch state, gh refusing) | split | 0 | 129 | 281 | 154 | 358 |
| report (offline: scratch state, gh refusing) | split+1335 | 0 | 97 | 154 | 111 | 243 |
| reflect x (no such open lane: refused) | main | 1 | 232 | 433 | 289 | 479 |
| reflect x (no such open lane: refused) | split | 1 | 140 | 301 | 158 | 344 |
| reflect x (no such open lane: refused) | split+1335 | 1 | 98 | 183 | 128 | 214 |
| seam 1 (usage refusal) | main | 2 | 235 | 455 | 272 | 468 |
| seam 1 (usage refusal) | split | 2 | 130 | 262 | 154 | 319 |
| seam 1 (usage refusal) | split+1335 | 2 | 81 | 105 | 89 | 177 |
| merge-ask abc (refusal; loads merge_ask.py on every tree) | main | 1 | 217 | 434 | 246 | 526 |
| merge-ask abc (refusal; loads merge_ask.py on every tree) | split | 1 | 119 | 213 | 139 | 274 |
| merge-ask abc (refusal; loads merge_ask.py on every tree) | split+1335 | 1 | 126 | 185 | 133 | 198 |
| python3 -c pass (floor) | - | 0 | 22 | 54 | 28 | 71 |

## Launches per test (strace -f -c -U calls -P <tree>/scripts/octo-feather-lane -e trace=execve --status=successful, one just test per test file)

| test | main launches (just test exit) | split launches (just test exit) | split+1335 launches (just test exit) |
|---|---|---|---|
| tests/gate/kit/test_lane_review_resolution.py | 17 (0) | 17 (0) | 17 (0) |
| tests/gate/kit/test_lane_reflect.py | 35 (0) | 35 (0) | 35 (0) |
| tests/gate/kit/test_lane_merge_order.py | 6 (0) | 6 (0) | 6 (0) |
| tests/gate/test_gate.py::test_script[tests/check-templates.sh] | 0 (0) | 0 (0) | 0 (0) |
| tests/gate/kit/test_lane_tickets.py | 65 (0) | 65 (0) | 65 (0) |

## The five tests' CPU (cpu_s per item from the junit report, validated; 3 runs per tree, rotating)

Box load average (1 min) before the timed runs: 11.2

| test file | main CPU s (runs), mean | split CPU s (runs), mean | split+1335 CPU s (runs), mean |
|---|---|---|---|
| tests/check-templates.sh | 8.3 7.4 7.8, 7.9 | 7.3 7.7 9.3, 8.1 | 9.6 8.8 7.9, 8.8 |
| tests/gate/kit/test_lane_merge_order.py | 7.3 6.7 7.4, 7.1 | 6.0 6.7 8.2, 6.9 | 7.5 7.5 6.5, 7.2 |
| tests/gate/kit/test_lane_reflect.py | 24.8 23.5 20.6, 23.0 | 17.7 20.2 23.9, 20.6 | 20.1 17.8 18.0, 18.6 |
| tests/gate/kit/test_lane_review_resolution.py | 10.9 9.7 10.6, 10.4 | 8.2 8.7 10.1, 9.0 | 10.0 9.4 8.5, 9.3 |
| tests/gate/kit/test_lane_tickets.py | 46.4 39.0 45.9, 43.8 | 35.3 37.7 44.5, 39.2 | 40.5 39.0 34.3, 37.9 |

Box load average (1 min) after the timed runs: 22.1

main: whole `just test` run CPU s 114.7 101.6 109.6; wall s 33 30 28 (wall includes waiting for a fast-run turn)

split: whole `just test` run CPU s 88.8 97.0 112.5; wall s 25 27 34 (wall includes waiting for a fast-run turn)

split+1335: whole `just test` run CPU s 109.6 97.2 93.5; wall s 26 25 26 (wall includes waiting for a fast-run turn)
