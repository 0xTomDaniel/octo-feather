#!/usr/bin/env python3
"""The merge ask's rules: a PR's facts read once into a Snapshot, judged by a pure check.

The design: issue #1146 (its design comment); the rules: issue-lifecycle spec #gates-pr-line,
#lanes-one-head (the checks, the judged head), #acceptance-merge-ask-evidence,
#acceptance-merge-ask-no-criterion, #delivery-qa-triage, quality spec #qc-results, the merge ask
(octo-feather-lane --help, merge-ask, its Checks line). Imported by scripts/octo-feather-lane
(`merge-ask` builds one snapshot, checks it and prints check's groups around its own `Checks:
missing` item; `verdict` and `fields` share the review comment's and the report's parsers
below, and `verdict` its review rounds: Round, posted_rounds, recorded_checks, check_set); how
a command finds
this module: the docstring of scripts/correction_lanes.py. Standard
library only (AGENTS.md Rules, kit scripts). The head proof (#lanes-one-head), the carried
checks, the full pass and the gate time (#lanes-checkpoints) are judged here too (#1150).

Interface:

    snapshot(pr, repo, files, read, qc_dir, trend, err=..., lanes, base=None) -> Snapshot
        The one reader: the status FILES (--status), then PR in REPO (None: this directory's)
        through READ, the command's reader ((gh pr view's JSON: body, headRefName, headRefOid,
        statusCheckRollup, baseRefName, comments; the PR's commits or why they are unread)),
        what the tracker skill's key-from-branch and pr-line print for its head branch
        (ParentLine) or its refusal (NoParent), the head's GitHub check facts (Checks), each read
        only when its rule needs it, a failed read kept as Unread, and the qc reports in QC_DIR
        at each commit of the PR. An unreadable status file raises ERR. Spec #gates-merge-order
        (Order): every other open PR on the PR's base branch (gh pr list, its answer validated
        against schemas/gh-pr-list.schema.json), its head fetched (git fetch origin
        pull/N/head) when this repo lacks it, git merge-tree of the two heads, the
        octo-feather-qa --verdict pins its qc.toml demos name at its head (the qc.toml
        validated by octo-feather-contract; one that fails is not read), and that command's
        --json records for them (read by eval_grading.Freshness) at the base (pr_base: BASE,
        --base, else origin/<base branch>) and at the base merged with the head (a
        commit-tree, no ref moved), each run in a scratch detached worktree. The lane's git
        facts over the base (Git: each PR commit's parents, subject,
        files or merge facts, its walk, the lane diff at each when the PR holds a merge), the
        full pass's (Gate: octo-feather-gate config and passed, read along the lane until one
        carries over), the gate time's (Trend: TREND, the state dir's check-runs.jsonl, the
        head's history, gate-budget.toml at the head) and the judged head's check runs, read
        only when a check skipped on the head and a Judged proof carries it. A correction lane's
        replay (Replay, #1226; read only when the verdict comment lists a Check line): its parent
        issue through the tracker skill's issue-view, the clean sample from LANES (the state
        dir's lanes/) and each `## Replay` row's command run at the head, each in its own qc
        sandbox over one GitHub snapshot (_runs; never outside it). The lane's behaviour-neutral
        opt-outs (Snapshot.optouts, #1259): the kit's check-behavior-smoke run here, its lines.
        The code owners files at the head and the merge base (Owned, #1260; _code_owners): their
        lines, the repository owner's login (REPO, else gh repo view; read only when a file
        exists) and the lane's changed paths each gives them, matched by git check-ignore
        (_owned). The built criteria the lane's own commits make stale (Snapshot.stale, #1422):
        qc's set (lane_commits.stale) at the PR head, then at the judged head when it differs.
        The prior rows of the status files at the merge base and the PR head, then the judged
        head when it differs (Snapshot.prior_rows, #1490; _prior_rows: git show). The roles
        the box ran off default while the lane ran (Snapshot.off, #1773; ran_off_default).
    check(s) -> Ask
        Pure, no I/O. Each refusal line the merge ask prints for S, in order, by rule, in the
        parts the command's own item goes between; none when S passes; with what a passing ask
        prints; Ask.order, the merge-order lines (spec #gates-merge-order), and Ask.gate_time,
        never a gap. Ask.tier (Tier, spec #gates-tiers), on any Ask: the tier, its reasons and
        whom the merge waits for (the block's form and the reasons: octo-feather-lane --help,
        merge-ask). Its spec calls' reads (snapshot, _calls): each `*.calls.jsonl` the diff from
        the merge base to the head changes, at both (git show), and each added call's ruling's
        created_at (gh api).

Shared with octo-feather-lane's other commands: bad_checks (lane status), check_runs,
current_runs (ci-start: the one reader of which run stands for a check on a head, #1493), git,
resolution_files (verdict, resolution), full_pass (ci-start: its reads, then its rule), and the
gate time's lines (report: budget_parse, budget_lines, passed_full, numbered_jsonl, stamp), the
roles off default (report: ran_off_default, its overlays now), each
read raising the ERR its caller passes. The plain gh reads (ci_workflows) and head_matches come
from scripts/tracker_calls.py.
"""

__all__ = [  # check's interface, then the helpers octo-feather-lane's other commands share
    "Ask",
    "Checks",
    "Comment",
    "Commit",
    "Gate",
    "Git",
    "Kind",
    "Merge",
    "NoParent",
    "NoWorkflow",
    "Order",
    "ParentLine",
    "Pin",
    "Policy",
    "Record",
    "Reported",
    "Round",
    "Sibling",
    "Snapshot",
    "Tier",
    "Trend",
    "Unread",
    "Withdrawal",
    "Workflows",
    "bad_checks",
    "budget_lines",
    "budget_parse",
    "check",
    "check_runs",
    "check_set",
    "current_runs",
    "full_pass",
    "git",
    "numbered_jsonl",
    "passed_full",
    "posted_rounds",
    "pr_base",
    "ran_off_default",
    "record",
    "recorded_checks",
    "resolution_files",
    "snapshot",
    "stamp",
    "unwrapped",
    "where_key",
    "withdrawn_lines",
]

import contextlib
import dataclasses
import datetime as dt
import functools
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shlex
import statistics
import subprocess
import sys
import tempfile
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, NamedTuple, ParamSpec, Protocol, TypedDict, TypeVar, cast

import lane_cli
import lane_commits
import tomllib
from correction_lanes import DIRECTOR_LOG, MARK, Refused, lane_logs, lane_record, quoted
from eval_grading import Freshness
from handoff_log import MalformedLineError, read_log
from kit_env import kit_python
from lane_cli import Refuse, lanes_dir, pr_number, pr_view, state_dir, take_repo
from tracker_calls import KIT, ci_workflows, gh, head_matches, tracker, utc

# GitHub's closing keywords: a PR body line with one closes that GitHub issue at merge, named
# as #N, as owner/repo#N or by the issue URL.
CLOSES = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b:?\s+"
    r"(?:[\w.-]+/[\w.-]+#|https?://(?:www\.)?github\.com/[\w.-]+/[\w.-]+/issues/|#)(\d+)\b",
    re.IGNORECASE,
)

# GitHub's answer to rules/branches on a plan without rulesets, as gh prints it on stderr `gh: <it>
# (HTTP 403)` (private repo, free plan; 0xTomDaniel/exosurface read 2026-11-05): no ruleset can be
# in force.
NO_RULESETS = "Upgrade to GitHub Pro or make this repository public to enable this feature."


# --- the snapshot ---


@dataclass(frozen=True)
class ParentLine:
    """The lane's parent as the tracker skill names it: KEY (key-from-branch), LINE (pr-line)."""

    key: str
    line: str


@dataclass(frozen=True)
class NoParent:
    """The tracker skill refused to name the parent: WHY, its error as tracker_calls words it."""

    why: str


# --- the checks (spec #lanes-one-head; octo-feather-lane --help, merge-ask Checks line) ---


@dataclass(frozen=True)
class Unread:
    """A read that failed: WHY, its refusal as worded."""

    why: str


@dataclass(frozen=True)
class ReviewLog:
    """The lane's hand-off log as the review facts read it (issue-lifecycle #lanes-review-findings,
    #1592): LANE, the name of the lane record whose `pr` is the PR; VERDICTS, each `review` line's
    verdict, in order (comms #handoff-kind-review); NOTES, the class of each `shadow` line naming
    the PR (comms #handoff-kind-shadow); SPAWNS, its `spawn` lines of role code-reviewer; BLOCKS,
    its `finding` lines of source code-review, blocking (comms #handoff-kind-finding): a lane that
    logged no `review` line still shows its chain."""

    lane: str
    verdicts: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()
    spawns: int = 0
    blocks: int = 0


class OffDefault(NamedTuple):
    """A value a box's role overlay set off its role's committed default (roles spec #role-overlay):
    ROLE (its role file's name), KEY, VALUE, DEFAULT (the role file's value now), FILE (the
    overlay); AT, when the director log's overlay line logged it, '' for one in effect now."""

    role: str
    key: str
    value: str
    default: str
    file: str
    at: str = ""


@dataclass(frozen=True)
class RanOff:
    """The roles the box ran off their committed defaults (ran_off_default): NOW, each value its
    overlays set off default now; REFUSED, each overlay a launch would refuse, `<role>: role
    overlay <file>: <why>`; LOGGED, each overlay line of the director log since the lane's start
    whose value is off default, Unread naming why not read, None when not asked (the report)."""

    now: tuple[OffDefault, ...] = ()
    refused: tuple[str, ...] = ()
    logged: "tuple[OffDefault, ...] | Unread | None" = None


@dataclass(frozen=True)
class Reported:
    """Checks reported on the head: the PR's ROLLUP (gh pr view statusCheckRollup, never empty)
    and, read only when it names a check (name and workflow) twice, RUNS: the head's check runs
    (REST check-runs) and its workflow runs (actions/runs as gh printed them); None otherwise."""

    rollup: list[dict[str, object]]
    runs: tuple[list[dict[str, object]], str] | Unread | None


@dataclass(frozen=True)
class Workflows:
    """No check reported on the head, and the workflow FILES under .github/workflows there."""

    files: list[str]


@dataclass(frozen=True)
class Policy:
    """The BASE branch's required-check policy: gh api's branches/BASE (BRANCH) and
    rules/branches/BASE (RULES), each (its JSON, '') or (None, why it could not be read); RULES
    read only when BRANCH names its required checks, else None."""

    base: str
    branch: tuple[object, str]
    rules: tuple[object, str] | None


@dataclass(frozen=True)
class NoWorkflow:
    """No check reported and no workflow file at the head: the base's POLICY, or why gh could not
    read it."""

    policy: Policy | Unread


@dataclass(frozen=True)
class Checks:
    """The HEAD commit's checks in REPO (None: this directory's): reported, or none reported and
    then the workflow files at it, none and the base's policy, or why the files could not be read
    (Unread)."""

    head: str
    repo: str | None
    at_head: Reported | Workflows | NoWorkflow | Unread


@dataclass(frozen=True)
class Comment:
    """A PR comment as gh printed it: its URL and BODY ("" for none)."""

    url: str
    body: str


# --- the head proof, the full pass and the gate time (#1150; spec #lanes-one-head,
# #lanes-checkpoints) ---

MERGE_PARENTS = 2  # a merge of main has two parents (spec #lanes-one-head)


@dataclass(frozen=True)
class Wrap:
    """A merge W whose second parent is itself a two-parent merge M, read as integrate's landing
    of a worker's merge of main (spec #lanes-one-head, #1332): MERGE, M; LANE, W's first parent;
    MAIN, M's second parent; BESIDE, the files W changes beside M (git diff --name-only M W; none:
    W's tree is M's); KEPT, LANE is an ancestor of M; FIRST, MAIN is on the base's first-parent
    history."""

    merge: str
    lane: str
    main: str
    beside: tuple[str, ...]
    kept: bool
    first: bool


@dataclass(frozen=True)
class Merge:
    """A two-parent merge's facts: ONTO, its second parent is an ancestor of the base; CONFLICT,
    git merge-tree of its parents conflicts; BEYOND, the files it changes beyond git's automatic
    merge (git diff --name-only, split on whitespace), None when its tree is that merge's;
    RESOLUTION, the files its resolution changed (resolution_files), read only when it conflicts
    or changes something beyond; WRAP, a merge not onto the base whose second parent is a merge:
    its wrapper facts. Its status files' facts (_status_rows; the rule: octo-feather-lane --help,
    merge-ask, Status files): REPROVE, the rows to prove again (`<spec>#<id>`); HAND, the rows
    merged by hand (`<file> <row>: ...`), whose files leave BEYOND and RESOLUTION."""

    onto: bool
    conflict: bool = False
    beyond: tuple[str, ...] | None = None
    resolution: tuple[str, ...] = ()
    wrap: Wrap | None = None
    reprove: tuple[str, ...] = ()
    hand: tuple[str, ...] = ()


@dataclass(frozen=True)
class Commit:
    """A commit of the PR: its PARENTS, SUBJECT (git log %s), the FILES a one-parent commit
    changes (git diff-tree), a two-parent merge's MERGE facts."""

    parents: tuple[str, ...]
    subject: str
    files: frozenset[str] = frozenset()
    merge: Merge | None = None


@dataclass(frozen=True)
class Git:
    """The lane's git facts over BASE, read once. HERE: the PR head is a commit in this repo.
    TOPO: `git rev-list --topo-order HEAD ^BASE`, Unread when git refused it. COMMITS: each of those
    commits; WALKS, each one's own `git rev-list --reverse C ^BASE` (git's order, oldest first,
    which every walk between two of them keeps; read only when the PR holds a merge, else the
    one chain's prefix); DIFFS, each one's lane diff (its own diff from its merge base with
    BASE, {path: its hunks (_lane_diff)}, status files aside), read only when the PR holds a merge.
    STATUS: the --status files relative to the repo's top, Unread naming one outside it."""

    base: str
    here: bool = True
    topo: tuple[str, ...] | Unread = ()
    commits: dict[str, Commit] = dataclasses.field(default_factory=dict)
    walks: dict[str, tuple[str, ...]] = dataclasses.field(default_factory=dict)
    diffs: dict[str, dict[str, str]] = dataclasses.field(default_factory=dict)
    status: frozenset[str] | Unread = frozenset()


@dataclass(frozen=True)
class Gate:
    """The full pass's facts (octo-feather-gate --help): CONFIG, `config HEAD`'s exit and identity
    fields ({} when unreadable); PASSES, `passed C`'s record ({} for none) of each lane commit
    read, the head first, then the topo order, up to the first that carries over."""

    config: tuple[int, dict[str, object]]
    passes: dict[str, dict[str, object]] = dataclasses.field(default_factory=dict)


@dataclass(frozen=True)
class Trend:
    """The gate time's facts: PATH, the state dir's check-runs.jsonl, and its ROWS
    (numbered_jsonl; None: no file); HISTORY, the head's last 1000 commits; BUDGET,
    gate-budget.toml at the head (None: no such file); NOW, when they were read. A failed read:
    Unread."""

    path: Path
    rows: tuple[list[tuple[int, dict[str, object]]], list[int]] | Unread | None
    history: frozenset[str] | Unread
    budget: str | Unread | None
    now: dt.datetime


# --- the merge order (#1152, spec #gates-merge-order): the open PRs this merge sets back ---


@dataclass(frozen=True)
class Pin:
    """A stored eval run an open PR's qc.toml demo pins (RUN_ID/SUITE/CASE, RUN), and its
    freshness as octo-feather-qa --verdict --json judged it at the base (MAIN) and at the base
    merged with this lane's head (MERGED)."""

    run: str
    main: Freshness
    merged: Freshness


@dataclass(frozen=True)
class Sibling:
    """Another open PR: NUMBER, head BRANCH, the files git merge-tree finds in conflict between its
    head and this lane's (CONFLICTS), and the runs its demos pin (PINS)."""

    number: int
    branch: str
    conflicts: list[str]
    pins: list[Pin]


@dataclass(frozen=True)
class Order:
    """The other open PRs on BASE (PRS, by number), and each read that failed (UNREAD), one line."""

    base: str
    prs: list[Sibling]
    unread: list[str]


@dataclass(frozen=True)
class Replayed:
    """A replay row's command as merge-ask ran it at the PR head in its own qc sandbox: its EXIT
    (None: it did not run) and its OUT, stdout then stderr; UNSERVED why the sandbox could not
    serve it ('' when it could), WROTE the writes the sandbox discarded (`<kind> <path>`)."""

    exit: int | None
    out: str
    unserved: str = ""
    wrote: tuple[str, ...] = ()


@dataclass(frozen=True)
class Replay:
    """A correction lane's replay facts (spec issue-lifecycle #lanes-correction, #1222): KEY its
    parent issue, CLS the class its title's marker (correction_lanes.MARK) names, PATHS the
    verdict's Check paths, FINDINGS the ids (`<lane> <at>`) of the finding lines its body and
    comments quote (correction_lanes.quoted), SAMPLE the clean lanes the fixed rule picks
    (_sample), RUNS each replayed row's sandboxed run, by its row, TABLE the PR body's `## Replay`
    rows and why a row is unreadable (_replay_table)."""

    key: str
    cls: str
    paths: tuple[str, ...]
    findings: tuple[str, ...]
    sample: tuple[str, ...]
    runs: "dict[Row, Replayed]"
    table: "tuple[list[Row], list[str]] | None" = None  # _replay_table's: None, no section


@dataclass(frozen=True)
class Owned:
    """A code owners file's facts at one end of the lane (spec #gates-tier-areas, #1260): FILE,
    the file GitHub reads (CODE_OWNERS, the first found), ` at the merge base <sha>` after it for
    the base's; OWNER, `@<login>` of the repository's owner; PATHS, each path the lane changes
    whose last matching line names OWNER, with that line's number and text; REFUSED, each line
    whose pattern git reads otherwise than GitHub (number, text, why), none matched when any is."""

    file: str
    owner: str
    paths: tuple[tuple[str, int, str], ...] = ()
    refused: tuple[tuple[int, str, str], ...] = ()


@dataclass(frozen=True)
class Snapshot:
    """A PR's facts, read once."""

    # the parent line (#1147): the PR's BODY, head BRANCH and the PARENT the tracker skill names
    body: str
    branch: str
    parent: ParentLine | NoParent
    # the checks (#1148): the head's CHECKS
    checks: Checks
    # the criterion, review and qc rules (#1149): PR number, HEAD (gh's headRefOid), its COMMITS
    # (sha, subject; newest first) or UNREAD, the gap naming why none were read; the SPECS,
    # {slug: criteria} of the --status files, NAMED when any was passed; the PR's COMMENTS; QC,
    # each PR commit's (lowercase sha) latest qc result per criterion (<spec>#<id>: (result,
    # report name))
    pr: int = 0
    head: str = ""
    commits: list[tuple[str, str]] = dataclasses.field(default_factory=list)
    unread: str = ""
    specs: dict[str, dict[str, dict[str, object]]] = dataclasses.field(default_factory=dict)
    named: bool = False
    comments: list[Comment] = dataclasses.field(default_factory=list)
    qc: dict[str, dict[str, tuple[dict[str, object], str]]] = dataclasses.field(
        default_factory=dict
    )
    # the merge order (#1152): ORDER, the other open PRs on the base, None when not read
    order: Order | None = None
    # the head proof, the carried checks, the full pass and the gate time (#1150): the lane's
    # GIT facts, the full pass's GATE facts, the gate time's TREND, each None when not read (no
    # rule on it); RUNS, the check runs (check_runs) of the judged head and of each commit below
    # it through qc's status-only commits (qc_chain), each (sha, runs), or why they are unread,
    # None when not read (none)
    git: Git | None = None
    gate: Gate | None = None
    trend: Trend | None = None
    runs: tuple[tuple[str, list[dict[str, object]]], ...] | Unread | None = None
    # the review rounds' chain (#1220, spec #lanes-one-head): FORK, git merge-base of the head
    # and the base, '' when not read
    fork: str = ""
    # the correction lane's replay (#1222): None when the lane is none or its verdict lists no
    # check
    replay: Replay | Unread | None = None
    # the lane's behaviour-neutral opt-outs (#1259): (commit, `Behaviour-neutral: <reason>`) each
    # as check-behavior-smoke prints them from FORK to the head, or why unread; None when not read
    optouts: list[tuple[str, str]] | Unread | None = None
    # the code owners files at the head and the merge base (#1260): None when neither has one
    owners: tuple[Owned, ...] | Unread | None = None
    # the lane's spec calls (#1258, spec #gates-tiers): CALLS, those its diff adds, read at the
    # head, and their rulings' times; Unread naming why not (no merge base among them)
    calls: "Calls | Unread | None" = None
    # made stale by this lane (quality spec #qc-reprove, #1422): STALE, each built criterion
    # (<spec>#<id>) the lane's own commits make stale at the judged head (the PR head while none
    # is known), with the changed paths its qc.toml entry covers, as qc finds them
    # (lane_commits.stale); Unread naming why not; None when not read
    stale: "dict[str, tuple[str, ...]] | Unread | None" = None
    # the prior rows (quality spec #qc-prior, #1490): PRIOR_ROWS, each <spec>#<id> whose row in
    # a --status file reads prior at the merge base or at the judged head (the PR head while none
    # is known); Unread naming why not; None when not read
    prior_rows: "frozenset[str] | Unread | None" = None
    # main's built rows (quality spec #qc-prior, #1691): BASE_BUILT, each <spec>#<id> whose row in
    # a --status file reads built at the merge base, with the PR that built it; Unread naming why
    # not; None when not read
    base_built: "dict[str, int] | Unread | None" = None
    # the set-once prior path (issue-lifecycle #spec-status-prior, #1488): PRIOR, each --status
    # file the lane gives its prior set (PriorSet); Unread naming why not; None when not read
    prior: "tuple[PriorSet, ...] | Unread | None" = None
    # the review facts' log (issue-lifecycle #lanes-review-findings, #1592): REVIEW_LOG, the
    # lane's hand-off log (ReviewLog), Unread naming why not; None when not read
    review_log: ReviewLog | Unread | None = None
    # the roles run off default while the lane ran (roles spec #role-overlay, #1773): OFF, the
    # box's overlays now and the director log's overlay lines since the lane record's started_at;
    # None when not read
    off: RanOff | None = None


@dataclass(frozen=True)
class Ask:
    """The merge ask's verdict on a Snapshot. Its gaps, each a refusal line, in six parts in the
    order printed: HEAD (the PR commits, parent line, section and Head; the command's `Checks:
    missing` follows), CHECKS (the Checks rules'), JUDGED (the criterion table to the Judged
    line), CARRIED (the checks skipped on the head, carried from the judged head), FULL (the
    full pass) and REVIEW (the review verdict to the criterion rows against Built and Failed);
    none when it passes. REFUSAL: why nothing can be judged (exit 1, no gap); ABORT: a read the
    full pass needs failed, the refusal alone (exit 1, no gap, no merge order). What a passing
    ask prints and the command reads: SECTION, the `## Merge ask` lines; JUDGED_HEAD and PROOF
    (its head proof line); CLASSES, the review's check classes; SOURCES, each row's decision
    source; JUDGMENTS, the model judgment comments (shown only); ORDER, the merge-order lines
    (shown only, spec #gates-merge-order, on any Ask); NO_CI, the no-CI fact's line on a pass,
    else ''; CURRENT, the head's checks after the current-head projection (the rollup when it
    could not be made); CARRIED_OK, a line per skipped check carried; TIER, the ask's tier
    (Tier, spec #gates-tiers: on any Ask check returns); GATE_TIME, the gate time
    lines (shown only, spec #lanes-checkpoints); ROUNDS, the verdict comment's review rounds, one
    line each, its check lines indented under it; PROVED, the criteria made stale by this lane
    with a pass at the judged head, one line each (shown only, quality spec #qc-reprove)."""

    head: list[str]
    checks: list[str] = dataclasses.field(default_factory=list)
    no_ci: str = ""
    current: list[dict[str, object]] = dataclasses.field(default_factory=list)
    judged: list[str] = dataclasses.field(default_factory=list)
    review: list[str] = dataclasses.field(default_factory=list)
    refusal: str = ""
    section: list[str] = dataclasses.field(default_factory=list)
    judged_head: str | None = None
    proof: str | None = None
    classes: list[str] = dataclasses.field(default_factory=list)
    sources: list[str] = dataclasses.field(default_factory=list)
    judgments: list[str] = dataclasses.field(default_factory=list)
    order: list[str] = dataclasses.field(default_factory=list)
    carried: list[str] = dataclasses.field(default_factory=list)
    full: list[str] = dataclasses.field(default_factory=list)
    abort: str = ""
    carried_ok: list[str] = dataclasses.field(default_factory=list)
    gate_time: list[str] = dataclasses.field(default_factory=list)
    rounds: list[str] = dataclasses.field(default_factory=list)
    replay: str = ""  # the correction lane's `Replay:` line (#1222), '' for none
    tier: "Tier | None" = None  # the ask's tier (spec #gates-tiers), on any Ask check returns
    proved: list[str] = dataclasses.field(default_factory=list)
    # prior criteria the lane's qc judged beside its claims (quality spec #qc-prior): the proved
    # and the gap blocks, shown only (prior_blocks)
    prior: list[str] = dataclasses.field(default_factory=list)
    # the lane's review history beside its verdict, shown only (review_facts)
    facts: list[str] = dataclasses.field(default_factory=list)
    # the roles the box ran off default while the lane ran, shown only (off_default_lines)
    off: list[str] = dataclasses.field(default_factory=list)

    @property
    def gaps(self) -> list[str]:
        return [*self.head, *self.checks, *self.judged, *self.carried, *self.full, *self.review]


class _TrackerError(Exception):
    """A tracker script's refusal, kept as NoParent."""


class _Unread(Exception):  # noqa: N818 (a read that failed, kept as Unread)
    """A read's refusal, kept as Unread."""


class _Gap(Exception):  # noqa: N818 (a rule's refusal line, as merge-ask prints it)
    """A Checks rule's refusal line, raised where the moved code refused."""


def snapshot(  # noqa: PLR0913  each read's input, the command's reader among them
    pr: int,
    repo: str | None,
    files: list[str],
    read: Callable[[], tuple[dict[str, object], list[tuple[str, str]] | str]],
    qc_dir: Path,
    *,
    trend: Path,
    err: type[Exception],
    lanes: Path,
    base: str | None = None,
) -> Snapshot:
    specs = statuses(files, err) if files else {}
    view, commits = read()
    body, branch = str(view["body"] or ""), str(view["headRefName"] or "")
    head = cast("str", view["headRefOid"])
    try:
        key = tracker("key-from-branch", branch, err=_TrackerError).strip()
        line = tracker("pr-line", key, err=_TrackerError).strip()
        parent: ParentLine | NoParent = ParentLine(key, line)
    except _TrackerError as e:
        parent = NoParent(str(e))
    rollup = cast("list[dict[str, object]]", view["statusCheckRollup"] or [])
    at = (
        _reported(head, rollup, repo)
        if rollup
        else _unreported(head, str(view["baseRefName"]), repo)
    )
    raw = cast("list[dict[str, object]]", view["comments"] or [])
    comments = [Comment(str(c.get("url") or ""), str(c.get("body") or "")) for c in raw]
    listed = commits if isinstance(commits, list) else []
    shas = {oid.lower() for oid, _ in listed} | {head.lower()}
    base_branch = str(view["baseRefName"] or "")
    order = _order(pr, head, base_branch or "main", pr_base(base_branch, base), repo)
    g = _git_facts(head, pr_base(base_branch, base), files, err)
    why = ""
    try:
        fork = git("merge-base", head, pr_base(base_branch, base), err=_Unread)[1].strip()
    except _Unread as e:
        fork, why = "", str(e)
    try:
        calls: Calls | Unread = _calls(head, fork, repo) if fork else Unread(why)
    except _Unread as e:
        calls = Unread(str(e))
    s = Snapshot(
        body,
        branch,
        parent,
        Checks(head, repo, at),
        pr=pr,
        head=head,
        commits=listed,
        unread="" if isinstance(commits, list) else commits,
        specs=specs,
        named=bool(files),
        comments=comments,
        qc={sha: qc_latest(qc_dir, sha) for sha in sorted(shas)},
        order=order,
        git=g,
        gate=_gate_facts(g, head),
        trend=_trend(trend, head),
        fork=fork,
        optouts=_optouts(head, fork) if fork else Unread("no merge base of the head and the base"),
        owners=_code_owners(head, fork, repo),
        calls=calls,
        stale=_stale_set(head, pr_base(base_branch, base)),
        prior_rows=_prior_rows(files, fork, head) if fork else Unread(why or "no merge base"),
        base_built=_built_rows(files, fork) if fork else Unread(why or "no merge base"),
        prior=_prior_sets(head, fork, files, why) if files else None,
        review_log=_review_log(pr, repo, lanes),
        off=ran_off_default(_lane_started(pr, repo, lanes), lanes.parent / DIRECTOR_LOG),
    )
    # the judged head's check runs, and each below it through qc's status-only commits: read only
    # when a check skipped on the head and a Judged proof carries it (the rules' own judged head
    # and proof, over the facts read above)
    a = _check(s)
    if a.judged_head and a.judged_head != head.lower():  # made stale at the judged head
        s = dataclasses.replace(s, stale=_stale_set(a.judged_head, pr_base(base_branch, base)))
        if fork:  # prior rows at the judged head
            s = dataclasses.replace(s, prior_rows=_prior_rows(files, fork, a.judged_head))
        a = _check(s)
    s = dataclasses.replace(s, replay=_replay(s, a.classes, repo, lanes))
    if a.refusal or a.abort or not _skipped(a.current) or not a.proof:
        return s
    if not a.judged_head or a.judged_head == head.lower():
        return s
    try:
        runs: tuple[tuple[str, list[dict[str, object]]], ...] | Unread = tuple(
            (
                c,
                check_runs(
                    c, repo, "below the judged head" if i else "the judged head", err=_Unread
                ),
            )
            for i, c in enumerate(qc_chain(s.git or Git(""), a.judged_head))
        )
    except _Unread as e:
        runs = Unread(str(e))
    return dataclasses.replace(s, runs=runs)


def pr_base(ref: str, base: str | None) -> str:
    """The base a PR's commits are read against: BASE (--base) when given, else REF, its base
    branch, on origin."""
    return base or f"origin/{ref or 'main'}"


def git(*args: str, ok: tuple[int, ...] = (0,), err: type[Exception]) -> tuple[int, str]:
    """git ARGS here: (exit, stdout); ERR naming the fix on another exit than OK's."""
    try:
        p = subprocess.run(
            ["git", *args],  # noqa: S607 (git from PATH)
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            check=False,
        )
    except FileNotFoundError:
        msg = "git not on PATH: install git"
        raise err(msg) from None
    if p.returncode not in ok:
        said = (p.stderr or p.stdout).strip().splitlines()
        msg = (
            f"git {' '.join(args[:2])} failed "
            f"({said[-1][:200] if said else f'exit {p.returncode}'}): run merge-ask in the lane "
            "worktree with the PR head and the base fetched (git fetch origin)"
        )
        raise err(msg)
    return p.returncode, p.stdout


def resolution_files(merge: str, *, err: type[Exception]) -> list[str]:
    """The files MERGE's resolution changed: what `git show --remerge-diff` prints for it
    (issue-lifecycle #lanes-one-head), the status-file merge driver's (driver_config)."""
    out = git(
        *driver_config(merge),
        "show",
        "--remerge-diff",
        "--format=",
        "--name-only",
        "-z",
        merge,
        err=err,
    )[1]
    return sorted(filter(None, out.split("\0")))


def driver_config(merge: str) -> tuple[str, ...]:
    """git's own options before a command that remakes MERGE (merge-tree, remerge-diff): the merge
    driver's config from pi-role's one source and MERGE's own tree's attributes (why:
    octo-feather-lane --help, merge-ask, Status files)."""
    role = _pi_role()
    return ("--attr-source", merge, "-c", f"{role.MERGE_DRIVER_KEY}={role.merge_driver()}")


@functools.cache
def _pi_role() -> "_PiRole":
    """scripts/pi-role, the merge driver config's owner, as a module."""
    loader = importlib.machinery.SourceFileLoader("pi_role", str(KIT / "scripts" / "pi-role"))
    spec = importlib.util.spec_from_loader("pi_role", loader)
    assert spec is not None, "a SourceFileLoader always yields a spec"
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return cast("_PiRole", mod)


class _PiRole(Protocol):
    MERGE_DRIVER_KEY: str

    def merge_driver(self) -> str: ...

    def parse(self, path: str) -> tuple[dict[str, Any], str]: ...

    def overlay(self, path: str, fm: dict[str, Any], *, say: bool) -> dict[str, str]: ...

    def overlay_file(self, path: str) -> Path: ...


