#!/usr/bin/env python3
"""The kit's check rules: each a function of a repo dir (and its tracked files, for a rule that
scans them), returning a Report.

A kit module, imported by name, never loaded by file path: by its commands (scripts/check-dashes,
scripts/check-refs, scripts/check-home-paths, scripts/check-lane-dispatch; how:
correction_lanes.py's docstring) and by tests (how: pyproject.toml, [tool.pytest.ini_options]
pythonpath). Standard library only (AGENTS.md Rules, kit scripts).

Interface:

    check_dashes(root, tracked) -> Report
        The dash rule (#121 D7): no line of a tracked file holds an en dash (U+2013) or an em dash
        (U+2014), outside its carve-outs: docs/specs/.viz/, docs/specs/.style/, .agents/skills/NAME/
        for each Skillfile `github` entry (NAME its third field), .skillfile/ and the root LICENSE.
        ROOT the repo dir, its Skillfile and files read under it; TRACKED its `git ls-files` paths,
        in git's order. Each hit an out line `path:n:line` (the line's bytes as read); then the err
        line asking for the fix, code 1. A file in scope that cannot be read: an err line naming
        it, code 1, never ok (fail closed). Else the out line `dashes: ok (N files)`, N the files in
        scope, code 0. A Skillfile that cannot be read raises OSError.
    check_refs(root, tracked) -> Report
        Pi-only references (overview #acceptance-pi-only, #acceptance-retired-words), five scans in
        this order, each hit an out line, then its err line asking for the fix:
        1. Claude/Codex instruction files and projections (CLAUDE.md, CLAUDE.local.md,
           AGENTS.override.md, .claude, .codex; any case, any depth; docs/adr/0001): out the path.
        2. Retired words (GLOSSARY.md) over all kit text, docs/ and the justfile included, outside
           its exempt files: GLOSSARY.md (it lists them), vendored skills (each Skillfile `github`
           entry's .agents/skills/NAME/) and .skillfile/ (upstream wording and quotes of it),
           docs/specs/.viz/ and .style/ (Spec Chat's vendored runtime and style, NOTICE), LICENSE
           (the upstream Apache-2.0 text), and the judgment suites' label data (cases.json,
           reference/expectations.json, REPORT.md of evals/judgment-*/: frozen quotes of history,
           the rest of each suite scanned; owner ruling 2026-10-25). EXEMPT's (file, exact quote)
           pairs are removed only in that file, then the rest of the line is tested again. A file
           in scope that cannot be read: an err scanner-error line naming it and no hit lines, code
           1, never ok (fail closed).
        3. Lane branch defaults (owned by docs/adr/0011, the one file exempt, with the label data).
        4. `Skill tool` / `Skill call` in skills (vendored too) and role files: Pi has none (#107).
        5. octo-lite product names (attribution stays in NOTICE) over FILES: the tracked files
           minus docs/ (ADRs name what was rejected), .skillfile/ (patches quote the upstream lines
           they remove), AGENTS.md, README.md, NOTICE, LICENSE and the justfile.
        ROOT, TRACKED and a Skillfile that cannot be read as check_dashes. Hit lines `path:n:line`
        as grep printed them in C.UTF-8 (a word boundary is Unicode's). A binary file, as grep
        calls it (a NUL byte: none of its lines; a matching line not UTF-8: not that line), gets
        the err line `check-refs: PATH: binary file matches` after its lines: a finding in every
        scan, a retired word refused by name whatever the file's bytes (#1117). No finding: the
        out line `refs: ok (N files)`, N the files of scan 5, code 0.
    check_anchors(root, tracked) -> Report
        Every spec anchor the kit cites still exists (issue-lifecycle #gates-merge, the owner's
        spec check 4; #1827): exact, it reads the citations and the anchors, no judgment. Kit-only:
        it reads the kit's own citation forms in the kit's own files; a target cites no spec so.
        Anchors: each docs/specs/<slug>.spec.html's data-anchor elements (spec_anchors.anchors);
        docs/specs/index.spec.html's `./<slug>.spec.html#<anchor>` links map a bare anchor to its
        spec. Citations, in TRACKED files of agents/*.md, scripts/ and the Skillfile's `local`
        skill dirs (never a vendored skill: upstream text): `[<slug> ]spec [<slug> ]#<anchor>`
        (the anchor in backticks or not), `<slug> #<anchor>`, `<slug>#<anchor>` and
        `[...]<slug>.spec.html#<anchor>`, each followed by a list (`, #<anchor>`, ` and
        #<anchor>`, ` or #<anchor>`, backticks or not) citing each listed anchor in the same spec;
        in each spec, its <a> links `href="#<anchor>"` (its own) and
        `href="./<slug>.spec.html#<anchor>"`, read by the kit's HTML reader
        (spec_anchors.links: either quote, none in a comment).
        <slug> a spec's file name; an anchor a lowercase word and dashes, so `#<anchor>` in help
        text is no citation. A citation naming its spec resolves when that spec holds the anchor;
        a bare one, when the index maps it to a spec holding it, or, unmapped, when any spec does.
        Each unresolved one an out line `path:n: <citation>: <why>` (why: `no anchor <a> in
        <slug>.spec.html`, `no spec <slug>.spec.html`, `no spec holds #<a>`), then the err line
        asking for the fix, code 1. A file in scope that cannot be read as UTF-8: an err line
        naming it, code 1 (fail closed). Else the out line `anchors: ok (N citations in M files)`,
        code 0. ROOT with no docs/specs/index.spec.html: the out line `anchors: does not apply:
        no docs/specs/index.spec.html`, code 0. Hand-written: lychee 0.24.2 (Apache-2.0 OR MIT,
        the maintained link checker with fragment checks) checks URL links' fragments against
        ids and headings, never prose citations (`spec #<anchor>`, `<slug>#<anchor>`) nor Spec
        Chat's data-anchor attributes and the index's map; the anchors are read by the kit's one
        reader, scripts/spec_anchors.py.
    check_home_paths(root, tracked) -> Report
        No absolute home path (/home/<user>/ or /Users/<user>/; #237, owner rulings 2026-10-27
        and 2026-11-19: paths that resolve on any box) in a tracked file, outside its exemptions,
        each upstream text the kit never edits: vendored skills (.agents/skills/NAME/ for each
        Skillfile `github` entry) and .skillfile/ (upstream wording, patches quoting it),
        docs/specs/.viz/ and .style/ (Spec Chat's vendored runtime and style, NOTICE), LICENSE and
        LICENSES/*.txt (licence texts, verbatim upstream). The judgment suites' label data and the
        tapes are scanned (their path prefixes were redacted, the tapes are re-captured scrubbed:
        tests/gate/kit/testkit/capture.py). A hit is a path's start: `/home` or `/Users` after no
        path character (letter, digit, `_ . - $ } / \\ ~`: so /tmp/x/home/src/, $t/home/x and
        ~/home/x are not) or after a JSON `\\n` or `\\t` escape, then a user name of real shape
        (a letter, digit or `_`, then those or `. -`; so /home/<user>/, /home/$USER/ and $HOME are
        not), then `/` or the name's end. ROOT, TRACKED and a Skillfile that cannot be read as
        check_dashes. Each hit an out line `path:n:line` as check_refs prints it, a binary file
        (as check_refs) the err line `check-home-paths: PATH: binary file matches` after its
        lines; then the err line asking for the fix, naming the placeholders
        ($(octo-feather-state)/..., <worktree>/..., ~/...) and the codemod that writes them
        (evidence/gh237/generalize_paths.py), code 1. A file in scope that cannot be read: an err
        line naming it, code 1, never ok (fail closed). Else the out line
        `home-paths: ok (N files)`, N the files in scope, code 0.
    check_lane_dispatch(root) -> Report
        The lazy dispatcher (owner ruling 2026-11-28 #1274, design #1274 section 1): ROOT's
        scripts/octo-feather-lane, read by ast from its source, imports only lane_cli and the
        standard library (sys.stdlib_module_names, by first dotted part) at module level: every
        Import and ImportFrom that runs on import, under top-level if, try, with or class bodies
        too, but none inside a function (loading a command's module when that command
        runs is the laziness). A relative import fails. Each other import an out line
        `scripts/octo-feather-lane:n:line`, then the err line asking for the fix, code 1. A
        dispatcher that cannot be read or parsed: an err line naming it, code 1 (fail closed).
        Else the out line `lane-dispatch: ok (N imports)`, N the module-level imports, code 0.
    Report: the exact lines the command prints, each with its stream, in order (no newline), and
        the exit code.
"""

