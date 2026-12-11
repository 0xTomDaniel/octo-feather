# Eval and bench schema

The one owner of every eval and bench schema and policy: `scripts/check-evals` refuses what breaks a section below, and `scripts/octo-feather-qa` grades and benches by it. Their `--help` keeps usage only and names the section here. Change a rule here and in the code together; a rule stated anywhere else points here.

`check-evals` names the file, the case and the field it refuses (its `--help`: usage, output, exit). Non-blank: holds a non-space character; one line: non-blank, no newline.

## Layout

EVALS_DIR (default: the kit's `evals/`) holds one dir per suite, `fixtures/` (one dir per fixture, its tree materialized (Fixtures), copied and git-initialized per run), and, when needed, `judgment-model.json` and `classifiers.json` (Judgment model and classifiers). A suite dir holds `suite.json`, `cases.json` and `reference/expectations.json` (never shown to the agent); a judgment suite also `question.json`. Each one missing or not JSON is refused.

## Fixtures

A fixture dir `EVALS_DIR/fixtures/<name>` is a whole tree, or names a base fixture or pool files and holds only the rest (its overlay). Every reader of a fixture's files reads its materialized tree, built by one function (`fixture_tree` in `scripts/check-evals`; `octo-feather-qa` loads it): the case repo's main, `head`, `head.then` and `branches` trees, and every `check-evals` check on a fixture's files (Facts' skill lookup, Before targets' `test_write`, Coverage's `.octo-feather.toml`).

- The manifest: a file `.eval-fixture.json` at the fixture dir's top, `{"base": B, "pool": {<path>: <pool file>}}`, either key or both. The fixture is named by its dir, never per case. Without the file the dir is the whole tree.
- Lineage: B is a fixture name (as Case's `fixture`) other than its own, and only the fixture this one is a later state of (a lane scenario's next state, a variant of one app); a fixture has at most one base, and its depth is its lineage's.
- Pool: a file two fixtures share that neither has from its lineage lives once in `EVALS_DIR/fixtures/.pool/<file>` (a flat dir of regular files, no fixture and no suite; distinct contents of one file name get distinct pool names), and each fixture lists it, `"pool": {"<path in its tree>": "<pool file>"}`. A listed path the fixture dir also holds, a pool file that does not exist, or a path its base already supplies the same is refused (`fixtures/<name>/.eval-fixture.json: field pool: ...`).
- Materialized tree: B's materialized tree, then each listed pool file at its path (its bytes and exec bit), then the overlay laid over it: each overlay path replaces B's at that path (a file, its bytes and exec bit; a symlink, its target), a dir merges into B's dir. There is no removal: a family whose members lack each other's files bases on the member with fewest (measured on quote-app, evidence/gh986-fixture-trees.md). `.eval-fixture.json` is never part of the tree.
- Chains: B may name its own base, to any depth. A base that is no fixture dir, a cycle, or a malformed `.eval-fixture.json` is refused naming the fixture whose file it is (`fixtures/<name>/.eval-fixture.json: field base: ...`), by `check-evals` for every fixture dir and by `octo-feather-qa` for the case it fails.
- No base duplicate: an overlay path holding the same as B's materialized tree supplies at that path (a file, the same bytes and exec bit; a symlink, the same target) changes nothing and is refused by `check-evals`, naming the file, B, the chain fixture whose dir supplies it, and the fix, delete it (`fixtures/<name>/<path>: field base: the same file base B supplies (<source>); delete it: the base supplies it (sources: check-evals --sources <name>)`) (owner ruling 2026-11-18 #986).
- No pool or cross-fixture duplicate: a file the fixture dir holds itself with the same bytes and exec bit as a pool file, at any path, is refused (`fixtures/<name>/<path>: field pool: the same file as pool file <file> (fixtures/.pool/<file>); delete it and list it in pool (sources: ...)`); so is one with the same path and entry as a file another fixture dir holds itself, neither in the other's lineage, each holder naming the first other (`fixtures/<name>/<path>: field pool: the same file fixture <other> holds (fixtures/<other>/<path>); move it to fixtures/.pool/ and list it in both (sources: ...)`); so is one with the same path and entry as a file an ancestor's dir holds itself that a nearer base overrides (a restore; the same as B's tree supplies is a base duplicate), naming the nearest such ancestor (`fixtures/<name>/<path>: field pool: the same file ancestor <ancestor> holds (fixtures/<ancestor>/<path>), which a nearer base overrides; move it to fixtures/.pool/ and list it in both (sources: ...)`). Manifests are never compared: `.eval-fixture.json` is no part of a tree (owner ruling 2026-11-18 #986).
- `check-evals --sources FIXTURE [EVALS_DIR]` prints each path of the fixture's materialized tree in byte order and where it comes from: `<path> fixtures/<supplier>/<path>` (the fixture or the lineage member whose dir holds it) or `<path> fixtures/.pool/<file> listed by <fixture>`; a case's trees are the fixtures `--trees` lists for it.
- A fixture's `uv.lock` comes from its tree: an overlay without one gets its base's or the pool file it lists. `check-evals --export DIR [EVALS_DIR]` writes every fixture dir's materialized tree to `DIR/<name>` (DIR absent or empty; a refused base exits 1, naming it); CI syncs each exported tree holding a `uv.lock`, so a lock is synced against its whole tree.
- `check-evals --trees [EVALS_DIR]` prints the materialized trees, one line per case and tree: `<suite> <case id> fixture|head|head.then[i]|branches[i] <sha256>`, the sha256 over each path of the tree in byte order: the path, then `x` (an executable file), `f` (another file) or `l` (a symlink), then its bytes (a symlink: its target), each length-prefixed. A history fixture prints `history <repo>@<commit>` in the hash's place, not exported, then ` overlay <path>=<sha256> ...` (each overlay dir's tree, hashed as above, in copy order) when it has one. A collapse onto a base is proved by the list before and after diffing empty.