def gate(*args: str) -> tuple[int, str]:
    """scripts/octo-feather-gate's exit code and stdout (it owns the full pass record and the gate
    configuration)."""
    p = subprocess.run(
        [sys.executable, str(KIT / "scripts" / "octo-feather-gate"), *args],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    return p.returncode, p.stdout


def _git_facts(head: str, base: str, files: list[str], err: type[Exception]) -> Git:
    """Git's reads (its docstring): a failed read of a listed commit raises ERR."""

    def run(*args: str, ok: tuple[int, ...] = (0,)) -> str:
        return git(*args, ok=ok, err=err)[1]

    here = not git("cat-file", "-e", f"{head}^{{commit}}", ok=(0, 1, 128), err=err)[0]
    try:
        topo = tuple(git("rev-list", "--topo-order", head, f"^{base}", err=_Unread)[1].split())
    except _Unread as e:
        return Git(base, here, Unread(str(e)))
    status = _status(files)
    subjects = dict(
        cast("tuple[str, str]", tuple(ln.split("\0", 1)))
        for ln in run("log", "--format=%H%x00%s", head, f"^{base}").split("\n")
        if "\0" in ln
    )
    commits: dict[str, Commit] = {}
    walks: dict[str, tuple[str, ...]] = {}
    for k in lane_commits.commits(head, base, run):
        c, parents = k.sha, k.parents
        subject = subjects[c].strip()
        if len(parents) == 1:
            commits[c] = Commit(parents, subject, k.files)
        elif len(parents) == MERGE_PARENTS:
            commits[c] = Commit(
                tuple(parents),
                subject,
                merge=_merge(c, (parents[0], parents[1]), base, head, err),
            )
        else:
            commits[c] = Commit(tuple(parents), subject)
    merged = any(len(k.parents) > 1 for k in commits.values())
    for i, c in enumerate(commits):  # one chain of commits has one walk order: its own
        walks[c] = (
            tuple(run("rev-list", "--reverse", c, f"^{base}").split())
            if merged
            else tuple(commits)[: i + 1]
        )
    diffs: dict[str, dict[str, str]] = {}
    if merged:  # a lane diff is read for a merge only
        aside: frozenset[str] = status if isinstance(status, frozenset) else frozenset()
        for c in commits:
            mb = run("merge-base", c, base).strip()
            out = run("diff", "--raw", "--no-renames", "--no-abbrev", "-z", mb, c).split("\0")
            raw = {f: m for m, f in zip(out[0::2], out[1::2], strict=False) if f and f not in aside}
            diffs[c] = _lane_diff(raw, _patch(mb, c, err))
    return Git(base, here, topo, commits, walks, diffs, status)


def _stale_set(at: str, base: str) -> dict[str, tuple[str, ...]] | Unread:
    """Each built criterion the lane's own commits over BASE make stale at AT, with the changed
    paths its qc.toml entry covers: qc's own set (lane_commits.stale, quality spec #qc-reprove),
    read in this repo; Unread naming why not."""
    try:
        top = git("rev-parse", "--show-toplevel", err=_Unread)[1].strip()
        found = lane_commits.stale(top, at, base)
    except (_Unread, OSError, ValueError, subprocess.SubprocessError) as e:
        return Unread(f"{type(e).__name__}: {e}")
    return {cid: tuple(paths) for _status, _anchor, cid, paths in found}


def _prior_rows(files: list[str], *revs: str) -> frozenset[str] | Unread:
    """Each <spec>#<id> whose row in a status file of FILES reads prior at any of REVS (git show;
    a file absent at a rev, or unreadable there, has none: octo-feather-spec-status check owns its
    form); Unread naming why not."""
    out: set[str] = set()
    try:
        for rev in revs:
            out |= {c for c, row in _rows_at(files, rev).items() if row.get("status") == "prior"}
    except (_Unread, ValueError) as e:
        return Unread(f"the status files' prior rows not read ({e})")
    return frozenset(out)


def _built_rows(files: list[str], rev: str) -> dict[str, int] | Unread:
    """Each <spec>#<id> whose row in a status file of FILES reads built at REV, with the PR that
    built it (git show, as _prior_rows reads them); Unread naming why not."""
    try:
        rows = _rows_at(files, rev)
    except (_Unread, ValueError) as e:
        return Unread(f"the status files' built rows not read ({e})")
    return {
        c: pr
        for c, row in rows.items()
        if row.get("status") == "built" and isinstance(pr := row.get("pr"), int)
    }


def _rows_at(files: list[str], rev: str) -> dict[str, dict[str, object]]:
    """Each <spec>#<id> row of a status file of FILES at REV (git show; a file absent at REV, or
    unreadable there, has none: octo-feather-spec-status check owns its form); _Unread or
    ValueError naming why not."""
    out: dict[str, dict[str, object]] = {}
    top = Path(git("rev-parse", "--show-toplevel", err=_Unread)[1].strip())
    git("cat-file", "-e", f"{rev}^{{commit}}", err=_Unread)
    for f in files:
        rel = Path(f).resolve().relative_to(top.resolve()).as_posix()
        rc, text = git("show", f"{rev}:{rel}", ok=(0, 128), err=_Unread)
        try:
            d = cast("object", json.loads(text)) if rc == 0 else None
        except ValueError:
            continue
        # isinstance checks, no schema library: kit scripts stay stdlib-only (AGENTS.md
        # Rules), as statuses() reads the same file
        if not isinstance(d, dict):
            continue
        d_ = cast("dict[str, object]", d)
        spec, rows = d_.get("spec"), d_.get("criteria")
        if not isinstance(spec, str) or not isinstance(rows, dict):
            continue
        slug = re.sub(r"\.spec\.html$", "", Path(spec).name)
        out |= {
            f"{slug}#{k}": cast("dict[str, object]", v)
            for k, v in cast("dict[str, object]", rows).items()
            if isinstance(v, dict)
        }
    return out


def _patch(old: str, new: str, err: type[Exception]) -> str:
    """`git diff -U0` of OLD to NEW, its bytes decoded losslessly (a file need not be UTF-8), the
    user's diff settings that change its form set aside."""
    args = ["diff", "-U0", "--no-renames", "--no-color", "--no-ext-diff", "--no-textconv"]
    args += ["--src-prefix=a/", "--dst-prefix=b/", old, new]
    p = subprocess.run(  # bytes: git() decodes its text strictly
        ["git", *args],  # noqa: S607 (git from PATH)
        capture_output=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    if p.returncode:
        git(*args, err=err)  # git's refusal, named as every read here names it
    return p.stdout.decode(errors="surrogateescape")


def _lane_diff(raw: dict[str, str], patch: str) -> dict[str, str]:
    """Each file's hunks in the lane's diff (spec #lanes-one-head: hunk by hunk wherever main's
    changes elsewhere in a file moved its lines), from RAW, {path: its `git diff --raw` line},
    and PATCH, git diff -U0 of the same commits: its modes and status, then each hunk's removed
    and added lines, git's `@@` line numbers aside. A binary file, or one whose path git quotes,
    is its raw line, blob ids and all, as before."""
    sections: dict[str, list[str] | None] = {}  # None: binary
    for part in re.split(r"^diff --git ", patch, flags=re.MULTILINE)[1:]:
        head, *body = part.split("\n")
        at = next((i for i, ln in enumerate(body) if ln.startswith("@@")), len(body))
        binary = any(ln.startswith(("Binary files ", "GIT binary patch")) for ln in body[:at])
        hunks = ["@@" if ln.startswith("@@") else ln for ln in body[at:] if ln]
        had = sections.get(head, [])  # a type change is two sections
        sections[head] = None if binary or had is None else [*had, *hunks]
    out: dict[str, str] = {}
    for f, m in raw.items():
        hunks = sections.get(f"a/{f} b/{f}")
        if hunks is None:
            out[f] = m
            continue
        src, dst, _, _, st = m.lstrip(":").split()
        out[f] = "\n".join([f"{src} {dst} {st}", *hunks])
    return out


def _merge(c: str, parents: tuple[str, str], base: str, head: str, err: type[Exception]) -> Merge:
    """Merge's reads for merge C of PARENTS (ours, theirs): the rest only when theirs is on BASE;
    HEAD, the PR head its REPROVE rows are built at."""
    ours, theirs = parents
    if git("merge-base", "--is-ancestor", theirs, base, ok=(0, 1), err=err)[0]:
        return Merge(onto=False, wrap=_wrap(c, ours, theirs, base, err))
    rc, out = git(
        *driver_config(c),
        "merge-tree",
        "--write-tree",
        "--no-messages",
        ours,
        theirs,
        ok=(0, 1),
        err=err,
    )
    auto, tree = (
        out.split("\n", 1)[0].strip(),
        git("rev-parse", f"{c}^{{tree}}", err=err)[1].strip(),
    )
    beyond = (
        None if auto == tree else tuple(git("diff", "--name-only", auto, tree, err=err)[1].split())
    )
    reprove, hand, settled = _status_rows(c, parents, head, beyond or (), err)
    if beyond is not None:
        beyond = tuple(f for f in beyond if f not in settled) or None
    resolution = tuple(resolution_files(c, err=err)) if rc or beyond is not None else ()
    resolution = tuple(f for f in resolution if f not in settled)
    return Merge(
        onto=True,
        conflict=bool(rc),
        beyond=beyond,
        resolution=resolution,
        reprove=reprove,
        hand=hand,
    )


_ABSENT = "absent"  # a row or key one side lacks, as the status rows name it


def _status_rows(
    c: str,
    parents: tuple[str, str],
    head: str,
    beyond: tuple[str, ...],
    err: type[Exception],
) -> tuple[tuple[str, ...], tuple[str, ...], frozenset[str]]:
    """(REPROVE, HAND, the files settled by hand: each in HAND, no row or key of it refused) of
    merge C's status files among the files both PARENTS changed and those it changes BEYOND git's
    merge (which: octo-feather-lane --help, merge-ask, Status files), each side read at its commit
    (no file: {}) and judged by the row rule's own settle. A side that is no JSON object is left
    to today's path."""
    ours, theirs = parents
    rc, mb = git("merge-base", ours, theirs, ok=(0, 1), err=err)
    if rc:
        return (), (), frozenset()
    mb = mb.split()[0]

    def names(a: str, b: str) -> set[str]:
        return set(filter(None, git("diff", "--name-only", "-z", a, b, err=err)[1].split("\0")))

    cands = sorted(names(mb, ours) & names(mb, theirs) | set(beyond))
    if not cands:
        return (), (), frozenset()
    said = git("--attr-source", c, "check-attr", "-z", "merge", "--", *cands, err=err)[1]
    out = said.split("\0")
    files = [
        p for p, _, v in zip(out[0::3], out[1::3], out[2::3], strict=False) if v == "octo-status"
    ]
    rule = _spec_status()
    reprove: list[str] = []
    hand: list[str] = []
    settled: set[str] = set()
    for f in files:
        sides = [_status_at(at, f, err) for at in (mb, ours, theirs, c, head)]
        if any(x is None for x in sides):
            continue
        o, a, b, merged, at_head = (x or {} for x in sides)
        rows = [_rows(x) for x in (o, a, b, merged, at_head)]
        slug = re.sub(r"\.status\.json$", "", Path(f).name)
        slug = re.sub(r"\.spec\.html$", "", Path(str(merged.get("spec") or slug)).name)
        ro, ra, rb, rm, rh = rows
        ids = list(dict.fromkeys([*ra, *rb, *ro, *rm]))
        reprove += [
            f"{slug}#{i}"
            for i in ids
            if ro.get(i, _ABSENT) not in (ra.get(i, _ABSENT), rb.get(i, _ABSENT))
            and _status_of(rh.get(i)) == "built"
        ]
        if f not in beyond:
            continue
        rule_writes = rule.settle(o, a, b)
        want = _rows(rule_writes.merged)
        refused = {  # each row alone through the rule: one it refuses keeps today's path
            i
            for i in ids
            if rule.settle(
                *({"criteria": {i: x[i]} if i in x else {}} for x in (ro, ra, rb))
            ).refused
        }
        keys = [k for k in dict.fromkeys([*rule_writes.merged, *merged]) if k != "criteria"]
        top = len(rule_writes.refused) > len(refused)  # a top-level key refused
        diff = [
            f"{f} {i}: the merge holds {_shown(rm.get(i, _ABSENT))}, the row rule writes "
            f"{_shown(want.get(i, _ABSENT))}"
            for i in ids
            if i not in refused and rm.get(i, _ABSENT) != want.get(i, _ABSENT)
        ]
        diff += [
            f"{f} key {k}: the merge holds {_shown(merged.get(k, _ABSENT))}, the row rule writes "
            f"{_shown(rule_writes.merged.get(k, _ABSENT))}"
            for k in ([] if top else keys)
            if merged.get(k, _ABSENT) != rule_writes.merged.get(k, _ABSENT)
        ]
        hand += diff
        if diff and not refused and not top:
            settled.add(f)
    return tuple(dict.fromkeys(reprove)), tuple(hand), frozenset(settled)


def _status_at(at: str, path: str, err: type[Exception]) -> dict[str, object] | None:
    """Status file PATH at commit AT as a JSON object ({} when AT has none); None when it is no
    JSON object."""
    rc, text = git("show", f"{at}:{path}", ok=(0, 128), err=err)
    if rc:
        return {}
    try:
        data: object = json.loads(text)
    except ValueError:
        return None
    return cast("dict[str, object]", data) if isinstance(data, dict) else None


def _rows(d: dict[str, object]) -> dict[str, object]:
    """A status file's criteria rows ({} when it has none as an object)."""
    rows = d.get("criteria")
    return cast("dict[str, object]", rows) if isinstance(rows, dict) else {}


def _status_of(row: object) -> object:
    """A row's status, None for no row."""
    return cast("dict[str, object]", row).get("status") if isinstance(row, dict) else None


def _shown(v: object) -> str:
    """A row or key's value as the hand-merge gap shows it: compact JSON, or absent."""
    return _ABSENT if v == _ABSENT else json.dumps(v, separators=(",", ":"))


def _wrap(c: str, ours: str, theirs: str, base: str, err: type[Exception]) -> Wrap | None:
    """Wrap's reads for merge C of OURS and THEIRS; None when THEIRS is no two-parent merge."""
    parents = git("rev-list", "--parents", "-n", "1", theirs, err=err)[1].split()[1:]
    if len(parents) != MERGE_PARENTS:
        return None
    beside = git("diff", "--name-only", "--no-renames", "-z", theirs, c, err=err)[1]
    kept = not git("merge-base", "--is-ancestor", ours, theirs, ok=(0, 1), err=err)[0]
    line = git("rev-list", "--first-parent", base, err=err)[1].split()
    return Wrap(
        theirs, ours, parents[1], tuple(filter(None, beside.split("\0"))), kept, parents[1] in line
    )


def unwrapped(w: Wrap, base: str) -> list[str]:
    """Each condition wrapper W fails (spec #lanes-one-head, #1332), naming the commits."""
    m = w.merge[:12]
    failed: list[str] = []
    if w.beside:
        failed.append(
            f"condition 1 fails: it changes {', '.join(w.beside)} beside {m} (adds to it)"
        )
    if not w.kept:
        failed.append(
            f"condition 2 fails: its first parent {w.lane[:12]} is not an ancestor of {m} "
            "(drops lane commits)"
        )
    if not w.first:
        failed.append(
            f"condition 3 fails: {m}'s second parent {w.main[:12]} is not on {base}'s "
            "first-parent history (a merge of another branch, not of main)"
        )
    return failed


def _status(files: list[str]) -> frozenset[str] | Unread:
    """The --status FILES relative to this repo's top; Unread naming one outside it."""
    try:
        top = os.path.realpath(git("rev-parse", "--show-toplevel", err=_Unread)[1].strip())
    except _Unread as e:
        return Unread(str(e))
    out: set[str] = set()
    for f in files:
        rel = os.path.relpath(os.path.realpath(f), top)
        if rel.startswith(".."):
            return Unread(
                f"--status {f} is outside this repo ({top}): run merge-ask in the lane worktree, "
                "naming its status file"
            )
        out.add(rel)
    return frozenset(out)


def _gate_facts(g: Git, head: str) -> Gate:
    """Gate's reads: HEAD's identity, then each lane commit's record until one carries over."""
    rc, out = gate("config", head)
    try:
        raw: object = json.loads(out) if rc == 0 else {}
    except ValueError:
        raw = {}
    facts = Gate((rc, cast("dict[str, object]", raw) if isinstance(raw, dict) else {}))
    if not g.here or not facts.config[1] or isinstance(g.topo, Unread):
        return facts  # the full pass stops there
    for c in [head, *(r for r in g.topo if r.lower() != head.lower())]:
        rc, out = gate("passed", c)
        try:
            rec: object = json.loads(out) if rc == 0 else None
        except ValueError:
            rec = None
        facts.passes[c] = cast("dict[str, object]", rec) if isinstance(rec, dict) else {}
        if _carries(g, facts.config[1], head, c, facts.passes[c]) == []:
            break
    return facts


def _trend(path: Path, head: str) -> Trend:
    """Trend's reads: PATH, the head's history, gate-budget.toml at it."""
    try:
        rows: tuple[list[tuple[int, dict[str, object]]], list[int]] | Unread | None = (
            numbered_jsonl(path)
        )
    except (OSError, UnicodeDecodeError) as e:
        rows = Unread(str(e))
    try:
        history: frozenset[str] | Unread = frozenset(
            git("rev-list", "--max-count=1000", head, err=_Unread)[1].split()
        )
    except _Unread as e:
        history = Unread(str(e))
    try:
        rc, text = git("show", f"{head}:{BUDGET}", ok=(0, 128), err=_Unread)
        budget: str | Unread | None = None if rc else text
    except _Unread as e:
        budget = Unread(str(e))
    now = dt.datetime.now(dt.UTC).replace(microsecond=0)
    return Trend(path, rows, history, budget, now)


def _reported(head: str, rollup: list[dict[str, object]], repo: str | None) -> Reported:
    """Reported's reads: the head's runs only when the rollup names a check twice."""
    checks = [c for c in rollup if c.get("__typename") == "CheckRun"]
    keys = [(str(c.get("name")), str(c.get("workflowName"))) for c in checks]
    if len(keys) == len(set(keys)):
        return Reported(rollup, None)
    try:
        runs = check_runs(head, repo, "the PR head", err=_Unread)
        out = gh(
            ["api", f"repos/{repo or '{owner}/{repo}'}/actions/runs?head_sha={head}&per_page=100"],
            f"read workflow identities on {head[:12]} (gh auth status)",
            err=_Unread,
        )
    except _Unread as e:
        return Reported(rollup, Unread(str(e)))
    return Reported(rollup, (runs, out))


def _unreported(head: str, base: str, repo: str | None) -> Workflows | NoWorkflow | Unread:
    """No check reported: the workflow files at HEAD, and only when there are none BASE's policy."""
    try:  # an unreadable no-CI fact is this one item failing closed, never an abort of the check
        wf = ci_workflows(repo, head, err=_Unread)[0]
        if wf:
            return Workflows(wf)
    except _Unread as e:
        return Unread(str(e))
    try:
        branch = _api(repo, f"branches/{base}")
        try:
            _branch_required(branch[0])
        except (KeyError, TypeError):
            return NoWorkflow(Policy(base, branch, None))
        return NoWorkflow(Policy(base, branch, _api(repo, f"rules/branches/{base}")))
    except _Unread as e:
        return NoWorkflow(Unread(str(e)))


def _api(repo: str | None, path: str) -> tuple[object, str]:
    """gh api repos/REPO/PATH: (its JSON, '') or (None, why: gh's last line, or no JSON)."""
    try:
        p = subprocess.run(
            ["gh", "api", f"repos/{repo or '{owner}/{repo}'}/{path}"],  # noqa: S607 (gh from PATH)
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            check=False,
        )
    except FileNotFoundError as e:
        msg = "gh not on PATH: install the GitHub CLI and log in (just install-check)"
        raise _Unread(msg) from e
    err = (p.stderr or p.stdout).strip().splitlines()
    if p.returncode:
        return None, err[-1][:200] if err else f"exit {p.returncode}"
    try:
        return json.loads(p.stdout), ""
    except ValueError:
        return None, f"no JSON ({p.stdout[:80]!r})"


def check_runs(
    sha: str, repo: str | None, what: str, *, err: type[Exception]
) -> list[dict[str, object]]:
    """GitHub's check runs on commit SHA (REST check-runs, the latest of each), each {id, name,
    status, conclusion, html_url}. WHAT names the commit in a refusal, raised as ERR."""
    out = gh(
        ["api", f"repos/{repo or '{owner}/{repo}'}/commits/{sha}/check-runs?per_page=100"],
        f"read the check runs of {sha[:12]}, {what} (gh auth status)",
        err=err,
    )
    try:
        data = json.loads(out)
        got = cast("list[object]", data["check_runs"])
        if data.get("total_count", len(got)) > len(got):
            msg = "incomplete check runs"
            raise ValueError(msg)  # noqa: TRY301 (refused below, as every malformed page)
    except (ValueError, KeyError, TypeError) as e:
        msg = (
            f"gh api check-runs of {sha[:12]} printed no check runs: check the gh on PATH "
            f"({out[:100]!r})"
        )
        raise err(msg) from e
    return [cast("dict[str, object]", r) for r in got if isinstance(r, dict)]


def current_runs(runs: Iterable[dict[str, object]], by: str) -> dict[str, dict[str, object]]:
    """Of RUNS on one head (check runs, or workflow runs), the one that stands for each check,
    keyed by str(its BY field): the newest (highest id), save that a skipped run never hides one
    that is not, whatever their order (#1493: a skipped duplicate from a push while the PR was a
    draft, after the green run)."""
    out: dict[str, dict[str, object]] = {}
    for r in runs:
        k = str(r.get(by))
        out[k] = max(
            (out.get(k, r), r),
            key=lambda r: (
                str(r.get("conclusion") or "").lower() != "skipped",
                int(str(r.get("id") or 0)),
            ),
        )
    return out


def statuses(files: list[str], err: type[Exception]) -> dict[str, dict[str, dict[str, object]]]:
    """{spec slug: criteria} from each --status file; ERR naming the first unreadable one."""
    specs: dict[str, dict[str, dict[str, object]]] = {}
    for f in files:
        try:
            d = json.loads(Path(f).read_text())
            slug = re.sub(r"\.spec\.html$", "", Path(d["spec"]).name)
            crit = d["criteria"]
            assert isinstance(crit, dict)
            assert all(isinstance(v, dict) for v in cast("dict[str, object]", crit).values())
        except (OSError, ValueError, KeyError, TypeError, AssertionError) as e:
            msg = (
                f"--status {f} is not a readable status file ({type(e).__name__}: {e}): name "
                "docs/specs/<slug>.status.json"
            )
            raise err(msg) from None
        specs[slug] = cast("dict[str, dict[str, object]]", crit)
    return specs


def qc_latest(d: Path, judged: str) -> dict[str, tuple[dict[str, object], str]]:
    """Each criterion's (<spec>#<id>) latest result in the qc reports in D at the JUDGED head,
    with its report's name (reports: octo-feather-qc --help, Report; OCTO_FEATHER_QC_DIR as
    there)."""
    latest: dict[str, tuple[dict[str, object], str]] = {}
    for p in sorted(
        d.glob(f"{judged.lower()}-*.json"),
        key=lambda p: (p.name.split("-")[1], p.stat().st_mtime_ns),
    ):
        # <head>-<UTC stamp>-<runid>.json, oldest first: a rerun's result replaces the earlier one
        try:
            rep = json.loads(p.read_text(encoding="utf-8"))
            spec, results = str(rep.get("spec")), list(rep.get("results") or [])
        except (OSError, ValueError, AttributeError, TypeError):
            continue
        for r in cast("list[object]", results):
            if isinstance(r, dict) and "id" in r:
                r_ = cast("dict[str, object]", r)
                latest[f"{spec}#{r_['id']}"] = (r_, p.name)
    return latest


# --- the check ---


def check(s: Snapshot) -> Ask:
    a = dataclasses.replace(_check(s), tier=tier(s))
    return dataclasses.replace(a, order=merge_order(s.order)) if s.order else a


def parent_line(s: Snapshot) -> list[str]:
    """Spec #gates-pr-line: the body carries the tracker skill's pr-line for the lane's parent
    (the key its key-from-branch reads from the PR branch), and closes no other GitHub issue."""
    if isinstance(s.parent, NoParent):
        return [
            (
                f"parent line: cannot name it for branch {s.branch!r} ({s.parent.why}); "
                "push the lane from its lane branch (docs/adr/0011)"
            )
        ]
    key, want = s.parent.key, s.parent.line
    lines = [ln.strip() for ln in s.body.splitlines()]
    got = [
        ln
        for ln in lines
        if ln == want
        or (ln.startswith(want) and not re.match(r"[\w-]", ln[len(want) : len(want) + 1]))
    ]
    out = (
        []
        if got
        else [
            (
                f"parent line: missing; add the line `{want}` "
                f"(the tracker skill's pr-line {key}) to the PR body"
            )
        ]
    )
    for ln in lines:
        for m in CLOSES.finditer(ln):
            if ln in got and m.end() <= len(want):
                # the parent line's own closing link (GitHub: Closes #<parent>), never the rest
                # of its line
                continue
            out.append(
                f"parent line: `{ln[:80]}` closes GitHub issue #{m.group(1)}, "
                f"not the lane's parent line `{want}`; remove it (the supervisor's close moves "
                "each ticket to done with the tracker skill's issue-done)"
            )
    return out


class _RefusedError(Exception):
    """The head proof refused (a commit not in the repo, a status file outside it): its message."""


def _proved(
    s: Snapshot, judged: str, head: str, **kw: "str | dict[str, str] | dict[str, Carry] | None"
) -> tuple[str | None, list[str]] | _RefusedError:
    """head_proof over S's git facts (KW its at, kept, rerun, resolved, carried), or its
    refusal."""
    try:
        return head_proof(s.git or Git(""), judged, head, **kw)  # pyright: ignore[reportArgumentType]
    except _RefusedError as e:
        return e


def _why(p: tuple[str | None, list[str]] | _RefusedError) -> tuple[str | None, list[str]]:
    """(proof line, why not) of a head proof, a refusal its one why."""
    return (None, [str(p)]) if isinstance(p, _RefusedError) else p


def _check(s: Snapshot) -> Ask:
    pr, head = s.pr, s.head
    checks, no_ci, current = head_checks(s.checks)
    # --- the PR's commits, the parent line, the section and its Head ---
    first = [f"PR commits: {s.unread}"] if s.unread else []
    first += parent_line(s)
    sec = section(s.body)
    if sec is None:
        first.append(
            "`## Merge ask` section: none in the PR body; add it (format: octo-feather-lane with "
            "no arguments)"
        )
    lines = sec or []
    stale = s.stale if isinstance(s.stale, dict) else {}
    no_crit = no_criterion(lines, s.commits, s.specs, pr, {c.split("#", 1)[1] for c in stale})
    if not s.named and not no_crit:  # a lane that claims a criterion names its status files
        return Ask([], checks, no_ci, current, refusal=NO_STATUS)
    h = field(lines, "Head")
    if not h or not h[1]:
        first.append(f"Head: missing; add `Head: {head}`")
    elif not head_matches(h[1].strip("`"), head):
        first.append(
            f"Head: names {h[1]}, the PR's head is {head[:12]} (stale): judge {head[:12]} (qc, "
            "review) and rewrite the section for it"
        )
    # --- the criterion table, qc's insufficient evidence, the judged head and its proof ---
    judged_gaps, t, rows, judged = criteria(s, lines, no_crit=no_crit)
    resolved = resolution_verdicts(s.comments)
    judged, proof, why = judged_proof(s, lines, judged, resolved, no_crit=no_crit)
    judged_gaps += why
    why, proved = made_stale(s, lines, judged)
    judged_gaps += why
    judged_gaps += prove_again(s, judged)
    judged_gaps += hand_merged(s)
    # --- the checks skipped on the head, carried from the judged head; the full pass ---
    carried, carried_ok = carried_checks(current, head, judged, proof, s.runs)
    try:
        full = [f"Full pass: {w}" for w in full_pass_of(s.git, s.gate, head)] if s.gate else []
    except _AbortError as e:
        return Ask([], checks, no_ci, current, abort=str(e))
    # --- the review verdict and its check classes, Built, Failed, the rows against them ---
    rest, classes, rounds = review(s, lines, judged, resolved)
    gaps, named_built = prior_affected(s, lines, judged)
    rest += gaps
    gaps, built = built_ids(s, lines, no_crit=no_crit)
    rest += gaps
    gaps, fails = failed(s, lines)
    rest += gaps
    prior, prior_built = prior_blocks(s, judged)
    prior += named_built
    if t is not None:  # a prior criterion proved counts in Built, with no row (quality #qc-prior)
        rest += rows_against(rows, built - prior_built, fails, set(proved) | prior_built)
    gaps, replayed = replay(s)
    rest += gaps
    rest += code_owner_gaps(s.owners)
    return Ask(
        first,
        checks,
        no_ci,
        current,
        judged_gaps,
        rest,
        section=lines,
        judged_head=judged,
        proof=proof,
        classes=classes,
        sources=sources(s, rows, judged),
        judgments=judgment_lines(s.comments),
        carried=carried,
        full=full,
        carried_ok=carried_ok,
        gate_time=gate_time(s.git, s.trend, head) if s.trend else [],
        rounds=rounds,
        replay=replayed,
        proved=[PROVED.format(judged=(judged or "")[:12]), *proved.values()] if proved else [],
        prior=prior,
        facts=review_facts(s),
        off=off_default_lines(s.off),
    )


def criteria(  # noqa: C901, PLR0912  one branch per row gap, in the order printed
    s: Snapshot, lines: list[str], *, no_crit: bool
) -> tuple[list[str], int | None, dict[str, str], str | None]:
    """(the criterion table's gaps, its header's index, {criterion: qc verdict} of its rows, the
    one head they judge) (spec #acceptance-merge-ask-evidence, quality #qc-results)."""
    pr, head, specs = s.pr, s.head, s.specs
    miss: list[str] = []
    rows: dict[str, str] = {}
    judged_at: set[str] = set()
    t = next(
        (
            i
            for i, ln in enumerate(lines)
            if re.fullmatch(
                r"\|\s*criterion\s*\|\s*qc verdict\s*\|\s*judged\s*\|\s*evidence\s*\|",
                ln.strip(),
                re.IGNORECASE,
            )
        ),
        None,
    )
    if t is None:
        old = any(
            re.fullmatch(
                r"\|\s*criterion\s*\|\s*qc verdict\s*\|\s*evidence\s*\|", ln.strip(), re.IGNORECASE
            )
            for ln in lines
        )
        if not no_crit:
            miss.append(
                f"criterion table: {'no judged column' if old else 'missing'}; add `| criterion "
                "| qc verdict | judged | evidence |` with one row per claimed criterion, judged "
                "naming the head `just qc` judged"
            )
    else:
        for ln in lines[t + 1 :]:
            if not ln.strip().startswith("|"):
                break
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            if len(cells) != ROW_CELLS:
                miss.append(
                    f"criterion row `{ln.strip()}`: needs 4 cells, criterion | qc verdict | "
                    "judged <sha> | evidence"
                )
                continue
            cid, why = resolve(cells[0], specs)
            v = cells[1].strip("`*").lower()
            if not cid:
                miss.append(f"criterion row: {why}")
                continue
            if cid in rows:
                miss.append(f"criterion row {cid}: listed twice; keep one")
            if v == "insufficient evidence":  # a result, never a failure to triage (#qc-results)
                miss.append(
                    f"criterion row {cid}: insufficient evidence is never triaged; rerun just qc "
                    "on it until it gives pass or fail"
                )
            elif v not in ("pass", "fail"):
                miss.append(
                    f"criterion row {cid}: qc verdict {cells[1]!r}; write pass or fail, as the qc "
                    "report says"
                )
            if not cells[3]:
                miss.append(
                    f"criterion row {cid}: no evidence; name the qc report and the command it ran"
                )
            sha, why = judged_sha(cells[2], s.commits, head, pr)
            if sha:
                judged_at.add(sha)
            else:
                miss.append(f"criterion row {cid}: {why}")
            rows[cid] = v
        if not rows and not no_crit:
            miss.append("criterion table: no rows; add one per claimed criterion")
    judged = next(iter(judged_at)) if len(judged_at) == 1 else None
    if len(judged_at) > 1:
        miss.append(
            f"criterion table: rows name {len(judged_at)} judged heads "
            f"({', '.join(sorted(x[:12] for x in judged_at))}); qc and the review judge one "
            "head: run just qc, naming every criterion the lane builds, and the review on one "
            "integrated head"
        )
    if judged and specs:
        miss += qc_insufficient(s.qc.get(judged, {}), judged, set(specs))
    return miss, t, rows, judged


def judged_proof(
    s: Snapshot, lines: list[str], judged: str | None, resolved: dict[str, str], *, no_crit: bool
) -> tuple[str | None, str | None, list[str]]:
    """(the judged head, its proof line to the PR head, the gaps): with no criterion the
    review verdict's head, or past a resolved merge the head qc judged; the Judged line names
    its proof (spec #lanes-one-head)."""
    head = s.head
    miss: list[str] = []
    jl = field(lines, "Judged")
    if no_crit:  # no qc: the review verdict's head is the judged head (spec #lanes-one-head)
        judged, why = verdict_head(lines, s.comments, s.commits, head, s.pr)
        miss += [why] if why else []
        # a resolved merge after it: the head qc judged (the PR head past qc's status-only
        # commits) is judged, the review verdict kept below by its resolution verdict; a refused
        # proof leaves it (named by the proof below)
        if judged and resolved:
            plain = _proved(s, judged, head)
            if not isinstance(plain, _RefusedError) and plain[1]:
                kept = _proved(s, judged, head, resolved=resolved)
                if not isinstance(kept, _RefusedError) and not kept[1]:
                    judged = qc_followed(s.git or Git(""), head)
    if not judged:
        return None, None, miss
    proof, why = _why(_proved(s, judged, head))
    miss += [f"Judged: {w}" for w in why]
    if (
        proof
        and (not no_crit or jl or judged != head.lower())
        and (not jl or jl[1].strip("`") != proof)
    ):
        miss.append(
            f"Judged: {'names ' + repr(jl[1]) if jl else 'missing'}; add the check's proof line "
            f"`Judged: {proof}`"
        )
    return judged, proof, miss


def built_ids(s: Snapshot, lines: list[str], *, no_crit: bool) -> tuple[list[str], set[str]]:
    """(Built's gaps, the ids it lists): exactly the status files' built with this PR, each in
    a `qc: built` commit of the PR (docs/adr/0022)."""
    pr, specs = s.pr, s.specs
    miss: list[str] = []
    built: set[str] = set()
    b = field(lines, "Built")
    if not b:
        miss.append("Built: missing; add `Built: <ids qc flipped to built>` (or `Built: none`)")
    elif b[1].strip("`").lower() != "none":
        for tok in filter(None, re.split(r"[\s,]+", b[1])):
            cid, why = resolve(tok, specs)
            if cid:
                built.add(cid)
            else:
                miss.append(f"Built: {why}")
    status = {
        f"{sl}#{k}"
        for sl, cr in specs.items()
        for k, v in cr.items()
        if v.get("status") == "built" and v.get("pr") == pr
    }
    if b and built != status:
        miss.append(
            f"Built: lists {' '.join(sorted(built)) or 'none'}, the status files hold built with "
            f"PR #{pr}: {' '.join(sorted(status)) or 'none'}; list exactly those (never edit the "
            "status file by hand)"
        )
    qc = [QC_COMMIT.match(sj) for _, sj in s.commits]
    qc_ids = {x for q in qc if q for x in q.group(1).split() if x != "(none)"}
    unpassed = sorted(c for c in built if c.split("#", 1)[1] not in qc_ids)
    if no_crit:
        pass  # builds no criterion: no qc run, no qc commit
    elif not any(qc):
        miss.append(
            f"Built: no `qc: built` commit on PR #{pr}; run just qc on the lane head "
            "(docs/adr/0022)"
        )
    elif unpassed:  # a subset: a later qc run may reset an earlier pass to planned
        miss.append(
            f"Built: {' '.join(unpassed)} in no `qc: built` commit of PR #{pr} (they passed "
            f"{' '.join(sorted(qc_ids)) or 'none'}); built only by just qc: run just qc on the "
            "head for them, never edit the status file by hand"
        )
    return miss, built


def failed(s: Snapshot, lines: list[str]) -> tuple[list[str], dict[str, str]]:
    """(Failed's gaps, {criterion: triage} it lists): `Failed: none`, or one `- <id>: <triage>`
    line per failed criterion (spec #delivery-qa-triage)."""
    miss: list[str] = []
    fails: dict[str, str] = {}
    f = field(lines, "Failed")
    if not f:
        miss.append(
            "Failed: missing; add `Failed: none`, or `Failed:` then one `- <id>: <triage>` line "
            "per failed criterion"
        )
    elif f[1].lower() not in ("none", ""):
        miss.append(
            f"Failed: {f[1]!r}; write `Failed: none`, or `Failed:` then one `- <id>: <triage>` "
            "line per failed criterion"
        )
    elif f[1] == "":
        for ln in lines[f[0] + 1 :]:
            fm = re.match(r"\s*[-*]\s+([^:\s]+):?\s*(.*)$", ln)
            if not fm:
                break
            cid, why = resolve(fm.group(1), s.specs)
            if not cid:
                miss.append(f"Failed: {why}")
                continue
            fails[cid] = fm.group(2).strip()
            if not fails[cid]:
                miss.append(
                    f"Failed: {cid} has no triage; add `- {cid}: <repair ticket, judging fix, or "
                    "outside the lane and why>` (spec #delivery-qa-triage)"
                )
        if not fails:
            miss.append(
                "Failed: empty list; write `Failed: none` or one `- <id>: <triage>` line per "
                "failed criterion"
            )
    return miss, fails


def rows_against(
    rows: dict[str, str], built: set[str], fails: dict[str, str], reproved: set[str]
) -> list[str]:
    """The criterion rows' gaps against Built and Failed: a row each, pass in Built (or REPROVED:
    made stale by this lane and passed again, its row keeping the PR that built it), fail
    triaged and not built."""
    miss = [
        f"criterion row {cid}: missing (it is in Built); add `| {cid} | pass | judged <sha> | "
        "<evidence> |`"
        for cid in sorted(built - rows.keys())
    ]
    miss += [
        f"criterion row {cid}: missing (it is in Failed); add `| {cid} | fail | judged <sha> "
        "| <evidence> |`"
        for cid in sorted(fails.keys() - rows.keys())
    ]
    for cid, v in sorted(rows.items()):
        if v == "pass" and cid not in built and cid not in reproved:
            miss.append(
                f"criterion row {cid}: pass but not in Built; qc flips each pass to built, so "
                "rerun just qc or correct the row"
            )
        if v == "fail" and cid not in fails:
            miss.append(
                f"criterion row {cid}: fail with no triage; add `- {cid}: <triage>` under Failed "
                "(spec #delivery-qa-triage)"
            )
        if v == "fail" and cid in built:
            miss.append(f"criterion row {cid}: fail but in Built; rerun just qc on it")
    return miss


def made_stale(
    s: Snapshot, lines: list[str], judged: str | None
) -> tuple[list[str], dict[str, str]]:
    """(the gaps, {criterion: its shown line} of those passed again) of each built criterion the
    lane's own commits made stale (S.stale), by its latest qc result at the JUDGED head (quality
    spec #qc-reprove, #acceptance-reprove-missing): none fails naming it and the changed paths;
    insufficient evidence fails as a claimed one does (qc_insufficient names those of a --status
    spec); a fail needs its triage under Failed; a pass is proved again."""
    if s.stale is None or not judged:
        return [], {}
    if isinstance(s.stale, Unread):
        why = (
            "made stale: the built criteria this lane's own commits make stale not read "
            f"({s.stale.why}): run merge-ask in the lane worktree with the base fetched"
        )
        return [why], {}
    latest, fails = s.qc.get(judged, {}), failed(s, lines)[1]
    miss: list[str] = []
    passed: dict[str, str] = {}
    for cid, paths in sorted(s.stale.items()):
        changed = ", ".join(paths)
        if cid not in latest:
            miss.append(
                f"made stale: {cid} (changed by this lane: {changed}): no qc result at the "
                f"judged head {judged[:12]}; run just qc on that head, which judges it again "
                "(quality spec #qc-reprove)"
            )
            continue
        r, name = latest[cid]
        v = str(r.get("verdict"))
        if v == "pass":
            passed[cid] = f"- {cid}: pass (changed by this lane: {changed}; qc report {name})"
        elif v == "fail" and cid not in fails:
            miss.append(
                f"made stale: {cid} (changed by this lane: {changed}) failed at the judged head "
                f"{judged[:12]} (qc report {name}): repair it, or list it under Failed with its "
                f"triage, `- {cid}: <triage>`, naming its --status (spec #delivery-qa-triage)"
            )
        elif v not in ("pass", "fail") and cid.split("#", 1)[0] not in s.specs:
            miss.append(
                f"made stale: {cid} (changed by this lane: {changed}): {v} at the judged head "
                f"{judged[:12]} (qc report {name}): never triaged; rerun just qc on it until it "
                "gives pass or fail"
            )
    return miss, passed


def prior_affected(
    s: Snapshot, lines: list[str], judged: str | None
) -> tuple[list[str], list[str]]:
    """(the gaps, the shown lines) of the clear review verdict's `Prior affected:` line (quality
    spec #qc-prior, #acceptance-prior-affected-line, #acceptance-prior-affected; a declaration
    check, ADR 0008): where a --status file holds a prior row at the merge base or the JUDGED head
    (S.prior_rows), none fails naming the line (where none holds one there is none to name); each
    criterion it names: prior_named."""
    hdr = _verdict_header(s, lines)
    if set(verdicts(hdr)) != {"clear"}:
        return [], []  # no clear verdict comment: review() names it
    ids, why = prior_lines(hdr)
    ids = ids if why else record(posted_rounds(hdr)[0]).prior  # the record's
    if why:
        return [f"Review verdict: {w}; fix the review report, then post it again" for w in why], []
    if isinstance(s.prior_rows, Unread) and (ids is None or ids):
        return [f"Prior affected: {s.prior_rows.why}: run merge-ask in the lane worktree"], []
    if ids is None:  # due only where a prior row exists
        return (
            [
                (
                    "Review verdict: no `Prior affected:` line; have the review report hold "
                    f"{PRIOR_FORM}, then `octo-feather-lane verdict {s.pr} "
                    f"{(judged or s.head)[:12]} <report>`"
                )
            ]
            if s.prior_rows
            else []
        ), []
    return prior_named(s, lines, ids, judged)


NAMED_BUILT = (
    "Prior affected, built on main (named by the review verdict, built since by another pull "
    "request: nothing more from this lane; quality spec #qc-prior):"
)


def prior_named(
    s: Snapshot, lines: list[str], ids: list[str], judged: str | None
) -> tuple[list[str], list[str]]:
    """(the gaps, the shown lines) of each criterion IDS the verdict names: one whose row at the
    merge base reads built by another PR (S.base_built, #acceptance-prior-affected-built) is
    shown, never a gap; else a prior row of a --status file at the merge base or the JUDGED head,
    judged by its latest qc result at the judged head as made_stale judges one; insufficient
    evidence fails here (qc_insufficient leaves prior results to prior_blocks)."""
    latest, fails = s.qc.get(judged or "", {}), failed(s, lines)[1]
    miss: list[str] = []
    shown: list[str] = []
    for cid in ids:
        slug = cid.split("#", 1)[0]
        if slug not in s.specs:
            miss.append(
                f"Prior affected: {cid}: spec {slug} has no --status file (pass --status "
                f"docs/specs/{slug}.status.json)"
            )
        elif isinstance(s.base_built, dict) and s.base_built.get(cid, s.pr) != s.pr:
            shown.append(
                f"- {cid}: named prior-affected by the review; built on main by PR "
                f"#{s.base_built[cid]}"
            )
        elif isinstance(s.prior_rows, frozenset) and cid not in s.prior_rows:
            miss.append(
                f"Prior affected: {cid} is no prior row at the merge base {s.fork[:12]} nor at "
                f"the judged head {(judged or s.head)[:12]}; name only prior criteria "
                "(octo-feather-spec-status show), review again and post the verdict"
            )
        elif not judged:
            continue  # no judged head: the criterion table's gaps name why
        elif cid not in latest:
            miss.append(
                f"Prior affected: {cid} (named by the review verdict): no qc result at the "
                f"judged head {judged[:12]}; run just qc on that head naming it (quality spec "
                "#qc-prior)"
            )
        elif latest[cid][0].get("verdict") == "fail" and cid not in fails:
            miss.append(
                f"Prior affected: {cid} (named by the review verdict) failed at the judged head "
                f"{judged[:12]} (qc report {latest[cid][1]}): repair it, or list it under Failed "
                f"with its triage, `- {cid}: <triage>` (spec #delivery-qa-triage)"
            )
        elif latest[cid][0].get("verdict") not in ("pass", "fail"):
            miss.append(
                f"Prior affected: {cid} (named by the review verdict): "
                f"{latest[cid][0].get('verdict')} at the judged head {judged[:12]} (qc report "
                f"{latest[cid][1]}): never triaged; rerun just qc on it until it gives pass or fail"
            )
    return miss, ["", NAMED_BUILT, *shown] if shown else []


PRIOR_BLOCKS = (
    (
        "pass",
        (
            "Prior proved (prior criteria this lane's qc built with this PR, each passed at the "
            "judged head {judged}; they count in Built; quality spec #qc-prior):"
        ),
    ),
    (
        "fail",
        (
            "Prior gaps (prior criteria that failed at the judged head {judged}, now planned, each "
            "for the director's gap lane, ADR 0021; never this lane's failure, no Failed triage; "
            "quality spec #qc-prior):"
        ),
    ),
    (
        "insufficient evidence",
        (
            "Prior unproved (insufficient evidence at the judged head {judged}; they stay prior, "
            "never this lane's failure; quality spec #qc-prior):"
        ),
    ),
)


def prior_blocks(s: Snapshot, judged: str | None) -> tuple[list[str], set[str]]:
    """(the shown-only blocks, the criteria proved) of each prior criterion qc judged beside the
    lane's claims (its latest result at the JUDGED head marked prior, quality spec #qc-prior):
    a pass is proved, built with this PR; a fail is a gap naming whether its tagged test or its
    demo failed and its qc report; insufficient evidence is shown. None is a gap of the ask."""
    lines: dict[str, list[str]] = {}
    proved: set[str] = set()
    for cid, (r, name) in sorted(s.qc.get(judged, {}).items() if judged else []):
        if r.get("prior") is not True:
            continue
        v, proof = str(r.get("verdict")), str(r.get("proof") or "proof")
        if v == "pass":
            proved.add(cid)
            line = f"- {cid}: pass ({proof}, record {r.get('record')}; qc report {name})"
        elif v == "fail":
            line = f"- {cid}: its {proof} failed (qc report {name})"
        else:
            missing = "; ".join(map(str, cast("list[object]", r.get("missing") or [])))
            line = f"- {cid}: {v} ({missing or 'evidence incomplete'}; qc report {name})"
        lines.setdefault(v, []).append(line)
    out: list[str] = []
    for v, head in PRIOR_BLOCKS:
        if v in lines:
            out += ["", head.format(judged=(judged or "")[:12]), *lines[v]]
    return out, proved


def prove_again(s: Snapshot, judged: str | None) -> list[str]:
    """A gap per Merge.reprove row of a merge of main after the JUDGED head (the rule:
    octo-feather-lane --help, merge-ask, Status files)."""
    g = s.git
    if not judged or g is None or isinstance(g.topo, Unread):
        return []
    walk, gone = g.walks.get(s.head.lower(), ()), set(g.walks.get(judged.lower(), ()))
    named: dict[str, str] = {}
    for c in (c for c in walk if c not in gone):
        m = g.commits[c].merge
        for cid in m.reprove if m and m.onto else ():
            named.setdefault(cid, c)
    return [
        f"prove again: {cid}: the lane and main both changed its row before merge {c[:12]}, after "
        f"the judged head {judged[:12]}: run just qc on the head, naming it, which judges it at "
        "the merged head"
        for cid, c in sorted(named.items())
    ]


def hand_merged(s: Snapshot) -> list[str]:
    """A gap per merge of main among all the lane's commits, judged or not, with Merge.hand rows
    (the rule: octo-feather-lane --help, merge-ask, Status files)."""
    g = s.git
    if g is None or isinstance(g.topo, Unread):
        return []
    return [
        f"hand-merged: merge {c[:12]} {k.subject[:60]!r} holds status rows other than the row rule "
        f"writes (octo-feather-spec-status --help, merge): {'; '.join(m.hand)}: redo the merge "
        "with the merge driver configured (pi-role --help, Merge driver)"
        for c, k in g.commits.items()
        if (m := k.merge) and m.onto and m.hand
    ]


def sources(s: Snapshot, rows: dict[str, str], judged: str | None) -> list[str]:
    """Shown on a pass: each row's decision source, the latest qc result at the judged head
    (quality spec #qc-results)."""
    if not rows or not judged:
        return []
    latest = s.qc.get(judged, {})
    return [
        (
            f"Decision sources (the latest qc result at the judged head {judged[:12]}; quality "
            "spec #qc-results):"
        ),
        *(
            f"- {cid}: {latest[cid][0].get('decision') or 'none named'}"
            if cid in latest
            else f"- {cid}: no qc result at the judged head"
            for cid in sorted(rows)
        ),
    ]


def review(  # noqa: C901  one branch per verdict gap, in the order printed
    s: Snapshot, lines: list[str], judged: str | None, resolved: dict[str, str]
) -> tuple[list[str], list[str], list[str]]:
    """(the gaps of the Review verdict and Reviewed lines, the review's check classes, its rounds'
    lines): this PR's marker comment, on the JUDGED head or one the head proof carries to it,
    clear, with usable check classes and no proxy (docs/adr/0008), its rounds chained from the
    base to its head (spec #lanes-one-head)."""
    pr, head = s.pr, s.head
    miss: list[str] = []
    review_checks: list[str] = []
    shown: list[str] = []
    rproof: str | None = None
    rwhy: list[str] = []
    rv = field(lines, "Review verdict")
    url = rv[1].strip("<>` ") if rv else ""
    m = COMMENT_URL.fullmatch(url)
    if not rv:
        miss.append(
            f"Review verdict: missing; run `octo-feather-lane verdict {pr} "
            f"{(judged or head)[:12]} <report>` and add `Review verdict: <the URL it prints>`"
        )
    elif not m or int(m.group(2)) != pr:
        miss.append(
            f"Review verdict: {url or 'empty'} is not a comment on PR #{pr}; link the URL "
            "`octo-feather-lane verdict` printed"
        )
    else:
        c = next((c for c in s.comments if c.url.endswith(f"#issuecomment-{m.group(3)}")), None)
        cb = c.body if c else ""
        hdr = cb.split("\n### Findings", 1)[0]  # the helper's own header, never the quoted report
        ch = HEAD_LINE.search(hdr)
        cvs = verdicts(hdr)
        cv = cvs[-1] if len(set(cvs)) == 1 else None
        rh = str(ch.group(1)).lower() if ch else None
        rat = [oid.lower() for oid, _ in s.commits if rh and oid.lower().startswith(rh)]
        if judged and cb.lstrip().startswith(MARKER) and len(rat) == 1 and rat[0] != judged:
            # reviewed before the judged head
            rproof, rwhy = _why(
                _proved(
                    s,
                    rat[0],
                    judged,
                    at="reviewed head",
                    kept="the review verdict",
                    resolved=resolved,
                    rerun=(
                        f"review {judged[:12]} afresh in full, then `octo-feather-lane verdict "
                        f"{pr} {judged[:12]} <report>`"
                    ),
                )
            )
        if c is None:
            miss.append(
                f"Review verdict: comment {m.group(3)} not on PR #{pr}; link the URL "
                "`octo-feather-lane verdict` printed"
            )
        elif not cb.lstrip().startswith(MARKER):
            miss.append(
                f"Review verdict: {url} is not a verdict comment (no marker); post it with "
                "`octo-feather-lane verdict`"
            )
        elif judged and (not ch or not judged.startswith(ch.group(1).lower())) and not rproof:
            miss += [f"Review verdict: {w}" for w in rwhy] or [
                (
                    f"Review verdict: the comment names head {ch.group(1) if ch else 'none'}, "
                    f"not the judged head {judged[:12]}; review {judged[:12]}, then "
                    f"`octo-feather-lane verdict {pr} {judged[:12]} <report>`"
                )
            ]
        elif cv != "clear":
            miss.append(
                f"Review verdict: {cv or 'none or conflicting'}, not clear; fix the blocking "
                "findings, qc and review again"
            )
        else:
            review_checks, why = check_lines(hdr)
            rounds, bad = posted_rounds(cb)
            review_checks = check_set(rounds) if not why else review_checks  # the record's
            proxy = [c for c in review_checks if c.endswith("| class: proxy")]
            if why:
                miss.append(
                    "Review verdict: the comment carries no usable check classification "
                    f"({why[0]}): have the review report hold {CHECK_FORM}, then "
                    f"`octo-feather-lane verdict {pr} {(judged or head)[:12]} <report>`"
                )
            elif proxy:
                miss.append(
                    f"Review verdict: clear with a proxy check ({proxy[0]}): a proxy check blocks "
                    "(docs/adr/0008); delete or replace it, review again, and post the verdict "
                    "with `octo-feather-lane verdict`"
                )
            shown = [ln for n, r in enumerate(rounds, 1) for ln in r.shown(n)]
            miss += [f"Review verdict: {w}" for w in bad]
            miss += [f"Review verdict: {w}" for w in chain_gaps(s, rounds)]
    rl = field(lines, "Reviewed")
    if rproof and (not rl or rl[1].strip("`") != rproof):
        miss.append(
            f"Reviewed: {'names ' + repr(rl[1]) if rl else 'missing'}; add the check's proof "
            f"line `Reviewed: {rproof}`"
        )
    return miss, review_checks, shown


# --- the head proof, the carried checks, the full pass and the gate time (#1150) ---


def qc_status_only(k: Commit, status: frozenset[str]) -> bool:
    """Whether one-parent commit K is qc's status-only commit, the one definition (spec
    issue-lifecycle #lanes-one-head, #gates-merge-guard): its subject qc's one line `qc: built ...
    (judged <sha>)`, its change only the status files STATUS."""
    q = QC_COMMIT.match(k.subject)
    return bool(q and q.group(2)) and k.files <= status


def qc_followed(g: Git, head: str) -> str:
    """The commit qc's status-only commits at the top of HEAD follow, the head qc judged (spec
    #lanes-one-head): HEAD itself when it is no such commit."""
    return qc_chain(g, head)[-1]


def qc_chain(g: Git, head: str) -> list[str]:
    """HEAD, then each commit below it through qc's status-only commits, ending at the one they
    follow (spec #lanes-one-head): [HEAD] when it is no such commit."""
    c = [head.lower()]
    status = g.status if isinstance(g.status, frozenset) else frozenset[str]()
    while (k := g.commits.get(c[-1])) and len(k.parents) == 1 and qc_status_only(k, status):
        c.append(k.parents[0].lower())
    return c


def head_proof(  # noqa: C901, PLR0912, PLR0913, PLR0915  one branch per commit kind (moved whole)
    g: Git,
    judged: str,
    head: str,
    *,
    at: str = "judged head",
    kept: str = "the qc verdict",
    rerun: str = "",
    resolved: dict[str, str] | None = None,
    carried: "dict[str, Carry] | None" = None,
) -> tuple[str | None, list[str]]:
    """(proof line, []) when the PR HEAD stands for the JUDGED head, else (None, why each part
    does not), over the lane's git facts G (what may lie between them: spec #lanes-one-head).
    AT names what JUDGED is, KEPT what carries over, RERUN the fix (a full gate pass: full_pass).
    RESOLVED, for the review verdict only: {merge sha: URL} of each clear resolution verdict,
    whose merge's resolution files may move. CARRIED, for the relay only (relay_steps): the
    commits its rule judged, left to it here, their files free to move. _RefusedError: a commit
    not in the repo, a status file outside it."""
    j, h = judged[:12], head[:12]
    if head.lower() == judged.lower():
        return f"{j} is the PR head", []
    rerun = rerun or f"run just qc and the review again, in parallel, on {h}"
    for sha in (judged, head):
        if sha.lower() not in g.walks:
            msg = (
                f"commit {sha[:12]} is not in this repo: run merge-ask in the lane worktree after "
                "git fetch origin"
            )
            raise _RefusedError(msg)
    if judged.lower() not in g.walks[head.lower()]:
        return None, [f"{at} {j} is not an ancestor of the PR head {h} (rebased or reset): {rerun}"]
    if isinstance(g.status, Unread):
        raise _RefusedError(g.status.why)
    status, base = g.status, g.base
    why: list[str] = []
    qc: list[str] = []
    merges: list[str] = []
    wrapped: list[tuple[str, str]] = []  # (W, M): integrate's wrapper of a merge of main
    touched: set[str] = set()
    reviewed: dict[str, list[str]] = {}
    gone = set(g.walks[judged.lower()])
    for c in (c for c in g.walks[head.lower()] if c not in gone):
        k = g.commits[c]
        parents, s = k.parents, k.subject
        if c in (carried or {}):
            continue
        if len(parents) == 1:
            other = sorted(k.files - status)
            if other:
                why.append(
                    f"commit {c[:12]} {s[:60]!r} after the {at} {j} changes {', '.join(other)}, "
                    f"not only the status file{'s' * (len(status) > 1)} qc writes "
                    f"({', '.join(sorted(status))}): {rerun}"
                )
            elif not qc_status_only(k, status):
                why.append(
                    f"commit {c[:12]} {s[:60]!r} after the {at} {j} is not a `qc: built ... "
                    f"(judged <sha>)` commit: only just qc writes the status file; drop it, then "
                    f"{rerun}"
                )
            else:
                qc.append(c)
                touched |= k.files
        elif (w := k.merge.wrap if k.merge else None) and not unwrapped(w, base):
            wrapped.append((c, w.merge))  # it counts as M, which the walk checks
        elif w:
            why.append(
                f"merge {c[:12]} {s[:60]!r} wraps merge {w.merge[:12]}, but "
                f"{'; '.join(unwrapped(w, base))}: only a merge of main, or integrate's merge of "
                f"a worker's merge of main adding nothing and dropping nothing, keeps {kept}; "
                f"{rerun}"
            )
        elif len(parents) != MERGE_PARENTS or k.merge is None or not k.merge.onto:
            why.append(
                f"merge {c[:12]} {s[:60]!r} brings in {', '.join(p[:12] for p in parents[1:])}, "
                f"not {base}: only a merge of main keeps {kept}; {rerun}"
            )
        else:
            m = k.merge
            if m.hand:  # its rows: hand_merged, on every lane merge of main
                why.append(
                    f"merge {c[:12]} {s[:60]!r} merged status rows by hand (merge-ask's "
                    f"hand-merged item names them): {kept} does not carry over; {rerun}"
                )
            hint = (
                ""
                if resolved is None
                else " without a clear resolution verdict naming it (review what "
                f"`octo-feather-lane resolution {c[:12]}` prints, then `octo-feather-lane verdict "
                f"<PR> {c[:12]} <report> --resolution`)"
            )
            if (m.conflict or m.beyond is not None) and resolved is not None and c in resolved:
                reviewed[c] = list(m.resolution)
            elif m.conflict:
                why.append(
                    f"merge {c[:12]} {s[:60]!r} resolved a conflict with {base}: {kept} does not "
                    f"carry over{hint}; {rerun}"
                )
            elif m.beyond is not None:
                why.append(
                    f"merge {c[:12]} {s[:60]!r} changes {', '.join(m.beyond)} beyond git's "
                    f"automatic merge{hint}: {rerun}"
                )
            else:
                merges.append(c)
    proof = f"{j} to {h}: " + (
        f"qc status commits {' '.join(c[:12] for c in qc)} change only {', '.join(sorted(touched))}"
        if qc
        else "no qc status commit"
    )
    free = [*reviewed.values(), *(x.files for x in (carried or {}).values())]
    if (merges or reviewed or carried) and not why and g.diffs:
        before, after = g.diffs[judged.lower()], g.diffs[head.lower()]
        moved = sorted(
            p
            for p in before.keys() | after.keys()
            if before.get(p) != after.get(p) and not any(p in fs for fs in free)
        )
        if moved:
            why.append(
                f"after merging {base}, the lane's own hunks changed in {', '.join(moved)} (main "
                f"changed the lane's own lines, or the lane's diff moved): {kept} does not carry "
                f"over; {rerun}"
            )
        elif merges:
            d = hashlib.sha256(
                "\n".join(f"{p} {before[p]}" for p in sorted(before)).encode(
                    errors="surrogateescape"
                )
            ).hexdigest()
            proof += (
                f"; clean merge{'s' * (len(merges) > 1)} of main {' '.join(c[:12] for c in merges)}"
                f": lane hunks identical ({len(before)} file{'s' * (len(before) != 1)}, sha256 "
                f"{d[:12]})" + (" outside the resolved files" if reviewed else "")
            )
        if not moved:
            proof += "".join(
                f"; resolution of merge {c[:12]} ({', '.join(fs)}) reviewed clear: "
                f"{(resolved or {})[c]}"
                for c, fs in reviewed.items()
            )
    proof += "".join(f"; wrapper {w[:12]} of {m[:12]} carries it (tree equal)" for w, m in wrapped)
    proof += "".join(f"; {x.proof}" for x in (carried or {}).values() if x.proof)
    return (None, why) if why else (proof, [])


def _skipped(rollup: list[dict[str, object]]) -> list[str]:
    """The checks ROLLUP reports skipped (a status context never is)."""
    return sorted(
        {
            str(c.get("name") or "?")
            for c in rollup
            if c.get("__typename") != "StatusContext"
            and "conclusion" in c
            and str(c.get("conclusion") or "").upper() == "SKIPPED"
        }
    )


def carried_checks(
    rollup: list[dict[str, object]],
    head: str,
    judged: str | None,
    proof: str | None,
    runs: tuple[tuple[str, list[dict[str, object]]], ...] | Unread | None,
) -> tuple[list[str], list[str]]:
    """(why each check skipped on HEAD fails, a line per one that passes; when a skipped check
    counts: spec issue-lifecycle #lanes-one-head). PROOF is the head proof's line for JUDGED to
    HEAD, RUNS the check runs of JUDGED and of each commit below it through qc's status-only
    commits (None: none): a check carries from the nearest with a run not skipped (#1704), else
    the last is named."""
    skipped = _skipped(rollup)
    h = head[:12]
    if not skipped:
        return [], []
    if not judged or judged == head.lower() or not proof:
        return [
            (
                f"Checks: skipped on head {h}: {', '.join(skipped)}; a skipped check is no pass "
                f"and no Judged proof carries a judged head's CI to {h} (issue-lifecycle "
                "#lanes-one-head): run `octo-feather-lane ci-start <PR>` on the judged head, wait "
                "for its CI, then rerun"
            )
        ], []
    if isinstance(runs, Unread):
        return [f"Checks: {runs.why}"], []
    why: list[str] = []
    ok: list[str] = []
    for name in skipped:
        at = (
            f"Checks: {name} skipped on head {h}, carried from the judged head {judged[:12]} by "
            "the Judged proof, and"
        )
        ran = [(c, current_runs(rs, "name").get(name)) for c, rs in runs or ((judged, []),)]
        c, r = next(
            ((c, r) for c, r in ran if r and str(r.get("conclusion") or "").lower() != "skipped"),
            ran[-1],
        )
        j = c[:12]
        status = str((r or {}).get("status") or "").lower()
        concl = str((r or {}).get("conclusion") or "").lower()
        if r is None:
            why.append(
                f"{at} {j} has no {name} run; run `octo-feather-lane ci-start <PR>` on {j}, wait "
                "for its CI, then rerun"
            )
        elif status != "completed":
            why.append(
                f"{at} pending on {j}: {name} {status or 'pending'}; wait for it to finish, then "
                "rerun"
            )
        elif concl == "skipped":
            why.append(
                f"{at} skipped on {j} too: CI never ran there; run `octo-feather-lane ci-start "
                f"<PR>` on {j}, then rerun"
            )
        elif concl not in ("success", "neutral"):
            why.append(
                f"{at} failing on {j}: {name} {concl or 'none'}; fix it (a red check is never "
                "pre-existing)"
            )
        else:
            below = f"below the judged head {judged[:12]} through qc status-only commits"
            ok.append(
                f"- {name}: skipped on {h}; {concl} on {j}, "
                + ("the judged head" if c == judged.lower() else below)
            )
    return why, ok


class _AbortError(Exception):
    """A read the full pass needs failed: the merge ask refuses with it alone."""


def _fix(head: str) -> str:
    return (
        f"run the full gate, just check, on {head[:12]} and record its pass "
        "(octo-feather-integrate --full records it; octo-feather-gate --help)"
    )


def _carries(
    g: Git, ident: dict[str, object], head: str, c: str, rec: dict[str, object]
) -> list[str] | None:
    """Why lane commit C's recorded full pass REC does not carry over to HEAD (none: it does);
    None when REC is no full pass of C."""
    if rec.get("tier") != "full" or str(rec.get("head", "")).lower() != c.lower():
        return None
    fix = _fix(head)
    if rec.get("clean") is not True:
        no = [
            (
                f"it was recorded on a dirty tree (clean {json.dumps(rec.get('clean'))}): it "
                f"proves nothing; {fix}"
            )
        ]
    else:
        try:
            _, no = head_proof(g, c, head, at="full pass", kept="the full pass", rerun=fix)
        except _RefusedError as e:
            no = [str(e)]
    return no or [
        f"its {k} {str(rec.get(k))[:12]} is not the head's current {str(v)[:12]} "
        f"(octo-feather-gate config {head[:12]}): stale; {fix}"
        for k, v in ident.items()
        if rec.get(k) != v
    ]


def full_pass_of(g: Git | None, gt: Gate, head: str) -> list[str]:
    """[] when HEAD has a current recorded full gate pass, else why not (the rule:
    issue-lifecycle #lanes-checkpoints). Current: recorded (octo-feather-gate passed) on a clean
    tree at HEAD, or at a lane commit the head proof proves HEAD stands for, with the identity
    fields of HEAD itself (octo-feather-gate config). _AbortError: the lane's commits unread."""
    g = g or Git("")
    h = head[:12]
    if not g.here:
        return [
            (
                f"commit {h} is not in this repo: run merge-ask in the lane worktree after git "
                "fetch origin"
            )
        ]
    rc, ident = gt.config
    if not ident:
        return [
            (
                f"head {h}: its gate configuration is unreadable (octo-feather-gate config {h} "
                f"exit {rc}): {_fix(head)}"
            )
        ]
    if isinstance(g.topo, Unread):
        raise _AbortError(g.topo.why)
    why: list[str] = []
    for c in [head, *(r for r in g.topo if r.lower() != head.lower())]:
        no = _carries(g, ident, head, c, gt.passes.get(c, {}))
        if no is None:
            continue
        if not no:
            return []
        why = why or [f"the full pass recorded at {c[:12]} does not carry over: {w}" for w in no]
    return [
        f"head {h} has no current recorded full gate pass for that head and its gate "
        "configuration"
        + (
            f"; {'; '.join(why)}"
            if why
            else f" (none recorded on {h} or the lane commits before it): {_fix(head)}"
        )
    ]


def full_pass(head: str, files: list[str], base: str, *, err: type[Exception]) -> list[str]:
    """ci-start's full pass: the lane's git and gate facts read (as snapshot reads them), then
    full_pass_of; a read it needs that failed raises ERR."""
    g = _git_facts(head, base, files, err)
    try:
        return full_pass_of(g, _gate_facts(g, head), head)
    except _AbortError as e:
        raise err(str(e)) from None


def gate_time(g: Git | None, t: Trend, head: str) -> list[str]:  # noqa: PLR0911 (one per line)
    """The full gate's wall time on the final head against gate-budget.toml at that head, with
    its trend and slowest items (spec issue-lifecycle #lanes-checkpoints). Shown only: the code
    reviewer judges it, no gate reads it, and merge-ask passes or fails the same without it."""
    g = g or Git("")
    h = head[:12]
    title = (
        f"Gate time (the full gate on the final head against {BUDGET} at {h}; the code reviewer "
        "judges it, no gate reads it: issue-lifecycle #lanes-checkpoints):"
    )
    if isinstance(t.rows, Unread):
        return [title, f"  unread: {t.rows.why}"]
    if t.rows is None:
        return [title, f"  no gate run recorded ({t.path}: none)"]
    if isinstance(g.topo, Unread):
        return [title, f"  unread: {g.topo.why}"]
    lane = [head, *(r for r in g.topo if r != head)]
    if isinstance(t.history, Unread):
        return [title, f"  unread: {t.history.why}"]
    runs = passed_full(t.rows[0], set(t.history))
    last = next((r for c in lane for r in reversed(runs) if r.get("head") == c), None)
    if last is None:
        return [
            title,
            f"  no passed full gate run recorded on {h} or the lane commits before it ({t.path})",
        ]
    if isinstance(t.budget, Unread):
        return [title, f"  unread: {t.budget.why}"]
    budget, why = budget_parse(t.budget)
    return [title, *budget_lines(last, runs[: runs.index(last)], budget, why, t.now, "  ")]


# --- the gate time's lines, shared with octo-feather-lane's report (moved whole, #1150) ---

BUDGET = (
    "gate-budget.toml"  # the repo root's gate-time budget, kept by the factory (form: budget_text)
)
BUDGET_TREND = 5  # trend runs shown when the repo has no budget file to set trend_runs
SLOWEST = 5  # slowest items shown


Budget = dict[str, float]  # budget_seconds, growth_share, trend_runs (an int)
Run = dict[str, object]  # one check-runs.jsonl line


def numbered_jsonl(path: Path) -> tuple[list[tuple[int, Run]], list[int]] | None:
    """A JSON lines file's object lines with their numbers, and the numbers of the lines that are
    not one; None with no file."""
    if not path.exists():
        return None
    rows: list[tuple[int, Run]] = []
    bad: list[int] = []
    for i, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not ln.strip():
            continue
        try:
            d: object = json.loads(ln)
        except ValueError:
            d = None
        if isinstance(d, dict):
            rows.append((i, cast("Run", d)))
        else:
            bad.append(i)
    return rows, bad


def budget_parse(text: str | None) -> tuple[Budget | None, str]:
    """gate-budget.toml's three numbers, or None and why: absent (text None) or invalid.
    budget_seconds: the full gate's wall-time budget; growth_share: the share of growth over the
    trend's median that is flagged; trend_runs: how many passed full runs before the latest make
    the trend. Any other key is left to its reader. Stdlib tomllib: the kit's scripts stay
    stdlib-only (AGENTS.md)."""
    if text is None:
        return None, f"{BUDGET}: none"
    try:
        d: dict[str, object] = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        return None, f"{BUDGET}: {e}"
    least = {"budget_seconds": 0.0, "growth_share": 0.0, "trend_runs": 1.0}
    ok: Budget = {}
    for k, low in least.items():
        v = d.get(k)
        if (
            isinstance(v, (int, float))
            and not isinstance(v, bool)
            and (v > low if k == "budget_seconds" else v >= low)
            and (k != "trend_runs" or isinstance(v, int))
        ):
            ok[k] = v
    bad = [f"{k} {d.get(k)!r} is not a number of the right range" for k in least if k not in ok]
    # Every other key is its own reader's, read and checked there (octo-feather-lane --help, report)
    return (None, f"{BUDGET}: " + "; ".join(bad)) if bad else (ok, "")


def total(d: Run) -> float:
    t = d.get("total_s")
    return float(t) if isinstance(t, (int, float)) else 0.0


def passed_full(rows: list[tuple[int, Run]], heads: set[str]) -> list[Run]:
    """check-runs.jsonl lines of passed full gate runs (tier full, exit 0, the runner's own
    fields) on HEADS, oldest first."""
    runs = [
        d
        for _, d in rows
        if d.get("tier") == "full"
        and d.get("exit") == 0
        and d.get("head") in heads
        and utc(d.get("start")) is not None
        and isinstance(d.get("total_s"), (int, float))
    ]
    # UTC instants of one form: text order is time order
    return sorted(runs, key=lambda d: str(d.get("start")))


def secs(x: float) -> str:
    return f"{round(x, 3):g}s"


def budget_lines(  # noqa: PLR0913, PLR0917  the run, its trend, the budget and how it is shown
    last: Run, before: list[Run], budget: Budget | None, why: str, now: object, pad: str
) -> list[str]:
    """The full gate run LAST against BUDGET, with the trend (passed full runs BEFORE it, oldest
    first) and its slowest items; flags OVER BUDGET and GROWN. Display only: no gate reads it
    (issue-lifecycle #lanes-checkpoints)."""
    t = total(last)
    run = (
        f"{pad}full gate: {secs(t)}, head {str(last.get('head'))[:12]}, started "
        f"{stamp(last.get('start'), now)}"
    )
    if budget is None:
        out = [f"{run}: no budget ({why})"]
    else:
        b = float(budget["budget_seconds"])
        out = [
            f"{run}: "
            + (
                f"OVER BUDGET by {secs(t - b)}"
                if t > b
                else f"within budget, {secs(b - t)} to spare"
            )
            + f" (budget {secs(b)})"
        ]
    base = before[-int(budget["trend_runs"] if budget else BUDGET_TREND) :]
    if not base:
        out.append(f"{pad}growth: no passed full run before it to compare")
    else:
        med = statistics.median(total(d) for d in base)
        grow = (t - med) / med if med else 0.0
        g = (
            f"{pad}growth: {grow:+.1%} over the trend's median {secs(med)} (the {len(base)} "
            f"passed full run{'s' * (len(base) > 1)} before it)"
        )
        if budget is None:
            out.append(f"{g}; no set share ({why})")
        else:
            share = float(budget["growth_share"])
            out.append(
                f"{g}; set share {share * 100:g}%: " + ("GROWN" if grow > share else "within")
            )
    out.append(
        f"{pad}trend: "
        + ", ".join(
            f"{secs(total(d))} {str(d.get('head'))[:12]} {d.get('start')}" for d in [*base, last]
        )
        + " (passed full runs, oldest first)"
    )
    raw = last.get("steps")
    steps: list[tuple[float, str]] = []
    for x in cast("list[object]", raw) if isinstance(raw, list) else []:
        st = cast("dict[str, object]", x) if isinstance(x, dict) else {}
        sec = st.get("seconds")
        if isinstance(sec, (int, float)):
            steps.append((float(sec), str(st.get("name"))))
    top = sorted(steps, key=lambda s: (-s[0], s[1]))[:SLOWEST]
    out.append(
        f"{pad}slowest: "
        + (", ".join(f"{name} {secs(sec)}" for sec, name in top) or "no items recorded")
    )
    return out


def stamp(s: object, now: object) -> str:
    t = utc(s)
    if t is None:
        return f"{s!r} (not a UTC instant)" if s not in (None, "") else "(not recorded)"
    n = int((cast("dt.datetime", now) - t).total_seconds())
    sign, n = ("", n) if n >= 0 else ("-", -n)
    d, h, m = n // 86400, n // 3600 % 24, n // 60 % 60
    age = (f"{d}d" if d else "") + (f"{h}h" if d or h else "") + f"{m}m"
    return f"{t:%Y-%m-%dT%H:%M:%SZ} ({sign}{age} ago)"


# --- the checks ---


def head_checks(c: Checks) -> tuple[list[str], str, list[dict[str, object]]]:
    """The Checks rules on C (spec #lanes-one-head; octo-feather-lane --help, merge-ask Checks
    line): (their gaps, the no-CI line, the current checks), as Ask names them."""
    h = c.head[:12]
    miss: list[str] = []
    no_ci = ""
    rollup: list[dict[str, object]] = []
    at = c.at_head
    if isinstance(at, Reported):
        rollup = at.rollup
        try:
            rollup = current_checks(at, c.head)
        except _Gap as e:
            miss.append(f"Checks: {e}")
    elif isinstance(at, Unread):
        miss.append(
            f"Checks: none reported on head {h}, and the no-CI fact could not be read ({at.why})"
        )
    elif isinstance(at, Workflows):
        miss.append(
            f"Checks: none reported on head {h}, its workflows {', '.join(at.files)}; "
            "push the head and wait for CI"
        )
    else:
        src = f"gh api repos/{c.repo or '<this repo>'}/git/trees/{h}"
        try:
            no_ci = (
                f"no CI: no workflow file under .github/workflows at head {h} ({src}); "
                + required_none(c.repo, at.policy)
            )
        except _Gap as e:
            miss.append(
                f"Checks: none reported on head {h}, no workflow file there ({src}), but {e}"
            )
    failed, pending = bad_checks(rollup)
    if failed:
        miss.append(
            f"Checks: failing on head {h}: {', '.join(failed)}; "
            "fix them (a red check is never pre-existing)"
        )
    if pending:
        miss.append(
            f"Checks: pending on head {h}: {', '.join(pending)}; "
            "wait for them to finish, then rerun"
        )
    return miss, no_ci, rollup


def bad_checks(rollup: list[dict[str, object]]) -> tuple[list[str], list[str]]:
    """(the failed checks, the pending ones) of ROLLUP (gh pr view statusCheckRollup), each
    `<name> <state>`."""
    failed: list[str] = []
    pending: list[str] = []
    for c in cast("list[dict[str, str]]", rollup):
        name = c.get("name") or c.get("context") or "?"
        if c.get("__typename") == "StatusContext" or ("state" in c and "conclusion" not in c):
            s = (c.get("state") or "").upper()
            (
                pending if s in ("PENDING", "EXPECTED", "") else failed if s != "SUCCESS" else []
            ).append(f"{name} {s.lower() or 'pending'}")
        elif (c.get("status") or "COMPLETED").upper() != "COMPLETED" or not c.get("conclusion"):
            pending.append(f"{name} {(c.get('status') or 'pending').lower()}")
        elif c["conclusion"].upper() not in ("SUCCESS", "NEUTRAL", "SKIPPED"):
            failed.append(f"{name} {c['conclusion'].lower()}")
    return failed, pending


def current_checks(at: Reported, head: str) -> list[dict[str, object]]:  # noqa: C901, PLR0915 (moved whole, #1148)
    """Project repeated checks through GitHub's actual head runs, retaining app/workflow/context
    identity."""
    rollup = at.rollup
    if at.runs is None:
        return rollup
    if isinstance(at.runs, Unread):
        raise _Gap(at.runs.why)
    runs, out = at.runs

    def obj(value: object) -> dict[str, object]:
        if not isinstance(value, dict):
            msg = "expected an object"
            raise ValueError(msg)  # noqa: TRY004 (refused below, as every malformed page)
        return cast("dict[str, object]", value)

    def number(value: object) -> int:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            msg = "expected a positive integer identity"
            raise ValueError(msg)
        return value

    def text(value: object) -> str:
        if not isinstance(value, str) or not value:
            msg = "expected nonempty text"
            raise ValueError(msg)
        return value

    checks = [c for c in rollup if c.get("__typename") == "CheckRun"]
    try:
        data = obj(json.loads(out))
        raw = data["workflow_runs"]
        if not isinstance(raw, list):
            msg = "expected workflow runs"
            raise ValueError(msg)  # noqa: TRY004, TRY301 (refused below, as every malformed page)
        workflows = [obj(w) for w in cast("list[object]", raw)]
        if number(data.get("total_count", len(workflows))) > len(workflows):
            msg = "incomplete workflow runs"
            raise ValueError(msg)  # noqa: TRY301
        suites: dict[int, int] = {}
        for w in workflows:
            if w["head_sha"] != head:
                msg = "workflow on another head"
                raise ValueError(msg)  # noqa: TRY301
            suite, workflow, _ = (
                number(w["check_suite_id"]),
                number(w["workflow_id"]),
                number(w["id"]),
            )
            suites[suite] = workflow
        latest = {
            int(k): (number(w["id"]), number(w["check_suite_id"]))
            for k, w in current_runs(workflows, "workflow_id").items()
        }
        identities: dict[str, tuple[int, int, str]] = {}
        grouped: dict[tuple[int, int, str], list[dict[str, object]]] = {}
        for r in runs:
            if r["head_sha"] != head:
                msg = "check on another head"
                raise ValueError(msg)  # noqa: TRY301
            suite, app = number(obj(r["check_suite"])["id"]), number(obj(r["app"])["id"])
            number(r["id"])
            text(r["status"])
            if r["conclusion"] is not None:
                text(r["conclusion"])
            key = (app, suites[suite], text(r["name"]))
            identities[text(r["html_url"])] = key
            grouped.setdefault(key, []).append(r)
        projected = [c for c in rollup if c.get("__typename") != "CheckRun"]
        seen: set[tuple[int, int, str]] = set()
        for c in checks:
            key = identities[text(c["detailsUrl"])]
            if key in seen:
                continue
            seen.add(key)
            candidates = [
                r for r in grouped[key] if number(obj(r["check_suite"])["id"]) == latest[key[1]][1]
            ]
            r = max(candidates, key=lambda r: number(r["id"]), default=None)
            projected.append(
                {
                    "__typename": "CheckRun",
                    "name": key[2],
                    "status": r["status"] if r else "QUEUED",
                    "conclusion": r["conclusion"] if r else None,
                }
            )
    except (ValueError, KeyError, TypeError) as e:
        msg = (
            f"current check identities on {head[:12]} unavailable ({e}): "
            "reread GitHub's complete head checks"
        )
        raise _Gap(msg) from e
    return projected


def _branch_required(branch: object) -> list[str]:
    """The checks gh api branches/BASE's JSON BRANCH requires; KeyError or TypeError when it names
    none (no protection.required_status_checks)."""
    prot = cast("dict[str, object]", cast("dict[str, object]", branch)["protection"])
    rsc = cast("dict[str, list[dict[str, object]]]", prot["required_status_checks"])
    return sorted({str(c) for c in rsc["contexts"]} | {str(c["context"]) for c in rsc["checks"]})


def required_none(repo: str | None, p: Policy | Unread) -> str:
    """The base branch's required-check policy P, when it requires no check: the line naming both
    sources. Raise _Gap naming the required checks, or the source that could not be read (fail
    closed)."""
    if isinstance(p, Unread):
        raise _Gap(p.why)
    base = p.base
    shown = f"repos/{repo or '<this repo>'}"
    br, why = p.branch
    try:
        req = _branch_required(br)
    except (KeyError, TypeError) as e:
        msg = (
            f"the required checks of base {base} could not be read "
            f"(gh api {shown}/branches/{base}: {why or 'no protection.required_status_checks'}): "
            "fix gh auth status or read access, then rerun"
        )
        raise _Gap(msg) from e
    rules, why = p.rules or (None, "not read")
    if why == f"gh: {NO_RULESETS} (HTTP 403)":
        rsrc = (
            f"gh api {shown}/rules/branches/{base}: rulesets unavailable on this plan, "
            "none in force"
        )
    elif isinstance(rules, list):
        try:
            for r in cast("list[dict[str, object]]", rules):
                if r["type"] == "required_status_checks":
                    params = cast("dict[str, list[dict[str, object]]]", r["parameters"])
                    req += sorted(str(c["context"]) for c in params["required_status_checks"])
        except (KeyError, TypeError) as e:
            msg = (
                f"the rulesets of base {base} could not be read "
                f"(gh api {shown}/rules/branches/{base}: "
                "a required_status_checks rule with no contexts): check the gh on PATH, then rerun"
            )
            raise _Gap(msg) from e
        rsrc = f"gh api {shown}/rules/branches/{base}: no required_status_checks rule"
    else:
        msg = (
            f"the rulesets of base {base} could not be read (gh api {shown}/rules/branches/{base}: "
            f"{why or 'no rule list'}): fix gh auth status or read access, then rerun"
        )
        raise _Gap(msg)
    if req:
        msg = (
            f"base {base} requires checks {', '.join(dict.fromkeys(req))} "
            f"(gh api {shown}/branches/{base}, "
            f"{shown}/rules/branches/{base}): push the head and wait for them"
        )
        raise _Gap(msg)
    return (
        f"base {base} requires no check "
        f"(gh api {shown}/branches/{base}: no required status check; {rsrc}), "
        "so required checks are none"
    )


# --- the rules' readers of the section, the comments and the commits ---


def section(body: str) -> list[str] | None:
    lines = (body or "").replace("\r\n", "\n").split("\n")
    for i, ln in enumerate(lines):
        if re.fullmatch(r"##\s+merge ask\s*", ln.strip(), re.IGNORECASE):
            end = next(
                (j for j in range(i + 1, len(lines)) if re.match(r"#{1,2}\s", lines[j])), len(lines)
            )
            return [x.rstrip() for x in lines[i:end]]
    return None


def field(lines: list[str], name: str) -> tuple[int, str] | None:
    for i, ln in enumerate(lines):
        m = re.match(rf"\s*{name}:\s*(.*)$", ln, re.IGNORECASE)
        if m:
            return i, m.group(1).strip()
    return None


def resolve(
    tok: str, specs: dict[str, dict[str, dict[str, object]]]
) -> tuple[str | None, str | None]:
    """(spec#id, None) or (None, why)."""
    tok = tok.strip().strip("`*")
    if "#" in tok:
        slug, cid = tok.split("#", 1)
        slug = re.sub(r"\.spec\.html$", "", slug.split("/")[-1])
        if slug not in specs:
            return None, (
                f"{tok}: spec {slug} has no --status file (pass --status "
                f"docs/specs/{slug}.status.json)"
            )
        return (
            (f"{slug}#{cid}", None)
            if cid in specs[slug]
            else (None, f"{tok}: no criterion {cid} in {slug}'s status file")
        )
    hits = [sl for sl in specs if tok in specs[sl]]
    if len(hits) == 1:
        return f"{hits[0]}#{tok}", None
    return None, (
        f"{tok}: in {' and '.join(hits)}; write <spec>#{tok}"
        if hits
        else f"{tok}: no such criterion in the --status files"
    )


def judged_sha(
    cell: str, commits: list[tuple[str, str]], head: str, pr: int
) -> tuple[str | None, str | None]:
    """(the PR commit a row's judged cell names, None) or (None, why)."""
    m = JUDGED.fullmatch(cell.strip())
    if not m:
        return None, (
            f"judged {cell or 'empty'!r}; write `judged <sha>`, the head qc and the review judged "
            "(7+ hex)"
        )
    sha = m.group(1).lower()
    at = [oid for oid, _ in commits if oid.lower().startswith(sha)]
    if len(at) != 1:
        return None, (
            f"judged {sha} is {'ambiguous among' if at else 'not a commit of'} PR #{pr}; name the "
            "head qc and the review judged (the sha in its `qc: built ... (judged <sha>)` commit, "
            f"or the PR head {head[:12]})"
        )
    return at[0].lower(), None


def no_criterion(
    lines: list[str],
    commits: list[tuple[str, str]],
    specs: dict[str, dict[str, dict[str, object]]],
    pr: int,
    reproved: set[str],
) -> bool:
    """The lane builds no criterion (spec #lanes-one-head): `Built: none`, `Failed: none`, no
    criterion row, no `qc: built` commit on the PR but one naming only ids in REPROVED (those
    its own commits made stale, quality spec #qc-reprove), and no status entry built with it."""
    b, f = field(lines, "Built"), field(lines, "Failed")
    if not b or b[1].strip("`").lower() != "none" or not f or f[1].strip("`").lower() != "none":
        return False
    t = next(
        (
            i
            for i, ln in enumerate(lines)
            if re.fullmatch(r"\|\s*criterion\s*\|.*\|", ln.strip(), re.IGNORECASE)
        ),
        None,
    )
    for ln in lines[t + 1 :] if t is not None else []:
        if not ln.strip().startswith("|"):
            break
        if not all(re.fullmatch(r":?-+:?", c.strip()) for c in ln.strip().strip("|").split("|")):
            return False
    for _, sj in commits:
        q = QC_COMMIT.match(sj)
        if not q:
            continue
        ids = {x for x in str(q.group(1)).split() if x != "(none)"}
        if not ids or not ids <= reproved:
            return False
    return not any(
        v.get("status") == "built" and v.get("pr") == pr
        for cr in specs.values()
        for v in cr.values()
    )


def verdict_head(
    lines: list[str], comments: list[Comment], commits: list[tuple[str, str]], head: str, pr: int
) -> tuple[str | None, str | None]:
    """(the PR commit the linked review verdict comment names as its Head, None), or (None,
    why); (None, None) when there is no such comment to read (the Review verdict check names
    that)."""
    rv = field(lines, "Review verdict")
    m = COMMENT_URL.fullmatch(rv[1].strip("<>` ")) if rv else None
    c = next((c for c in comments if m and c.url.endswith(f"#issuecomment-{m.group(3)}")), None)
    cb = c.body if c else ""
    if not cb.lstrip().startswith(MARKER):
        return None, None
    ch = HEAD_LINE.search(cb.split("\n### Findings", 1)[0])
    at = [oid for oid, _ in commits if ch and oid.lower().startswith(ch.group(1).lower())]
    if len(at) != 1:
        return None, (
            f"Review verdict: the comment names head {ch.group(1) if ch else 'none'}, not one "
            f"commit of PR #{pr}: review the PR head {head[:12]}, then `octo-feather-lane verdict "
            f"{pr} {head[:12]} <report>`"
        )
    return at[0].lower(), None


def qc_insufficient(
    latest: dict[str, tuple[dict[str, object], str]], judged: str, specs: set[str]
) -> list[str]:
    """Each criterion of the SPECS (slugs) whose LATEST result in the qc reports at the JUDGED
    head is insufficient evidence (quality spec #qc-results), named with what is missing and
    its report."""
    out: dict[str, tuple[str, str]] = {}  # <spec>#<id>: (what is missing, report), or ("", report)
    for cid, (r, name) in latest.items():
        if cid.split("#", 1)[0] in specs and r.get("prior") is not True:  # prior: prior_blocks
            short = r.get("verdict") == "insufficient evidence"
            missing = "; ".join(map(str, cast("list[object]", r.get("missing") or [])))
            out[cid] = ((missing or "evidence incomplete") if short else "", name)
    return [
        f"criterion {cid}: insufficient evidence at the judged head {judged[:12]} ({why}; qc "
        f"report {name}): never triaged; make what is missing available, then rerun just qc on "
        "it until it gives pass or fail"
        for cid, (why, name) in sorted(out.items())
        if why
    ]


def resolution_verdicts(comments: list[Comment]) -> dict[str, str]:
    """{merge sha: URL} of each clear `verdict --resolution` comment among COMMENTS (spec
    #lanes-one-head)."""
    out: dict[str, str] = {}
    for c in comments:
        rm = RESOLUTION_HEAD.match(c.body.lstrip())
        hdr = c.body.split("\n### Findings", 1)[0]
        vs = verdicts(hdr)
        if rm and set(vs) == {"clear"} and not check_lines(hdr)[1]:
            out[rm.group(1)] = c.url
    return out


FACTS = "Review facts (beside the review verdict, issue-lifecycle #lanes-review-findings):"
OFF_DEFAULT = (
    "Roles run off default while the lane ran (roles #role-overlay; shown only: the check passes "
    "or fails the same without it):"
)


def review_facts(s: Snapshot) -> list[str]:
    """The lane's review history for the owner beside the verdict, shown only: code reviewer runs
    and blocking runs (the lane's `review` lines), resolution reviews (the PR's `verdict
    --resolution` comments) and would-be notes by class (the lane's `shadow` lines for the PR);
    none when the log was not read (no snapshot read)."""
    if s.review_log is None:
        return []
    log = s.review_log
    n = sum(1 for c in s.comments if RESOLUTION_HEAD.match(c.body.lstrip()))
    resolutions = f"- resolution reviews: {n} (the PR's verdict --resolution comments)"
    if isinstance(log, Unread):
        return [
            FACTS,
            f"- code reviewer runs, blocking runs, would-be notes: not read ({log.why})",
            resolutions,
        ]
    by_class = ", ".join(f"{c} {k}" for c, k in sorted(Counter(log.notes).items()))
    runs, blocking = len(log.verdicts), log.verdicts.count("blocking")
    return [
        FACTS,
        (
            f"- code reviewer runs: {runs} (lane {log.lane}'s hand-off log, review lines; its "
            f"code-reviewer spawn lines: {log.spawns})"
        ),
        f"- blocking runs: {blocking} (its blocking code-review finding lines: {log.blocks})",
        resolutions,
        f"- would-be notes: {len(log.notes)} (the lane's shadow lines for PR #{s.pr})"
        + (f": {by_class}" if by_class else ""),
    ]


def off_default_lines(r: RanOff | None) -> list[str]:
    """The roles the box ran off their committed defaults while the lane ran, for the owner beside
    the check (roles spec #role-overlay), shown only: one line per role, key, value and overlay
    file, saying whether it is in effect now and when the director log logged it; each overlay a
    launch would refuse; the log not read. None when the box ran every role on its defaults."""
    if r is None:
        return []
    seen: dict[tuple[str, str, str, str], list[str]] = {}
    for o in r.now:
        seen.setdefault((o.role, o.key, o.value, o.file), []).append("in effect now")
    logged = r.logged if isinstance(r.logged, tuple) else ()
    for o in logged:
        seen.setdefault((o.role, o.key, o.value, o.file), []).append(f"logged {o.at}")
    default = {(o.role, o.key): o.default for o in (*r.now, *logged)}
    out = [
        f"- {role}: {key} {value} (role file: {default[role, key]}), role overlay {file}; "
        + ", ".join(when)
        for (role, key, value, file), when in seen.items()
    ]
    out += [f"- refused at launch: {x}" for x in r.refused]
    if isinstance(r.logged, Unread) and out:  # nothing else to say: no line
        out.append(f"- director log since the lane's start: not read ({r.logged.why})")
    return [OFF_DEFAULT, *out] if out else []


def judgment_lines(comments: list[Comment]) -> list[str]:
    """One line per judgment comment on the PR, for the owner beside the review verdict. Read
    for display only: no gate reads a judge's answer (spec judgment#rule-advisory)."""
    out: list[str] = []
    for c in comments:
        b = c.body.lstrip()
        m = re.match(r"<!-- octo-feather-model-judgment: ([\w.-]+) -->", b)
        if not m:
            continue
        hdr = b.split("\n### ", 1)[0].split("\n")
        f = {
            k: v.strip()
            for k, v in (ln.split(":", 1) for ln in hdr if ":" in ln)
            if k in JUDGMENT_FIELDS
        }
        url = c.url or "?"
        if any(k not in f for k in JUDGMENT_FIELDS) or not f["Judgment"].startswith(
            "model judgment"
        ):
            out.append(
                f"- {m.group(1)}: unreadable judgment comment, ignored (rerun octo-feather-lane "
                f"judge): {url}"
            )
            continue
        out.append(
            f"- {f['Question']}: {f['Answer']}, confidence {f['Confidence']} (model judgment by "
            f"{f['Model']}, advisory: no gate reads it; calibration: {f['Calibration']}; PR head "
            f"{f['PR head'][:12]}, review head {f['Review head'][:12]}): {url}"
        )
    return out


# --- the review comment, the code review's report and the PR's commits, as written (issue #48) ---

MARKER = "<!-- octo-feather-review-verdict -->"
# The one comment per reviewed resolution of a main merge, naming the merge (issue-lifecycle
# #lanes-one-head); octo-feather-lane's RESOLUTION_MARKER writes it.
RESOLUTION_HEAD = re.compile(r"^<!-- octo-feather-review-resolution: ([0-9a-f]{40}) -->")
COMMENT_URL = re.compile(r"https://github\.com/([^/\s]+/[^/\s]+)/pull/(\d+)#issuecomment-(\d+)")
VERDICT_LINE = re.compile(r"^Verdict: (clear|blocking)\s*$")
HEAD_LINE = re.compile(r"^Head:\s*`?([0-9a-fA-F]{7,40})`?\s*$", re.MULTILINE)
QC_COMMIT = re.compile(r"^qc: built (.*?)(?: \(judged ([0-9a-f]+)\))?\s*$")
JUDGED = re.compile(r"`?(?:judged\s+)?`?([0-9a-fA-F]{7,40})`?", re.IGNORECASE)


CHECK_LINE = re.compile(r"^Check:[ \t]*(.*?)\s*$")
CHECK_SHAPE = re.compile(
    r"`?([^`\s|]+?)`?:\s+(\S[^|]*?)\s*\|\s*reads:\s*(\S[^|]*?)\s*\|\s*class:\s*(\S+)"
)
# The rule ends on its owner in parentheses, non-empty: `<rule> (<owner>)` (docs/adr/0008: the
# owned rule, never the docstring).
OWNED = re.compile(r"(\S.*?)\s+\(([^()]*[^()\s][^()]*)\)")
CHECKS_LINE = re.compile(r"^Checks:[ \t]*(.*?)\s*$")
CHECK_FORM = (
    "`Checks: none` when the diff adds or changes nothing to classify (docs/adr/0008, Who builds "
    "what), else one line each `Check: <path>: <rule> (<owner>) | reads: <what it reads> | "
    "class: exact|proxy|declaration` (docs/adr/0008)"
)
# The declaration class: docs/adr/0008 rung 2; how merge-ask shows it: spec issue-lifecycle
# #lanes-one-head.
DECLARATION = "| class: declaration"
JUDGMENT_FIELDS = (
    "Judgment",
    "Question",
    "Model",
    "Answer",
    "Confidence",
    "Calibration",
    "PR head",
    "Review head",
)
ROW_CELLS = 4  # criterion | qc verdict | judged <sha> | evidence
NO_STATUS = "name the lane's status file: --status docs/specs/<slug>.status.json (once per spec)"
PROVED = (
    "Proved again (built criteria this lane's own commits made stale, each passed at the judged "
    "head {judged}; quality spec #qc-reprove):"
)


# The Markdown this module reads, no more. scope: .agents/skills/code-review/SKILL.md (Verdict
# step) for a verdict report; scope: octo-feather-lane --help (ticket) for a ticket body.
FENCE = re.compile(r"`{3,}|~{3,}")


def markdown(text: str, *, comments: bool = False) -> list[tuple[str, str]]:
    """Each line of TEXT with its kind, `fence`, `quote`, `comment` or `text`, in the scope
    above. With COMMENTS a line holding only comment is `comment` and any other line comes with
    its comments cut out."""
    out: list[tuple[str, str]] = []
    fence: str | None = None
    quote, cmt = False, False  # cmt: an HTML comment is open
    for ln in text.replace("\r\n", "\n").split("\n"):
        if fence:
            s = ln.rstrip(" \t")
            if len(s) >= len(fence) and s == fence[0] * len(s):
                fence = None
            out.append((ln, "fence"))
            continue
        was, t = cmt, ln
        if comments:
            t, cmt = cut_comments(ln, open_=cmt)
            if (was or t != ln) and not t.strip():
                out.append((ln, "comment"))
                continue
        if not was and (f := FENCE.match(t)):
            fence, quote = f.group(0), False
            out.append((ln, "fence"))
            continue
        quote = (quote or (not was and t.startswith(">"))) and bool(t.strip())
        out.append((t, "quote" if quote else "text"))
    return out


def cut_comments(ln: str, *, open_: bool) -> tuple[str, bool]:
    """(L with its HTML comments cut, whether one is open at its end), OPEN_ if one is open at
    its start."""
    out, i = "", 0
    while True:
        if open_:
            e = ln.find("-->", i)
            if e < 0:
                return out, True
            i, open_ = e + 3, False
        s = ln.find("<!--", i)
        if s < 0:
            return out + ln[i:], False
        out, i, open_ = out + ln[i:s], s + 4, True


def outside(text: str) -> list[str]:
    """The lines markdown() reads as text, in order."""
    return [ln for ln, kind in markdown(text) if kind == "text"]


def verdicts(text: str) -> list[str]:
    """Every `Verdict: clear|blocking` line in the verdict reader's scope, in order (scope:
    .agents/skills/code-review/SKILL.md (Verdict step))."""
    # column 0: `> Verdict:` never matches
    return [m.group(1) for ln in outside(text) if (m := VERDICT_LINE.match(ln))]


def check_lines(text: str) -> tuple[list[str], list[str]]:
    """(the report's check classification as normalized lines, why it is unusable)
    (docs/adr/0008)."""
    checks: list[tuple[str, str]] = []
    nones: list[str] = []
    why: list[str] = []
    for ln in outside(text):
        if m := CHECKS_LINE.match(ln):
            nones.append(m.group(1))
        elif m := CHECK_LINE.match(ln):
            s = CHECK_SHAPE.fullmatch(m.group(1))
            if not s:
                why.append(
                    f"check line `{ln.strip()}` is not `Check: <path>: <rule> (<owner>) | "
                    "reads: <what it reads> | class: exact|proxy|declaration`"
                )
                continue
            path, rule, reads, cls = s.groups()
            o = OWNED.fullmatch(rule)
            if not o:
                why.append(
                    f"check line for {path} names no owner: write its rule as stated where it "
                    "is owned, then the owner in parentheses, `<rule> (<spec criterion, ADR or "
                    "owner ruling>)` (docs/adr/0008)"
                )
                continue
            rule = f"{o.group(1)} ({o.group(2).strip()})"
            if cls.lower() not in ("exact", "proxy", "declaration"):
                why.append(
                    f"check line for {path} has class {cls!r}; write `class: exact`, "
                    "`class: proxy` or `class: declaration` (docs/adr/0008)"
                )
                continue
            checks.append(
                (f"Check: {path}: {rule} | reads: {reads} | class: {cls.lower()}", cls.lower())
            )
    bad_none = [v for v in nones if v.strip("`").lower() != "none"]
    if bad_none:
        why.append(
            f"`Checks: {bad_none[0]}`; `Checks:` takes only `none`; name each check on its own "
            "`Check:` line"
        )
    if not checks and not nones and not why:
        why.append(f"report classifies no check: add {CHECK_FORM}")
    if checks and nones:
        why.append(
            "report has `Checks: none` and `Check:` lines; keep the `Check:` lines, one per "
            "added or changed check"
        )
    lines = [c for c, _ in checks] or (["Checks: none"] if nones and not bad_none else [])
    return lines, why


CLEARED_LINE = re.compile(r"^Opt-out cleared:[ \t]*(.*?)\s*$")
PRIOR_LINE = re.compile(r"^Prior affected:[ \t]*(.*?)\s*$")
PRIOR_ID = re.compile(r"`?([^\s`#]+)#([^\s`#]+)`?")
PRIOR_FORM = "`Prior affected: <spec>#<anchor> ...` or `Prior affected: none`"


def prior_lines(text: str) -> tuple[list[str] | None, list[str]]:
    """(the criteria TEXT's `Prior affected:` lines name, <spec slug>#<anchor> each, [] for
    none; None with no such line, why a line is unusable), in the verdict reader's scope (form:
    .agents/skills/code-review/SKILL.md, Verdict step, Report fields; #1490)."""
    vals = [m.group(1) for ln in outside(text) if (m := PRIOR_LINE.match(ln))]
    if not vals:
        return None, []
    ids: list[str] = []
    why: list[str] = []
    for v in vals:
        toks = [t for t in re.split(r"[\s,]+", v) if t]
        if [t.strip("`").lower() for t in toks] == ["none"]:
            continue
        bad = [t for t in toks if not PRIOR_ID.fullmatch(t)]
        if bad or not toks:
            why.append(f"`Prior affected: {v}` is not {PRIOR_FORM}")
            continue
        for t in toks:
            m = cast("re.Match[str]", PRIOR_ID.fullmatch(t))
            slug = re.sub(r"\.spec\.html$", "", m.group(1).split("/")[-1])
            ids.append(f"{slug}#{m.group(2)}")
    return list(dict.fromkeys(ids)), why


def decision_lines(text: str) -> tuple[list[str], list[str], list[str]]:
    """(TEXT's owner decision lines as written, the commits its `Opt-out cleared:` lines name, why
    a line is unusable), in the verdict reader's scope (form: .agents/skills/code-review/SKILL.md,
    Verdict step, Report fields; #1259)."""
    owner: list[str] = []
    cleared: list[str] = []
    why: list[str] = []
    for ln in outside(text):
        if m := CLEARED_LINE.match(ln):
            sha = m.group(1).strip("`")
            if SHA_NAMED.fullmatch(sha):
                cleared.append(sha.lower())
            else:
                why.append(
                    f"`{ln.strip()}` is not `Opt-out cleared: <commit sha>`, the opt-out's commit "
                    "as `check-behavior-smoke` names it (7 to 40 hex)"
                )
        elif OWNER_DECISION.match(ln):
            if ln.split(":", 1)[1].strip():
                owner.append(ln.rstrip())
            else:
                why.append(f"`{ln.strip()}` names no decision: write the decision after the colon")
    return list(dict.fromkeys(owner)), list(dict.fromkeys(cleared)), why


WITHDRAWN_LINE = re.compile(r"^Withdrawn:[ \t]*(.*?)\s*$")
WITHDRAWN = re.compile(r"(\S.*?)\s*\|\s*reason:\s*(\S.*?)")
WITHDRAWN_FORM = "`Withdrawn: <subject> | reason: <why>`"
CHECK_SUBJECT = re.compile(r"`?([^`\s|]+?)`?:\s+(\S[^|]*?)")  # a check's `<path>: <rule>`


def withdrawn_lines(text: str) -> tuple[list[tuple[tuple[str, ...], str, str]], list[str]]:
    """(TEXT's `Withdrawn:` lines, each (its subject's key, the subject as written, the reason),
    why a line is unusable), in the verdict reader's scope (form: .agents/skills/code-review/
    SKILL.md, Verdict step, Report fields; what it withdraws: issue-lifecycle
    #lanes-review-record)."""
    out: list[tuple[tuple[str, ...], str, str]] = []
    why: list[str] = []
    for ln in outside(text):
        if not (m := WITHDRAWN_LINE.match(ln)):
            continue
        w = WITHDRAWN.fullmatch(m.group(1))
        key = _withdrawn_subject(w.group(1)) if w else None
        if w and key:
            out.append((key, w.group(1), w.group(2)))
        else:
            why.append(
                f"`{ln.strip()}` is not {WITHDRAWN_FORM}, the subject a check's `<path>: "
                "<rule>`, a prior criterion's `<spec>#<anchor>` or an `Owner decision:` line"
            )
    return out, why


def _withdrawn_subject(text: str) -> tuple[str, ...] | None:
    """The key of a `Withdrawn:` line's subject TEXT, as entry_subject keys an entry."""
    t = text.strip()
    if PRIOR_ID.fullmatch(t):
        return entry_subject(f"Prior affected: {t}")
    if OWNER_DECISION.match(t):
        return entry_subject(t)
    s = CHECK_SUBJECT.fullmatch(t)
    return ("check", *_rule_key(s.group(1), s.group(2))) if s else None


# The review rounds of the verdict comment (#1220, spec #lanes-one-head): octo-feather-lane
# verdict writes them under ROUNDS, one ROUND_LINE each, its check lines under it; merge-ask reads
# them. A comment with no ROUNDS section (posted before rounds) is one legacy round: the whole
# lane, ending at its Head (#1218 design, term 1).
ROUNDS = "### Rounds"
ROUND_LINE = re.compile(
    r"^- Round \d+: (\S+)\.\.([0-9a-f]{7,40}), (full|delta|legacy)(?: \(([^()]*)\))?, "
    r"verdict (clear|blocking)$"
)
ROUND_CHECK = re.compile(r"^  - (Checks?: .*)$")
# The robustness classes a round's blocks name (issue-lifecycle #lanes-review-findings; #1590):
# verdict counts the rounds in a row that block on one class from these posted lines alone; ` | `
# parts them, as no class holds `|` (a Finding line's field separator).
ROUND_ROBUST = re.compile(r"^  - Robustness blocks: (.+)$")
Kind = Literal["full", "delta", "legacy"]
# A round's label: its report kept under an earlier form of the report (#lanes-review-record).
EARLIER = "earlier form"


@dataclass(frozen=True)
class Round:
    """One posted review round: START..END the range its reviewer diffed (START '' for a legacy
    round, the whole lane), KIND full (START on the base), delta (START the previous round's END)
    or legacy, its VERDICT, its CHECKS (normalized check lines, `Checks: none` alone) and the
    ROBUST classes its blocking report's robustness blocks name; EARLIER when its report was kept
    under an earlier form of the report (issue-lifecycle #lanes-review-record)."""

    start: str
    end: str
    kind: Kind
    verdict: str
    checks: tuple[str, ...]
    robust: tuple[str, ...] = ()
    earlier: bool = False
    prior: tuple[str, ...] | None = None  # the criteria its `Prior affected:` names; None: no line
    decisions: tuple[str, ...] = ()  # its owner decision lines
    withdrawn: tuple["Withdrawal", ...] = ()

    def entries(self) -> list[str]:
        """What it names for the review record (issue-lifecycle #lanes-review-record), as lines."""
        checks = [c for c in self.checks if c.startswith("Check: ")]
        return [*checks, *(f"Prior affected: {p}" for p in self.prior or ()), *self.decisions]

    def line(self, n: int) -> list[str]:
        """Its lines in the comment, as round N."""
        kind = "legacy (posted before rounds)" if self.kind == "legacy" else self.kind
        kind += f" ({EARLIER})" if self.earlier else ""
        head = f"- Round {n}: {self.start or 'lane'}..{self.end}, {kind}, verdict {self.verdict}"
        robust = [f"  - Robustness blocks: {' | '.join(self.robust)}"] if self.robust else []
        prior = [] if self.prior is None else [f"Prior affected: {' '.join(self.prior) or 'none'}"]
        named = [*prior, *self.decisions, *(w.line for w in self.withdrawn)]
        return [head, *(f"  - {c}" for c in [*self.checks, *named]), *robust]

    def shown(self, n: int) -> list[str]:
        """Its lines as merge-ask prints them, as round N."""
        span = (
            f"the lane to {self.end[:12]}, posted before rounds (counted whole)"
            if self.kind == "legacy"
            else f"{self.start[:12]}..{self.end[:12]} {self.kind}"
        )
        gone = [w.line for w in self.withdrawn]
        return [
            f"- Round {n}: {span}, verdict {self.verdict}",
            *(f"  - {c}" for c in [*self.checks, *gone]),
        ]


@dataclass(frozen=True)
class Withdrawal:
    """An entry a round withdrew (issue-lifecycle #lanes-review-record): ENTRY its line as the
    record held it, NAMED the round that named it, REASON the report's."""

    entry: str
    named: int
    reason: str

    @property
    def line(self) -> str:
        """Its line under the withdrawing round."""
        return f"Withdrawn: {self.entry} | named by round {self.named} | reason: {self.reason}"


def posted_rounds(body: str) -> tuple[list[Round], list[str]]:
    """(the rounds of the verdict comment BODY, why a line of its rounds is unreadable); one
    legacy round when it has no rounds section, none when it names no Head either."""
    hdr = body.split("\n### Findings", 1)[0]
    if f"\n{ROUNDS}\n" not in hdr:
        h, vs = HEAD_LINE.search(hdr), verdicts(hdr)
        if not h:
            return [], []
        cls = tuple(check_lines(hdr)[0])
        return _header_named(
            [Round("", h.group(1).lower(), "legacy", vs[-1] if vs else "", cls)], hdr
        ), []
    rounds: list[Round] = []
    bad: list[str] = []
    for ln in hdr.split(f"\n{ROUNDS}\n", 1)[1].split("\n"):
        if m := ROUND_LINE.match(ln):
            start = "" if m.group(3) == "legacy" else m.group(1).lower()
            kind = cast("Kind", m.group(3))
            earlier = m.group(4) == EARLIER
            rounds.append(Round(start, m.group(2).lower(), kind, m.group(5), (), (), earlier))
        elif (c := ROUND_CHECK.match(ln)) and rounds:
            r = rounds[-1]
            rounds[-1] = dataclasses.replace(r, checks=(*r.checks, c.group(1)))
        elif (c := ROUND_ROBUST.match(ln)) and rounds:
            robust = tuple(x.strip() for x in c.group(1).split(" | "))
            rounds[-1] = dataclasses.replace(rounds[-1], robust=robust)
        elif (c := ROUND_NAMED.match(ln)) and rounds:
            rounds[-1] = _named(rounds[-1], c.group(1))
        elif ln.strip():
            bad.append(
                f"unreadable round line `{ln.strip()[:80]}` in the comment's {ROUNDS}; post the "
                "next round with `octo-feather-lane verdict`, which rewrites them"
            )
    return _header_named(rounds, hdr.split(f"\n{ROUNDS}\n", 1)[0]), bad


ROUND_NAMED = re.compile(
    r"^  - ((?:Prior affected|Owner decision[^:\n]*|Withdrawn): .*)$", re.IGNORECASE
)
ROUND_WITHDRAWN = re.compile(r"Withdrawn: (.+?) \| named by round (\d+) \| reason: (.+)")


def _named(r: Round, line: str) -> Round:
    """Round R with LINE, one of its prior, owner decision or withdrawn lines, added."""
    if w := ROUND_WITHDRAWN.fullmatch(line):
        gone = Withdrawal(w.group(1), int(w.group(2)), w.group(3))
        return dataclasses.replace(r, withdrawn=(*r.withdrawn, gone))
    if line.startswith("Prior affected:"):
        return dataclasses.replace(r, prior=(*(r.prior or ()), *(prior_lines(line)[0] or [])))
    return dataclasses.replace(r, decisions=(*r.decisions, line))


def _header_named(rounds: list[Round], top: str) -> list[Round]:
    """ROUNDS, the prior criteria and owner decisions the comment's header TOP holds that no round
    names counted as named by the last round: a comment posted before rounds named them held them
    in its header only (#1899)."""
    if not rounds:
        return rounds
    named = {entry_subject(x) for r in rounds for x in r.entries()}
    named |= {entry_subject(w.entry) for r in rounds for w in r.withdrawn}
    ids, decided = prior_lines(top)[0], decision_lines(top)[0]
    more = [i for i in ids or [] if entry_subject(f"Prior affected: {i}") not in named]
    said = ids is not None and all(r.prior is None for r in rounds)
    last = rounds[-1]
    if more or said:
        last = dataclasses.replace(last, prior=(*(last.prior or ()), *more))
    late = tuple(d for d in decided if entry_subject(d) not in named)
    return [*rounds[:-1], dataclasses.replace(last, decisions=(*last.decisions, *late))]


AT_LINE = re.compile(r":\d+$")  # `<path>:<line>`: the path alone


def where_key(at: str) -> str:
    """A finding's `at:`, a log line's where or a check's path as one key: the path without
    `:<line>`, or the command."""
    return AT_LINE.sub("", at.strip().strip("`"))


def _check_subject(line: str) -> tuple[str, str] | None:
    """A `Check:` line's subject (the rule: issue-lifecycle #lanes-review-record); None for any
    other line."""
    s = CHECK_SHAPE.fullmatch(line[len("Check: ") :]) if line.startswith("Check: ") else None
    return _rule_key(s.group(1), s.group(2)) if s else None


def _rule_key(path: str, rule: str) -> tuple[str, str]:
    o = OWNED.fullmatch(rule)
    rule = (o.group(1) if o else rule).replace("`", "")
    return where_key(path), " ".join(rule.split())


def entry_subject(line: str) -> tuple[str, ...] | None:
    """The subject of a review record entry LINE (a `Check:` line, `Prior affected: <one id>`,
    an owner decision line) as one key (issue-lifecycle #lanes-review-record); None for another."""
    if key := _check_subject(line):
        return ("check", *key)
    if line.startswith("Prior affected:"):
        ids = prior_lines(line)[0] or []
        return ("prior", ids[0]) if len(ids) == 1 else None
    if OWNER_DECISION.match(line):
        return ("decision", " ".join(line.split(":", 1)[1].split()))
    return None


def subject_text(line: str) -> str:
    """Entry LINE's subject as a `Withdrawn:` line names it (form: withdrawn_lines)."""
    if s := CHECK_SHAPE.fullmatch(line.removeprefix("Check: ")):
        return f"{where_key(s.group(1))}: {s.group(2)}"
    return line.removeprefix("Prior affected: ")


@dataclass(frozen=True)
class Record:
    """The review record over posted rounds (issue-lifecycle #lanes-review-record): HELD, each
    entry's subject to (the round naming it, counted from 1, its line), in the order first named;
    SAID, whether any round gave a `Prior affected:` line; WITHDRAWN, (the withdrawing round,
    its withdrawal) each."""

    held: dict[tuple[str, ...], tuple[int, str]]
    said: bool
    withdrawn: list[tuple[int, Withdrawal]]

    def of(self, kind: str) -> list[tuple[int, str]]:
        """The entries held of KIND (check, prior, decision)."""
        return [v for k, v in self.held.items() if k[0] == kind]

    @property
    def prior(self) -> list[str] | None:
        """The prior criteria held, as `prior_lines` gives them; None when no round said any."""
        ids = [ln.removeprefix("Prior affected: ") for _, ln in self.of("prior")]
        return ids if self.said else None


def record(rounds: list[Round]) -> Record:
    """The review record ROUNDS make, by the rule of issue-lifecycle #lanes-review-record: the one
    place posted rounds become the record."""
    i = max((k for k, r in enumerate(rounds) if r.kind != "delta"), default=0)
    held: dict[tuple[str, ...], tuple[int, str]] = {}
    gone: list[tuple[int, Withdrawal]] = []
    for n, r in enumerate(rounds, 1):
        for x in r.entries():
            key = entry_subject(x)
            if key and (key[0] != "check" or n > i):
                held[key] = (n, x)
        for w in r.withdrawn:
            held.pop(entry_subject(w.entry) or (), None)
            gone.append((n, w))
    said = any(r.prior is not None for r in rounds)
    return Record(held, said, gone)


def recorded_checks(rounds: list[Round]) -> list[tuple[int, str]]:
    """The review record's checks over ROUNDS, each (the round naming it, counted from 1, its line
    as written): record's."""
    return record(rounds).of("check")


def check_set(rounds: list[Round]) -> list[str]:
    """The lane's check lines over ROUNDS, the record's (recorded_checks); `Checks: none` when
    none."""
    return [c for _, c in recorded_checks(rounds)] or ["Checks: none"]


def chain_gaps(s: Snapshot, rounds: list[Round]) -> list[str]:
    """Why ROUNDS, S's verdict comment's, do not chain from the base to their last head (the rule:
    octo-feather-lane --help, merge-ask)."""
    if not rounds:
        return []
    i = len(rounds) - 1
    while i > 0 and rounds[i].start == rounds[i - 1].end:
        i -= 1
    first, lane = rounds[i], {oid.lower() for oid, _ in s.commits}
    if first.kind == "legacy" or (first.kind == "full" and first.start not in lane):
        return []
    fork = s.fork[:12] or (s.git.base if s.git else "the base")
    a, b = first.start[:12], rounds[-1].end[:12]
    return [
        (
            f"the review rounds cover {a}..{b} only: no posted round covers {fork}..{a}, the lane "
            f"before them; post the round that reviewed up to {a} with `octo-feather-lane "
            f"verdict`, or review the lane from {fork} and post that round"
        )
    ]


# The correction lane's replay, pure (#1222; spec issue-lifecycle #lanes-correction; the rule:
# octo-feather-lane --help, merge-ask). Its reads: _replay, at the end.

REPLAY_HEAD = ("finding", "case", "command", "result")  # its table's columns, in order
CLAIMS = {"caught": "caught", "missed": "pass", "pass": "pass"}  # a result, the run it claims
NOT_REPLAYABLE = "not replayable:"
TAIL = 300  # characters of a run's output a refusal quotes


class Row(NamedTuple):
    """A `## Replay` row: FINDING (an id `<lane> <at>`, `trigger` or `clean <lane>`), CASE, the
    COMMAND cell's text (backticks cut) and its RESULT."""

    finding: str
    case: str
    command: str
    result: str


def _ran(run: Replayed, cls: str) -> str | None:
    """What RUN shows for the issue's class CLS, `caught` or `pass` (the rule: octo-feather-lane
    --help, merge-ask), else None."""
    if run.exit == 0:
        return "pass"
    return "caught" if run.exit is not None and cls in run.out else None


def replay(s: Snapshot) -> tuple[list[str], str]:
    """(the gaps of S's `## Replay` table, its `Replay:` line) for a correction lane; ([], '')
    for any other lane."""
    r = s.replay
    if r is None:
        return [], ""
    if isinstance(r, Unread):
        return [f"Replay: {r.why}"], ""
    table = r.table
    rows, bad = table or ([], [])
    gaps = [f"Replay: {w}" for w in bad]
    if table is None:
        gaps.append(
            f"Replay: no `## Replay` section; #{r.key} is a correction lane ({r.cls}) and the "
            "verdict lists a check: add `| finding | case | command | result |`, a row per "
            "finding and per clean lane below (octo-feather-lane --help, merge-ask)"
        )
    findings = r.findings or ("trigger",)
    named = {row.finding for row in rows}
    gaps += [
        f"Replay: no row for finding `{f}`" + (" (the issue lists no finding)" * (f == "trigger"))
        for f in findings
        if f not in named
    ]
    gaps += [
        f"Replay: no row for clean lane `clean {x}`" for x in r.sample if f"clean {x}" not in named
    ]
    shown: dict[str, list[str]] = {}  # each row's finding, the results its runs showed
    said_rows: list[str] = []  # each row as its sandboxed run showed it
    for row in rows:
        if row.result.startswith(NOT_REPLAYABLE) and row.result[len(NOT_REPLAYABLE) :].strip():
            shown.setdefault(row.finding, [])
            said_rows.append(f"- `{row.finding}`: {row.result} (as the row says; not run)")
            continue
        claim = CLAIMS.get(row.result)
        if claim is None:
            gaps.append(
                f"Replay: row `{row.finding}` result `{row.result}` is none of caught, missed, "
                "pass, `not replayable: <why>`"
            )
            continue
        if _program(row.command) not in r.paths:
            gaps.append(
                f"Replay: row `{row.finding}` runs `{row.command}`, whose program is no path on a "
                f"verdict Check line ({', '.join(r.paths)}): replay the lane's own check"
            )
            continue
        run = r.runs.get(row, Replayed(None, "not run"))
        if run.unserved:  # never run outside the sandbox: shown, not judged
            shown.setdefault(row.finding, [])
            said_rows.append(f"- `{row.finding}`: {NOT_REPLAYABLE} {run.unserved}")
            continue
        got = _ran(run, r.cls)
        if got != claim:
            said = " ".join(run.out.split())[-TAIL:]
            how = f"exited {run.exit}" if run.exit is not None else "did not run"
            needs = f"a non-zero exit naming {r.cls}" if claim == "caught" else "exit 0"
            gaps.append(
                f"Replay: row `{row.finding}` claims {row.result} ({needs}); its run at "
                f"{s.head[:12]} {how}: ...{said}"
            )
            continue
        shown.setdefault(row.finding, []).append(claim)
        wrote = f"; {len(run.wrote)} writes discarded: {', '.join(run.wrote[:3])}" * bool(run.wrote)
        said_rows.append(f"- `{row.finding}`: {row.result}, sandboxed run exited {run.exit}{wrote}")
    k = sum("caught" in shown.get(f, []) for f in findings)
    m = sum(f in shown and not shown[f] for f in findings)
    clean = [shown[f"clean {x}"] for x in r.sample if shown.get(f"clean {x}")]
    refused = sum("caught" in c for c in clean)
    line = (
        f"Replay: caught {k} of {len(findings)} ({m} not replayable); false refusals {refused} of "
        f"{len(clean)} clean"
    )
    return gaps, "\n".join([line, *said_rows])


# The merge-order rule, pure (spec #gates-merge-order)


def merge_order(o: Order) -> list[str]:
    """The merge-order lines for O: what they name and that they are never a gap, issue-lifecycle
    spec #gates-merge-order; a pin's newly stale items, those octo-feather-qa names stale only
    with this lane merged in."""
    out: list[str] = []
    for p in o.prs:
        who = f"PR #{p.number} ({p.branch})"
        if p.conflicts:
            out.append(f"- {who}: its head conflicts with this head in {', '.join(p.conflicts)}")
        for pin in p.pins:
            was, now = pin.main.stale, pin.merged.stale
            if was is None or now is None:
                said = (pin.main if was is None else pin.merged).said
                out.append(f"- not read: {who} pinned run {pin.run}: octo-feather-qa said {said}")
            elif new := [x for x in now if x not in was]:
                out.append(f"- {who}: this merge stales its pinned run {pin.run}: {'; '.join(new)}")
    out += [f"- not read: {u}" for u in o.unread]
    if not out:
        n = len(o.prs)
        out = [
            (
                f"- none: {n} other open pull request{'s' * (n != 1)} on {o.base}, none this "
                "merge would stale or conflict with"
            )
        ]
    head = (
        "Merge order (issue-lifecycle #gates-merge-order; shown only: this merge ask passes or "
        "fails the same without it):"
    )
    return [head, *out]


# The tier rule, pure (spec #gates-tiers, #gates-tier-relay; issue #1257): each reason one entry


class Reason(NamedTuple):
    """One reason the ask found: the TIER it gives and its TEXT, the `- <text>` line printed."""

    tier: int
    text: str


# The opt-outs check-behavior-smoke prints (that script owns what an opt-out is)
OPT_OUT = re.compile(r"^behavior smoke: opt-out ([0-9a-f]{7,40}) Behaviour-neutral: (.*)$")
SHA_NAMED = re.compile(r"[0-9a-fA-F]{7,40}")


@dataclass(frozen=True)
class Tier:
    """The ask's tier N, its REASONS and whom its merge WAITS for (octo-feather-lane --help,
    merge-ask); TOLD, the `Severe unreachable:` lines of the verdict comment and of each
    resolution verdict, told to the owner after them, never a reason: they raise no tier and wait
    for no one."""

    n: int
    reasons: list[Reason]
    waits: str
    told: list[str] = dataclasses.field(default_factory=list)

    @property
    def lines(self) -> list[str]:
        """The tier block as merge-ask prints it."""
        reasons = [f"- {r.text}" for r in self.reasons]
        return [f"Tier: {self.n}", *reasons, f"Waits for: {self.waits}", *self.told]


# a column-0 line starting `Owner decision` up to its first colon (#1184 wrote `Owner decision 1
# (...): ...`); it only raises a tier, so the looser match is the safe side
OWNER_DECISION = re.compile(r"Owner decision[^:\n]*:", re.IGNORECASE)
OWNER_TIER = 3  # the tier that waits for the owner, whatever the merge order names
# a severe unreachable block's line in the verdict comment's header (octo-feather-lane verdict)
SEVERE = re.compile(r"^Severe unreachable:[ \t]*\S")


def sets_back(o: Order) -> list[str]:
    """`PR #N: <why>` for each other open PR O names this merge sets back, or may: its head
    conflicting with this one, a pinned run this merge newly stales, a pinned run not read
    (merge_order's own findings); then `not read: <line>` for each read of O that failed. A read
    that failed cannot prove no PR is set back, so it waits as one that is."""
    out: list[str] = []
    for p in o.prs:
        files = ", ".join(p.conflicts)
        why = [f"its head conflicts with this head in {files}"] if files else []
        for pin in p.pins:
            was, now = pin.main.stale, pin.merged.stale
            if was is None or now is None:
                why.append(f"its pinned run {pin.run} not read")
            elif [x for x in now if x not in was]:
                why.append(f"this merge stales its pinned run {pin.run}")
        if why:
            out.append(f"PR #{p.number}: {' and '.join(why)}")
    return out + [f"not read: {u}" for u in o.unread]


def tier(s: Snapshot) -> Tier:
    """S's tier from the records the ask already holds (the rule: octo-feather-lane --help,
    merge-ask)."""
    lines = section(s.body) or []
    fails = failed(s, lines)[1]
    reasons = [Reason(3, f"failed criterion {c}{': ' + w if w else ''}") for c, w in fails.items()]
    hdr = _verdict_header(s, lines)
    _, cleared, _ = decision_lines(hdr)
    rec = record(posted_rounds(hdr)[0])  # issue-lifecycle #lanes-review-record
    owner = [x for _, x in rec.of("decision")]
    clear = set(verdicts(hdr)) == {"clear"}
    said = [ln.strip() for ln in lines if OWNER_DECISION.match(ln)]
    reasons += [Reason(3, ln) for ln in dict.fromkeys([*said, *(x.strip() for x in owner)])]
    reasons += _opt_out_reasons(s.optouts, cleared if clear else [])
    held = [x for _, x in rec.of("check")] if clear else []
    declared = [c for c in held if c.endswith(DECLARATION)]
    reasons += [Reason(3, "declaration check: " + c.removeprefix("Check: ")) for c in declared]
    for _, w in rec.withdrawn:  # issue-lifecycle #lanes-review-record (ADR 0033)
        was = f" (withdrawn: {w.reason}; named by round {w.named})"
        if OWNER_DECISION.match(w.entry):
            reasons.append(Reason(3, w.entry + was))
        elif clear and w.entry.endswith(DECLARATION):
            reasons.append(Reason(3, "declaration check: " + w.entry.removeprefix("Check: ") + was))
    seen: set[str] = set()  # a path either end's file gives the owner, named once (head first)
    for o in s.owners if isinstance(s.owners, tuple) else ():
        for p, n, ln in o.paths:
            if p not in seen:
                seen.add(p)
                reasons.append(
                    Reason(3, f"code owner: {p} is {o.owner}'s ({o.file} line {n}: `{ln}`)")
                )
    reasons += call_reasons(s, lines)
    reasons += prior_reasons(s.prior)
    n = max((r.tier for r in reasons), default=1)
    back = sets_back(s.order) if s.order else []
    if n >= OWNER_TIER:
        waits = "the owner"
    elif back:
        waits = f"the director's order ({'; '.join(back)})"
    else:
        waits = "nobody"
    # the verdict comment's header, then each resolution verdict's
    heads = [hdr.split(f"\n{ROUNDS}", 1)[0]]
    heads += [
        c.body.split("\n### Findings", 1)[0]
        for c in s.comments
        if RESOLUTION_HEAD.match(c.body.lstrip())
    ]
    told = list(dict.fromkeys(x.strip() for h in heads for x in h.splitlines() if SEVERE.match(x)))
    return Tier(n, reasons, waits, told)


def relay_proof(
    s: Snapshot, relayed: str, head: str, by: str = "the director's relay"
) -> tuple[str | None, list[str]]:
    """(proof line, []) when the approval BY (the director's relay, or the owner's answer) on
    record for the full head RELAYED carries to the full HEAD over S's facts, else (None, why)
    (which commits carry: spec issue-lifecycle #gates-merge-guard): the head proof, each commit
    relay_steps judges left to it."""
    r, h = relayed.lower(), head.lower()
    rerun = f"send a new merge ask for {h[:12]}"
    kw = {"at": "approved head", "kept": by, "rerun": rerun}
    steps = relay_steps(s, r, h)
    proof, why = _why(_proved(s, r, h, **kw, carried=steps))
    for c, x in steps.items():
        k = (s.git or Git("")).commits[c]
        why += [
            f"{x.kind} {c[:12]} {k.subject[:60]!r} after the approved head {r[:12]}: {w}"
            for w in x.why
        ]
    return (None, why) if why else (proof, [])


@dataclass(frozen=True)
class Carry:
    """A commit after the relayed head that relay_steps judges (spec issue-lifecycle
    #gates-merge-guard): KIND, `eval repin`,
    `resolved main merge` or `lane merge`; FILES, those its change may move in the lane's diff;
    PROOF, its part of the proof line ('' when it does not carry); WHY, each condition it fails
    (none: it carries)."""

    kind: str
    files: tuple[str, ...] = ()
    proof: str = ""
    why: tuple[str, ...] = ()


QC_TOML = "qc.toml"  # the driver contract at the repo's top (quality spec #qc-contract)
MARK_START = re.compile(r"^<{7,}(?: |$)")  # a conflict region's first marker line, git's own
MARK_END = re.compile(r"^>{7,}(?: |$)")  # its last
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,\d+)? @@")


def relay_steps(s: Snapshot, relayed: str, head: str) -> dict[str, Carry]:
    """Each commit after RELAYED up to HEAD that the head proof leaves to the relay's own kinds
    (spec issue-lifecycle #gates-merge-guard), oldest first, judged by _step; a commit whose git
    read failed does not carry, named."""
    g = s.git
    if g is None or relayed not in g.walks or head not in g.walks or relayed not in g.walks[head]:
        return {}
    gone = set(g.walks[relayed])
    status: frozenset[str] = g.status if isinstance(g.status, frozenset) else frozenset()
    out: dict[str, Carry] = {}
    once: dict[str, list[str]] = {}  # the head-wide conditions, read once

    def carries(c: str) -> bool:
        k = g.commits.get(c)
        if c in gone or k is None:
            return c in gone
        if c in out:
            return not out[c].why
        m = k.merge
        if len(k.parents) == 1:
            return qc_status_only(k, status)
        return m is not None and (
            (m.onto and not m.hand) or (m.wrap is not None and not unwrapped(m.wrap, g.base))
        )

    for c in (c for c in g.walks[head] if c not in gone):
        try:
            x = _step(s, c, (relayed, head), carries, once)
        except _Unread as e:
            x = Carry("commit", why=(f"not read, so it does not carry: {e}",))
        if x is not None:
            out[c] = x
    return out


def _step(
    s: Snapshot,
    c: str,
    heads: tuple[str, str],
    carries: Callable[[str], bool],
    once: dict[str, list[str]],
) -> Carry | None:
    """Commit C after the relayed head as relay_steps judges it (None: a kind the head proof
    judges); HEADS the relayed head and the head; _Unread: a git read that failed."""
    g = s.git or Git("")
    status: frozenset[str] = g.status if isinstance(g.status, frozenset) else frozenset()
    k, m = g.commits[c], g.commits[c].merge
    lane = m is not None and not m.onto and (m.wrap is None or bool(unwrapped(m.wrap, g.base)))
    if len(k.parents) == 1 and QC_TOML in k.files and not qc_status_only(k, status):
        return _repin(c, k.parents[0])
    if m is not None and m.onto and (m.conflict or m.beyond is not None):
        return _resolution(s, c, (k, m), heads, once)
    if lane and len(k.parents) == MERGE_PARENTS:
        return _lane_merge(c, k, g.base, carries)
    return None


def _repin(c: str, parent: str) -> Carry:
    """Commit C (of PARENT) read as an eval repin (spec issue-lifecycle #gates-merge-guard):
    qc.toml at both (pins cut: _unpinned), the eval store's run dirs, and each added file against
    _evidence's block (_filled); each mismatch named."""
    said = git("diff-tree", "-r", "-z", "--no-renames", "--name-status", parent, c, err=_Unread)[1]
    parts = said.split("\0")
    changed = dict(zip(parts[1::2], parts[0::2], strict=False))
    why: list[str] = []
    other = sorted(f for f, st in changed.items() if f and f != QC_TOML and st != "A")
    if other:
        why.append(f"no eval repin: it changes {', '.join(other)} beside qc.toml and added files")
    try:
        docs = [tomllib.loads(_text(f"{rev}:{QC_TOML}")) for rev in (parent, c)]
    except tomllib.TOMLDecodeError as e:
        return Carry("commit", why=(f"no eval repin: qc.toml not read ({e})",))
    (before, b_pins), (after, a_pins) = (_unpinned(d) for d in docs)
    why += [f"no eval repin: {w}" for w in _changed(before, after)]
    pins = sorted(a_pins - b_pins)
    runs = sorted({p.split("/", 1)[0] for p in pins} - {p.split("/", 1)[0] for p in b_pins})
    if not runs:
        why.append("no eval repin: it moves no demo to another stored run")
    qa = Path(os.environ.get("OCTO_FEATHER_QA_DIR") or state_dir() / "qa")
    why += [
        f"no eval repin: pin {p} is no case of a stored run in {qa}"
        for p in pins
        if not (qa / p).is_dir()
    ]
    made = {r: _evidence(qa / r) for r in runs if (qa / r).is_dir()}
    added = sorted(f for f, st in changed.items() if st == "A")
    of: dict[str, str] = {}
    for f in added:
        text = _text(f"{c}:{f}")
        r = next((r for r, e in made.items() if isinstance(e, str) and _filled(e, text)), None)
        if r:
            of[f] = r
        else:
            why.append(
                f"no eval repin: it adds {f}, not the evidence `octo-feather-qa --analyze` "
                f"prints for {' or '.join(runs) or 'any run it pins'} (only its Smoke: and "
                "Removed: lines filled)"
            )
    why += [
        f"no eval repin: run {r}'s evidence not made ({e[1]})"
        for r, e in made.items()
        if isinstance(e, tuple)
    ]
    why += [
        f"no eval repin: no file it adds is run {r}'s evidence"
        for r in made
        if isinstance(made[r], str) and r not in of.values()
    ]
    if why:
        return Carry("commit", why=tuple(why))
    shown = ", ".join(f"{f} (run {r})" for f, r in of.items())
    proof = f"eval repin {c[:12]} moves qc's demos to run {', '.join(runs)}, evidence {shown}"
    return Carry("eval repin", (QC_TOML, *added), proof)


STUBS = ("Smoke: ", "Removed: ")  # the evidence block's lines left to fill (octo-feather-qa --help)


def _evidence(run: Path) -> str | tuple[None, str]:
    """The evidence block `octo-feather-qa --analyze RUN --evidence` prints for stored run RUN,
    run here (the lane's checkout); (None, why) when it exits non-zero."""
    p = subprocess.run(
        [str(KIT / "scripts" / "octo-feather-qa"), "--analyze", str(run), "--evidence"],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    return p.stdout if p.returncode == 0 else (None, _said(p))


def _filled(block: str, text: str) -> bool:
    """TEXT is BLOCK, line for line, but for the lines starting with a STUBS prefix, which TEXT
    fills (the same prefix, any rest)."""
    a, b = block.rstrip("\n").split("\n"), text.rstrip("\n").split("\n")
    return len(a) == len(b) and all(
        x == y or any(x.startswith(t) and y.startswith(t) for t in STUBS)
        for x, y in zip(a, b, strict=True)
    )


def _changed(before: dict[str, object], after: dict[str, object]) -> list[str]:
    """What differs between two qc.toml documents, by table and entry: `demo 'x' changes
    covers`, or `qc.toml's <key> changes` for another key."""
    out: list[str] = []
    for key in sorted(before.keys() | after.keys()):
        x, y = before.get(key), after.get(key)
        if x == y:
            continue
        if not isinstance(x, dict) or not isinstance(y, dict):
            out.append(f"qc.toml's {key} changes")
            continue
        xd, yd = cast("dict[str, object]", x), cast("dict[str, object]", y)
        for name in sorted(xd.keys() | yd.keys()):
            a, b = xd.get(name), yd.get(name)
            if a == b:
                continue
            ad = cast("dict[str, object]", a) if isinstance(a, dict) else {}
            bd = cast("dict[str, object]", b) if isinstance(b, dict) else {}
            keys = sorted(f for f in ad.keys() | bd.keys() if ad.get(f) != bd.get(f))
            out.append(f"{key} {name!r} changes {', '.join(keys) if ad and bd else 'its entry'}")
    return out


def _unpinned(doc: dict[str, object]) -> tuple[dict[str, object], set[str]]:
    """qc.toml DOC with each demo command's pins (_pins: RUN_ID/SUITE/CASE) cut to `<run>/SUITE/
    CASE`, and the pins cut."""
    pins: set[str] = set()
    demos = doc.get("demo")
    if not isinstance(demos, dict):
        return doc, pins
    out: dict[str, object] = {}
    for name, d in cast("dict[str, object]", demos).items():
        entry = cast("dict[str, object]", d) if isinstance(d, dict) else None
        cmd = entry.get("command") if entry else None
        if entry is None or not isinstance(cmd, str):
            out[name] = d
            continue
        for p in _pins(cmd):
            pins.add(p)
            cmd = cmd.replace(p, f"<run>/{p.partition('/')[2]}")
        out[name] = {**entry, "command": cmd}
    return {**doc, "demo": out}, pins


def _resolution(
    s: Snapshot,
    c: str,
    km: tuple[Commit, Merge],
    heads: tuple[str, str],
    once: dict[str, list[str]],
) -> Carry:
    """Merge C (its commit and merge facts KM) of the base that resolved a conflict, read for the
    conditions spec issue-lifecycle #gates-merge-guard numbers (_outside, resolution_verdicts,
    _green, _new_calls) between HEADS (the relayed head, the head): each that fails named; ONCE
    keeps the head-wide reads."""
    (k, m), (relayed, head) = km, heads
    why: list[str] = []
    outside = _outside(c, k.parents[0], k.parents[1])
    if outside:
        why.append(
            "condition 1 fails: its resolution changes lines outside any region that conflicted "
            f"(`git show --remerge-diff {c[:12]}`: - numbered in git's automatic merge, + in "
            f"the merge): {'; '.join(outside)}"
        )
    url = resolution_verdicts(s.comments).get(c)
    if not url:
        why.append(
            "condition 2 fails: no clear review of its resolution on the pull request (review "
            f"what `octo-feather-lane resolution {c[:12]}` prints, then `octo-feather-lane "
            f"verdict <PR> {c[:12]} <report> --resolution`)"
        )
    if "green" not in once:
        once["green"] = _green(s, head)
    if "calls" not in once:
        once["calls"] = _new_calls(s, relayed)
    why += [f"condition 3 fails: {w}" for w in once["green"]]
    why += [f"condition 4 fails: {w}" for w in once["calls"]]
    files = (*m.resolution, *(m.beyond or ()))
    if why:
        return Carry("resolved main merge", files, why=tuple(why))
    proof = (
        f"resolution of merge {c[:12]} ({', '.join(m.resolution) or 'no file'}) inside the "
        f"regions that conflicted, reviewed clear: {url}; gate, CI and qc green on "
        f"{head[:12]}, no spec call added"
    )
    return Carry("resolved main merge", tuple(dict.fromkeys(files)), proof)


SHOWN = 5  # lines outside a conflicted region printed per file, the rest counted


def _outside(c: str, ours: str, theirs: str) -> list[str]:
    """Each file whose resolution in merge C changes lines outside a region that conflicted, with
    those lines as `git show --remerge-diff` prints them (-U0, the kit's merge driver config):
    `<file>:<n> -<text>` numbered in git's automatic merge, `<file>:<n> +<text>` in C; SHOWN per
    file, then a count of the rest. A region: the lines of git's automatic merge of OURS and
    THEIRS (_auto) from `<<<<<<<` to `>>>>>>>`; a conflicted file with no markers (binary,
    modify/delete) is one region whole."""
    auto, conflicted = _auto(c, ours, theirs)
    found: list[str] = []
    for path, hunks in _remerge(c):
        regions: list[tuple[int, int]] = []
        if path in conflicted:
            start = 0
            for i, ln in enumerate(_text(f"{auto}:{path}").split("\n"), 1):
                if MARK_START.match(ln):
                    start = i
                elif MARK_END.match(ln) and start:
                    regions.append((start, i))
                    start = 0
            if not regions:
                continue  # conflicted whole
        bad = [
            shown
            for (a, n), shown in hunks
            if not any(
                (st <= a < en) if n == 0 else (st <= a and a + n - 1 <= en) for st, en in regions
            )
        ]
        lines = [f"{path}:{x}" for b in bad for x in b]
        if lines:
            more = len(lines) - SHOWN
            where = "no conflict in it" if path not in conflicted else "outside its conflicts"
            found.append(
                f"{path} ({where}): {'; '.join(lines[:SHOWN])}"
                + (f"; and {more} more line{'s' * (more > 1)}" if more > 0 else "")
            )
    return found


def _remerge(c: str) -> list[tuple[str, list[tuple[tuple[int, int], list[str]]]]]:
    """Each file of `git show --remerge-diff -U0` of merge C (driver_config): its hunks, each its
    old (start, count) and its lines, `<n> -<text>` (n in git's automatic merge) and `<n>
    +<text>` (n in C), each text cut at 200 characters."""
    args = [*driver_config(c), "show", "--remerge-diff", "-U0", "--format=", "--no-color"]
    args += ["--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/", c]
    p = subprocess.run(  # bytes: a file need not be UTF-8 (as _patch)
        ["git", *args],  # noqa: S607 (git from PATH)
        capture_output=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    if p.returncode:
        git(*args, err=_Unread)  # git's refusal, named
    out: list[tuple[str, list[tuple[tuple[int, int], list[str]]]]] = []
    text = p.stdout.decode(errors="surrogateescape")
    for part in re.split(r"^diff --git ", text, flags=re.MULTILINE)[1:]:
        top, *body = part.split("\n")
        hm = re.fullmatch(r"a/(.*) b/\1", top)
        hunks: list[tuple[tuple[int, int], list[str]]] = []
        old = new = 0
        for ln in body:
            if h := HUNK.match(ln):
                old, new = int(h.group(1)), int(h.group(3))
                hunks.append(((old, int(h.group(2) or 1)), []))
            elif hunks and ln[:1] == "-":
                hunks[-1][1].append(f"{old} -{ln[1:201]}")
                old += 1
            elif hunks and ln[:1] == "+":
                hunks[-1][1].append(f"{new} +{ln[1:201]}")
                new += 1
        out.append((hm.group(1) if hm else top, hunks))
    return out


def _auto(c: str, ours: str, theirs: str) -> tuple[str, set[str]]:
    """(the tree of git's automatic merge of OURS and THEIRS, conflict markers and all, the files
    that conflicted), merge-tree run with merge C's driver config (driver_config)."""
    rc, out = git(
        *driver_config(c),
        "merge-tree",
        "--write-tree",
        "--no-messages",
        ours,
        theirs,
        ok=(0, 1),
        err=_Unread,
    )
    auto, *rest = out.split("\n")
    return auto.strip(), {ln.split("\t", 1)[1] for ln in rest if "\t" in ln} if rc else set()


def _text(blob: str) -> str:
    """Blob BLOB's text ('' for none, or for a binary blob, which holds no line or run id)."""
    try:
        rc, out = git("cat-file", "-p", blob, ok=(0, 128), err=_Unread)
    except UnicodeDecodeError:
        return ""
    return "" if rc else out


def _green(s: Snapshot, head: str) -> list[str]:
    """Why the gate, CI or qc is not green on HEAD, as the merge ask's own check reads S: its
    full pass, its checks and the checks carried to the head, its criterion rows and judged
    head."""
    a = _check(s)
    h = head[:12]
    if a.refusal or a.abort:
        return [f"the merge ask at {h} cannot be judged ({a.refusal or a.abort})"]
    parts = (("gate", a.full), ("CI", [*a.checks, *a.carried]), ("qc", a.judged))
    return [f"{name} not green on {h}: {'; '.join(gaps)}" for name, gaps in parts if gaps]


def _new_calls(s: Snapshot, relayed: str) -> list[str]:
    """Each spec call the lane adds at the head and not at RELAYED (each against its merge base with
    the base), by the call log's own identity (scripts/octo-feather-spec-status); why unread."""
    if not isinstance(s.calls, Calls):
        return [f"spec calls not read ({s.calls.why if s.calls else 'not read'})"]
    try:
        fork = git("merge-base", relayed, (s.git or Git("")).base, err=_Unread)[1].strip()
        had = [_spec_status().identity(json.loads(c.line)) for c in _added(relayed, fork)]
    except _Unread as e:
        return [f"spec calls at {relayed[:12]} not read ({e})"]
    new: list[str] = []
    for c in s.calls.added:
        if (k := _spec_status().identity(json.loads(c.line))) in had:
            had.remove(k)
        else:
            new.append(c.name)
    return [f"{', '.join(new)} added after {relayed[:12]}"] if new else []


def _lane_merge(c: str, k: Commit, base: str, carries: Callable[[str], bool]) -> Carry:
    """Merge C not of BASE (spec issue-lifecycle #gates-merge-guard, the lane's own merge): its
    tree against git's automatic merge of its parents (_auto), and each commit it brings in (git
    rev-list) through CARRIES; each mismatch named."""
    ours, theirs = k.parents[0], k.parents[1]
    why: list[str] = []
    auto, conflicted = _auto(c, ours, theirs)
    if conflicted or auto != git("rev-parse", f"{c}^{{tree}}", err=_Unread)[1].strip():
        why.append(
            "it is not git's automatic merge of its parents (it resolved a conflict or changes "
            "something beyond it): only a lane merge git made alone carries"
        )
    brought = git("rev-list", "--reverse", theirs, f"^{ours}", f"^{base}", err=_Unread)[1].split()
    left = [b for b in brought if not carries(b)]
    if left:
        shown = ", ".join(b[:12] for b in left)
        why.append(f"it brings in {shown}, neither held by the approved head nor carried")
    if why:
        return Carry("lane merge", why=tuple(why))
    return Carry(
        "lane merge",
        (),
        f"lane merge {c[:12]}, git's own merge, brings in only commits the approved head holds or "
        f"that carry ({len(brought)} commit{'s' * (len(brought) != 1)})",
    )


def _opt_out_reasons(
    optouts: list[tuple[str, str]] | Unread | None, cleared: list[str]
) -> list[Reason]:
    """A reason per behaviour-neutral opt-out, CLEARED the commits a clear verdict names (the
    rule: octo-feather-lane --help, merge-ask)."""
    if isinstance(optouts, Unread):
        return [Reason(3, f"behaviour-neutral opt-outs not read: {optouts.why}")]
    out: list[Reason] = []
    for sha, why in optouts or []:
        if any(c.startswith(sha) or sha.startswith(c) for c in cleared):
            out.append(Reason(2, f"opt-out {sha} cleared by the review verdict: {why}"))
        else:
            out.append(Reason(3, f"opt-out {sha} not cleared by the review verdict: {why}"))
    return out


def _optouts(head: str, base: str) -> list[tuple[str, str]] | Unread:
    """The lane's behaviour-neutral opt-outs, (commit, `Behaviour-neutral: <reason>`) each, as
    the kit's check-behavior-smoke prints them for BASE..HEAD in this repo (#1259)."""
    try:
        top = git("rev-parse", "--show-toplevel", err=_Unread)[1].strip()
    except _Unread as e:
        return Unread(str(e))
    cmd = [sys.executable, str(KIT / "scripts" / "check-behavior-smoke")]
    p = subprocess.run(
        [*cmd, "--base", base, "--head", head, "--repo", top],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    out = p.stdout.splitlines()
    if p.returncode not in (0, 1) or any(ln.startswith("behavior smoke: skipped") for ln in out):
        said = (p.stdout + p.stderr).strip().splitlines()
        return Unread(f"check-behavior-smoke exit {p.returncode}: {said[-1] if said else ''}")
    found = [m for ln in out if (m := OPT_OUT.match(ln))]
    return [(m.group(1).lower(), f"Behaviour-neutral: {m.group(2)}") for m in found]


def code_owner_gaps(o: tuple[Owned, ...] | Unread | None) -> list[str]:
    """The code owners files' refusal lines: their read that failed, or each line whose pattern git
    reads otherwise than GitHub, named (CODE_OWNERS_DIFFER): never a guessed owner."""
    if isinstance(o, Unread):
        return [f"code owners: {o.why}"]
    return [
        (
            f"code owners: {f.file} line {n} `{ln}`: {why}; git's matcher would read another owner "
            "than GitHub, so no path is sorted: write the line in syntax both read alike "
            "(octo-feather-lane --help, merge-ask)"
        )
        for f in o or ()
        for n, ln, why in f.refused
    ]


# The code owners file (spec #gates-tier-areas; issue #1260): where GitHub looks, in its order, the
# first found the one read (docs.github.com, About code owners).
CODE_OWNERS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")
# A CODEOWNERS pattern follows gitignore's rules, matched here by git's own matcher (_owned), save
# where GitHub reads the syntax otherwise (docs.github.com, About code owners: no `\#` escape, no
# `!` negation, no `[ ]` range; the rest as GitHub was seen to read it, github.com/chdsbd/
# gh-codeowners examples/CODEOWNERS). A line using one is refused, naming it, never matched.
CODE_OWNERS_DIFFER: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"!"), "`!` negates in git, GitHub reads no negation"),
    (re.compile(r"[\[\]]"), "`[ ]` is a range in git, GitHub has none and skips the line"),
    (re.compile(r"\\"), "`\\` escapes in git (`\\#` a pattern starting with #), not in GitHub"),
    (re.compile(r"\*\*\*"), "git reads `***` as `**`, GitHub skips the line"),
    (re.compile(r"\*\*/$"), "a last `**/` matches directories only in git, files too in GitHub"),
    (re.compile(r"^/+$"), "git reads a bare `/` otherwise than GitHub, which matches nothing"),
    (re.compile(r"/\*$"), "a last `/*` matches direct files only in GitHub, all below in git"),
)


def code_owner_differs(pattern: str) -> str | None:
    """Why git reads PATTERN, a CODEOWNERS line's first field, otherwise than GitHub; None when
    both read it alike (CODE_OWNERS_DIFFER)."""
    return next((why for rx, why in CODE_OWNERS_DIFFER if rx.search(pattern)), None)


# The lane's spec calls (spec #gates-tiers, #gates-spec-calls, #gates-call-loudness; issue #1258)

RULING_COVERS = re.compile(r"^Ruling covers:[ \t]*(.*?)\s*$")


@dataclass(frozen=True)
class Call:
    """A spec call: its spec's SLUG (its log `<slug>.calls.jsonl`) and the fields the call log
    holds (scripts/octo-feather-spec-status docstring): AT, KIND, ANCHORS, RULING ('' for none)
    and DENIED, the owner's denial's `at` ('' for none); LINE the whole call as its log holds
    it, one JSON object (what the merge records, octo-feather-lane --help, merge); STEPS an
    interface call's walkthrough steps; LOG its call log's path in the repo."""

    slug: str
    at: str
    kind: str
    anchors: tuple[str, ...]
    ruling: str = ""
    denied: str = ""
    line: str = ""
    steps: tuple[str, ...] = ()
    log: str = ""

    @property
    def name(self) -> str:
        return f"spec call {self.slug} {self.at} {self.kind} {', '.join(self.anchors)}"


@dataclass(frozen=True)
class Calls:
    """The calls the lane diff adds (ADDED, each log's in its order), and RULINGS: for each call
    not denied that links a ruling of its form (scripts/octo-feather-spec-status, RULING),
    GitHub's created_at of that issue or comment, or why it was not read."""

    added: list[Call]
    rulings: dict[str, str | Unread]
    # by call (its log and line: two specs' identical lines are two calls), a call whose ruling
    # is the owner's approve on its own call ask on record (_approval)
    approvals: dict[Call, str | Unread] = dataclasses.field(default_factory=dict)


def ruling_covers(text: str) -> list[str]:
    """Each `Ruling covers: <url>` line's value in TEXT, in the verdict reader's scope, in order
    (octo-feather-lane verdict checks its form, ruling_form)."""
    return [m.group(1) for ln in outside(text) if (m := RULING_COVERS.match(ln))]


def ruling_form(url: str) -> bool:
    """URL is of a call's ruling's form (scripts/octo-feather-spec-status, RULING)."""
    return bool(_spec_status().RULING.fullmatch(url))


def _verdict_header(s: Snapshot, lines: list[str]) -> str:
    """The header of the review verdict comment the section's `Review verdict:` links ('' for
    none): the helper's own lines, never the quoted report."""
    rv = field(lines, "Review verdict")
    m = COMMENT_URL.fullmatch(rv[1].strip("<>` ")) if rv else None
    c = next((c for c in s.comments if m and c.url.endswith(f"#issuecomment-{m.group(3)}")), None)
    if not c or not c.body.lstrip().startswith(MARKER):
        return ""
    return c.body.split("\n### Findings", 1)[0]


def _instant(t: str) -> dt.datetime | None:
    try:
        return dt.datetime.fromisoformat(t)
    except ValueError:
        return None


def call_reasons(s: Snapshot, lines: list[str]) -> list[Reason]:
    """A reason per call the lane diff adds, by the rule and in the form octo-feather-lane --help
    (merge-ask, the tier) states."""
    if s.calls is None:
        return []
    if isinstance(s.calls, Unread):
        return [Reason(3, f"spec calls not read: {s.calls.why}")]
    covers = ruling_covers(_verdict_header(s, lines))
    out: list[Reason] = []
    for c in s.calls.added:
        if c.denied:
            out.append(Reason(2, f"{c.name}: denied {c.denied}"))
        elif c.kind == "clarifies":
            out.append(Reason(2, c.name))
        elif c.kind == _spec_status().INTERFACE:  # however small, whatever ruling (#gates-tiers)
            out.append(Reason(3, f"{c.name}: interface call, steps {', '.join(c.steps)}"))
        else:
            ruled = _ruled(c, s.calls.rulings.get(c.ruling), covers)
            out.append(_approved(c, s.calls.approvals.get(c)) or ruled)
    return out


def _ruled(c: Call, made: str | Unread | None, covers: list[str]) -> Reason:
    """Call_reasons' reason for C, of a kind other than clarifies and not denied: MADE its
    ruling's created_at (None: no ruling of the form _calls reads), COVERS the verdict's
    `Ruling covers:` URLs."""
    r = c.ruling
    if not r:
        return Reason(3, f"{c.name}: no ruling linked")
    if made is None:  # _calls reads every ruling of the form
        return Reason(3, f"{c.name}: ruling {r} is no GitHub issue or issue comment URL")
    if isinstance(made, Unread):
        return Reason(3, f"{c.name}: ruling {r} not read ({made.why})")
    at, when = _instant(c.at), _instant(made)
    if not at or not when or when >= at:
        return Reason(3, f"{c.name}: ruling {r} made {made}, not before the call")
    if r not in covers:
        why = f"the review verdict carries no `Ruling covers: {r}`"
        return Reason(3, f"{c.name}: ruling {r} ({made}) not confirmed: {why}")
    return Reason(2, f"{c.name}: ruled by {r} ({made}), the review verdict covers it")


def _approved(c: Call, got: str | Unread | None) -> Reason | None:
    """C's reason when GOT (_approval) finds its ruling the owner's approve on its own ask
    (issue-lifecycle #gates-tier-ruling): tier 2 while C and its anchors' text read as he approved
    them, no reviewer's word needed; else None (_ruled's)."""
    if got is None:
        return None
    if isinstance(got, Unread):
        return Reason(3, f"{c.name}: ruling {c.ruling}: its approval not read ({got.why})")
    return Reason(2, f"{c.name}: approved by the owner on its ask, {c.ruling}")


def _calls(head: str, fork: str, pr_repo: str | None) -> Calls:
    """Calls' reads: each `*.calls.jsonl` the lane diff (FORK to HEAD) changes, at both ends; a
    call at HEAD not at FORK (scripts/octo-feather-spec-status's identity: a call denied since is
    the same call) is added; then each such ruling's created_at (gh api), and whether it is the
    owner's approve on the call's own ask (_approval; PR_REPO the PR's, None: gh repo view's).
    _Unread on a log that is not one JSON call per line."""
    added = _added(head, fork)
    spec_status = _spec_status()
    rulings: dict[str, str | Unread] = {}
    for c in added:
        m = spec_status.RULING.fullmatch(c.ruling)
        unread = c.denied or c.kind in ("clarifies", spec_status.INTERFACE)  # it lowers none
        if unread or not m or c.ruling in rulings:
            continue
        repo, n, comment = m.groups()
        path = f"repos/{repo}/issues/comments/{comment}" if comment else f"repos/{repo}/issues/{n}"
        try:
            fix = f"read the ruling {c.ruling} (gh auth status)"
            rulings[c.ruling] = gh(["api", path, "--jq", ".created_at"], fix, err=_Unread).strip()
        except _Unread as e:
            rulings[c.ruling] = Unread(str(e))
    approvals: dict[Call, str | Unread] = {}
    named = [pr_repo]
    for c in added:
        if c.ruling and not c.denied and c.kind not in ("clarifies", spec_status.INTERFACE):
            try:
                if (got := _approval(c, head, named)) is not None:
                    approvals[c] = got
            except _Unread as e:
                approvals[c] = Unread(str(e))
    return Calls(added, rulings, approvals)


def _approval(c: Call, head: str, repo: list[str | None]) -> str | None:
    """Whether C's ruling is the owner's approve on C's own ask, on record (inbox.call_approval:
    the answer's comment C's ruling, of any tracker, on the ask of C's lane and spec in the PR's
    repository, REPO[0], else this directory's, read once, only when such an answer is on record,
    and kept there): `approved` when that ask's subject key is C as logged with its anchors' text
    at HEAD (_head_version), else None (a call changed since is a new call, read by its ruling
    alone). _Unread when the record or the spec at HEAD is unread."""
    import inbox  # noqa: PLC0415 (only a call linking a ruling reads the owner's answers)
    import start_lane  # noqa: PLC0415

    now = json.loads(c.line)
    spec = Path(c.log).name.removesuffix(".calls.jsonl") + ".spec.html"

    def key() -> "inbox.Key":
        text, unread = _head_version(c, head)
        if unread:
            raise _Unread(unread)
        if repo[0] is None:
            repo[0] = start_lane.repository(_Unread)
        return inbox.subject_key(repo[0], str(now.get("lane")), "call", spec, now, text)

    got, notes = inbox.call_approval(c.ruling, key)
    if got is None and notes:
        raise _Unread(notes[0])
    return got


def _head_version(c: Call, head: str) -> tuple[dict[str, str], str]:
    """C's anchors' text in its spec at HEAD (inbox.call_text) and "", or ({}, why it is unread:
    the spec not at HEAD, or git failing): what a merge ask's call ask and an approval's ask are
    matched by."""
    import inbox  # noqa: PLC0415

    spec = f"{c.log.removesuffix('.calls.jsonl')}.spec.html"
    try:
        rc, html = git("show", f"{head}:{spec}", ok=(0, 128), err=_Unread)
    except _Unread as e:
        return {}, str(e)
    if rc:
        return {}, f"{spec} not there"
    return inbox.call_text(html, json.loads(c.line)), ""


def _added(head: str, fork: str) -> list[Call]:
    """The calls the lane diff FORK to HEAD adds (_calls); _Unread on a log that is not one JSON
    call per line."""
    spec_status = _spec_status()
    diff = git("diff", "--name-only", "--no-renames", "-z", fork, head, err=_Unread)[1]
    added: list[Call] = []
    for f in sorted(p for p in diff.split("\0") if p.endswith(".calls.jsonl")):
        ends: list[list[dict[str, object]]] = []
        for rev in (fork, head):
            rc, text = git("show", f"{rev}:{f}", ok=(0, 128), err=_Unread)
            got, errs = spec_status.parse_log("" if rc else text, f"{f} at {rev[:12]}")
            if errs:
                raise _Unread(errs[0])
            ends.append(got)
        seen = [spec_status.identity(c) for c in ends[0]]
        for c in ends[1]:
            if (k := spec_status.identity(c)) in seen:
                seen.remove(k)
                continue
            denied = c.get("denied")
            anchors = c.get("anchors")
            steps = c.get("steps")
            added.append(
                Call(
                    Path(f).name.removesuffix(".calls.jsonl"),
                    str(c.get("at", "")),
                    str(c.get("kind", "")),
                    tuple(map(str, cast("list[object]", anchors)))
                    if isinstance(anchors, list)
                    else (),
                    str(c.get("ruling") or ""),
                    str(cast("dict[str, object]", denied).get("at") or "denied")
                    if isinstance(denied, dict) and denied
                    else "",
                    json.dumps(c, ensure_ascii=False),
                    tuple(map(str, cast("list[object]", steps))) if isinstance(steps, list) else (),
                    f,
                )
            )
    return added


# The set-once prior path (issue-lifecycle #spec-status-prior, #acceptance-prior-set-owner; #1488)


class PriorSet(NamedTuple):
    """A --status FILE the lane gives its prior set: its copy at the merge base has no prior_at,
    its head copy has AT; ROWS, each `<slug>#<id>` prior at the head, in the file's order."""

    file: str
    at: str
    rows: tuple[str, ...]


def prior_reasons(prior: "tuple[PriorSet, ...] | Unread | None") -> list[Reason]:
    """An `Owner decision:` reason (3) per prior set the lane gives, every row it makes prior
    listed; the sets not read, naming why (3)."""
    if prior is None:
        return []
    if isinstance(prior, Unread):
        return [Reason(3, f"prior sets not read: {prior.why}")]
    return [
        Reason(
            3,
            f"Owner decision: {p.file} gains its prior set at {p.at[:12]}, the set-once path "
            f"(issue-lifecycle #spec-status-prior): {len(p.rows)} rows made prior: "
            f"{' '.join(p.rows) or 'none'}",
        )
        for p in prior
    ]


def _prior_sets(
    head: str, fork: str, files: list[str], why: str
) -> "tuple[PriorSet, ...] | Unread":
    """Each of the --status FILES whose copy at FORK (the merge base; '' unread, WHY) is an object
    with no prior_at and whose copy at HEAD has one (git show at both ends); a file with no copy
    at FORK (a first init) is none. Unread naming a copy that is not JSON."""
    if not fork:
        return Unread(why or "no merge base of the head and the base")
    rel = _status(files)
    if isinstance(rel, Unread):
        return rel
    out: list[PriorSet] = []
    try:
        for f in sorted(rel):
            ends: list[dict[str, object] | None] = []
            for rev in (fork, head):
                rc, text = git("show", f"{rev}:{f}", ok=(0, 128), err=_Unread)
                try:
                    got: object = json.loads(text) if rc == 0 else None
                except ValueError as e:
                    msg = f"{f} at {rev[:12]} is not JSON: {e}"
                    raise _Unread(msg) from e
                ends.append(cast("dict[str, object]", got) if isinstance(got, dict) else None)
            old, new = ends
            if old is None or "prior_at" in old or new is None or "prior_at" not in new:
                continue
            crit = new.get("criteria")
            rows_at = cast("dict[str, object]", crit) if isinstance(crit, dict) else {}
            slug = Path(f).name.removesuffix(".status.json")
            rows = [
                f"{slug}#{k}"
                for k, r in rows_at.items()
                if isinstance(r, dict) and cast("dict[str, object]", r).get("status") == "prior"
            ]
            out.append(PriorSet(f, str(new["prior_at"]), tuple(rows)))
    except _Unread as e:
        return Unread(str(e))
    return tuple(out)


@functools.cache
def _spec_status() -> "_SpecStatus":
    """scripts/octo-feather-spec-status, the call log's and the row rule's owner, as a module."""
    loader = importlib.machinery.SourceFileLoader(
        "spec_status", str(KIT / "scripts" / "octo-feather-spec-status")
    )
    spec = importlib.util.spec_from_loader("spec_status", loader)
    assert spec is not None, "a SourceFileLoader always yields a spec"
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return cast("_SpecStatus", mod)


class _Settled(Protocol):
    merged: dict[str, object]
    refused: list[str]


class _SpecStatus(Protocol):
    RULING: re.Pattern[str]
    INTERFACE: str

    def settle(
        self, o: Mapping[str, object], a: Mapping[str, object], b: Mapping[str, object]
    ) -> _Settled: ...

    def parse_log(self, text: str, where: str) -> tuple[list[dict[str, object]], list[str]]: ...
    def identity(self, c: dict[str, object]) -> str: ...
    def as_logged(self, c: dict[str, object]) -> str: ...
    def list_calls(self, found: list[tuple[Path, dict[str, object]]], base_desc: str) -> str: ...
    def numbers(self, found: list[tuple[Path, dict[str, object]]]) -> list[int]: ...


# The merge-order reads (spec #gates-merge-order)


class _UnreadError(Exception):
    """A merge-order read that failed, kept as one Order.unread line."""


QA = KIT / "scripts" / "octo-feather-qa"
CONTRACT = KIT / "scripts" / "octo-feather-contract"
GH_PRS = KIT / "schemas" / "gh-pr-list.schema.json"
# The kit's locked jsonschema, by kit_env.kit_python (its docstring): this module stays standard
# library only, so the validation runs in the kit's project environment, never the network.
VALIDATE = """import json, sys, jsonschema
a = sys.argv[1]  # a schema file, or a schema's JSON text
schema = json.loads(a if a.startswith("{") else open(a, encoding="utf-8").read())
v = jsonschema.validators.validator_for(schema)
v.check_schema(schema)
try:
    doc = json.loads(sys.stdin.read())
except ValueError as e:
    sys.exit(f"not JSON: {e}")
for e in v(schema).iter_errors(doc):
    print(f"{'.'.join(map(str, e.absolute_path)) or 'the answer'}: {e.message}", file=sys.stderr)
    sys.exit(1)
"""
SHELL_OPS = {";", "&&", "||", "|", "&", "(", ")"}
IDENT = {
    f"GIT_{who}_{k}": v
    for who in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "merge-ask"), ("EMAIL", "merge-ask@localhost"))
}