__all__ = [
    "Report",
    "Stream",
    "check_anchors",
    "check_dashes",
    "check_home_paths",
    "check_lane_dispatch",
    "check_refs",
]

import ast
import os
import re
import sys
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Stream = Literal["out", "err"]


@dataclass(frozen=True)
class Report:
    lines: tuple[tuple[Stream, bytes], ...]
    code: int


# En and em dash, as bytes, so this file passes the scan it holds.
DASHES = (b"\xe2\x80\x93", b"\xe2\x80\x94")


def check_dashes(root: Path, tracked: Sequence[str]) -> Report:
    skillfile = (root / "Skillfile").read_text(encoding="utf-8")
    entries = (line.split() for line in skillfile.splitlines())
    vendored = tuple(f".agents/skills/{e[2]}/" for e in entries if e[:1] == ["github"] and e[2:])
    skip = ("docs/specs/.viz/", "docs/specs/.style/", ".skillfile/", *vendored)
    files = [p for p in tracked if p != "LICENSE" and not p.startswith(skip)]
    lines: list[tuple[Stream, bytes]] = []
    hit = unread = False
    for path in files:
        try:
            text = (root / path).read_bytes()
        except OSError as e:
            why = f"check-dashes: cannot read {path}: {e.strerror}; the check cannot pass"
            lines.append(("err", why.encode()))
            unread = True
            continue
        rows = text.split(b"\n")
        if rows[-1] == b"":
            rows.pop()  # the final newline ends the last line, it is not a line
        for n, row in enumerate(rows, 1):
            if any(d in row for d in DASHES):
                lines.append(("out", os.fsencode(path) + f":{n}:".encode() + row))
                hit = True
    if hit:
        fix = b"check-dashes: replace the em/en dashes above with a colon, comma or parentheses"
        lines.append(("err", fix))
    elif not unread:
        lines.append(("out", f"dashes: ok ({len(files)} files)".encode()))
    return Report(tuple(lines), 1 if hit or unread else 0)


