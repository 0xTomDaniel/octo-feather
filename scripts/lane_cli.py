#!/usr/bin/env python3
"""lane_cli: the lane commands' shared parts: what two or more command groups use, the help's order (help_doc) and the live kit install's rule (kit_install). Moved from scripts/octo-feather-lane, the dispatcher (ticket #1333)."""

import ast
import datetime
import functools
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterable
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import cast

import tracker_calls

dtm = datetime   # the hub's `import datetime as dtm`


def kit_install() -> Path:
    """The live kit install, the one rule for which dir it is: just install-check asks this too
    (#422), start and post-merge's step 3 through live_install, which refuses what _resolved
    says is no install."""
    return _resolved()[0]


def live_install(err: type[Exception]) -> Path:
    """kit_install(), the install start fetches and post-merge's step 3 refreshes; ERR, nothing
    moved, when it is no install (_resolved; #1414)."""
    kit, why = _resolved()
    if why:
        raise err(why)
    return kit


def _resolved() -> tuple[Path, str]:
    """The install and, when it is none, why (#1414): OCTO_FEATHER_KIT_INSTALL, never a lane's
    worktree; else the kit dir this runs from, unless that is a lane's worktree: then the kit dir
    of the `octo-feather-lane` first on PATH (resolved through symlinks; herdr-spawn and
    octo-feather-start put the install's scripts dir there), never a lane's worktree itself and
    never the clone's main checkout (the box's install is a detached worktree beside it, #422)."""
    fix = "nothing was changed; set OCTO_FEATHER_KIT_INSTALL to the install, then rerun"
    if named := os.environ.get("OCTO_FEATHER_KIT_INSTALL"):
        kit = Path(named)
        if clone := _lane_clone(kit):
            return kit, (
                f"kit install {kit} (OCTO_FEATHER_KIT_INSTALL) is a lane's worktree of the kit"
                f" install clone {clone}, never the install: nothing was changed; unset"
                " OCTO_FEATHER_KIT_INSTALL (the install is then the kit dir of the"
                " octo-feather-lane first on PATH) or set it to the install, then rerun"
            )
        return kit, ""
    clone = _lane_clone(KIT)
    if not clone:
        return KIT, ""
    lane = f"kit dir {KIT} is a lane's worktree of the kit install clone {clone}, never the install"
    on = shutil.which("octo-feather-lane")
    if not on:
        return KIT, f"{lane}, and no octo-feather-lane is on PATH to name the install: {fix}"
    kit = Path(on).resolve().parent.parent
    if other := _lane_clone(kit):
        return KIT, (
            f"{lane}, and the octo-feather-lane first on PATH ({on}) is in {kit}, a lane's"
            f" worktree of the kit install clone {other} too: {fix}"
        )
    return kit, ""


def _lane_clone(at: Path) -> Path | None:
    """The main checkout (git worktree list, first entry) of the clone AT is a lane's worktree of:
    a linked worktree on a branch other than main; else None (a main checkout, a detached
    worktree as the box's install, #422, or no clone)."""

    def git(*args: str) -> str:
        p = subprocess.run(
            ["git", "-C", str(at), *args],  # noqa: S607 (git from PATH)
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            check=False,
        )
        return "" if p.returncode else p.stdout.strip()

    first = git("worktree", "list", "--porcelain").split("\n", 1)[0].removeprefix("worktree ")
    if not first or Path(first).resolve() == at.resolve():
        return None
    return Path(first) if git("symbolic-ref", "-q", "--short", "HEAD") not in ("", "main") else None


NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
KIT = Path(__file__).resolve().parent.parent


class Refuse(Exception):
    """A refusal: message names the fix, exit 1, nothing moved."""


gh = functools.partial(tracker_calls.gh, err=Refuse)   # the lane's gh calls raise its own Refuse
pr_view = functools.partial(tracker_calls.pr_view, err=Refuse)


def lanes_dir() -> Path:
    state = Path(__file__).resolve().with_name("octo-feather-state")
    out = subprocess.run([str(state)], capture_output=True, text=True, check=True).stdout
    return Path(out.strip()) / "lanes"