def _git(*args: str, ok: tuple[int, ...] = (0,)) -> tuple[int, str]:
    """git ARGS in the current repo: (exit, stdout); _UnreadError naming it on another exit."""
    p = subprocess.run(
        ["git", *args],  # noqa: S607 (git from PATH, as the command runs it)
        capture_output=True,
        text=True,
        env={**os.environ, **IDENT},
        check=False,
    )
    if p.returncode not in ok:
        said = (p.stderr or p.stdout).strip().splitlines()
        msg = f"git {' '.join(args[:2])} failed ({said[-1][:200] if said else p.returncode})"
        raise _UnreadError(msg)
    return p.returncode, p.stdout


def _pins(command: str) -> list[str]:
    """The RUN_ID/SUITE/CASE arguments of each `octo-feather-qa --verdict` in shell COMMAND."""
    lex = shlex.shlex(command, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    words = list(lex)
    out: list[str] = []
    for i, w in enumerate(words[:-1]):
        if Path(w).name == "octo-feather-qa" and words[i + 1] == "--verdict":
            for a in words[i + 2 :]:
                if a.startswith("-") or a in SHELL_OPS:
                    break
                out.append(a)
    return out


class _Demo(TypedDict, total=False):
    """A qc.toml demo entry as the contract's schema (schemas/qc.v*.schema.json) admits it: the
    key the merge order reads."""

    command: str


def _said(p: subprocess.CompletedProcess[str], prefix: str = "") -> str:
    """P's stderr lines, PREFIX cut from each, joined; its exit when it printed none."""
    lines = [ln.removeprefix(prefix) for ln in p.stderr.strip().splitlines()]
    return "; ".join(lines)[:300] or f"exit {p.returncode}"


def _demo_pins(oid: str) -> list[str]:
    """The pins of every qc.toml demo at commit OID, the contract validated first by
    octo-feather-contract; none without a qc.toml there."""
    rc, text = _git("show", f"{oid}:qc.toml", ok=(0, 128))
    if rc:
        return []
    with tempfile.TemporaryDirectory(prefix="merge-ask-qc-") as tmp:
        path = Path(tmp) / "qc.toml"
        path.write_text(text, encoding="utf-8")
        p = subprocess.run([str(CONTRACT), str(path)], capture_output=True, text=True, check=False)
    if p.returncode:
        why = _said(p, f"octo-feather-contract: {path}: ")
        msg = f"qc.toml at {oid[:12]} fails octo-feather-contract ({why})"
        raise _UnreadError(msg)
    # valid against its format's schema above: [demo] a table of tables, each command a string
    demos = cast("dict[str, _Demo]", tomllib.loads(text).get("demo", {}))
    cmds = [d["command"] for d in demos.values() if "command" in d]
    return list(dict.fromkeys(p for c in cmds for p in _pins(c)))


def _merge_tree(ours: str, theirs: str) -> tuple[str, list[str]]:
    """(the tree git merge-tree writes for OURS and THEIRS, the files in conflict)."""
    rc, out = _git(
        "merge-tree", "--write-tree", "--name-only", "--no-messages", ours, theirs, ok=(0, 1)
    )
    lines = out.splitlines()
    if not lines or not re.fullmatch(r"[0-9a-f]{40,64}", lines[0]):
        msg = f"git merge-tree of {ours[:12]} and {theirs[:12]} printed no tree"
        raise _UnreadError(msg)
    return lines[0], list(dict.fromkeys(lines[1:])) if rc else []


def _merged(base: str, head: str, name: str) -> str:
    """A commit of BASE (NAME) merged with HEAD (git merge-tree, then commit-tree: no ref moved)."""
    tree, conflicts = _merge_tree(base, head)
    if conflicts:
        msg = f"this head does not merge cleanly with {name} ({', '.join(conflicts)})"
        raise _UnreadError(msg)
    return _git("commit-tree", tree, "-p", base, "-p", head, "-m", f"merge-ask: {name} + head")[
        1
    ].strip()


def _verdicts(rev: str, pins: list[str]) -> list[Freshness]:
    """octo-feather-qa --verdict --json PINS, run in a scratch detached worktree at REV: each pin's
    freshness, its record read by eval_grading.Freshness, the format's one reader."""
    with tempfile.TemporaryDirectory(prefix="merge-ask-order-") as tmp:
        wt = str(Path(tmp) / "wt")
        _git("worktree", "add", "-q", "--detach", wt, rev)
        try:
            p = subprocess.run(
                [str(QA), "--verdict", "--json", *pins],
                capture_output=True,
                text=True,
                cwd=wt,
                check=False,
            )
        finally:
            _git("worktree", "remove", "--force", wt, ok=(0, 128))
    try:
        recs: object = json.loads(p.stdout)
    except ValueError:
        recs = None
    lines = cast("list[object]", recs) if isinstance(recs, list) else []
    if p.returncode not in (0, 1, 77) or len(lines) != len(pins):
        said = p.stderr.strip().splitlines()
        msg = (
            f"octo-feather-qa --verdict at {rev[:12]} exited {p.returncode}"
            f" ({said[-1][:200] if said else 'no error line'})"
        )
        raise _UnreadError(msg)
    return [Freshness.read(x) for x in lines]


class _GhPR(TypedDict):
    """A gh pr list row, as schemas/gh-pr-list.schema.json admits it."""

    number: int
    headRefName: str
    headRefOid: str


class _Open(NamedTuple):
    """An open PR the merge order reads."""

    number: int
    branch: str
    oid: str


def _open_prs(pr: int, base_branch: str, repo: str | None) -> list[_Open]:
    """Every open PR but PR on BASE_BRANCH, by number; gh's answer validated first against
    schemas/gh-pr-list.schema.json."""
    fields = "number,headRefName,headRefOid"
    args = ["pr", "list", "--state", "open", "--base", base_branch, "--limit", "200"]
    out = gh(
        [*args, "--json", fields, *(["-R", repo] if repo else [])],
        "check gh auth status, then rerun",
        err=_UnreadError,
    )
    try:
        p = kit_python("-c", VALIDATE, str(GH_PRS), stdin=out, capture=True)
    except OSError as e:
        msg = f"cannot run uv for the kit's locked jsonschema ({e})"
        raise _UnreadError(msg) from e
    if p.returncode:
        msg = f"gh pr list's answer fails schemas/gh-pr-list.schema.json ({_said(p)})"
        raise _UnreadError(msg)
    rows = cast("list[_GhPR]", json.loads(out))  # valid above
    got = [_Open(r["number"], r["headRefName"], r["headRefOid"]) for r in rows]
    return sorted(x for x in got if x.number != pr)


def _sibling(
    head: str, n: int, branch: str, oid: str
) -> tuple[int, str, list[str], list[str]] | str:
    """PR N's (number, branch, files in conflict with HEAD, pins), its head OID fetched when this
    repo lacks it; the unread line when a read fails."""
    try:
        if _git("cat-file", "-e", f"{oid}^{{commit}}", ok=(0, 1, 128))[0]:
            _git("fetch", "-q", "--no-write-fetch-head", "origin", f"pull/{n}/head")
        return n, branch, _merge_tree(head, oid)[1], _demo_pins(oid)
    except _UnreadError as e:
        return f"PR #{n} ({branch}) head {oid[:12]}: {e}"


def _order(pr: int, head: str, base_branch: str, base: str, repo: str | None) -> Order:
    """The Order the reads give for PR at HEAD on BASE_BRANCH (BASE the ref to merge with, REPO
    gh's; spec #gates-merge-order); each failed read one unread line."""
    try:
        rows = _open_prs(pr, base_branch, repo)
    except _UnreadError as e:
        return Order(base_branch, [], [f"open pull requests on {base_branch}: {e}"])
    read = [_sibling(head, *r) for r in rows]
    found = [x for x in read if not isinstance(x, str)]
    unread = [x for x in read if isinstance(x, str)]
    pins = list(dict.fromkeys(p for *_, ps in found for p in ps))
    said: dict[str, tuple[Freshness, Freshness]] = {}
    if pins:
        try:
            main = _git("rev-parse", "--verify", f"{base}^{{commit}}")[1].strip()
            at_main = _verdicts(main, pins)
            at_merged = _verdicts(_merged(main, head, base), pins)
            said = {p: (a, b) for p, a, b in zip(pins, at_main, at_merged, strict=True)}
        except _UnreadError as e:
            unread.append(f"pinned runs {' '.join(pins)}: {e}")
    prs = [Sibling(n, b, c, [Pin(p, *said[p]) for p in ps if p in said]) for n, b, c, ps in found]
    return Order(base_branch, prs, unread)


# The code owners reads (#1260; the rule: tier, code_owner_gaps, above)


class _Line(NamedTuple):
    """A code owners line git and GitHub read alike: its NUMBER, TEXT, PATTERN and OWNERS."""

    number: int
    text: str
    pattern: str
    owners: tuple[str, ...]


def _code_owners(head: str, fork: str, repo: str | None) -> tuple[Owned, ...] | Unread | None:
    """The code owners file at HEAD and at FORK, the merge base (as GitHub reads the base's, so a
    lane editing the file never lowers its own tier: either end's file only raises), each with
    each path the lane changes (git diff FORK HEAD, renames as a delete and an add) its last
    matching line gives to REPO's owner (None: this directory's gh repo, gh repo view); the head's
    first. None when neither end has such a file (no FORK read: the head's alone). A line either
    file's git and GitHub read otherwise (code_owner_differs) is refused and nothing matched."""
    try:
        ends = [(head, "")]
        if fork:
            ends.append((fork, f" at the merge base {fork[:12]}"))
        found: list[tuple[str, list[_Line], tuple[tuple[int, str, str], ...]]] = []
        for rev, at in ends:
            rcs = (
                git("cat-file", "-e", f"{rev}:{f}", ok=(0, 1, 128), err=_Unread)[0]
                for f in CODE_OWNERS
            )
            file = next((f for f, rc in zip(CODE_OWNERS, rcs, strict=False) if not rc), None)
            if file is not None:
                text = git("show", f"{rev}:{file}", err=_Unread)[1]
                found.append((file + at, *_code_owner_lines(text)))
        if not found:
            return None
        if any(refused for *_, refused in found):
            return tuple(Owned(f, "", refused=r) for f, _, r in found if r)
        if repo is None:
            out = gh(
                ["repo", "view", "--json", "nameWithOwner"], "check gh auth status", err=_Unread
            )
            repo = cast("_NamedRepo", _validated(out, NAMED_REPO, "gh repo view"))["nameWithOwner"]
        owner = f"@{repo.split('/', 1)[0]}"
        diff = git("diff", "--name-only", "--no-renames", "-z", fork, head, err=_Unread)[1]
        paths = sorted(filter(None, diff.split("\0")))
        return tuple(Owned(f, owner, _owned(paths, lines, owner)) for f, lines, _ in found)
    except _Unread as e:
        return Unread(f"cannot read the code owners file at {head[:12]} ({e}); fix it, then rerun")


def _code_owner_lines(text: str) -> tuple[list[_Line], tuple[tuple[int, str, str], ...]]:
    """(the lines of code owners file TEXT git and GitHub read alike, each other line's number,
    text and why), comments and blank lines aside; an owner field starting `#` ends the line."""
    lines: list[_Line] = []
    refused: list[tuple[int, str, str]] = []
    for n, raw in enumerate(text.splitlines(), 1):
        words = raw.split()
        if not words or words[0].startswith("#"):
            continue
        if why := code_owner_differs(words[0]):
            refused.append((n, raw.strip(), why))
            continue
        owners: list[str] = []
        for w in words[1:]:
            if w.startswith("#"):
                break
            owners.append(w)
        lines.append(_Line(n, raw.strip(), words[0], tuple(owners)))
    return lines, tuple(refused)


def _owned(paths: list[str], lines: list[_Line], owner: str) -> tuple[tuple[str, int, str], ...]:
    """Each of PATHS whose last matching line of LINES names OWNER (case aside, as GitHub logins),
    with that line's number and text. git check-ignore --no-index (the real matcher, in an empty
    scratch repo, case-sensitive as GitHub) runs one line at a time, the last first: over all the
    lines at once git stops at the first leading directory any line matches (`*` then `*.js`
    gives src/x.js to `*`), where GitHub takes the last line matching the path."""
    left, out = set(paths), list[tuple[str, int, str]]()
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}
    with tempfile.TemporaryDirectory(prefix="merge-ask-owners-") as tmp:
        r, pat = Path(tmp) / "r", Path(tmp) / "pattern"
        _run_git(["init", "-q", "--template=", str(r)], cwd=tmp, env=env)
        for ln in reversed(lines):
            if not left:
                break
            pat.write_text(ln.pattern + "\n", encoding="utf-8")
            args = ["-c", f"core.excludesFile={pat}", "-c", "core.ignorecase=false"]
            args += ["check-ignore", "--no-index", "-v", "-n", "-z", "--stdin"]
            f = _run_git(args, cwd=str(r), env=env, stdin="".join(f"{p}\0" for p in sorted(left)))
            f = f.split("\0")  # source, line number, pattern (empty: none), path; per path
            hit = {f[i + 3] for i in range(0, len(f) - 3, 4) if f[i + 2]}
            left -= hit
            if owner.lower() in (o.lower() for o in ln.owners):
                out += [(p, ln.number, ln.text) for p in hit]
    return tuple(sorted(out))