# check_refs' patterns, each bracketing a letter so this file does not match the scan that holds it.
PROJECTION = re.compile(
    r"(^|/)(CLAUDE(\.local)?\.md|AGENTS\.override\.md|\.claude|\.codex)(/|$)", re.IGNORECASE
)
UNSCANNED = r"(docs/|\.skillfile/|AGENTS\.md$|README\.md$|NOTICE$|LICENSE$|justfile$)"
LABELS = r"evals/judgment-[^/]+/(cases\.json|reference/expectations\.json|REPORT\.md)$"
RETIRED = re.compile(r"\b(meta-)?[o]perators?\b|\b[h]umans?\b", re.IGNORECASE)
LANE = re.compile(r"octo-feather/g[h]<|g[h]<[^>]*>-<")
SKILL_TOOL = re.compile(r"Skill tool|Skill call")
OCTO_LITE = re.compile(r"octo-lit[e]-|\.octo-lit[e]|octo-lit[e]:")
# Exempt quotes of frozen or upstream text, not kit naming: each a (file, exact quote) pair, removed
# only in that file, then the rest of its line is scanned (PR #1072). Each quote sees its line with
# its newline.
EXEMPT: dict[str, tuple[re.Pattern[str], ...]] = {
    # Frozen spec anchor kept from octo-lite (docs/adr/0021): its definition, the index map, its
    # citers (the director role and the anchors list of the comms spec call log).
    "docs/specs/comms.spec.html": (re.compile(r'data-anchor="handoff-[o]perator(-wrap)?"'),),
    "docs/specs/index.spec.html": (
        re.compile(r'data-anchor="map-handoff-[o]perator"'),
        re.compile(r'#handoff-[o]perator(?=[<"])'),
    ),
    "agents/director.md": (re.compile(r"`#handoff-[o]perator`"),),
    "docs/specs/comms.calls.jsonl": (re.compile(r'"handoff-[o]perator"'),),
    # The #acceptance-retired-words criterion names the words it bans.
    "docs/specs/overview.spec.html": (re.compile(r"uses the retired word [o]perator or [h]uman"),),
    # The corrector quotes vendored pstack correct.
    "agents/corrector.md": (re.compile(r'"The [o]perator" there is the owner'),),
    # NOTICE attribution names the octo-lite file the director came from.
    "NOTICE": (re.compile(r"\(was agents/meta-[o]perator\.md\)"),),
    # Spec Chat names the owner side of a spool (its directory and event actor) so on disk: the one
    # SPOOL_SIDE value per file.
    "scripts/octo-feather-accepted": (re.compile(r'^SPOOL_SIDE = "[h]uman"(?=\s)'),),
    "tests/accepted.sh": (re.compile(r"^SPOOL_SIDE=[h]uman(?=;)"),),
}
PROJECTION_FIX = (
    "Claude/Codex instruction files or projections above are not allowed; Pi is the only runtime,"
    " AGENTS.md the only instruction file (docs/adr/0001)"
)
RETIRED_FIX = (
    "retired words above; use director for the top agent and owner for the person (GLOSSARY.md)"
)
LANE_FIX = (
    "lane branch default above; the lane branch is `gh<N>`: write only a pointer, docs/adr/0011"
)
SKILL_TOOL_FIX = (
    "Skill tool named above; Pi has none: write 'read the `<name>` skill (`../<name>/SKILL.md`)',"
    " vendored skills through .skillfile/patches (#107)"
)
OCTO_LITE_FIX = (
    "octo-lite product names above; rename to octo-feather (attribution stays in NOTICE)"
)

