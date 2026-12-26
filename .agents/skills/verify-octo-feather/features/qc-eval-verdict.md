# qc-eval-verdict

Criteria:

- [quality#acceptance-qc-eval-verdict](../../../../docs/specs/quality.spec.html#acceptance-qc-eval-verdict)
- [quality#acceptance-qc-eval-stale-model](../../../../docs/specs/quality.spec.html#acceptance-qc-eval-stale-model)
- [roles#acceptance-overlay-not-default-proof](../../../../docs/specs/roles.spec.html#acceptance-overlay-not-default-proof)

Drive criterion: `quality#acceptance-qc-eval-verdict`

## Sub-features

- `fresh` `just qc` on a scratch target whose declared demo is `octo-feather-qa --verdict <run>/s1/c1`, the stored run pinned at the target's first commit: `PASS acceptance-a`, the demo's output (`fresh.obs.demo`, from the qc report) `PASS s1/c1: stored PASS, run <id>, kit <sha>, runs 2/2 passed; fresh at HEAD <head>`, the sandbox proof line `qa runs read-only: <qa dir> at ...`; exit 0.
- `second-head` the same at a head that changes only `README.md`: the same pass; exit 0.
- `stale` at a head that changes the run's role file `agents/worker.md`: `INSUFFICIENT EVIDENCE acceptance-a` naming `agents/worker.md changed`, no `FAIL` line; exit 2.
- `opened` at a head that changes `NOTES.md`, a file the runs' open record holds outside the launch set: the same pass, the demo's output then the information line `open record (information, #1383) <run>/s1/c1: would stale at HEAD <head>: NOTES.md changed (opened by the run) (by run-1 call t1: cat NOTES.md, ...`; exit 0.
- `json` at that head, `octo-feather-qa --verdict --json <run>/s1/c1` in the target: one record, verdict `PASS`, `stale` empty, `info` holding the one would-be stale path `NOTES.md`, reason `changed (opened by the run)`, its windows each run's tool call `t<k>` with the command its transcript shows, `cat NOTES.md`, and no open-record miss; exit 0.
- `no-record` the runs' sandbox.json holding no open record, as every run stored before it: the same pass, the information line ending `would stale: none; run-1, run-2: no open record`; exit 0.
- `stale-by-model` at a head whose only change gives the role file a `model: p/new` line (the runs ran `m`): `PASS acceptance-a`, then `  stale by model: worker`; the demo's output `... fresh at HEAD <head>; stale by model: ran m, agents/worker.md at HEAD <head> names p/new`; the status row at the qc commit built with `stale_by_model` `["worker"]`; exit 0.
- `merge-ask` then `octo-feather-lane merge-ask 7` on PR #7 at that qc status commit (served by the offline gh from a scratch snapshot, its section listing `demo#acceptance-a` passed and built, the judged head's full pass recorded): incomplete on one item only, `Review verdict: missing` (the offline gh posts no verdict comment), nothing naming `acceptance-a`; exit 1.
- `model-line` at that head, `octo-feather-qa --verdict <pin>` in the target: `PASS s1/c1: stored PASS, ... fresh at HEAD <head>; stale by model: ran m, agents/worker.md at HEAD <head> names p/new`; exit 0.
- `thinking-moved` at a head whose only change gives the role file a `thinking: max` line: `INSUFFICIENT EVIDENCE acceptance-a` naming `agents/worker.md changed`, no `stale by model`; exit 2.
- `launcher-same` at a head whose only change rewords the target's launcher (its own `scripts/pi-role`), its launch for the worker the same, `octo-feather-qa --verdict <pin>` in the target: `PASS s1/c1: stored PASS, ... fresh at HEAD <head>`; exit 0.
- `launcher-launch` at a head whose launcher delegates to the kit's real one and adds the extension `e.ts` to its `--json` and `--args` args, `octo-feather-qa --verdict <pin>` in the target: `INSUFFICIENT s1/c1: stored PASS, ... stale at HEAD <head>: scripts/pi-role changed (its launch of agents/worker.md differs: + --extension; + <KIT>/extensions/e.ts; ...`, stderr naming the same; exit 77.
- `default-mode` the runs recorded as a `--role-default` run records them (`role_mode` default, no role overlay, the role file's thinking): the same pass, the demo's line with no `role file's default` words; exit 0.
- `overlay-made` the runs recorded as made on a box whose worker overlay set thinking high (`role_overlay` {file, sets}, the run's thinking high, the role file's medium): `INSUFFICIENT EVIDENCE acceptance-a`, its reason `exit 77 ...: octo-feather-qa: insufficient evidence: <pin>: run <id> s1/c1/run-1: did not prove its role file's default: made under role overlay <file>, which set thinking high`, no `FAIL` line; exit 2.
- `overlay-line` at that record, `octo-feather-qa --verdict <pin>` in the target: `INSUFFICIENT s1/c1: ... fresh at HEAD <head>; ran m thinking high, off its role file's default (thinking medium) by role overlay <file>; did not prove its role file's default: made under role overlay <file>, which set thinking high`, stderr naming the same; exit 77 (qc keeps only an insufficient demo's reason, so the line is read here).

## How to get to it (user POV)

- A supervisor declares an eval-backed criterion's demo in `qc.toml` as `octo-feather-qa --verdict RUN_ID/SUITE/CASE...`, the stored runs that prove it, then runs `just qc docs/specs/<slug>.status.json <PR> <id>...`. What the mode reads, what makes a run stale and its exits: `octo-feather-qa --help`, Verdict.

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.
- Unprivileged nested user namespaces (`unshare -rm`): the qc sandbox needs them.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive qc-eval-verdict`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/qc-eval-verdict/`.

The drive makes a scratch target (a role launching the skill `s` and the extension `e.ts`, the tracker skill pi-role needs, its `scripts/pi-role` a copy of the kit's real one, the kit modules it loads linked beside it and their bytecode ignored, so the launcher answers `--launch-set`, `--json` and `--print-env` as `octo-feather-qa --verdict` asks it and its edits are the target's own, suite `s1` with case `c1`, fixture `fx`, the kit's `tests/fixtures/spec-status/good/demo.spec.html` and its status file), scratch box state (`XDG_STATE_HOME` under `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/qc-eval-verdict/state`) and, in its `qa/`, a stored run of `s1/c1` in `octo-feather-qa`'s layout (two passed runs, kit sha the target's first commit, each run's sandbox.json a whole open record holding `NOTES.md` in the window of its one tool call and the proof line naming the target the kit under test, its transcript that call's start, `cat NOTES.md`). Each case resets the target to that head, then makes its change.

- **Fresh** (`fresh`, `second-head`). Observe exit 0 and the lines Sub-features names.
- **Stale** (`stale`). Observe exit 2 and the role file named.
- **Open record as information** (`opened`, `no-record`, `json`). Observe exit 0, the pass, and the information naming the opened file with its opening calls, or the missing record.
- **Stale by model** (`stale-by-model`, `merge-ask`, `model-line`, `thinking-moved`; the rule: quality#qc-fallback, issue-lifecycle#spec-status-model). Observe the lines and exits Sub-features names.
- **The launcher by what it produces** (`launcher-same`, `launcher-launch`; the rule: quality#qc-fallback). The drive appends a comment line to the target's launcher copy, then replaces it with a scratch executable delegating to the kit's real `pi-role`, one extension more in its `--json` and `--args` args and itself named in its `--launch-set` files. Observe the lines and exits Sub-features names.
- **Overlay verdict (roles#role-overlay)** (`default-mode`, `overlay-made`, `overlay-line`). The drive rewrites each stored run's input.json and result.json launch fields (`octo-feather-qa --help`, Launch record); the overlay file is only named, never made or read. Observe the pass with no off-default words, then the insufficient result naming the overlay file and what it set.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the real qa runs dir is never read.

## Gotchas

- The stored run is canned: the drive proves the verdict is read from stored grading and judged fresh or stale, not that the case's agent would pass.