def _run_git(args: list[str], *, cwd: str, env: dict[str, str], stdin: str = "") -> str:
    """git ARGS in CWD with ENV and STDIN: its stdout; _Unread naming it on an exit past 1."""
    p = subprocess.run(
        ["git", *args],  # noqa: S607 (git from PATH)
        input=stdin,
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
        check=False,
    )
    if p.returncode > 1:
        sub = next(a for a in args if a in ("init", "check-ignore"))
        msg = f"git {sub} failed ({_said(p)})"
        raise _Unread(msg)
    return p.stdout


# The correction lane's replay reads (#1222; the rule: replay, above)

MARKED = re.compile(
    re.escape(MARK.split("{}")[0]) + r"([^\]\s]+)[^\]]*" + re.escape(MARK.split("{}")[1])
)
REPLAY_TIMEOUT = 120  # seconds a row's sandboxed run may take, then it is not replayable
UNAVAILABLE = "sandbox unavailable"
SAMPLE = 5  # the clean lanes the fixed rule names (#1218 design, term 4)


def _replay(
    s: Snapshot, classes: list[str], repo: str | None, lanes: Path
) -> Replay | Unread | None:
    """S's Replay when its parent issue's title carries the correction-lane marker and CLASSES,
    the verdict's check lines, name a Check path; None when not; Unread naming the read that
    failed. REPO gh's (None: this directory's), LANES the state dir's lanes/."""
    shapes = (CHECK_SHAPE.fullmatch(c.removeprefix("Check: ")) for c in classes)
    paths = tuple(dict.fromkeys(m.group(1) for m in shapes if m))
    if not paths or not isinstance(s.parent, ParentLine):
        return None
    key = s.parent.key
    try:
        cls = _marked(key)
        if cls is None:
            return None
        out = tracker("issue-view", key, "--notes", err=_Unread)
        got = cast("_Noted", _validated(out, NOTED, f"issue-view {key} --notes"))
        texts = [n["body"] for n in got["notes"]]
        findings = tuple(dict.fromkeys(f"{run} {at}" for t in texts for _, (run, at) in quoted(t)))
        sample = _sample(s, cls, repo, lanes)
        table = _replay_table(s.body)
        rows = [
            row
            for row in dict.fromkeys((table or ([], []))[0])
            if row.result in CLAIMS and _program(row.command) in paths
        ]
        named = [key, *(t for row in rows for t in re.findall(r"#(\d+)", row.case))]
        issues = tuple(dict.fromkeys(int(t) for t in named if t.isdigit()))
        runs = _runs(s.head, rows, issues) if rows else {}
    except _Unread as e:
        return Unread(f"cannot read correction lane facts for #{key} ({e}); fix it, then rerun")
    return Replay(key, cls, paths, findings, sample, runs, table)