Hit = tuple[str, int, str]  # path, line number, the line


def grep(path: str, text: bytes, pattern: re.Pattern[str]) -> tuple[list[Hit], bool]:
    """TEXT's lines PATTERN matches, as grep prints them in C.UTF-8; and whether grep calls TEXT
    binary there: a NUL byte in it (no line printed) or a matching line not UTF-8 (that line not
    printed)."""
    if not pattern.search(text.decode("utf-8", "replace")):
        return [], False  # no line can match: most files, read once
    rows = text.split(b"\n")
    if rows[-1] == b"":
        rows.pop()  # the final newline ends the last line, it is not a line
    hits: list[Hit] = []
    binary = False
    for n, row in enumerate(rows, 1):
        line = row.decode("utf-8", "replace")
        if pattern.search(line):
            if b"\0" in text:
                return [], True
            if line.encode() == row:
                hits.append((path, n, line))
            else:
                binary = True
    return hits, binary


def scan(
    texts: dict[str, bytes | OSError],
    paths: Sequence[str],
    pattern: re.Pattern[str],
    keep: Callable[[Hit], bool] = lambda _: True,
) -> list[tuple[Stream, bytes]]:
    """The out line of each hit of PATTERN in PATHS that KEEP keeps, in grep's order, each binary
    file's err line after its hits. Unreadable files skipped (the retired-words scan reports
    them)."""
    found: list[tuple[Stream, bytes]] = []
    for path in paths:
        text = texts[path]
        if isinstance(text, OSError):
            continue
        hits, binary = grep(path, text, pattern)
        found += [out(h) for h in hits if keep(h)]
        if binary:
            found.append(("err", f"check-refs: {path}: binary file matches".encode()))
    return found