def lane_name(args: list[str], cmd: str = "archive") -> str:
    if len(args) != 1 or not NAME.fullmatch(args[0]) or args[0].endswith((".toml", ".jsonl")):
        raise Refuse(f"usage: octo-feather-lane {cmd} NAME (the lane record's name without .toml, e.g. supervisor-gh12; got {' '.join(args) or 'nothing'})")
    return args[0]


@functools.cache
def reflect_module():
    """scripts/octo-feather-reflect: the question list, brief, reflector run, reply parser and log lines."""
    loader = importlib.machinery.SourceFileLoader("octo_feather_reflect", str(KIT / "scripts" / "octo-feather-reflect"))
    spec = importlib.util.spec_from_loader("octo_feather_reflect", loader)
    assert spec is not None, "a SourceFileLoader always yields a spec"
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def pr_number(s: str) -> int:
    if not re.fullmatch(r"[1-9][0-9]*", s or ""):
        raise Refuse(f"PR must be a positive integer, got {s!r}")
    return int(s)


def take_repo(args: list[str]) -> tuple[list[str], str | None]:
    if "--repo" not in args:
        return args, None
    i = args.index("--repo")
    if i + 1 >= len(args) or not re.fullmatch(r"[\w.-]+/[\w.-]+", args[i + 1]):
        raise Refuse("--repo needs OWNER/NAME")
    return args[:i] + args[i + 2:], args[i + 1]


def no_traceback(fn):
    """Malformed PR data from gh is a refusal naming the fix, never a traceback."""
    def run(args: list[str]) -> int:
        try:
            return fn(args)
        except (KeyError, TypeError, AttributeError, ValueError, IndexError) as e:
            raise Refuse(f"unexpected PR data from gh ({type(e).__name__}: {e}): check the gh on PATH (gh --version), then rerun") from e
    return run


class Unchecked(Refuse):
    """Nothing could be checked (gh, file or specs error): exit 2, no ticket reported as passed."""


def q(v: str) -> str:
    """V as a Markdown code span."""
    return f"`` {v} ``" if "`" in v else f"`{v}`"


def state_dir() -> Path:
    return lanes_dir().parent


# --- a spec PR's own record (issue 1614; issue-lifecycle #gates-merge): written by octo-feather-spec-pr, read by
# relay, merge, the post-merge routine and digest; apart from lanes/, so no reader of lanes/ sees it ---

SPEC_PR = "spec-"  # a spec PR's name in post-merge and the director log: spec-<slug>; no lane key (gh<n>, eng-<n>) takes it
PANE = re.compile(r"[A-Za-z0-9_-]+:p[A-Za-z0-9_-]+")  # a Herdr pane id, <space>:p<n>: a record's supervisor, or ""
SPEC_PR_KEYS = {"slug": str, "pr": int, "repository": str, "branch": str, "head": str, "opened_at": str,
                "supervisor": str}


@dataclass(frozen=True)
class SpecPr:
    """$(octo-feather-state)/spec-prs/<slug>.toml: the spec PR octo-feather-spec-pr opened on spec/<slug> (its pr
    step), its repository (OWNER/NAME), branch, the head it published, when the record was first written for that
    PR (UTC ISO 8601), and the supervisor's pane id ("" until one is named)."""

    slug: str
    pr: int
    repository: str
    branch: str
    head: str
    opened_at: str
    supervisor: str

    @property
    def name(self) -> str:
        """Its name in the post-merge records and the director log: spec-<slug>."""
        return SPEC_PR + self.slug

    @property
    def space(self) -> str:
        """Its supervisor's Herdr space id, the pane id's prefix; "" when none is named."""
        return self.supervisor.split(":", 1)[0]


ENDED = re.compile(r"merged|closed|superseded by PR #([1-9][0-9]*)")  # an archived record's `reason`


@dataclass(frozen=True)
class Ended:
    """An archived spec PR record (SpecPrs archive): the record, why it ended (`merged`, `closed`: closed unmerged,
    or `superseded by PR #<n>`: a newer spec PR of its slug published), and where it lies."""

    rec: SpecPr
    reason: str
    path: Path

    @property
    def by(self) -> int | None:
        """The newer spec PR that superseded it; None when it ended otherwise."""
        m = ENDED.fullmatch(self.reason)
        return int(m.group(1)) if m and m.group(1) else None