def _marked(key: str) -> str | None:
    """The class issue KEY's title marker (correction_lanes.MARK) names; None for no marker."""
    out = tracker("issue-view", key, err=_Unread)
    view = cast("_Titled", _validated(out, TITLED, f"issue-view {key}"))
    m = MARKED.search(view["title"])
    return m.group(1) if m else None


# Each tracker and gh answer the replay reads, validated once at its edge (quality spec
# #acceptance-edge-validated) by the kit's locked jsonschema (VALIDATE), then typed: only the
# fields read, each required with its type; the tools' other fields pass.
TITLED = {"type": "object", "required": ["title"], "properties": {"title": {"type": "string"}}}
NOTED = {  # issue-view --notes (github-issues SKILL.md; skills spec #tracker-script-issue-view)
    "type": "object",
    "required": ["notes"],
    "properties": {
        "notes": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["body"],
                "properties": {"body": {"type": "string"}},
            },
        }
    },
}
NAMED_REPO = {  # gh repo view --json nameWithOwner
    "type": "object",
    "required": ["nameWithOwner"],
    "properties": {"nameWithOwner": {"type": "string", "pattern": "^[^/\\s]+/[^/\\s]+$"}},
}


class _Titled(TypedDict):
    title: str


class _Note(TypedDict):
    body: str


