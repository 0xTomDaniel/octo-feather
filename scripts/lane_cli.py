#!/usr/bin/env python3
"""lane_cli: the lane commands' shared parts: what two or more command groups use, the help's order (help_doc) and the live kit install's rule (kit_install). Moved from scripts/octo-feather-lane, the dispatcher (ticket #1333)."""

import ast
import datetime
import functools
import importlib.machinery
import importlib.util
import os
import re
import shutil
import subprocess
from collections.abc import Iterable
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