class SpecPrs:
    """The spec PR records of state dir STATE (one interface for octo-feather-spec-pr, relay, merge, the post-merge
    routine and digest): open ones in spec-prs/<slug>.toml, archived ones in spec-prs/archive/<slug>-<pr>.toml (one
    file per PR, so a later spec PR of the same slug never takes an earlier one's place). Every read validates the
    record whole (exactly SPEC_PR_KEYS, each of its type, an int no bool, the slug and PR its file's; an archived one
    adds `reason`, ENDED); one that is unreadable or no record raises ERR naming the file and the fix. Each write
    replaces a file whole (a temp file renamed over it).

    A record's end states (#1615; issue-lifecycle #gates-merge): it is archived with its reason, `merged` (the
    post-merge routine's teardown), `closed` (merge finding the PR closed unmerged) or `superseded by PR #<n>` (put
    for a newer PR of its slug), and an archived record is matched only by its own PR (named, ended), never by a
    later one; a head moved after a relay keeps the record open and merge refuses (octo-feather-lane --help,
    merge)."""

    def __init__(self, state: Path, err: type[Exception]) -> None:
        self.dir, self._err = state / "spec-prs", err

    def of(self, pr: int) -> SpecPr | None:
        """The open record whose `pr` is PR; None when none; two or more ERR, naming them."""
        hits = [r for p in sorted(self.dir.glob("*.toml")) if (r := self._read(p)) is not None and r.pr == pr]
        if len(hits) > 1:
            raise self._err(f"spec PR records {', '.join(r.slug + '.toml' for r in hits)} in {self.dir} all have "
                            f"pr = {pr}: keep it only in its own spec's, then rerun")
        return hits[0] if hits else None

    def named(self, name: str, pr: int) -> SpecPr | None:
        """The record of spec PR PR named NAME (spec-<slug>), open or archived; None when NAME is no spec PR's name
        or neither holds that PR's record."""
        if not name.startswith(SPEC_PR):
            return None
        slug = name.removeprefix(SPEC_PR)
        for path in (self.dir / f"{slug}.toml", self._archived(slug, pr)):
            if (rec := self._read(path)) is not None and rec.pr == pr:
                return rec
        return None

    def open_named(self, name: str) -> SpecPr | None:
        """The open record named NAME (spec-<slug>); None when NAME is no spec PR's name or none is open."""
        return self._read(self.dir / f"{name.removeprefix(SPEC_PR)}.toml") if name.startswith(SPEC_PR) else None

    def ended(self, pr: int) -> Ended | None:
        """The archived record of PR; None when none; two or more ERR, naming them."""
        hits = [e for p in sorted((self.dir / "archive").glob(f"*-{pr}.toml")) if (e := self._ended(p)) is not None
                and e.rec.pr == pr]
        if len(hits) > 1:
            raise self._err(f"archived spec PR records {', '.join(e.path.name for e in hits)} in {self.dir / 'archive'} "
                            f"all have pr = {pr}: keep it only in its own spec's, then rerun")
        return hits[0] if hits else None

    def put(self, slug: str, pr: int, repository: str, branch: str, head: str) -> tuple[Path, str, Ended | None]:
        """Spec PR PR of SLUG published at HEAD, recorded: a record of the same PR keeps its opened_at and
        supervisor (now, and none, for a new one) and takes HEAD; one of another PR is archived first, superseded by
        PR. The record's path, what happened (written, head rewritten or unchanged) and the record it superseded."""
        path = self.dir / f"{slug}.toml"
        was = self._read(path)
        same = was is not None and was.pr == pr
        gone = None
        if was is not None and not same:
            reason = f"superseded by PR #{pr}"
            gone, was = Ended(was, reason, self.archive(was, reason)[0]), None
        at = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        opened, sup = (was.opened_at, was.supervisor) if was is not None and same else (at, "")
        rec = SpecPr(slug, pr, repository, branch, head, opened, sup)
        if rec == was:
            return path, "unchanged", gone
        self.dir.mkdir(parents=True, exist_ok=True)
        self._write(path, asdict(rec))
        return path, "written" if was is None else "head rewritten", gone

    def supervise(self, pr: int, was: str, pane: str) -> tuple[Path, SpecPr]:
        """PANE written as the open record of PR's `supervisor` (#1616; octo-feather-start --spec-pr), only while
        the record still names WAS (what the start checked), else ERR naming who changed it. Its path and the
        record now."""
        if not PANE.fullmatch(pane):
            raise self._err(f"{pane!r} is no Herdr pane id (<space>:p<n>): nothing recorded")
        rec = self.of(pr)
        if rec is None:
            raise self._err(f"no open spec PR record in {self.dir} has pr = {pr} any more: supervisor {pane} "
                            "recorded nowhere; close it (herdr-close), then rerun")
        if rec.supervisor != was:
            raise self._err(f"spec PR record {self.dir / (rec.slug + '.toml')} names supervisor "
                            f"{rec.supervisor!r} now, not {was!r}: another start named it; close {pane} "
                            "(herdr-close), then rerun")
        path, rec = self.dir / f"{rec.slug}.toml", replace(rec, supervisor=pane)
        self._write(path, asdict(rec))
        return path, rec

    def archive(self, rec: SpecPr, reason: str) -> tuple[Path, bool]:
        """REC, the open record of its slug, archived with REASON (ENDED): its archived path, and whether this call
        moved it there (False: it already was, its reason kept)."""
        if not ENDED.fullmatch(reason):
            raise ValueError(reason)
        to = self._archived(rec.slug, rec.pr)
        if (e := self._ended(to)) is not None and e.rec == rec:
            return to, False
        to.parent.mkdir(parents=True, exist_ok=True)
        self._write(to, {**asdict(rec), "reason": reason})
        (self.dir / f"{rec.slug}.toml").unlink()
        return to, True

    def _write(self, path: Path, rec: dict[str, object]) -> None:
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.stem}.", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:  # TOML basic strings and integers as JSON writes them
            f.write("".join(f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in rec.items()))
        Path(tmp).replace(path)

    def _archived(self, slug: str, pr: int) -> Path:
        return self.dir / "archive" / f"{slug}-{pr}.toml"

    def _ended(self, path: Path) -> Ended | None:
        got = self._load(path, archived=True)
        return None if got is None else Ended(got[0], got[1], path)

    def _read(self, path: Path) -> SpecPr | None:
        got = self._load(path, archived=path.parent.name == "archive")
        return None if got is None else got[0]

    def _load(self, path: Path, *, archived: bool) -> tuple[SpecPr, str] | None:
        import tomllib
        try:
            raw: dict[str, object] = tomllib.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
            raise self._err(f"spec PR record {path} unreadable ({e}): fix or remove it, then rerun") from e
        keys = {**SPEC_PR_KEYS, **({"reason": str} if archived else {})}
        bad = [f"keys {sorted(raw)}, want {sorted(keys)}"] if set(raw) != set(keys) else []
        bad += [f"{k} {raw[k]!r} is no {t.__name__}" for k, t in keys.items()
                if k in raw and (not isinstance(raw[k], t) or isinstance(raw[k], bool))]
        reason = str(raw.pop("reason", ""))
        if not bad and raw["supervisor"] and not PANE.fullmatch(str(raw["supervisor"])):
            bad.append(f"supervisor {raw['supervisor']!r} is neither \"\" nor a Herdr pane id (<space>:p<n>)")
        if archived and not bad and not ENDED.fullmatch(reason):
            bad.append(f"reason {reason!r} is none of merged, closed, superseded by PR #<n>")
        if bad:
            raise self._err(f"spec PR record {path} is no record ({'; '.join(bad)}): fix or remove it, then rerun")
        rec = SpecPr(**cast("dict[str, str | int]", raw))  # pyright: ignore[reportArgumentType]
        if path.stem != (f"{rec.slug}-{rec.pr}" if archived else rec.slug):  # open: <slug>.toml; archived: <slug>-<pr>.toml
            raise self._err(f"spec PR record {path} names slug {rec.slug!r} and PR {rec.pr}, not its file's: fix or "
                            "remove it, then rerun")
        return rec, reason