class _Noted(TypedDict):
    notes: list[_Note]


class _NamedRepo(TypedDict):
    nameWithOwner: str  # gh's field


def _kit(script: str, *args: str, stdin: str, what: str) -> str:
    """SCRIPT's stdout, run by the kit's locked Python (kit_python, offline) with ARGS and STDIN;
    _Unread naming WHAT and its stderr when it fails or cannot run."""
    try:
        p = kit_python("-c", script, *args, stdin=stdin, capture=True)
    except OSError as e:
        msg = f"cannot run uv for the kit's locked environment ({e})"
        raise _Unread(msg) from e
    if p.returncode:
        msg = f"{what}: {_said(p)}"
        raise _Unread(msg)
    return p.stdout


def _validated(out: str, schema: Mapping[str, object], what: str) -> object:
    """OUT, WHAT's JSON answer, once SCHEMA holds for it (VALIDATE: the failing field named)."""
    _kit(VALIDATE, json.dumps(schema), stdin=out, what=f"{what} answered no valid JSON")
    return json.loads(out)


# The `## Replay` section read by markdown-it-py (pinned in pyproject.toml and uv.lock) in the
# kit's locked environment, as VALIDATE is; what it reads as a row: octo-feather-lane --help,
# merge-ask. Prints {"section": bool, "tables": [{"head": [cell...], "rows": [[cell...]...]}...]}.
REPLAY_TABLE = """import json, sys
from markdown_it import MarkdownIt
tokens = MarkdownIt("commonmark").enable("table").parse(sys.stdin.read())
section, inside, head, tables, row = False, False, False, [], None
for i, t in enumerate(tokens):
    if t.type == "heading_open" and t.tag in ("h1", "h2"):
        inside = t.tag == "h2" and tokens[i + 1].content.strip().lower() == "replay"
        section = section or inside
    elif inside and t.type == "table_open":
        tables.append({"head": [], "rows": []})
    elif inside and t.type == "tr_open":
        row = []
    elif inside and t.type == "inline" and row is not None:
        row.append("".join(c.content for c in t.children or []).strip())
    elif inside and t.type in ("thead_open", "thead_close"):
        head = t.type == "thead_open"
    elif inside and t.type == "tr_close":
        if head:
            tables[-1]["head"] = row
        else:
            tables[-1]["rows"].append(row)
        row = None
print(json.dumps({"section": section, "tables": tables}))
"""