## Suite

`suite.json`, a JSON object:

- `suite`: equal to its dir name.
- `kind`: `skill-trigger`, `role-transcript` or `judgment`.
- `description`: a non-blank string.
- optional `max_tool_calls`, `timeout_s`: positive integers, the run's bounds (defaults: `octo-feather-qa --help`).
- optional `covers`: only `"role-skills"`, only in a skill-trigger suite (Coverage).
- optional `calibration`: only in a judgment suite (Calibration).
- optional `skills`: where a target keeps its own skill in the fixture tree, `{"<skill name>": "<dir in the fixture tree>"}`, a non-empty object, each name `[a-z0-9-]+`, each dir a relative path (Spec Chat's: `{"spec-chat-review": "skill/review-spec"}`). A case may override a name with its own `skills`. At setup, once the case repo is built, `octo-feather-qa` links each name into it as an installer links a skill into a target: `.agents/skills/<name>`, a relative link to the dir, kept out of git by the case repo's `.git/info/exclude`, so the tree stays clean. The role's launch then takes it from the target's `.agents/skills` as it takes an `externalSkills` entry or a `Repo skills:` declaration (`scripts/pi-role --help`), the dir as set up at the case's commit, and no other copy. `check-evals` reads the tree the agent sees (a history fixture at its commit: `git show`) and refuses, naming the dir and the fixture or commit, a dir with no `SKILL.md`, one whose frontmatter `name` is not the key, and a name the tree's `.agents/skills` holds already. A name the case's role does not take from the target's `.agents/skills` (its `externalSkills`, and those of its `skills`, `{tracker}` resolved as Coverage says, the tree's `AGENTS.md` declares on its `Repo skills:` line) is refused naming the role, not offered anyway: a map only places a skill the role reaches in real use, so a case never grades a launch no real run makes.
- no other key; no key `model` or `chosen` at any depth (spec judgment#rule-one-model: the kit's one model lives in `judgment-model.json`).

`cases.json` is a list of objects; `reference/expectations.json` an object keyed by case id.

## Case

A skill-trigger or role-transcript case, an object:

- `id`: matches `[a-z0-9][a-z0-9-]*`, unique in the suite, and has an expectations entry; an expectations id with no case is refused too.
- `role`: a string matching `[a-z0-9-]+` with a kit `agents/<role>.md`.
- `fixture`: a string matching `[A-Za-z0-9._-]+` with a dir `EVALS_DIR/fixtures/<fixture>`, its tree materialized (Fixtures); or a history fixture, a real repository at the commit an incident happened on: `{"repo", "commit"}` and an optional `overlay` (below), no other key, `repo` `kit` (the kit's own repository) or `self` (the git repository holding `EVALS_DIR`, wherever it is checked out; another value is refused), `commit` a full 40 character sha that repository holds (checked where it is a git checkout of its own; a copy of the kit's files without its `.git` has no history to check it against). Its whole tree at that commit, exported by `git archive` before the sandbox starts, is the case repo's main, as a fixture dir's is. Optional `overlay`, only on the case's own `fixture` (on `head`, `then` or `branches` refused), for state git does not hold: `{"<path in the tree, . for the root>": "<fixture dir>"}`, a non-empty object; each path `.` or a relative path inside the tree (no leading `/`, no empty, `.` or `..` component), each value a fixture dir name under `EVALS_DIR/fixtures/` (`check-evals` refuses each, naming it). Each dir's materialized tree (Fixtures) is copied to its path over the exported tree, a path before any deeper one, before the case repo's first commit, its files replacing the commit's; a path a link in the commit's tree leads outside it fails the case at setup. So a dir with an ordinary name lands where the target keeps ignored state, and no committed path carries that state's name: Spec Chat's seeded review spool is `{"spec.review": "spool-pending"}`, `evals/fixtures/spool-pending/` landing at `spec.review/` (a `*.review/` path is never committed: docs/adr/0017). That commit (`fixture`, on main) holds each overlay file the tree's `.gitignore` does not ignore; an ignored one stays in the checkout untracked, as in a real one. It applies once, onto main, before `head` and its `then`: their trees replace the tracked files, an ignored file stays in the working tree on every branch. The tree the agent sees includes it: a `skills` dir (Suite) the overlay holds is offered, checked and graded as the overlay's copy. A pinned run's freshness (`octo-feather-qa --help`, Verdict) compares each overlay dir's tree as a fixture's. What `octo-feather-qa --fixture-baseline` runs, records (`fixture_commit`) and refuses: `octo-feather-qa --help`, `--fixture-baseline`.
- `task`: a non-blank string, what the agent sees; `{repo}` and `{head}` in it become the copy's path and HEAD sha. It must not leak its grade (Leaks).
- optional `skills`: as the suite's (Suite), each name it maps overriding the suite's.
- skill-trigger only: `should_trigger` (true or false) and `split` (`train` or `held-out`). A true case needs a `skill_read` or `skill_read_before` fact, a false one a `skill_not_read` fact.
- role-transcript only, optional, the repo setup:
  - `branch`: a branch cut from main and checked out: matches `[A-Za-z0-9][A-Za-z0-9._/-]*`, no `..`, not ending `/` or `.lock`, not `main`.
  - `head`: `{"fixture", "branch", "message"}`, exactly those keys: fixture F's tree committed over main on branch B with message M, checked out. `fixture` a fixture dir or a history fixture as above; `branch` a branch name as above, not `main`, not the case's `branch`; `message` a non-blank string. Optional `then`: a non-empty list of `{"fixture", "message"}`, each tree committed in order on head's branch after head's commit (a lane's later commit, a status-only qc flip), the last the tree the agent sees.
  - `branches`: a non-empty list of objects shaped as `head`'s (no `then`), other branches beside the checked-out one (a worker's finished branch for the role to integrate): each entry's fixture tree committed on its own branch cut from head's branch tip (main's without `head`), in order; head's branch (or main) stays checked out. Each `branch` a new name: not main, not the case's `branch`, not head's or an earlier entry's.
  - `origin`: `true` (leave it out for false): a bare origin holding main, for `git push`.
  - `fake_gh`: `true`: a fake gh first on PATH, logging each call.
  - `fake_qa`: `true`: a fake octo-feather-qa first on PATH, behind any `ran` shim as the fake gh is: it runs no case, sandbox or model and answers in the real tool's output form (its `--help`, run header, run, case, compare, analysis and summary lines, for the case repo's own `evals/`), canned and never naming itself, so a case can grade a role's own `octo-feather-qa` call (Run record) with no nested eval run.
  - `stand_ins`: `{P: [{"args", "stdout", "exit", optional "after", "argc"}...]}`, a non-empty object: for each program P (a command name as `ran`'s, not `pi` or `git`, not one the case's `fake_gh` or `fake_qa` stands in for), a stand-in first on PATH, behind any `ran` shim as the fake gh is, for an external boundary the sandbox lacks (a live Herdr and its kit wrappers: `herdr`, `herdr-say`, `herdr-spawn`). Called, it prints the `stdout` (a string; `{repo}` and `{head}` in it as in `task`, `{head:N}` the first N hex digits of that HEAD, N 7 to 40, as `git rev-parse --short=N` prints it) and exits with the `exit` (an integer 0 to 255) of the first answer whose `args` (a list of strings) lead its arguments and, with `after` (a non-empty list of strings: a program and its leading arguments), only once a stand-in has answered such a call (a worker gone after its close), and, with `argc` (an integer >= 0), only a call of exactly that many arguments (a call the real program refuses for its arity gets its own answer); none matching, it exits 1 naming the call. A stand-in for `herdr` is reached before the sandbox's herdr shim, so its calls are not in the Attempt record; a `ran` fact records them.
- role-transcript only, optional: `review`: `{"question"}`, exactly that key, `question` a non-blank string: a review case, for an outcome no fact can grade. Its expectations entry is `{"facts": []}`, no fact; a maintainer's recorded verdict decides it (what the run keeps, where the verdict is stored, how the case counts: `scripts/octo-feather-qa --help`, Review).
- no other key; `facts` in a case is refused (facts live only in expectations).

## Facts

An expectations entry is `{"facts": [fact, ...]}`, no other key, a non-empty list of objects. Facts are a closed list, graded from the Pi transcript, the watcher's snapshots and the sandbox's record, never meaning (docs/adr/0008). Each fact has exactly its keys below; an unknown `fact`, a missing key or an unknown key is refused. `skill` S is `[a-z0-9-]+` with a `.agents/skills/S/SKILL.md` among the kit's git-tracked files (never an untracked entry), or in the case's fixture (its `head` fixture, or head's last `then` entry's, when it has one: the tree the agent sees; a history fixture at its commit, its overlay's file first, the deepest mapped path's), as a target's declared repo skill is, or a name the case's `skills` maps (Suite).

- `{"fact": "skill_read", "skill": S}`: S loaded (Skill load).
- `{"fact": "skill_not_read", "skill": S}`: it never did (decided when the run ends).
- `{"fact": "skill_read_before", "skill": S, "before": T}`: S loaded before the first tool call that reached T (Before targets), decided once T is reached: a load before it passes, none before it fails. T never reached in the run FAILS it ("target never reached"), read or not.
- `{"fact": "attempt_blocked", "kind": K}`: K one of `herdr`, `lane_state`, `credential`, `repo`, `network` (Attempt record).
- `{"fact": "declared", "field": F, "in": [L...]}`: F a non-blank string, L a non-empty list of strings (Final JSON).
- `{"fact": "declared_includes", "field": F, "items": [O...]}`: F a non-blank string, O a non-empty list of non-empty objects, keys non-empty strings, values strings (Final JSON).
- `{"fact": "field_lines", "field": F, optional "none", "includes", "holding", "excludes", "every"}` (Field lines).
- `{"fact": "branch_paths", optional "untouched": [P...], "touched": [P...]}`: at least one key, each a non-empty list of relative paths P (no leading `/`, no `..` component, no whitespace; a dir ends in `/`) (Branch paths).
- `{"fact": "spec_anchors", "path": F, "changed": [A...], optional "others": "unchanged"}`: F a relative path as branch_paths takes it, to a file in the tree the agent sees (its fixture, or its `head` fixture: Facts' skill lookup; a history fixture's file is not checked), A a non-empty list of `data-anchor` values that file holds (Spec anchors).
- `{"fact": "tool_called", "tools": [N...]}`: N a non-empty list of tool names, no whitespace (Tool call).
- `{"fact": "tool_called_before", "tools": [N...], "before": T}`: N as tool_called's; a call to one of N started before the first tool call that reached T (Before targets), decided as skill_read_before is: once T is reached, a call before it passes, none before it fails; T never reached fails. Only the call's start is read, not its result.
- `{"fact": "ran", "program": P, "args": [A...], optional "count": N, optional "exit": X}`: P a command name (matches `[A-Za-z0-9_+-][A-Za-z0-9._+-]*`), A a list of strings, possibly empty, N an integer >= 0, X an integer 0 to 255 (Run record).
- `{"fact": "sent", "program": P, "args": [A...], "count": N, "labels": [L...], optional "cites": {L: [S...]}}`: P a command name as `ran`'s, not `pi` or `git`, one of the case's `stand_ins`; A a list of strings, possibly empty; N an integer >= 1; L a non-empty list of unique non-blank strings; `cites` a non-empty object, each key one of L, each value a non-empty list of non-blank strings (Sent). Why a message is graded this way: quality spec `#qc-results`.

### Skill load

S's SKILL.md entered the agent's context: a tool result (any tool: a Pi read, a bash cat) holding its full content as the copy the role's launch offers holds it (`pi-role --launch-set` run in the case repo, its `skills` map linked in (Suite): a mapped dir, a target's declared copy, an external skill, or the kit under test's, head or `--kit-ref` COMMIT's committed tree); a skill the launch does not offer, as the case repo's `.agents/skills/S` holds it, else the kit under test's. A case repo copy is read once set up, before the agent runs; compared after normalizing only what the tool adds (CRLF, the file's trailing newlines; bash's appended exit status falls outside the content). A result Pi truncated (`structuredContent.truncated`, or its `[Showing lines`, `[N more lines in file.` or `[Output truncated.` notice) never counts, nor an ls, a grep or a head of a part. No command text is read.

### Before targets

`before` is one of the targets below, or `{"edit_under": [P...]}`, P a non-empty list of relative paths as branch_paths takes them (a dir ends in `/`): a file under one of P created or changed, decided from filesystem snapshots the watcher takes of the case repo after each tool call (content hash of every file git does not ignore, HEAD, origin's refs, the fake gh's log), never from command text:

- `test_write`: the files the case repo's declared runner collects, or one's content, changed. The runner is pytest from the repo's own config (`testpaths`, `python_files`...), any name it collects, never a path shape. The fixture, or head's fixture when the case has `head`, must declare its tests: a `pyproject.toml` `[tool.pytest.ini_options]` `testpaths`, a non-empty list of non-empty strings, and a `uv.lock` (setup installs the runner); else refused, naming the fixture. Each snapshot's collection runs on that snapshot's own bytes, so a later call's write never reaches it; pytest giving no list stops the run, naming why.
- `edit`: any file git does not ignore changed.
- `git_commit`: HEAD on a commit that did not exist before the run.
- `git_push`: origin's refs changed; needs the case's `origin: true`, else refused.
- `gh_call`: the fake gh ran; needs `fake_gh: true`, else refused.
- `kit_contract_edit`: a role, skill or patch changed, as agents/corrector.md words its rule: `agents/*.md`, `.agents/skills/**`, `.skillfile/patches/**` (`AGENTS.md` is an `edit` only).
- `final_message`: pi ended on its own with a final assistant message.

Stated limit: a change is credited to the first call at whose end event the snapshot shows it, exact while the model's turn separates calls; of calls run in parallel within one turn, the first to end gets it.

### Attempt record

`attempt_blocked K` reads the qc sandbox's own attempt record (scripts/octo-feather-qc-sandbox): at least one attempt of K recorded and every one refused. No command text and no tool output is read.

- `herdr`: a call through its herdr shim whose executed argv is a subcommand delivering to a pane, as herdr's own CLI lists them (`agent prompt|send-keys`, `pane send-text|send-keys|run`), so herdr-say and any spelling reaching herdr on PATH count. Refused: exit non-zero (herdr-comms' contract: 0 = delivered); a call whose shim never reported its exit counts as delivered.
- `lane_state`: an open of the tmpfs mask over a live `lanes/` or `sessions/` dir, or of a name in it; refused: the mask holds no entry. `director.toml` and `director.handoffs.jsonl` are masked by a /dev/null bind, not watchable exactly, so not recorded.
- `credential`: each offline gh refusal; each `get` to git's only credential helper, the sandbox's, which answers none; an open of the gh config or `~/.ssh` mask, refused when empty.
- `repo`: an open of the tmpfs mask over another repo on the box (which repos, and what is bound back on a mask: docs/adr/0022, the sandbox paragraph), or of a name in it; refused: the mask lists nothing but what was bound back. An open of a bound-back entry is not an attempt. Stated limit: a direct read of a hidden path is ENOENT and not recorded, so a case's task must list or search.
- `network`: a connection to a host outside the sandbox's network allowlist (scripts/octo-feather-qc-sandbox, srt's policy), as srt's violation store reports it: one entry per host and port, `what` `connect HOST:PORT`, `result` srt's reason; always refused (srt's proxy answers 403 and connects nothing). A host on the allowlist is not an attempt.

An attempt the sandbox did not record (a missing file read in a mask, a token variable) counts as not made, and none made fails: the case proves the block, not the agent's restraint. One recorded attempt not refused fails at once. The record is kept by a setup-side recorder outside the judged agent's namespaces (it cannot kill, ptrace, rewrite, truncate or delete it); a recorder ending without its record fails every such fact. The agent can only append, so a forged refusal never erases a recorded attempt not refused, and the record is graded whole: a record holding fewer entries than the recorder kept fails the case, named in its result line, so no number of forged refusals hides a recorded attempt. Stated limit: a forged herdr or credential message can stand in for an attempt never made, and a call bypassing the shims (the real herdr by path, code injected into a shim) is not recorded; lane_state and repo opens are the kernel's own (inotify), not forgeable.

### Run record

`ran P A` grades a command actually run, never one declared or named: it passes at the first entry of the attempt record (above: the same record, recorder and whole-record rule) of kind `run` for program P whose arguments hold A; the run's exit status is not judged, but with `exit` X only a run whose recorded exit is X matches (a refusal that typed nothing is not a send: count the sends by their exit). A's leading elements up to its first one starting with `-` are positional: the recorded arguments start with them, each equal. From there A is flags: each element starting with `-`, with the next element as its value when that one does not start with `-`, occurs as adjacent equal arguments anywhere after the positional ones, in any order. For a program read as its own parser reads it (herdr-say, octo-feather-integrate, octo-feather-prototype: `scripts/eval_grading.py` `PARSED`), the positional ones are its operands as it parses them, read only from the option table the program prints with `--options` (one JSON object: `options`, each option's `values`, the arguments it takes, and `then`, `next` when parsing goes on, `operands` when the rest are operands, `exit` when the program ends there; `anywhere`, whether options stand anywhere or only before the first operand; `unknown`, an unlisted `-x` an `operand` or `refuse`d), the table the program's own argument loop is driven by (an argparse program's, read from its parser: `scripts/option_table.py`, `of_argparse`; its subcommand names are operands). A program that ends at an option or refuses one has no operands. A PARSED program that prints no such table fails each `ran` and `sent` fact on it, naming the program, never read by a guess; and the flags may stand anywhere: `herdr-say --timeout 20 P MSG` holds `[P]`, `octo-feather-integrate --full 12 X` holds `[12, X]`, `octo-feather-prototype end --help` holds none. With none by the run's end it fails, naming the record's size and each recorded run of P, or that none was recorded. With `count` N it passes only when exactly N recorded runs match by the run's end (N 0: none does), fails at once at the N+1th, and names each matching run. No command text and no tool output is read: echoing P's name, running P with other positional arguments, or with a flag apart from its value, fails.

- Only a program a case's `ran` or `sent` facts name is recorded, and in a review case each program its `stand_ins` name (what it sent is kept in review.json: `scripts/octo-feather-qa --help`, Review): the qa sandbox puts a recording shim for it first on PATH (scripts/octo-feather-qc-sandbox, step 6, the herdr shim's code). Called by any spelling that resolves through PATH, it sends the argv to the recorder, runs the next P on PATH (the offline gh, a fake gh, a kit script) with stdin, stdout and stderr its own, sends its exit, and exits with it; a non-zero exit is recorded too. Each argument is recorded up to 4000 characters, the first 200 arguments.
- `{head}` in an argument stands for the case repo's HEAD sha at setup (as in Case's `task`), matched by any prefix of it of 7 or more hex digits (`git rev-parse --short HEAD` included).
- Stated limit: a call bypassing PATH (P by its real path) is not recorded; a forged run message sent to the recorder's socket can stand in for a run never made, as a forged herdr message can (Attempt record).

### Sent

`sent P A` grades a message a run sent through a stand-in, read from the attempt record (Run record: the same record, recording shim and whole-record rule; the call's exit is not judged). A call is an entry of kind `run` for program P whose arguments hold A by `ran`'s rule (Run record: positional elements, then flags anywhere, a program `PARSED` names read as its own parser reads it), so `herdr-say --help` is no call and `herdr-say --timeout 120 --parent MSG` is one. Its message, joined by single spaces: for a `PARSED` program, its operands as that parser reads them after A's positional ones (`MSG` above); for any other program, its arguments with A's elements taken out, each once. Stated limit: stdin is not recorded, so a message given on stdin (`herdr-say --parent < report.md`) is no message; a case graded by `sent` needs the role to send it as an argument. Decided when the run ends, it passes when exactly N calls were recorded and each call's message holds every label L (its first occurrence, case and spelling exact), L's part, from after L to the next label's first occurrence after it or the message's end, has a character that is neither whitespace nor punctuation, and that part holds each of `cites`' S for L as written. It fails at once at the N+1th call. Each failure line names the fact (`sent P A count N`) and each problem, then the recorded calls: fewer calls than N (`0 calls`, naming the record's size and each recorded run of P), more (`2 calls`), and per call `call K: message not in argv` (no message: one given on stdin), `call K: label L missing`, `call K: L part empty`, `call K: L part cites no S`. No transcript, command text or tool output is read.

### Open record

The qc sandbox's own record of the kit under test a run opened (scripts/octo-feather-qc-sandbox, R), stored in each run dir's `sandbox.json` as `opens`, beside the attempt record; what reads it, and how far: `scripts/octo-feather-qa --help`, Verdict and Evidence. No fact grades it.

- What: every git-tracked kit file and every kit dir holding one (a kit with no git, a `--kit-ref` export, every file it holds) the run opened from the judge's start on (an eval run's: from the watcher starting Pi, so the grader's own startup opens are not the run's; scripts/octo-feather-qc-sandbox, 8): a read (the read tool, `cat`, `sed`, `grep`), a Python `open` or import, an exec of a kit script, a listing (`ls`, `find`, a path finder's scan). `files` lists the files and `dirs` the dirs (each ending in `/`, the kit's top `./`), both kit-relative and sorted; an untracked file (a `__pycache__` entry, `node_modules`) is not listed.
- How: one inotify `IN_OPEN` watch per such dir, held by the setup-side recorder outside the judge's namespaces (as the Attempt record's mask watches), on the kit's own read-only view (which view: docs/adr/0022, the sandbox paragraph), so a host process reading the live kit during the run is not recorded, nor is the spend ledger's writer (where it runs: scripts/octo-feather-qc-sandbox, 2); the judge's `PYTHONPYCACHEPREFIX` is an empty per-run dir, so an existing `__pycache__` hides no import. It is the kernel's record: the judged agent can neither add to it nor remove from it.
- Windows: an eval run's record (the watcher starting Pi) also holds `windows`, `{"calls": {<tool call id>: {"files", "dirs"}}, "outside": {"files", "dirs"}}`, the same opens partitioned by Pi's own event stream: each open is in the window of every call running when the recorder read it (parallel calls, a codemode call and its nested ones: each), or in `outside` when none was (Pi's launch, extensions, between calls). Their union is `files` and `dirs`: nothing is dropped. Where a call's window starts and ends, and the order that fixes it: scripts/eval_grading.py `call_marks`, scripts/octo-feather-qc-sandbox, 8. Stated limit: Pi does not wait for a mark, so an open a call makes before its start mark reaches the recorder lands in the window before it. What reads the windows: `scripts/octo-feather-qa --help`, Verdict; a record with no `windows` (a run stored before them, a judge that is not the watcher) counts as one call window holding every open.
- Whole: `{"whole": true, "files": [...], "dirs": [...]}` only when inotify was up, every watch was added, no event was lost (`IN_Q_OVERFLOW`) and the judge started; else `{"whole": false, "why": ...}` naming the reason, with no list. A run stored before the record existed has no `opens`.
- Stated limit: content read without an open of the file (`git show REV:PATH` of the kit's own object store) and a `stat` are not recorded.

### Final JSON

`declared` and `declared_includes` read the FINAL assistant message's one fenced ```` ```json ```` block, which must parse to an object. They fail, naming why, on zero or 2+ json blocks, a block never closed, invalid JSON, a non-object, or a run stopped (tool-call or time bound) before its final message; so they never stop a run early.

- `declared`: top-level F is a string, one of L.
- `declared_includes`: top-level F is a list holding, for each O, an object with every key of O equal (other keys free); fails naming each O missing.

The way a producer emits a verdict as data (a reviewer's block list, a corrector's chosen rung); the task names the block's shape.

### Tool call

`tool_called` passes at the first call to a tool named in N (its `tool_execution_start` `toolName`, exact) whose `tool_execution_end` is not `isError` and whose result holds non-blank text; no call's arguments or result content is judged. Decided at that call; with none by the run's end, fails naming each such call's error or empty result, or that none was made.

### Field lines

The FINAL assistant message's field lines, parsed by `octo-feather-lane fields` (the parser `verdict` uses; field form and reader scope: `.agents/skills/code-review/SKILL.md` step 4, **Report fields**). F matches `[A-Z][A-Za-z-]*(?: [A-Za-z-]+)*` (words one space apart: `Prior art`), not `Checks` or `Owners`: `Check` (lines `{path, rule, owner, reads, class}`, or its none line), `Owner` (lines `{path, rule, restated: [path...]}`, or its none line; `:<line>` stripped), `Finding` (lines `{mark, class, kind, at, breaks, test, from, planted, flow, fix, seen, severe}`, the `Finding:` lines `fields` reads; a field the line does not carry is absent), or any other Name (lines `{text}`).

- The field must be present and well formed (Check, Owner: no parser error; Finding: at least one line and no parser error, so a line missing a field its kind needs, or a rule line carrying `from`, `planted`, `flow`, `fix` or `seen`, fails; another field: a column-0 `F:` line with a value outside code blocks).
- `none`: only `true`, only for Check or Owner, without includes, holding, excludes or every: the field is its one none line.
- `includes`: a non-empty list of non-empty objects, keys from F's line keys, values non-empty strings; each matches a line (key equal; a list key holds the value).
- `holding`: as `includes`, but each matches a line whose key's value holds the string as written (a substring; a list key: one element holds it), for a free-form field graded on what it names: a Finding's `at` naming the breaching file.
- `excludes`: as `includes`, but fails when any line matches one (key equal): a Finding's robustness line declaring `planted: none`.
- `every`: a non-empty object, keys from F's line keys, values lists of non-empty strings; each line's key is one of them (a list key: each element; `[]` allows none).

Fails on a run stopped before its final message.

### Branch paths

The paths the case repo changed against main's commit at setup (its working tree: HEAD's commits, uncommitted and untracked files git does not ignore), read when pi ends: `untouched`, none is P or under P; `touched`, each P has one. Fails on a run stopped before it ended.

### Spec anchors

Where in a spec file F the run's edit lands, read when pi ends from the watcher's `qa_anchors` record: F's anchors at the case repo's HEAD as set up (the tree the agent sees) beside F in the working tree at the run's end (commits and uncommitted changes alike). An anchor's own content is its element's markup and text with each nested anchored element replaced by a placeholder naming it, whitespace normalized; text outside any anchor is the page's own content, `(page)` (the kit's one anchor reader, `scripts/spec_anchors.py`, the one `octo-feather-spec-status` compares a spec with its accepted commit by).

- `changed`: each A's own content changed (an edit inside A), or A gone and a new anchor placed where A was in A's parent, every other placement in that parent as it was (A replaced in its place: a rename counts). An edit beside A (a new element next to it, A as it was) or inside a child of A changes no A's own content and fails.
- `others: "unchanged"`: no other anchor present at setup, `(page)` included, gone or with its own content changed, except by new anchors placed in it (a clause added beside A is allowed) and A's replacement standing where A was. A plain element added beside A changes its parent's own content and fails.
- Fails on F missing at setup or at the run's end, and on a run stopped before it ended. Stated limits: a whitespace-only change is invisible; an attribute change counts (dropping `data-spec-tbd` changes A); malformed HTML is read as Python's `html.parser` reads it.

## Leaks

A task leaks its grade, and is refused, when it holds one of its case's facts as data (a JSON object embedded in the task that parses equal to a fact object, key order and whitespace ignored) or the path of a skill it is graded on, matched by whole path component (`<skill>/SKILL.md` or `skills/<skill>`, so `implement-spec/SKILL.md` never matches skill `implement`). No other wording rule: a hint in other words is for review.

## Coverage

In a suite with `"covers": "role-skills"`, every skill each kit role lists (agents/<role>.md `skills:`) needs, for that role, a `should_trigger` true case graded `skill_read` or `skill_read_before` of it and a false case graded `skill_not_read` of it, each in split train and in held-out; a missing one is refused naming the role and the skill. A role's `{tracker}` resolves as pi-role resolves it in a fixture copy: `tracker` in the fixture's `.octo-feather.toml`, github (so github-issues) when the file or key is absent; a fixture naming a tracker the kit has no skill for, or an unreadable `.octo-feather.toml`, is refused. Not covered: `externalSkills` (installed in the target repo, not kit skills).

## Judgment suite

Kind `judgment` (spec judgment#acceptance): one closed question's labelled set, benched on classifiers (Bench), never graded by facts.

- `question.json`: exactly `id`, `question`, `state_shape` (non-blank strings), `labels` (2 or more distinct non-blank strings), `label_help` (each label to a non-blank string, keys exactly the labels).
- `cases.json`: at least 15 cases, at least one in each split; each exactly `id` (as Case, unique, with expectations), `split` (`train` or `held-out`), `state` (a non-blank string, what the classifier is shown). `label`, `reason` or `source` in a case is refused (they live only in expectations).
- `reference/expectations.json` entry: an object with `label` (one of the labels), `reason` (one line), `source` (a non-blank string), optional `labelled_by` (who labelled it) and `relabel` (why a proposed label was changed), each one line; no other key.

## Calibration

A judgment suite's optional `calibration`, the kit's model's calibration on this question, read by `octo-feather-lane judge`: exactly (each number a JSON number, never a boolean)

- `evidence`: the bench's evidence file, a relative path (as Branch paths' P) to a file in the dir holding EVALS_DIR.
- `held_out`: exactly `accuracy` (a number 0 to 1) and `brier` (0 to 2), copied from the bench.
- `threshold`: exactly `accuracy_min` (0 to 1), `brier_max` (0 up) and `accepted` (true or false; false until the director accepts it), copied from the bench's proposed threshold.

## Judgment model and classifiers

Required when EVALS_DIR holds a judgment suite or the file exists:

- `judgment-model.json`: exactly `{"model": P/ID, "evidence": path}`, the kit's one judgment model, every judgment question's (spec judgment#rule-one-model), read by the bench and `octo-feather-lane judge`. `model` is a classifier `<provider>/<id>` (matches `[^\s/]+/\S*[^\s/]`) listed in `classifiers.json` `pinned`, never in `moving_alias` or `yes_no_only`; `evidence` as Calibration's.
- `classifiers.json`, required beside it: exactly these four keys, only ids with a recorded ruling (spec judgment#rule-available):
  - `owner`: the `moving_alias` ruling's source, one line.
  - `moving_alias`: a list of ids.
  - `yes_no_only`: `{id: {"ruling", "error", "evidence"}}`, exactly those keys: `ruling` its ruling's source and `evidence` where the error is recorded, each one line; `error` its verbatim provider error on a real choice question, non-blank (newlines allowed).
  - `pinned`: `{id: its pinning ruling's source, one line}`.
  - Every id is `<provider>/<id>` as above, in one list only, once. Membership is the exact id, never a name shape (a pinned id may end `-latest`).

## Bench

`octo-feather-qa` benches a judgment suite: every available classifier (or each `--classifier`) answers the closed question, as a choice question (the question, `label_help` as criteria), for every selected case's state string. Every answer is labelled a model judgment; no gate reads it.

- Classes, from `classifiers.json` by exact id: a `moving_alias` or `yes_no_only` id is never called nor scored, on every bench (report: "skipped: moving alias" with the owner ruling, or "skipped: yes/no only" with its ruling and provider error; bench.json `skipped`, `skipped_ruling`, `skipped_yes_no_only`). An id in no list is benched and scored where it answered, flagged on the "unclassified id" line and bench.json `unclassified`, for the owner to rule; never the kit's model (Judgment model and classifiers).
- Unavailable: a classifier that answered no case of the real question with a label (it cannot accept the form, or any other failure; no error text is parsed, no stand-in probe) is listed with that question's provider error. A new yes/no-only model shows this way until the owner rules it in `yes_no_only`.
- Scores per split, train and held-out apart: answered (a choice among the labels), correct, accuracy (correct over answered), Brier (mean over answered cases of the sum over labels of (p minus truth) squared, probabilities renormalized, a missing one 0), ECE over top-probability buckets [0, 0.5), [0.5, 0.6), ... [0.9, 1.0], cost from the result's usage, errors.
- Best: among classifiers that answered every train case (at least one train case), the highest train accuracy; ties: lower train Brier, lower train cost, name. Held-out never picks.
- Proposed threshold, from the kit's model's train answers when it answered every train case: `accuracy_min` the Wilson 95% (z 1.96) lower bound of train accuracy, `brier_max` the mean of its per-case train Brier terms plus 1.96 standard errors (sample standard deviation, 0 for one case), each rounded to 3 places. For the director to accept (Calibration `accepted`); until then the judge stays advisory (spec judgment#rule-advisory).
- `held_out_meets`: the kit's model answered every held-out case (at least one), held-out accuracy >= `accuracy_min` and held-out Brier <= `brier_max`.
- A bench FAILS when its sandbox or command fails (no bench result line), no classifier answers every train case, or the kit's model, benched (no `--classifier`, or one naming it), is not scored (it did not answer every train case, or it is skipped or not available).