def director_only(does: str, after: str) -> None:
    """Refuse, `only the director DOES`, nothing recorded and AFTER, unless HERDR_PANE_ID is the `pane` of
    $(octo-feather-state)/director.toml (`relay`, `digest --sent`, `veto`: --help)."""
    import tomllib
    toml = lanes_dir().parent / "director.toml"
    try:
        director = tomllib.loads(toml.read_text(encoding="utf-8")).get("pane")
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        director = f"unread ({type(e).__name__})"
    me = os.environ.get("HERDR_PANE_ID", "")
    if not me or not isinstance(director, str) or me != director:
        raise Refuse(f"only the director {does}: this pane is {me or 'unset (no HERDR_PANE_ID)'}, the director's "
                     f"pane in {toml} is {director if isinstance(director, str) else 'unset'}; nothing recorded, {after}")


# octo-feather-lane --help, in order: (module, chunk) for each chunk of a module's HELP.
HELP_ORDER = (
    ("lane_cli", "header"),
    ("lane_reflection", "archive"),
    ("lane_reflection", "reflect"),
    ("post_merge", "archive-merged"),
    ("lane_review", "verdict-usage"),
    ("merge_ask", "merge-ask-usage"),
    ("ci_start", "ci-start-usage"),
    ("ci_wait", "ci-wait-usage"),
    ("lane_review", "judge"),
    ("lane_review", "follow-up"),
    ("lane_review", "escape"),
    ("merge_ask", "merge-ask"),
    ("lane_ticketing", "tickets"),
    ("lane_reporting", "spend"),
    ("lane_reflection", "intake"),
    ("lane_reporting", "report"),
    ("post_merge", "merge"),
    ("lane_ruling", "ruling"),
    ("post_merge", "kit-refresh"),
    ("start_lane", "start"),
    ("lane_promote", "promote"),
    ("merge_digest", "digest"),
    ("lane_cli", "footer"),
)