class _Table(TypedDict):
    head: list[str]
    rows: list[list[str]]


class _Section(TypedDict):
    section: bool
    tables: list[_Table]


def _replay_table(body: str) -> tuple[list[Row], list[str]] | None:
    """(the `## Replay` section's rows in BODY, why a table or row of it is no row, empty fields
    named); None when BODY has no such section. The rule: octo-feather-lane --help, merge-ask."""
    out = _kit(REPLAY_TABLE, stdin=body or "", what="the PR body's Markdown (markdown-it-py)")
    got = cast("_Section", json.loads(out))  # REPLAY_TABLE's own answer, its shape above
    if not got["section"]:
        return None
    form = f"`| {' | '.join(REPLAY_HEAD)} |`"
    rows: list[Row] = []
    bad: list[str] = []
    for t in got["tables"]:
        if tuple(c.lower() for c in t["head"]) != REPLAY_HEAD:
            bad.append(f"table `| {' | '.join(t['head'])} |` is not {form}")
            continue
        for n, cells in enumerate(t["rows"], 1):
            row = Row(*cells)
            empty = [f for f, v in zip(REPLAY_HEAD, cells, strict=True) if not v]
            if empty:
                who = row.finding or f"#{n} of the table"
                bad.append(f"row `{who}`: {', '.join(empty)} empty; a row is {form}")
                continue
            rows.append(row)
    return rows, bad


def _runs(head: str, rows: list[Row], issues: tuple[int, ...]) -> dict[Row, Replayed]:
    """Each of ROWS run in its own qc sandbox (octo-feather-qc sandboxed(), as its capture() runs a
    demo: writes discarded, no Pi, no network) over this worktree, which must be at HEAD, and one
    offline read-only GitHub snapshot (octo-feather-qc github_snapshot(), ISSUES in full) for all
    of them. A row the sandbox cannot serve gets Replayed.unserved, never a run outside it."""
    qc = _qc()
    at = git("rev-parse", "HEAD", err=_Unread)[1].strip()
    if at != head:
        why = f"this worktree is at {at[:12]}, not the PR head {head[:12]}: rerun there"
        return dict.fromkeys(rows, Replayed(None, "", why))
    runid = os.urandom(3).hex()
    snap, said = _quiet(qc.github_snapshot, False, runid, issues)  # noqa: FBT003  qc's own
    if snap is None:  # its fetch failed (67)
        return dict.fromkeys(rows, Replayed(None, "", f"no GitHub snapshot: {said}"))
    try:
        return {
            row: _run(qc, row.command, snap, f"merge-ask-{head[:12]}-{runid}-r{n}")
            for n, row in enumerate(rows)
        }
    finally:
        if "dir" in snap:
            qc.drop(str(snap["dir"]))


class _Record(TypedDict, total=False):
    """The fields of a qc sandbox record (octo-feather-qc sandboxed();
    scripts/octo-feather-qc-sandbox, steps 7 and 10) a replay reads: the proof lines, the attempt
    record or why it is missing, the overlay upper dir's entries ([kind, path])."""

    proof: list[str]
    attempts: list[dict[str, object]]
    attempts_error: str
    upper: list[list[str]]


class _Qc(Protocol):
    """What a replay uses of scripts/octo-feather-qc (_qc): its one sandbox and snapshot."""

    def github_snapshot(
        self,
        skip: bool,  # noqa: FBT001  qc's own signature
        runid: str,
        issues: tuple[int, ...],
    ) -> dict[str, object]: ...

    def sandboxed(
        self, judge: list[str], session: str, gh: dict[str, object], *, pi: bool
    ) -> tuple[subprocess.CompletedProcess[str] | None, _Record]: ...

    def drop(self, path: str) -> None: ...

    def worktree_writes(self, upper: list[list[str]]) -> list[str]: ...


_P = ParamSpec("_P")
_T = TypeVar("_T")


def _quiet(call: Callable[_P, _T], *args: _P.args, **kw: _P.kwargs) -> tuple[_T | None, str]:
    """(CALL(*ARGS, **KW), '') with what it streams to stderr dropped (the sandbox's proof and
    cleanup lines, each row's: its record keeps what a reason needs); (None, its last stderr line
    and exit) when it exits, as octo-feather-qc's die() does on a sandbox or snapshot it cannot
    have. Stated limit: one thread, as merge-ask is."""
    sink = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="replace", write_through=True)
    try:
        with contextlib.redirect_stderr(sink):
            return call(*args, **kw), ""
    except SystemExit as e:
        said = sink.buffer.getvalue().decode(errors="replace").strip()
        return None, f"{(said.splitlines() or [''])[-1][:TAIL]} (exit {e.code})"


def _qc() -> _Qc:
    """scripts/octo-feather-qc as a module: its sandbox and snapshot, not a second (as
    octo-feather-qa loads it)."""
    loader = importlib.machinery.SourceFileLoader(
        "octo_feather_qc", str(KIT / "scripts" / "octo-feather-qc")
    )
    spec = importlib.util.spec_from_loader("octo_feather_qc", loader)
    assert spec is not None, "a SourceFileLoader always yields a spec"
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return cast("_Qc", mod)  # a module from a path: typed by what a replay uses of it


def _program(command: str) -> str | None:
    """COMMAND's program, split as a shell would without one; None when it cannot be split."""
    try:
        argv = shlex.split(command)
    except ValueError:
        return None
    return argv[0] if argv else None


def _run(qc: _Qc, command: str, snap: dict[str, object], session: str) -> Replayed:
    """COMMAND run in its own qc sandbox (the demo command shape of octo-feather-qc capture(), at
    this worktree's top, under REPLAY_TIMEOUT) with the offline gh over SNAP; unserved: the proof
    failed or the sandbox is unavailable, or the run made an attempt the sandbox refused (an
    offline gh refusal, a masked path, a host), named."""
    root = git("rev-parse", "--show-toplevel", err=_Unread)[1].strip()
    cmd = [
        "timeout",
        "--foreground",
        "-k",
        "10",
        str(REPLAY_TIMEOUT),
        "env",
        f"QC_REPO={root}",
        "sh",
        "-c",
        'cd "$QC_REPO" || exit 127; exec sh -c "$1"',
        "qc-demo",
        command,
    ]
    got, said = _quiet(qc.sandboxed, cmd, session, snap, pi=False)
    if got is None:  # unshare missing (66) or macOS (69)
        return Replayed(None, "", f"{UNAVAILABLE}: {said}")
    run, rec = got
    if run is None:
        failed = [
            ln.split("FAIL", 1)[1].strip()[:TAIL] for ln in rec.get("proof", []) if "FAIL" in ln
        ]
        return Replayed(None, "", f"{UNAVAILABLE}: {'; '.join(failed) or 'its proof failed'}")
    refused = [a for a in rec.get("attempts", []) if a.get("refused")]
    why = "; ".join(f"{a.get('what')}: {a.get('result')}"[:TAIL] for a in refused[:2])
    if "attempts_error" in rec:
        why = f"no attempt record ({rec['attempts_error']})"
    if run.returncode in (124, 137):
        why = why or f"timed out after {REPLAY_TIMEOUT}s"
    wrote = tuple(qc.worktree_writes(rec.get("upper", [])))  # git's own and ignored ones aside
    return Replayed(run.returncode, run.stdout + run.stderr, why, wrote)


def _sample(s: Snapshot, cls: str, repo: str | None, lanes: Path) -> tuple[str, ...]:
    """The clean sample's lanes for the issue's class CLS (the rule: octo-feather-lane --help,
    merge-ask), REPO the PR's (None: this directory's gh repo), LANES the state dir's lanes/."""
    if repo is None:
        out = gh(["repo", "view", "--json", "nameWithOwner"], "check gh auth status", err=_Unread)
        repo = cast("_NamedRepo", _validated(out, NAMED_REPO, "gh repo view"))["nameWithOwner"]
    name = repo
    shas = [oid for oid, _ in s.commits] or [s.head]
    times = git("show", "-s", "--format=%ct", *shas, err=_Unread)[1].split()
    first = dt.datetime.fromtimestamp(min(int(t) for t in times), dt.timezone.utc)
    found: list[tuple[dt.datetime, str]] = []
    for lane, path, lines in lane_logs(lanes):
        if path.parent.name != "archive" or not lines:
            continue
        try:
            rec = lane_record(lanes, lane)
        except Refused as e:
            raise _Unread(str(e)) from e
        if not rec or str(rec[1].get("repository") or "").lower() != name.lower():
            continue
        last = utc(lines[-1].get("at"))
        if last is None or last >= first:
            continue
        if any(d.get("kind") == "finding" and d.get("class") == cls for d in lines):
            continue
        found.append((last, lane))
    return tuple(lane for _, lane in sorted(found, reverse=True)[:SAMPLE])


def _review_log(pr: int, repo: str | None, lanes: Path) -> ReviewLog | Unread:
    """The ReviewLog of the lane whose record names PR (_lane_of). Unread naming why: no such
    record, or several, or its log unreadable."""
    rec = _lane_of(pr, repo, lanes)
    if isinstance(rec, Unread):
        return rec
    log = rec.with_suffix(".handoffs.jsonl")
    try:
        lines = read_log(log)[0] if log.is_file() else []
    except (OSError, MalformedLineError) as e:
        return Unread(f"{log}: {e}")
    return ReviewLog(
        rec.stem,
        tuple(str(d.get("verdict")) for d in lines if d.get("kind") == "review"),
        tuple(
            str(d.get("class")) for d in lines if d.get("kind") == "shadow" and d.get("pr") == pr
        ),
        sum(1 for d in lines if d.get("kind") == "spawn" and d.get("role") == "code-reviewer"),
        sum(
            1
            for d in lines
            if d.get("kind") == "finding"
            and d.get("source") == "code-review"
            and d.get("blocking") is True
        ),
    )


def _lane_started(pr: int, repo: str | None, lanes: Path) -> str | Unread:
    """The started_at of the lane whose record names PR (_lane_of), or why not read."""
    rec = _lane_of(pr, repo, lanes)
    if isinstance(rec, Unread):
        return rec
    try:
        at = tomllib.loads(rec.read_text(encoding="utf-8")).get("started_at")
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        return Unread(f"{rec}: {e}")
    if utc(at) is None:
        return Unread(f"lane record {rec} has no readable started_at ({at!r})")
    return str(at)


def ran_off_default(since: str | Unread | None, log: Path) -> RanOff:
    """The roles the box runs off their committed defaults (RanOff; roles spec #role-overlay): each
    kit role file and the box's overlay for it, as the launcher reads and decides it (pi-role parse
    and overlay, its refusals included: one it refuses is REFUSED, never in effect); with SINCE, a
    lane's started_at, also the overlay lines of the director log LOG (box_config.logged writes
    them) at or after it, read by handoff_log.read_log. Information only: no rule reads it."""
    role = _pi_role()
    now: list[OffDefault] = []
    refused: list[str] = []
    defaults: dict[str, dict[str, Any]] = {}
    for p in sorted((KIT / "agents").glob("*.md")):
        try:
            fm, _ = role.parse(str(p))
        except SystemExit as e:  # the launcher refuses this role file: no launch runs it
            refused.append(f"{p.stem}: role file {p}: {e.code}")
            continue
        defaults[p.stem] = fm
        try:  # the launcher's own decision, the reviewer's family rule included: say off, log off
            values = role.overlay(str(p), fm, say=False)
        except SystemExit as e:  # it refuses the launch: no role runs on this overlay
            refused.append(f"{p.stem}: {str(e.code).partition(' not started: ')[2] or e.code}")
            continue
        f = role.overlay_file(str(p))
        now += [
            OffDefault(p.stem, k, v, str(fm.get(k) or "unset"), str(f))
            for k, v in values.items()
            if v != fm.get(k)
        ]
    if since is None or isinstance(since, Unread):
        return RanOff(tuple(now), tuple(refused), since)
    start = utc(since)
    try:
        lines = read_log(log)[0] if log.is_file() else []
    except (OSError, ValueError, MalformedLineError) as e:
        return RanOff(tuple(now), tuple(refused), Unread(f"{log}: {e}"))
    logged: list[OffDefault] = []
    for d in lines:
        at, name, key = utc(d.get("at")), str(d.get("role")), str(d.get("key"))
        if d.get("kind") != "overlay" or at is None or start is None or at < start:
            continue
        default = defaults.get(name, {}).get(key)
        if d.get("value") != default:
            value, file = str(d.get("value")), str(d.get("file"))
            logged.append(OffDefault(name, key, value, str(default or "unset"), file, str(d["at"])))
    return RanOff(tuple(now), tuple(refused), tuple(logged))