def retired(hit: Hit) -> bool:
    path, _, line = hit
    rest = line + "\n"
    for quote in EXEMPT.get(path, ()):
        rest = quote.sub("", rest)
    return bool(RETIRED.search(rest))


def out(hit: Hit) -> tuple[Stream, bytes]:
    path, n, line = hit
    return ("out", os.fsencode(path) + f":{n}:{line}".encode())


def read(path: Path) -> bytes | OSError:
    try:
        return path.read_bytes()
    except OSError as e:
        return e


def check_refs(root: Path, tracked: Sequence[str]) -> Report:
    skillfile = (root / "Skillfile").read_text(encoding="utf-8")
    entries = (line.split() for line in skillfile.splitlines())
    vendored = "|".join(re.escape(e[2]) for e in entries if e[:1] == ["github"] and e[2:])
    unowned = (
        rf"(\.agents/skills/({vendored})/|\.skillfile/|docs/specs/\.(viz|style)/|GLOSSARY\.md$"
        rf"|LICENSE$|{LABELS})"
    )
    files = [p for p in tracked if not re.match(UNSCANNED, p)]
    own = [p for p in tracked if not re.match(unowned, p)]
    lane = [p for p in tracked if not re.match(rf"(docs/adr/0011-|{LABELS})", p)]
    skills = [p for p in tracked if p.startswith((".agents/skills/", "agents/"))]
    texts = {p: read(root / p) for p in tracked}
    lines: list[tuple[Stream, bytes]] = []
    bad = False

    def fail(found: list[tuple[Stream, bytes]], fix: str) -> None:
        nonlocal bad
        lines.extend(found)
        if found:
            lines.append(("err", f"check-refs: {fix}".encode()))
            bad = True

    fail([("out", os.fsencode(p)) for p in tracked if PROJECTION.search(p)], PROJECTION_FIX)
    unread = [(p, e) for p in own if isinstance(e := texts[p], OSError)]
    for path, e in unread:
        why = f"cannot read {path} ({e.strerror or e}); fix the scan, the check cannot pass"
        lines.append(("err", f"check-refs: retired-words scanner error: {why}".encode()))
    found = scan(texts, own, RETIRED, retired)
    if unread:
        lines += [f for f in found if f[0] == "err"]
        bad = True
    else:
        fail(found, RETIRED_FIX)  # a binary file refused by name, never passed (#1117)
    fail(scan(texts, lane, LANE), LANE_FIX)
    fail(scan(texts, skills, SKILL_TOOL), SKILL_TOOL_FIX)
    fail(scan(texts, files, OCTO_LITE), OCTO_LITE_FIX)
    if not bad:
        lines.append(("out", f"refs: ok ({len(files)} files)".encode()))
    return Report(tuple(lines), 1 if bad else 0)


# An absolute home path's start (check_home_paths' docstring); `/(?:home|Users)/` keeps this file
# clean under the check it holds.
HOME_PATH = re.compile(
    r"(?:(?<=\\[nt])|(?<![A-Za-z0-9_.$}/\\~-]))/(?:home|Users)/[A-Za-z0-9_][A-Za-z0-9_.-]*"
    r"(?![A-Za-z0-9_.-])"
)
HOME_PATHS_FIX = (
    b"check-home-paths: absolute home paths above; write $(octo-feather-state)/... for octo-feather"
    b" state, <worktree>/... for a kit clone or worktree, ~/... for any other home path"
    b" (evidence/gh237/generalize_paths.py rewrites them)"
)


ANCHOR = r"([a-z][a-z0-9]*(?:-[a-z0-9]+)*)"
ANCHORS_FIX = (
    b"check-anchors: each citation above names an anchor its spec does not hold; cite one it"
    b" holds, or keep the anchor in the spec (a spec call), then rerun"
)