def help_doc(modules: Iterable[str] = ()) -> str:
    """octo-feather-lane --help: each module's HELP chunks in HELP_ORDER, read from its source, never imported
    (the dispatcher loads only the module of the command it runs). Refuse, naming the module and the chunk: a
    HELP that is not one plain literal dict of str, a chunk HELP_ORDER names that its module's HELP lacks, a chunk
    of one of MODULES (the dispatcher's command modules) that HELP_ORDER does not list."""
    here, chunks = Path(__file__).resolve().parent, dict[str, dict[str, str]]()
    wanted = list(dict.fromkeys(modules))
    for mod in dict.fromkeys([*(m for m, _ in HELP_ORDER), *wanted]):
        tree = ast.parse((here / f"{mod}.py").read_text(encoding="utf-8"))
        nodes = [n for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "HELP" for t in n.targets)]
        if not nodes:
            chunks[mod] = {}
            continue
        value = nodes[0].value
        pairs = list(zip(value.keys, value.values, strict=True)) if isinstance(value, ast.Dict) else []
        if len(nodes) > 1 or not isinstance(value, ast.Dict) or not all(
                isinstance(k, ast.Constant) and isinstance(k.value, str)
                and isinstance(v, ast.Constant) and isinstance(v.value, str) for k, v in pairs):
            msg = f"help: {mod}.py HELP is not one plain literal dict of str chunks"
            raise Refuse(msg)
        chunks[mod] = {cast("str", cast("ast.Constant", k).value): cast("str", cast("ast.Constant", v).value)
                       for k, v in pairs}
    for mod, chunk in HELP_ORDER:
        if chunk not in chunks[mod]:
            msg = f"help: HELP_ORDER names chunk {chunk} of {mod}.py, which its HELP lacks"
            raise Refuse(msg)
    for mod in wanted:
        for chunk in chunks[mod]:
            if (mod, chunk) not in HELP_ORDER:
                msg = f"help: {mod}.py HELP chunk {chunk} is not in lane_cli.HELP_ORDER"
                raise Refuse(msg)
    return "".join(chunks[m][c] for m, c in HELP_ORDER)


# This module's chunks of octo-feather-lane --help, joined in lane_cli.HELP_ORDER by lane_cli.help_doc.
HELP = {
    "header": """\
octo-feather-lane: lane bookkeeping in this Herdr session's state dir (spec comms #lane-record).

""",
    "footer": """\
One subcommand per function, listed in COMMANDS; add a subcommand there.
""",
}