def _lane_of(pr: int, repo: str | None, lanes: Path) -> Path | Unread:
    """The record of the lane (LANES/*.toml, LANES/archive/*.toml) that names PR its `pr`; records
    naming it in more than one repository are told apart by REPO (None: gh repo view's). Unread
    naming why: no such record, or several."""
    named: list[tuple[Path, str]] = []
    for rec in sorted([*lanes.glob("*.toml"), *lanes.glob("archive/*.toml")]):
        try:
            d = tomllib.loads(rec.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
            continue  # another lane's broken record; the reader that owns it names it
        if d.get("pr") == pr:
            named.append((rec, str(d.get("repository") or "")))
    try:
        if len(named) > 1:
            if repo is None:
                out = gh(
                    ["repo", "view", "--json", "nameWithOwner"], "check gh auth status", err=_Unread
                )
                repo = cast("_NamedRepo", _validated(out, NAMED_REPO, "gh repo view"))[
                    "nameWithOwner"
                ]
            named = [(r, n) for r, n in named if n.lower() == repo.lower()]
        if len(named) != 1:
            which = ", ".join(str(r) for r, _ in named)
            return Unread(
                f"lane records {which} name PR #{pr}"
                if named
                else f"no lane record in {lanes} names PR #{pr}"
            )
    except _Unread as e:
        return Unread(str(e))
    return named[0][0]


# --- moved from scripts/octo-feather-lane (ticket #1333, evidence/gh1274-split/split.py): merge-ask; help: octo-feather-lane --help ---  # noqa: E501


lane_git = functools.partial(git, err=Refuse)
no_traceback = cast("Callable[[Any], Callable[[list[str]], int]]", lane_cli.no_traceback)


def pr_commits(pr: int, head: str, base: str) -> list[tuple[str, str]]:
    """PR's commits, (sha, subject) each, newest first, read from this directory's repo: `git log BASE..HEAD`, HEAD the
    PR's head (gh's headRefOid), BASE its base branch on origin or --base; never `gh pr view --json commits`, which
    lists at most 100. Refused when either is not a commit here: the lane worktree with both fetched."""  # noqa: E501
    if lane_git("cat-file", "-e", f"{head}^{{commit}}", ok=(0, 1, 128))[0]:
        raise Refuse(  # noqa: TRY003
            f"PR #{pr}'s head {head[:12]} is not a commit in this repo: run it in the lane worktree after "  # noqa: E501, EM102
            "git fetch origin (the PR's commits are read from git)"
        )
    if lane_git("rev-parse", "--verify", "-q", f"{base}^{{commit}}", ok=(0, 1))[0]:
        raise Refuse(  # noqa: TRY003
            f"base {base} is not a commit here: git fetch origin, or pass --base REF (the PR's base branch)"  # noqa: E501, EM102
        )
    out = lane_git("log", "--format=%H%x00%s", f"{base}..{head}")[1]
    return [cast("tuple[str, str]", tuple(l.split("\0", 1))) for l in out.split("\n") if "\0" in l]  # noqa: E741


def ask_of(
    pr: int, repo: str | None, files: list[str], base_arg: str | None
) -> "tuple[Snapshot, Ask]":
    """The merge ask check of PR as it stands, read fresh (merge_ask.snapshot) and judged (merge_ask.check): merge-ask's
    and the merge's one read of it (--help, merge-ask, merge)."""  # noqa: E501
    from lane_reporting import ReportSources  # noqa: PLC0415

    def read() -> tuple[dict[str, object], list[tuple[str, str]] | str]:
        """The PR as gh prints it, and its commits or why they are unread (named with the other gaps)."""  # noqa: E501
        d = pr_view(pr, "body,baseRefName,headRefName,headRefOid,statusCheckRollup,comments", repo)
        try:
            return d, pr_commits(
                pr,
                cast("str", d["headRefOid"]),
                pr_base(cast("str | None", d["baseRefName"]) or "", base_arg),
            )
        except Refuse as e:
            return d, str(e)

    s = snapshot(
        pr,
        repo,
        files,
        read,
        Path(os.environ.get("OCTO_FEATHER_QC_DIR") or state_dir() / "qc"),
        trend=state_dir() / ReportSources.TREND,
        err=Refuse,
        lanes=lanes_dir(),
        base=base_arg,
    )
    return s, check(s)


def gaps(a: Ask) -> list[str]:
    """Each item A's full pass lacks, in the order merge-ask names them (none: the ask passes,
    every lane, one building no criterion too); A's refusal or abort aside, the caller's."""
    miss = list(a.head)
    if not field(a.section, "Checks"):
        miss.append("Checks: missing; add `Checks: <the head's checks, all passing>`")
    return [*miss, *a.checks, *a.judged, *a.carried, *a.full, *a.review]


def raise_owner_ask(s: Snapshot, a: Ask, repo: str | None, more: list[str] | None = None) -> None:
    """Tier 3 ask S, A of the PR read in REPO (None: this directory's) raised in the owner's inbox
    (inbox.raise_merge: its fields and binding) only when it passes in full (no refusal, abort or
    gaps), one line on stderr naming it, or why none was raised: the ask passes or fails the same
    either way. MORE: why lines after the tier's (merge's, when the owner's answer does not carry
    to S's head)."""
    import inbox  # noqa: PLC0415 (only a passing tier 3 ask raises)

    failing = [x for x in (a.refusal, a.abort) if x] + gaps(a)
    if failing:
        print(  # noqa: T201
            f"inbox: no ask raised in the owner's inbox: the merge ask at {s.head[:12]} fails "
            f"({len(failing)} item{'s' * (len(failing) > 1)}): {'; '.join(failing)}",
            file=sys.stderr,
        )
        return

    verdict = field(a.section, "Review verdict")
    calls = s.calls.added if isinstance(s.calls, Calls) else []
    evidence = [verdict[1].strip("<>` ")] if verdict else []
    evidence += [f"docs/specs/{slug}.calls.jsonl" for slug in dict.fromkeys(c.slug for c in calls)]
    why = [r.text for r in a.tier.reasons] if a.tier else []
    why += more or []
    n = _spec_status().numbers([(Path(c.log), json.loads(c.line)) for c in calls])
    deny = [
        inbox.MergeCall(c.name, c.log, json.loads(c.line), text, i, unread)
        for c, i in zip(calls, n, strict=True)
        if not c.denied
        for text, unread in [_head_version(c, s.head)]
    ]
    try:
        r = inbox.raise_merge(s.pr, s.head, repo, why, evidence, deny)
    except inbox.CallAskOpen:
        raise  # a refusal: merge-ask exits non-zero, saying it (inbox #kind-merge)
    except Refuse as e:
        print(f"inbox: no ask raised in the owner's inbox: {e}", file=sys.stderr)  # noqa: T201
        return
    where = "is in" if r.new else "is already in"
    print(  # noqa: T201
        f"inbox: merge ask {r.ask.id} (PR #{s.pr} at {s.head[:12]}) {where} the owner's inbox; "
        f"who waits: lane {r.ask.lane}'s supervisor ({r.pane})",
        file=sys.stderr,
    )
    for aid, why in inbox.TOLD.items():  # the director told of each ask raised, else why not
        if why:
            print(f"inbox: director NOT told of ask {aid}: {why}", file=sys.stderr)  # noqa: T201


@no_traceback
def cmd_merge_ask(args: list[str]) -> int:  # noqa: C901, PLR0912, PLR0915
    if "-h" in args or "--help" in args:  # its chunks of octo-feather-lane --help, in order
        doc = "".join(HELP[c] for m, c in lane_cli.HELP_ORDER if m == "merge_ask")
        print(doc.rstrip())  # noqa: T201
        return 0
    args, repo = take_repo(args)
    files, rest, i, base_arg = [], [], 0, None
    while i < len(args):
        if args[i] == "--status" and i + 1 < len(args):
            files.append(args[i + 1])
            i += 2
        elif args[i] == "--base" and i + 1 < len(args):
            base_arg = args[i + 1]
            i += 2
        else:
            rest.append(args[i])
            i += 1
    if len(rest) != 1:
        raise Refuse(  # noqa: TRY003
            f"usage: octo-feather-lane merge-ask PR [--status FILE...] [--base REF] [--repo O/R] (got {' '.join(args) or 'nothing'})"  # noqa: E501, EM102
        )
    pr = pr_number(rest[0])
    if repo is not None:  # a lane's PR read in another repository: refused before any read
        import inbox  # noqa: PLC0415

        inbox.check_bound(pr, repo, "nothing read, no ask raised")
    s, a = ask_of(pr, repo, cast("list[str]", files), base_arg)
    head = s.head
    tier = (
        a.tier.lines if a.tier else []
    )  # spec #gates-tiers; incomplete on a failing ask, stderr only
    incomplete = ["", "Incomplete merge ask (it fails below; never send this tier):", *tier]
    if a.refusal:
        print(  # noqa: T201
            "\n".join([*a.order, *incomplete]), file=sys.stderr
        )  # shown only (spec #gates-merge-order)
        raise Refuse(a.refusal)
    if a.abort:  # a read the full pass needs failed
        print("\n".join(incomplete).strip(), file=sys.stderr)  # noqa: T201
        raise Refuse(a.abort)
    miss = gaps(a)
    lines = a.section
    no_ci, carried, gate_time = a.no_ci, a.carried_ok, a.gate_time  # the gate time: shown only
    if miss:
        print(  # noqa: T201
            "\n".join(
                [
                    *gate_time,
                    "",
                    *a.facts,
                    *([""] if a.facts else []),
                    *a.off,
                    *([""] if a.off else []),
                    *a.order,
                    *incomplete,
                ]
            ),
            file=sys.stderr,
        )  # shown only (spec #gates-merge-order; the review facts, #lanes-review-findings; roles
        # run off default, roles #role-overlay)
        raise Refuse(
            f"PR #{pr} merge ask incomplete ({len(miss)} item{'s' * (len(miss) > 1)}), head {head[:12]}:\n"  # noqa: E501
            + "\n".join(f"  - {x}" for x in miss)
        )
    print("\n".join(lines).strip())  # noqa: T201
    print("\n" + "\n".join(tier))  # the tier block, inside the section (spec #gates-tiers)  # noqa: T201
    if isinstance(s.calls, Calls) and s.calls.added:  # as `octo-feather-spec-status calls` lists
        found = [(Path(c.log), json.loads(c.line)) for c in s.calls.added]
        print("\n" + _spec_status().list_calls(found, "the merge base"))  # noqa: T201
    if no_ci:
        print(f"\nChecks: {no_ci}")  # noqa: T201
    if carried:
        print(  # noqa: T201
            "\nChecks carried from the judged head (issue-lifecycle #lanes-one-head):\n"
            + "\n".join(carried)
        )
    if a.sources:
        print("\n" + "\n".join(a.sources))  # noqa: T201
    if a.proved:  # shown only (quality spec #qc-reprove)
        print("\n" + "\n".join(a.proved))  # noqa: T201
    if a.prior:  # shown only (quality spec #qc-prior)
        print("\n".join(a.prior))  # noqa: T201
    if a.judgments:  # shown only, after the pass was decided above
        print(  # noqa: T201
            "\nModel judgments (advisory, spec judgment#rule-advisory: no gate reads them; this merge ask is ready or not without them):"  # noqa: E501
        )
        print("\n".join(a.judgments))  # noqa: T201
    declared = [
        c for c in a.classes if c.endswith(DECLARATION)
    ]  # shown only (spec issue-lifecycle #lanes-one-head)
    print("\nReview check classes (from the verdict comment, docs/adr/0008):")  # noqa: T201
    print(  # noqa: T201
        "\n".join(f"- {c}" for c in a.classes if c not in declared)
        or "- none but the declaration checks below"
    )
    if declared:
        print(f"\nDeclaration checks (stopgaps; owner rules at merge): {len(declared)}")  # noqa: T201
        print("\n".join(f"- {c}" for c in declared))  # noqa: T201
    if a.rounds:
        print("\nReview rounds (from the verdict comment, issue-lifecycle #lanes-one-head):")  # noqa: T201
        print("\n".join(a.rounds))  # noqa: T201
    if a.facts:  # shown only (issue-lifecycle #lanes-review-findings)
        print("\n" + "\n".join(a.facts))  # noqa: T201
    if a.off:  # shown only (roles #role-overlay)
        print("\n" + "\n".join(a.off))  # noqa: T201
    if a.replay:  # a correction lane's (--help, merge-ask)
        print("\n" + a.replay)  # noqa: T201
    print("\n" + "\n".join(gate_time))  # noqa: T201
    print(  # noqa: T201
        "\n" + "\n".join(a.order)
    )  # shown only, after the pass was decided above (spec #gates-merge-order)
    if a.tier and a.tier.n >= OWNER_TIER:
        raise_owner_ask(s, a, repo)
    print(  # noqa: T201
        f"next: octo-feather-lane merge {pr} {head} (it merges, or names whom the merge waits for)",
        file=sys.stderr,
    )
    return 0


# This module's chunks of octo-feather-lane --help, joined in lane_cli.HELP_ORDER by lane_cli.help_doc.  # noqa: E501
HELP = {
    "merge-ask-usage": """\
  octo-feather-lane merge-ask PR [--status FILE...] [--base REF] [--repo O/R]
                                   check the PR body's `## Merge ask` section; print it on pass
""",
    "merge-ask": """\
`merge-ask` reads through `gh pr view --json` (also under the qc sandbox's offline gh) and
the git repo of the current directory (the lane worktree, PR head and BASE fetched; BASE
defaults to the PR's base branch on origin): the PR's commits and their subjects (BASE..head:
`gh pr view --json commits` lists at most 100; `verdict` reads them the same way), the judged
head's qc.toml for a lane with criterion rows, and the history when the PR head is not the judged head. The PR body carries the
parent line (spec issue-lifecycle #gates-pr-line): the target's tracker skill's `pr-line` for
the key its `key-from-branch` reads from the PR's branch (Closes #82 on GitHub, Tracks ENG-123
on Linear), and no other line closes a GitHub issue. The section, up to the next `## ` heading:

  ## Merge ask
  Head: <sha>                     the PR's head H' (7+ hex prefix)
  Checks: <summary>               verified: every check on that head SUCCESS, none pending; a SKIPPED one only
                                  as the judged head's green run, or the nearest below it through qc status-only
                                  commits (named), carried by the Judged proof (#lanes-one-head);
                                  none reported (an empty rollup, never a skipped check)
                                  passes only when both hold, else fails naming the one that does not or
                                  could not be read: the no-CI fact for that head (post-merge step 2), and
                                  the PR base's required-check policy requires no check: `gh api
                                  repos/<repo>/branches/<base>` protection.required_status_checks empty, and
                                  `gh api repos/<repo>/rules/branches/<base>` no required_status_checks rule
                                  (its plan-has-no-rulesets 403 counts as none). Printed after the section
                                  as `Checks: no CI: ...`, naming each fact and source
  Judged: <proof>                 = the line the check prints for H to H' (below)
  | criterion | qc verdict | judged | evidence |
  |---|---|---|---|
  | <spec>#<id> | pass | judged <sha> | <report path, command> |   one row per claimed criterion
  Review verdict: <comment URL>   this PR's verdict comment: head H, verdict clear
  Built: <id> <id>                = status entries built with this PR, each named by one of its `qc: built` commits
  Failed: none                    or `Failed:` then one `- <id>: <triage>` line per fail row

Every row names one judged head H (7+ hex), a commit of the PR: the head qc and the code
review both judged, in parallel (spec #lanes-one-head). H to H' may hold only (a) `qc: built
... (judged <sha>)` commits changing only the --status files and (b) merges of BASE that keep
the verdict by the rule of spec #lanes-one-head, the lane's own diff against BASE read from
BASE's merge base to the head, status files aside, hunk by hunk (what a file's hunks are:
scripts/merge_ask.py, _lane_diff), so main's changes elsewhere in a lane file keep it. Anything else fails naming the commit and
file: run just qc and the review again. `Judged:` is the proof: `<H12> is the PR head`, or
`<H12> to <H'12>:` the qc commits and files, and per main merge `lane hunks identical (N files, sha256 <12 hex>)`.
Ids are <spec slug>#<id> or a bare id one --status file names; pass --status once per spec.
Every lane's PR head needs a current recorded full gate pass (the rule: spec #lanes-checkpoints): the record
`octo-feather-gate passed` prints for it, or for a lane commit it stands for by the same H to H' check, whose
record is clean and whose gate_config and list are the head's own (`octo-feather-gate config`); else `Full pass:` fails naming the head.
Insufficient evidence (quality spec #qc-results) is never triaged: the check fails naming each criterion whose row
says it, or whose latest result in the qc reports at the judged head says it (octo-feather-qc --help, Report;
OCTO_FEATHER_QC_DIR as there), with what is missing, until a rerun of just qc gives it pass or fail.
Made stale by this lane (quality spec #qc-reprove): each built criterion the lane's own commits (merges of BASE
aside) make stale at the judged head, as qc finds them (scripts/lane_commits.py stale: a built row of any
docs/specs/*.status.json, named or not, whose qc.toml entry covers a changed path), is judged by its latest result
in the qc reports at the judged head: none fails naming it and the changed paths (`made stale: <spec>#<id>
(changed by this lane: <paths>): no qc result ...`), insufficient evidence fails as above, a fail needs its
`- <id>: <triage>` line under Failed (its --status named), and a pass is proved again: its row keeps the PR that
built it, a pass row of it needs no Built entry, and a pass prints `Proved again`, one `- <spec>#<id>: pass
(changed by this lane: <paths>; qc report <name>)` line each, after `Decision sources`, shown only. The set not
read fails naming why.
Prior criteria (quality spec #qc-prior): each latest result at the judged head that qc marks `prior` (a prior row it
judged beside the lane's claims) is never a gap and needs no row or Failed triage (but one the review verdict names, Prior affected below); after `Proved again`, shown only:
`Prior proved` (a pass, built with this PR: it counts in Built), `- <spec>#<id>: pass (<tagged test|demo>, record
<id>; qc report <name>)`; `Prior gaps` (a fail, now planned, for the director's gap lane, ADR 0021), `- <spec>#<id>:
its <tagged test|demo> failed (qc report <name>)`; `Prior unproved` (insufficient evidence: it stays prior), with
what is missing.
Prior affected (quality spec #qc-prior; a declaration check, docs/adr/0008): when a --status file holds a prior
row at the merge base of the head and BASE or at the judged head (git show), a clear verdict comment's header
must carry `Prior affected: <spec>#<anchor> ...` or `Prior affected: none` (verdict, above; its form: the
code-review skill, Verdict step, Report fields; a spec path, docs/specs/<slug>.spec.html#<anchor>, read as
<slug>#<anchor>), else the check fails naming the line; with none there, the line is not needed. Each criterion it names must be such a prior row, else it fails naming it, and is judged by its latest result in the qc reports at the judged head as one made
stale is (above): none fails naming it (`Prior affected: <spec>#<id> (named by the review verdict): no qc
result ...`), a fail needs its row and its `- <id>: <triage>` line under Failed, and insufficient evidence fails.
A named criterion whose row at the merge base reads built by another PR (main built it since) needs nothing more,
whether or not it is such a prior row: shown only, after the Prior blocks, under `Prior affected, built on main`,
`- <spec>#<id>: named prior-affected by the review; built on main by PR #<n>` (#acceptance-prior-affected-built).
Status files (issue-lifecycle #spec-status-file): every read that remakes a merge of BASE (git merge-tree, git
show --remerge-diff; `resolution` too) passes the status-file merge driver's config itself, the command pi-role
sets (pi-role --help, Merge driver), with attributes from the merge's own tree (git --attr-source), so a status
file the driver settled is no conflict and no resolution whatever the caller's env. For each merge of BASE after
the judged head, each row of a status file (merge=octo-status) both its parents changed since their merge base
and built at the PR head fails, `prove again: <spec>#<id>: ...`, until just qc judges a head holding the merge.
Each merge of BASE among the lane's commits, before the judged head or after it, whose status file holds a row or key
other than the row rule writes for it (octo-feather-spec-status --help, merge: a merge made without the driver,
resolved by hand) fails, `hand-merged: merge <sha> ...`, naming the file and each such row with what the merge
holds and what the rule writes, never as a resolution to review, and no head proof carries across it; a row or key
the rule refuses keeps the resolution and its review. A status file is one the merge's own tree gives
merge=octo-status (git check-attr): a merge whose tree predates that attribute reads as before.
The verdict comment must also carry its check classes (`Checks: none` or `Check:` lines), read as the
review record its rounds make by verdict's rule (verdict, above; a comment posted before that rule too), none
`class: proxy`, and its rounds (verdict, above) must chain from BASE to its Head: walking back from the last round
while each starts where the one before it ended, the first is a full round starting off the PR's commits or a
legacy comment; else the check names the range the rounds cover and the lane before them no posted round covers.
Its owner decisions and `Prior affected:` criteria are the review record's too. Pass prints the rounds, each
withdrawn entry under the round that withdrew it, under `Review rounds`, after `Review check classes`, then the lane's review history beside the verdict
(issue-lifecycle #lanes-review-findings), shown only, each count from its source:

  Review facts (beside the review verdict, issue-lifecycle #lanes-review-findings):
  - code reviewer runs: N (lane <name>'s hand-off log, review lines; its code-reviewer spawn lines: S)
                                  N: its `"kind": "review"` lines, one per review verdict consumed (comms
                                  #handoff-kind-review); S: its `spawn` lines of role code-reviewer
  - blocking runs: N (its blocking code-review finding lines: F)
                                  N: those review lines with verdict blocking; F: its `finding` lines with
                                  source code-review and blocking true (comms #handoff-kind-finding), so a
                                  lane that logged no review line still shows its chain
  - resolution reviews: N (the PR's verdict --resolution comments)   PR comments starting with the resolution
                                  marker (verdict --resolution, above), clear or blocking
  - would-be notes: N (the lane's shadow lines for PR #<pr>): <class> <n>, ...   its `"kind": "shadow"` lines
                                  naming the PR (verdict writes them; comms #handoff-kind-shadow), by class

The lane is the one whose record ($(octo-feather-state)/lanes/*.toml or lanes/archive/*.toml) has `pr` = PR; records
of several repositories naming it are told apart by --repo, else `gh repo view`. No such record, or a log it cannot
read: `- code reviewer runs, blocking runs, would-be notes: not read (<why>)`, the resolution reviews still counted.
A failing ask prints the block too, on stderr after `Gate time`, shown only.
Then the roles the box ran off their committed defaults while the lane ran (roles spec #role-overlay), shown only:
the ask passes or fails the same without it; on a failure after the review facts, on stderr:

  Roles run off default while the lane ran (roles #role-overlay; shown only: the check passes or fails the same without it):
  - <role>: <key> <value> (role file: <default>), role overlay <file>; in effect now, logged <at>, ...
                                  one line per role, key, value and overlay file off the role file's value:
                                  `in effect now`, the box's overlay as pi-role launches it (parse, overlay)
                                  for each kit agents/*.md; `logged <at>`, each overlay line of the director
                                  log ($(octo-feather-state)/director.handoffs.jsonl, box_config.logged writes
                                  them) at or after the lane record's started_at (the lane: review facts, above)
  - refused at launch: <role>: role overlay <file>: <why>   an overlay pi-role refuses (no launch ran it)
  - director log since the lane's start: not read (<why>)   no lane record names the PR, no started_at, or a
                                  log it cannot read; said only beside a line above
No block when every role ran on its defaults.
Pass: the section on stdout, then `Decision sources`, one line per row: the decision source
of the criterion's latest result in the qc reports at the judged head (as for insufficient evidence, above), or
`no qc result at the judged head`, shown only (quality spec #qc-results); `Review check classes` (below); then `Gate time`, the full gate on the final head (the passed
full run, check-runs.jsonl in the state dir, on the PR head or the latest lane commit before it that has one)
against gate-budget.toml at the PR head, in the report's lines (report, above; the trend: passed full runs on the
head's history), flagged and shown only: the code reviewer judges it, no gate reads it, and the ask passes or
fails the same without it (spec issue-lifecycle #lanes-checkpoints; on a failure the block goes to stderr before
the items). `Review check classes` lists the comment's
lines for the owner, its `class: declaration` lines (the class: docs/adr/0008 rung 2) under `Declaration checks (stopgaps; owner rules
at merge): <n>` after it (how: spec issue-lifecycle #lanes-one-head), shown only (sent up whole with herdr-say --parent only when the ask waits for the director's order). Failure: each missing item
with its fix on stderr, exit 1. A pass ends with `next: octo-feather-lane merge <PR> <head>` on stderr, outside
what is sent: merge (below) decides whether it goes.
A pass at tier 3 (below) also raises the ask in the owner's inbox, before that line, one line on
stderr: `inbox: merge ask <id> (PR #<n> at <head12>) is in the owner's inbox; who waits: lane
<lane>'s supervisor (<pane>)`, `is already in` for the same PR and head still open, or `inbox: no
ask raised in the owner's inbox: <why>` (no open lane record with `pr = <PR>`, one lacking its
supervisor, issue or repository, or one in another repository than the PR read, --repo else this
directory's: scripts/inbox.py, bound_lane); the ask passes the same. With --repo naming another
repository than that lane record's, merge-ask is refused before any read, naming both, exit 1. Its fields and checks: scripts/inbox.py,
raise_merge, which also sets the deny it offers for the lane's spec calls (below) and takes over
their open call asks; an open call ask of the lane on another version of a call than the head's, or
one whose text the head cannot give, refuses merge-ask instead, exit 1, naming the ask, both
versions and how to settle it, nothing raised or withdrawn; a new ask tells the director one fixed line (inbox #raise-director-told), a
telling that failed named on stderr, `inbox: director NOT told of ask <id>: <why>`; the owner
answers it with octo-feather-inbox (its --help). Besides this
command, only merge raises it, on the same full pass: at a head the owner's answer does not carry
to (merge, below); relay never does.

The spec calls the lane diff adds (the tier's, below), any tier, listed on a pass right after the
tier block as `octo-feather-spec-status calls` lists them (its --help; issue-lifecycle
#gates-spec-calls).

The tier (spec issue-lifecycle #gates-tiers, #gates-tier-relay): every ask is sorted into tier 1, 2 or 3, the
highest any reason gives (no reason: 1), printed on a pass right after the section's lines, on stdout:

  Tier: N
  - <reason>                      one line per reason
  Waits for: nobody | the director's order (PR #N: <why>) | the owner
  Severe unreachable: <...>       each such line of the verdict comment's header, then of each
                                  resolution verdict's on the PR, as written, once (verdict, follow-up,
                                  above): told to the owner, never a reason; it raises no tier and makes
                                  no merge wait (issue-lifecycle #lanes-review-findings)

Reasons (tier): each criterion the section's `Failed:` lists, with its triage (3); each line of the section that
starts at column 0 with `Owner decision` and holds a colon (`Owner decision: <text>`, `Owner decision 1 (<what>):
<text>`), shown as written (3): any agent raises the tier by adding one; each such line in the header of the
verdict comment `Review verdict:` links (verdict, above), shown as written (3); each behaviour-neutral opt-out
the kit's check-behavior-smoke prints for the lane (`--base` the merge base of the head and BASE, `--head` the
head: its `opt-out <sha>` lines), `opt-out <sha> cleared by the review verdict: Behaviour-neutral: <reason>`
when that comment is clear and an `Opt-out cleared:` line in its header names the commit (2), else `opt-out <sha>
not cleared by the review verdict: ...` (3); opt-outs that could not be read, naming why (3); each `Check:` line
of that comment's header classed `class: declaration` (Declaration checks, above) when the comment is clear,
`declaration check: <the line after `Check: `>` (3): the owner rules on it before the merge; each owner decision
or declaration check (the latter when clear) a round withdrew (verdict, above), shown so with ` (withdrawn: <reason>;
named by round N)` after it (3; issue-lifecycle #lanes-review-record); each spec call the lane diff adds (a
line of a `*.calls.jsonl` the diff from the merge base to the PR head changes, read at both ends with git show,
not at the merge base: the same call with or without `denied`, as `octo-feather-spec-status calls` counts it),
named `spec call <slug> <at> <kind> <anchors>`: denied by the owner, `: denied <at>` (2); clarifies (2); an
interface call (kind interface, a change to a screen of an accepted evolutionary prototype), `: interface call,
steps <its steps>` (3), however small, its ruling never read: a ruling never lowers it; any
other kind (3, `: no ruling linked`), unless its `ruling` URL's issue or issue comment was created before its
`at` (GitHub's created_at, `gh api ... --jq .created_at`) and the header of the review verdict comment the
section links carries `Ruling covers: <that URL>` (verdict, above): then `: ruled by <url> (<created_at>), the
review verdict covers it` (2); else the reason it is not, `ruling <url> is no GitHub issue or issue comment
URL`, `not read (...)`, `made <created_at>, not before the call` or `not confirmed: the review verdict carries no
...` (3), but a ruling (any tracker's link) that the inbox records as the owner's approve on the call's own ask
(its answer's comment, by `octo-feather-inbox answer <ask> approve` or his words read as approve: scripts/inbox.py,
call_approval; its subject key, subject_key: the call's lane, spec and repository; issue-lifecycle #gates-tier-ruling)
reads `: approved by the owner on its ask, <url>` (2), no reviewer's word needed, while its complete call is the
call as logged and its anchors' text at the head is as asked (its subject key, nothing less); a call changed since
is a new call, its ruling read as any other above; a comment's `Approves call:` line alone is no approval;
those answers or its spec at the head not read, `ruling <url>: its approval not read (<why>)` (3); a log not read,
`spec calls not read: <why>` (3); each --status file the lane gives its prior set (the set-once path, issue-lifecycle
#spec-status-prior: its copy at the merge base of the head and BASE has no `prior_at`, its head copy has one, each
read with git show; no copy at the merge base, a first init: none), `Owner decision: <file> gains its prior set at
<sha12>, the set-once path (issue-lifecycle #spec-status-prior): N rows made prior: <slug>#<id> ...`, every row
prior at the head listed (3); those files not read, `prior sets not read: <why>` (3); each path the lane changes (git diff from
the merge base of the head and BASE to the head, a rename as its two paths) whose owners in the code owners file at the
head or at the merge base (each end's first of .github/CODEOWNERS, CODEOWNERS, docs/CODEOWNERS, GitHub's order; either
only raises, so a lane editing it never lowers its own tier; none at either: no path) include `@<owner>`,
the owner login of --repo O/R (else of `gh repo view`; an `@org/team` never counts): `code owner: <path> is @<owner>'s
(<file>[ at the merge base <sha12>] line N: `<line>`)` (3), the head's file named first. The line is the last one matching the path, as GitHub takes it, each line matched
by git's own matcher (`git check-ignore --no-index`, one line at a time: scripts/merge_ask.py, _owned). A line
of either file whose pattern git reads otherwise than GitHub (each such syntax and why: merge_ask.CODE_OWNERS_DIFFER) fails the
ask, `code owners: <file> line N `<line>`: <why>; ...`, each named, and no path is sorted. A tier 3 ask waits for the owner;
a tier 1 or 2 ask whose merge order (below) names an open PR this merge sets back (its head conflicts with this head,
or this merge stales its pinned run), or one of whose reads failed (a `- not read:` line: it cannot prove none is set
back), waits for the director's order, naming each (`PR #N: <why>`, `PR #N: its pinned run <run> not read`,
`not read: <what>`; `; ` between), its tier unchanged; else for nobody. A failing ask prints the block on stderr alone, after the line `Incomplete
merge ask (it fails below; never send this tier):`, after the merge order and before the items, never on stdout.

`Merge order` (spec issue-lifecycle #gates-merge-order), shown only, after `Gate time` on a pass, and on stderr
after it, before the items, on a failure (before the refusal when nothing can be judged): the ask passes or fails
the same without it. It names each other open PR on the PR's base (`gh pr list --state open --base <base>`), its
head fetched (`git fetch origin pull/N/head`) when the repo lacks it, that this merge would set back: `- PR #N
(<branch>): its head conflicts with this head in <files>` (git merge-tree of the two heads), and `- PR #N
(<branch>): this merge stales its pinned run RUN/SUITE/CASE: <items>` for each `octo-feather-qa --verdict` pin its
qc.toml demos name at its head (none without a qc.toml), the items that command names stale for it at BASE merged
with this head (a git commit-tree, no ref moved) and not at BASE, each run in a scratch detached worktree
(its --json records, read by eval_grading.Freshness: octo-feather-qa --help, Verdict; a pin stale by model only names
no stale item). A read that fails, or a pin that command judges no freshness for, is
one `- not read: ...` line; nothing named prints `- none: <n> other open pull requests on <base>, none this merge
would stale or conflict with`.

A correction lane (spec issue-lifecycle #lanes-correction, #1226): the parent issue (key-from-branch, read with
the tracker skill's issue-view) carries `reflect`'s title marker `[correction-lane <class>]`, and the verdict
comment lists a Check line. Its PR body then carries a `## Replay` section, a table `| finding | case | command |
result |` read as GitHub renders it (markdown-it-py, merge_ask.REPLAY_TABLE: a table in a fence or an HTML
comment is none, `\\|` is a pipe in its cell, each of the four cells filled), one row per finding (id
`<lane> <at>`, from the finding lines of the issue's body and comments as
`reflect` quotes them: `- <lane> <at> <source>: ...`), or one row `trigger` when it quotes none, and one row
`clean <lane>` per lane of the clean sample: lanes archived in the state dir (lanes/archive) whose record's
`repository` is the PR's, whose hand-off log's last line is dated before the PR's first commit (its earliest
committer time) and holds no finding of the class, newest last line first, 5 (fewer if fewer exist). Result:
`caught`, `missed`, `pass` or `not replayable: <why>`. merge-ask runs each other row's command itself, only
ever inside the qc sandbox, each row in its own (octo-feather-qc sandboxed(), the shape its demos run in: `sh -c`
at this worktree's top, which must be at the PR head; writes discarded, no network, no Pi, 120 s at most) with
the offline read-only gh over one GitHub snapshot per merge ask (octo-feather-qc github_snapshot(), naming the
parent issue and each `#N` of the rows' case cells, so older tickets are in full): its program must be a path on
a verdict Check line; `caught` holds on a non-zero exit whose output names the class, `missed` and `pass` on exit
0. A row the sandbox cannot serve (the worktree not at the PR head, no snapshot, the sandbox unavailable or its
proof failed, an attempt it refused: an offline gh refusal, a write to GitHub included, a masked path (Pi's
sessions included) or a host, or 120 s passed) is shown `not replayable: <reason>`, never judged and never run
outside it. Stated limit: the sandbox unsets the caller's Herdr pane (HERDR_PANE_ID) and masks Pi's sessions, so a
check that needs the pane (`skills`) cannot run there; its rows declare `not replayable: <reason>`. It fails naming each
finding and clean lane with no row (all of them with no section), each row whose program is on no Check line,
and each whose claim differs from its run, with the run's exit and the end of its output. Pass prints
`Replay: caught k of n (m not replayable); false refusals f of c clean` (c: clean rows run, f: those caught)
after `Review rounds`, then one line per row: what its run showed and the worktree writes the sandbox
discarded; a low k is never refused: the owner judges it. Not detected: a parent with no marker.

A lane that builds no criterion (spec #lanes-one-head) says `Built: none` and `Failed: none` with no
criterion row (no table, or its header alone), and its PR holds no `qc: built` commit (but one naming only
criteria its own commits made stale, proved again) and no --status entry built with it; --status is then optional. Its judged head H is the review verdict comment's Head:
the check needs Head, Checks, the parent line and Review verdict, and `Judged:` only when H is not the
PR head (the same proof as above).

A review verdict on a head before the judged head (or, building no criterion, before the PR head, or the head
qc judged when only qc's status-only commits follow it) holds when the
same proof carries it there, with each main merge that resolved a conflict or changed anything beyond git's
automatic merge allowed when a clear `verdict --resolution` comment names it, and only its resolution's files moved
in the lane diff; the section then needs `Reviewed: <proof>`, the line the check prints, naming the reviewed head,
each merge, its files and its resolution verdict's URL. Without it the check names the merge. Integrate's merge W
of a worker branch whose tip is the worker's merge of main M counts as M under the conditions of spec
issue-lifecycle #lanes-one-head; the proof then adds `; wrapper W of M carries it (tree equal)`, and a refusal
names the condition that failed and the commits. A lane that claims any criterion (a Built or Failed id, a qc commit,
a status entry built with the PR) with no row is refused naming the criterion table.

""",  # noqa: E501
}