def check_anchors(root: Path, tracked: Sequence[str]) -> Report:
    """Every spec anchor the kit cites still exists (the module docstring)."""
    from spec_anchors import anchors, links  # noqa: PLC0415  # the kit's one reader of a spec

    if not (root / "docs" / "specs" / "index.spec.html").is_file():
        return Report((("out", b"anchors: does not apply: no docs/specs/index.spec.html"),), 0)
    pages = [p for p in tracked if re.fullmatch(r"docs/specs/[a-z0-9-]+\.spec\.html", p)]
    texts = {p: read(root / p) for p in [*pages, *_cited_in(root, tracked)]}
    lines: list[tuple[Stream, bytes]] = [
        ("err", f"check-anchors: cannot read {p} ({e}): fix it".encode())
        for p, e in texts.items()
        if isinstance(e, OSError)
    ]
    text = {p: b.decode("utf-8", "replace") for p, b in texts.items() if isinstance(b, bytes)}
    held = {_slug(p): set(anchors(text[p])) for p in pages if p in text}
    index = text.get("docs/specs/index.spec.html", "")
    mapped = {k.anchor: k.spec for k in links(index) if k.spec}
    n = 0
    for path, body in text.items():
        if path in pages:
            own = _slug(path)
            found = [(k.line, f'href="{k.href}"', k.spec or own, k.anchor) for k in links(body)]
        else:
            found = list(_citations(body, held))
        for at, cited, named, a in found:
            n += 1
            if why := _unresolved(named, a, held, mapped):
                lines.append(("out", f"{path}:{at}: {cited}: {why}".encode()))
    if any(s == "out" for s, _ in lines):
        lines.append(("err", ANCHORS_FIX))
    if not lines:
        lines.append(("out", f"anchors: ok ({n} citations in {len(text)} files)".encode()))
    return Report(tuple(lines), 1 if lines[-1][0] == "err" else 0)


def _slug(page: str) -> str:
    return Path(page).name.removesuffix(".spec.html")


def _citations(body: str, held: dict[str, set[str]]) -> Iterator[tuple[int, str, str | None, str]]:
    """Each citation in BODY, a role's, local skill's or script's text (check_anchors' forms): its
    line, its text, the spec it names (None: bare) and its anchor. A list after a citation,
    `` `#a`, `#b` `` or `#a and #b`, cites each of its anchors in the same spec; an anchor cited
    by two forms at once counts once."""
    slug = "|".join(sorted(held, key=len, reverse=True)) or "(?!)"
    forms = (
        re.compile(rf"(?:\b({slug}) )?\bspec (?:({slug}) )?`?#{ANCHOR}"),
        re.compile(rf"(?<![\w./-])({slug}) `?#{ANCHOR}"),
        re.compile(rf"(?<![\w./-])({slug})#{ANCHOR}"),
        re.compile(rf"([a-z0-9-]+)\.spec\.html#{ANCHOR}"),
    )
    more = re.compile(rf"`?(?:,| and| or) `?#{ANCHOR}")
    seen: set[int] = set()
    for f in forms:
        for m in f.finditer(body):
            named = next((g for g in m.groups()[:-1] if g), None)
            found = [(m.start(len(m.groups())), m.group(0), m.groups()[-1])]
            end = m.end()
            while n := more.match(body, end):
                found.append((n.start(1), n.group(0).lstrip("`, "), n.group(1)))
                end = n.end()
            for at, cited, a in found:
                if at not in seen:
                    seen.add(at)
                    yield body.count("\n", 0, at) + 1, cited, named, a


def _unresolved(
    named: str | None, a: str, held: dict[str, set[str]], mapped: dict[str, str]
) -> str:
    """Why anchor A, cited in spec NAMED (None: bare), resolves to no data-anchor; "" when it
    resolves (check_anchors' rule)."""
    spec = named or mapped.get(a)
    if spec is None:
        return "" if any(a in h for h in held.values()) else f"no spec holds #{a}"
    if spec not in held:
        return f"no spec {spec}.spec.html"
    return "" if a in held[spec] else f"no anchor {a} in {spec}.spec.html"


