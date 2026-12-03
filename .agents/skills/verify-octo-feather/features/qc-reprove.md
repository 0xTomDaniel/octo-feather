# qc-reprove

Criteria:

- [quality#acceptance-reprove-stale](../../../../docs/specs/quality.spec.html#acceptance-reprove-stale)
- [quality#acceptance-reprove-main](../../../../docs/specs/quality.spec.html#acceptance-reprove-main)
- [quality#acceptance-reprove-row](../../../../docs/specs/quality.spec.html#acceptance-reprove-row)
- [quality#acceptance-reprove-once](../../../../docs/specs/quality.spec.html#acceptance-reprove-once)

Drive criterion: `quality#acceptance-reprove-stale`
Drive criterion: `quality#acceptance-reprove-main`
Drive criterion: `quality#acceptance-reprove-row`
Drive criterion: `quality#acceptance-reprove-once`

## Sub-features

- `built` `just qc` on the scratch target's main, PR 5, naming acceptance-a and acceptance-b: both built by PR 5.
- `stale` a lane whose one commit changes src/a, acceptance-a's covered path: `just qc` with no id judges acceptance-a again at the lane head, its report marking it made stale by this lane with src/a; acceptance-b is not judged.
- `row` after `stale`, acceptance-a's row in the status file at the head that run left: built with PR 5, the PR that built it on main, naming the new record and the lane head.
- `main` a lane whose own commit changes only notes, then merges main, which changed src/b, acceptance-b's covered path: `just qc` with no id marks nothing made stale, judges nothing and writes no report.
- `shared` a lane whose one commit changes src/a and src/b, the covered paths of two criteria declaring one demo command: `just qc` with no id judges both from one run of that command.

## How to get to it (user POV)

- A supervisor runs `just qc docs/specs/<slug>.status.json... <PR> [<id>...]` on the lane's judged head (which status files: issue-lifecycle spec `#qc-interim`), naming the ids the lane builds, none when it builds none. `octo-feather-qc` with no arguments prints its usage, which owns which built criteria it finds made stale and how the report marks them.

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.
- Unprivileged nested user namespaces (`unshare -rm`): each demo runs in the qc sandbox.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather run qc-reprove` (or `drive qc-reprove` after `launch`). Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/qc-reprove/`.

The drive makes a scratch target on main: the kit's `tests/fixtures/spec-status/good/demo.spec.html` and its status file, `src/a` and `src/b`, a `qc.toml` declaring the contract's `qc_demo_pass` as the demo of acceptance-a (covers `src/a`) and of acceptance-b (covers `src/b`); scratch box state (`XDG_STATE_HOME` under the run state) and the stub classifier on the qc sandbox's PATH.

- **built** (`built`). In the target on main, run `just --justfile <kit>/justfile qc docs/specs/demo.status.json 5 acceptance-a acceptance-b`. Observe exit 0 and both rows built with PR 5.
- **stale** (`stale`). On branch `stale` from main, commit a change to `src/a`, then run `just --justfile <kit>/justfile qc docs/specs/demo.status.json 9`. Observe exit 0; the report's one result, acceptance-a, pass at the lane head, `reprove` `{"paths": ["src/a"]}`; the output line `  made stale by this lane: src/a`; the marks printed as `qc-reprove stale: report <head12>; made stale by this lane: acceptance-a (src/a)` (observed as `marks`).
- **row** (`row`). After **stale**, at the head its run left, run `octo-feather-spec-status show docs/specs/demo.status.json`. Observe exit 0 and acceptance-a's line `built (PR #5), current: record <rid> captured at <head12>`, where `<rid>` is the stale report's record (not main's) and `<head12>` the lane head it judged; the line printed as `qc-reprove row at <head12>:  acceptance-a: ...`.
- **main** (`main`). On branch `lane-main` from main, commit `notes`; on main commit a change to `src/b`; merge main into `lane-main`, then run the same `just qc`. Observe exit 0, `qc: no id named and no built criterion made stale by this lane's own commits at <head12>: nothing judged`, no report, the head unchanged; the marks printed as `qc-reprove main: report none; made stale by this lane: none` (observed as `marks`).
- **shared** (`shared`). On branch `shared` from main (after the `main` case), commit a change to `src/a` and `src/b`, then run the same `just qc`. Observe exit 0; one `qc: demo demo#acceptance-a, demo#acceptance-b: $ <qc_demo_pass> (run <session>)` line on stderr; the report's `runs` one entry, that command with `criteria` both ids (observed as `runs`); both results pass at the lane head, each with its own record and `run` that entry's session, marked made stale with src/a and src/b; printed as `qc-reprove shared: 1 demo run(s) at <head12>: <session> judged demo#acceptance-a, demo#acceptance-b`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch records stay in the scratch store.

## Gotchas

- A lane's own commits are read over the target's default branch as `octo-feather-gate base` finds it (its `--help`): the scratch target has no origin, so its local `main`.
- The `stale` lane is cut before main moves; the `main` lane's merge brings main's src/b change, which is no lane commit.