LOCAL = re.compile(r"local\s+\S+\s+\S+\s+(\S+)")  # a Skillfile `local` entry: its skill dir


def _cited_in(root: Path, tracked: Sequence[str]) -> list[str]:
    """The tracked files whose citations check_anchors reads: agents/*.md, scripts/ and the
    Skillfile's `local` skill dirs."""
    skillfile = root / "Skillfile"
    text = skillfile.read_text(encoding="utf-8") if skillfile.is_file() else ""
    local = tuple(f"{m.group(1)}/" for m in map(LOCAL.match, text.splitlines()) if m)
    return [
        p
        for p in tracked
        if re.fullmatch(r"agents/[^/]+\.md", p) or p.startswith(("scripts/", *local))
    ]


def check_home_paths(root: Path, tracked: Sequence[str]) -> Report:
    skillfile = (root / "Skillfile").read_text(encoding="utf-8")
    entries = (line.split() for line in skillfile.splitlines())
    vendored = "|".join(re.escape(e[2]) for e in entries if e[:1] == ["github"] and e[2:])
    exempt = (
        rf"(\.agents/skills/({vendored})/|\.skillfile/|docs/specs/\.(viz|style)/|LICENSE$"
        r"|LICENSES/[^/]+\.txt$)"
    )
    files = [p for p in tracked if not re.match(exempt, p)]
    lines: list[tuple[Stream, bytes]] = []
    hit = unread = False
    for path in files:
        text = read(root / path)
        if isinstance(text, OSError):
            why = f"cannot read {path} ({text.strerror or text}); the check cannot pass"
            lines.append(("err", f"check-home-paths: {why}".encode()))
            unread = True
            continue
        hits, binary = grep(path, text, HOME_PATH)
        lines += [out(h) for h in hits]
        if binary:
            lines.append(("err", f"check-home-paths: {path}: binary file matches".encode()))
        hit = hit or bool(hits) or binary
    if hit:
        lines.append(("err", HOME_PATHS_FIX))
    elif not unread:
        lines.append(("out", f"home-paths: ok ({len(files)} files)".encode()))
    return Report(tuple(lines), 1 if hit or unread else 0)


DISPATCHER = "scripts/octo-feather-lane"
DISPATCH_FIX = (
    "check-lane-dispatch: the dispatcher imports only lane_cli and the standard library at module"
    " level (owner ruling 2026-11-28 #1274): move it into the module of the command that uses it,"
    " which the dispatcher loads when that command runs (COMMANDS)"
)


def module_level(node: ast.AST) -> Iterator[ast.Import | ast.ImportFrom]:
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.Import | ast.ImportFrom):
            yield child
        elif not isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef):
            yield from module_level(child)  # a function body runs only when called


def check_lane_dispatch(root: Path) -> Report:
    try:
        text = (root / DISPATCHER).read_bytes()
        tree = ast.parse(text, DISPATCHER)
    except (OSError, SyntaxError) as e:
        why = f"check-lane-dispatch: cannot read {DISPATCHER}: {e}; the check cannot pass"
        return Report((("err", why.encode()),), 1)
    rows = text.split(b"\n")
    imports = list(module_level(tree))
    lines: list[tuple[Stream, bytes]] = []
    for node in imports:
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        else:
            names = [(node.module or "") if node.level == 0 else ""]  # a relative import: "" fails
        if any(n != "lane_cli" and n.split(".")[0] not in sys.stdlib_module_names for n in names):
            row = rows[node.lineno - 1]
            lines.append(("out", DISPATCHER.encode() + f":{node.lineno}:".encode() + row))
    if lines:
        return Report((*lines, ("err", DISPATCH_FIX.encode())), 1)
    return Report((("out", f"lane-dispatch: ok ({len(imports)} imports)".encode()),), 0)
