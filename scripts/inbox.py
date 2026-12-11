#!/usr/bin/env python3
"""inbox: the Asks record, what the owner's inbox reads and writes (inbox spec #ask, #ask-life,
#answering, #who-raises; docs/adr/0036, 0037; issues 1672, 1673). The terminal client is
scripts/octo-feather-inbox (its --help); a later client (the A2A endpoint) calls the same seam.

The record: an ask is the fold of its events, each one `gate` line in the hand-off log of the lane
it belongs to, `$(octo-feather-state)/lanes/<lane>.handoffs.jsonl` (comms spec #handoff-kind-gate):
{"at", "kind": "gate", "gate", "ask": "<lane>-<n>", "event": raised|replied|answered|withdrawn,
"answer", "by", ...}. `raised` carries the ask's fields (ADR 0037) as `fields`, and as `effects`
what its answer's effects need (the tracker skill, the issue key and the repository), read at the
raise, so an answer is built from the record alone and reads nothing from the current directory.
Gate lines without an `ask` id (hand-written before this module) are not asks: ignored. A lane
archived takes its log, and its asks, out of lanes/. Every read-check-append holds one flock,
`$(octo-feather-state)/inbox.lock`: the first answer that passes wins.

A merge ask (raise_merge) is `valid_for` its PR at a head: an answer to it is refused, nothing
recorded, when the PR's head cannot be read or is no longer that head, and a list marks it `head
not checked` when the forge cannot be read, never showing it as current (director, #1672).

A notice (gate `notice`, kind notice: inbox #kinds) is an ask nobody waits on: `waits` empty,
`blocks` empty, `expected` {"choices": ["dismiss"]}; its one answer is the owner's dismiss, which
does nothing more than close it (inbox #ask-life), so its effects hold only the repository.
Raised by the command that logs what it is about, under the lock with that write (`notices`).

An answer read from the owner's words (the director's ruling, answer_ruling) is an `answered`
line with `how` "read", `by` the reader, the `words` and the reading as `answer`, written under
the lock with the notice of that reading (inbox #answering).

Interface: `asks()` (every ask on record), `waiting(asks)` (the open ones in list order),
`find(asks, id)`, `choices(ask)`, `head_moved(ask)`, `raise_question(...)`, `raise_review(...)`,
`raise_merge(...)`, `notices(lane, ...)`, `answer_words(...)`, `answer_choice(...)`,
`answer_ruling(...)` (the director's ruling read as merge), `dismiss(id)`,
`now()` (the clock ages are read against). An ask's `expected` answer is one flat form (ADR
0037): `{"words": true}` (the owner's words), `{"link": URL}` (taken on the page URL opens, as a
spec review's Accept, ADR 0021), `{"choices": [...]}` (named answers, as a merge ask's) or a
notice's `{"choices": ["dismiss"]}`; every open ask but a notice offers more info besides (inbox
#answering). Standard library only (AGENTS.md Rules, kit scripts); how a command finds this
module: scripts/correction_lanes.py.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import fcntl
import os
import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, cast

import tomllib  # stdlib since 3.11; ruff, at the 3.10 floor, sorts it as third-party
import tracker_calls
from handoff_log import encode, read_log
from lane_cli import KIT, NAME, Refuse, director_only, lanes_dir

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

LOG = ".handoffs.jsonl"
ASSETS = KIT / ".agents" / "skills" / "herdr-comms" / "assets"  # this kit's herdr-say
# A client lists approvals above questions above notices (inbox #ask).
KIND_ORDER = {"approval": 0, "question": 1, "notice": 2}
# Only the owner answers an ask (inbox #answering). This is a check on a declaration, a stopgap
# (docs/adr/0008), never proof: an agent's pane declares itself (herdr-spawn sets OCTO_FEATHER_ROLE,
# Pi sets PI_CODING_AGENT), and a process that unsets both passes. It guards an agent's mistake, as
# the up-chain guard does (ADR 0015). What proves the owner is lane 3's per-client token (inbox
# #wire-auth); nothing on the box proves it today.
AGENT_DECLARED = ("OCTO_FEATHER_ROLE", "PI_CODING_AGENT")


@dataclass(frozen=True)
class Fields:
    """An ask's fields (inbox #ask, ADR 0037), as its `raised` line holds them."""

    kind: str
    factory: str
    waits: str  # the lane whose supervisor waits; its pane is read from the lane record at a wake
    blocks: list[str]
    title: str
    why: list[str]
    evidence: list[str]
    expected: dict[str, object]
    raised_at: str
    valid_for: dict[str, object] = field(default_factory=dict)  # a merge ask's {pr, head, repo}

    def json(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "from": {"factory": self.factory, "waits": self.waits},
            "blocks": self.blocks,
            "valid_for": self.valid_for,
            "title": self.title,
            "why": self.why,
            "evidence": self.evidence,
            "expected": self.expected,
            "raised_at": self.raised_at,
        }


@dataclass(frozen=True)
class Effects:
    """What an answer's effects need, read at the raise: tracker skill, issue key, repository."""

    tracker: str
    issue: str
    repo: str


@dataclass
class Ask:
    """One ask, folded from its events: open until answered or withdrawn (inbox #ask-life)."""

    id: str
    lane: str
    gate: str
    fields: Fields
    effects: Effects
    state: str = "open"  # open, answered or withdrawn
    answer: dict[str, object] = field(default_factory=dict)


def _strs(v: object) -> list[str] | None:
    if not isinstance(v, list):
        return None
    items = cast("list[object]", v)
    strs = [x for x in items if isinstance(x, str)]
    return strs if len(strs) == len(items) else None


def _raised(d: dict[str, object]) -> tuple[Fields, Effects] | None:
    """A `raised` line's fields and effects; None when either is of another shape. A hand-written
    check, as handoff_log's: kit scripts stay stdlib-only (AGENTS.md Rules), no schema library."""
    f, e = d.get("fields"), d.get("effects")
    if not isinstance(f, dict) or not isinstance(e, dict):
        return None
    f, e = cast("dict[str, object]", f), cast("dict[str, object]", e)
    src, expected, valid = f.get("from"), f.get("expected"), f.get("valid_for", {})
    if not isinstance(src, dict) or not isinstance(expected, dict) or not isinstance(valid, dict):
        return None
    src = cast("dict[str, object]", src)
    text = [*(f.get(k) for k in ("kind", "title", "raised_at")), src.get("factory")]
    text.append(src.get("waits"))
    lists = [_strs(f.get(k)) for k in ("blocks", "why", "evidence")]
    eff = [e.get(k) for k in ("tracker", "issue", "repo")]
    strs = [x for x in (*text, *eff) if isinstance(x, str)]
    if len(strs) != len(text) + len(eff) or any(x is None for x in lists):
        return None
    kind, title, raised_at, factory, waits, tracker, issue, repo = strs
    blocks, why, evidence = cast("list[list[str]]", lists)
    fields = Fields(
        kind,
        factory,
        waits,
        blocks,
        title,
        why,
        evidence,
        cast("dict[str, object]", expected),
        raised_at,
        cast("dict[str, object]", valid),
    )
    return fields, Effects(tracker, issue, repo)


def _fold(lane: str, lines: list[dict[str, object]]) -> tuple[list[Ask], int]:
    """LANE's asks from its log LINES, in raise order, and the count of ask lines unread."""
    by: dict[str, Ask] = {}
    bad = 0
    for d in lines:
        aid, event = d.get("ask"), d.get("event")
        if d.get("kind") != "gate" or not isinstance(aid, str):
            continue  # not an ask line; a legacy gate line has no ask id
        if event == "raised" and aid not in by and (got := _raised(d)):
            by[aid] = Ask(aid, lane, str(d.get("gate")), *got)
        elif aid in by and by[aid].state == "open" and event in ("answered", "withdrawn"):
            by[aid].state, by[aid].answer = str(event), d
        elif event not in ("raised", "replied", "answered", "withdrawn") or aid not in by:
            bad += 1
    return list(by.values()), bad


def asks() -> tuple[list[Ask], list[str]]:
    """Every ask in the open lanes' logs, and a note for each log holding ask lines not read."""
    out: list[Ask] = []
    notes: list[str] = []
    for p in sorted(lanes_dir().glob(f"*{LOG}")):
        lane = p.name.removesuffix(LOG)
        try:
            lines, _ = read_log(p)
        except (OSError, ValueError) as e:
            notes.append(f"{p} unread ({e}): its asks are not shown")
            continue
        got, bad = _fold(lane, lines)
        out += got
        if bad:
            notes.append(f"{p}: {bad} ask line(s) of another shape, not read")
    return out, notes


def waiting(found: list[Ask]) -> list[Ask]:
    """The open asks in list order: approvals, questions, notices; then the one blocking more
    lanes; then the older (inbox #ask)."""
    open_ = [a for a in found if a.state == "open"]
    return sorted(
        open_,
        key=lambda a: (KIND_ORDER.get(a.fields.kind, 9), -len(a.fields.blocks), a.fields.raised_at),
    )


def find(found: list[Ask], aid: str) -> Ask:
    for a in found:
        if a.id == aid:
            return a
    msg = f"no ask {aid} on record (octo-feather-inbox list names the open ones)"
    raise Refuse(msg)


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _stamp(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


@contextlib.contextmanager
def _locked() -> Generator[None]:
    """The inbox's one lock, held around a read-check-append."""
    with (lanes_dir().parent / "inbox.lock").open("a") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        yield


def _append(lane: str, line: dict[str, object]) -> None:
    with (lanes_dir() / f"{lane}{LOG}").open("a", encoding="utf-8") as log:
        log.write(encode(line) + "\n")


def _lane_record(lane: str, nothing: str) -> dict[str, object]:
    """LANE's open record (lanes/LANE.toml); refused, saying NOTHING, when absent or unreadable."""
    p = lanes_dir() / f"{lane}.toml"
    if not NAME.fullmatch(lane) or not p.is_file():
        msg = f"no open lane {lane}: {p} is not there (see octo-feather-lane report); {nothing}"
        raise Refuse(msg)
    try:
        return tomllib.loads(p.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        msg = f"cannot read lane record {p} ({e}): fix it, then rerun; {nothing}"
        raise Refuse(msg) from e


@dataclass(frozen=True)
class Raised:
    """A raise's outcome: the ask, whether it is new (else the same one already open), and the
    pane of the supervisor who waits, as its lane record names it now."""

    ask: Ask
    new: bool
    pane: str


def raise_question(lane: str, title: str, why: list[str], evidence: list[str]) -> Raised:
    """The director's question TITLE (one line: whitespace runs made one space) in the name of
    LANE's supervisor (inbox #who-raises), raised, or the same question already open. Refused
    outside the director's pane, or for a lane with no record, nothing raised."""
    nothing = "no question raised"
    director_only("raises a question to the owner", nothing)
    rec = _lane_record(lane, nothing)
    expected: dict[str, object] = {"words": True}
    return _raise(
        lane, rec, Raise("question", "question", "director", expected, title, why, evidence)
    )


def raise_review(lane: str, link: str, title: str, why: list[str], evidence: list[str]) -> Raised:
    """The review LINK lane LANE sends up, an approval answered on the page LINK opens (inbox
    #kinds; Accept spec stays that page's button, ADR 0021), titled TITLE, raised, or the same one
    already open. Only LANE's supervisor raises it (inbox #who-raises): refused, nothing raised,
    unless HERDR_PANE_ID is the lane record's `supervisor`. That is a check on a declaration, a
    stopgap (docs/adr/0008), as director_only's: it guards an agent's mistake, a process setting
    the variable passes it."""
    nothing = "no review raised"
    if not re.fullmatch(r"https?://\S+", link):
        msg = f"the review link must be one http(s) link, not {link!r}; {nothing}"
        raise Refuse(msg)
    rec = _lane_record(lane, nothing)
    me, sup = os.environ.get("HERDR_PANE_ID", ""), rec.get("supervisor")
    if not me or me != sup:
        msg = (
            f"only lane {lane}'s supervisor raises its review link: this pane is "
            f"{me or 'unset (no HERDR_PANE_ID)'}, the lane record's supervisor is "
            f"{sup or 'unset'}; nothing recorded, {nothing}"
        )
        raise Refuse(msg)
    expected: dict[str, object] = {"link": link}
    return _raise(
        lane, rec, Raise("review", "approval", "supervisor", expected, title, why, evidence)
    )


@dataclass(frozen=True)
class Raise:
    """What a raise records: the gate, the ask's kind, who raised it, the answer expected (ADR
    0037), its title (one line: whitespace runs made one space), why and evidence."""

    gate: str
    kind: str
    by: str
    expected: dict[str, object]
    title: str
    why: list[str]
    evidence: list[str]


def _raise(lane: str, rec: dict[str, object], r: Raise) -> Raised:
    """R's ask for LANE (its open record REC) in the name of its supervisor, raised under the
    lock, or the same ask (gate, title and expected answer) already open."""
    nothing = f"no {r.gate} raised"
    got = {k: rec.get(k) for k in ("supervisor", "issue", "repository")}
    miss = [k for k, v in got.items() if not isinstance(v, str) or not v]
    if miss:
        msg = f"lane record {lane}.toml has no {', '.join(miss)} (comms #lane-record); {nothing}"
        raise Refuse(msg)
    title, pane = _one_line(r.title), str(got["supervisor"])
    effects = Effects(
        tracker_calls.tracker_skill(Refuse),
        tracker_calls.parent_key(str(got["issue"]), err=Refuse),
        str(got["repository"]),
    )
    with _locked():
        found, _ = asks()
        mine = [a for a in found if a.lane == lane]
        for a in mine:
            same = a.gate == r.gate and a.fields.title == title and a.fields.expected == r.expected
            if a.state == "open" and same:
                # the same ask raised twice is one ask (inbox #ask-life)
                return Raised(a, new=False, pane=pane)
        at = _stamp(now())
        fields = Fields(
            r.kind, effects.repo, lane, [lane], title, r.why, r.evidence, r.expected, at
        )
        aid = f"{lane}-{_taken(lane, nothing) + 1}"
        line: dict[str, object] = {"at": at, "kind": "gate", "gate": r.gate, "ask": aid}
        line |= {"event": "raised", "answer": "", "by": r.by, "fields": fields.json()}
        line["effects"] = {"tracker": effects.tracker, "issue": effects.issue, "repo": effects.repo}
        _append(lane, line)
        return Raised(Ask(aid, lane, r.gate, fields, effects), new=True, pane=pane)


@contextlib.contextmanager
def notices(lane: str, nothing: str) -> Generator[Callable[[str, list[str], list[str]], Raised]]:
    """Notices about LANE's work (inbox #kinds): LANE's open record read first, refused saying
    NOTHING when absent or naming no repository, so the caller writes nothing either; then, under
    the inbox lock, the caller writes what the notices are about and raises each with the function
    yielded, f(title, why, evidence) (title one line); the same notice still open is one."""
    rec = _lane_record(lane, nothing)
    repo = rec.get("repository")
    if not isinstance(repo, str) or not repo:
        msg = f"lane record {lane}.toml has no repository (comms #lane-record); {nothing}"
        raise Refuse(msg)

    def raise_one(title: str, why: list[str], evidence: list[str]) -> Raised:
        title = _one_line(title)
        found, _ = asks()
        for a in found:
            if (
                a.lane == lane
                and a.state == "open"
                and a.gate == "notice"
                and a.fields.title == title
            ):
                return Raised(a, new=False, pane="")
        at = _stamp(now())
        expected: dict[str, object] = {"choices": ["dismiss"]}
        fields = Fields("notice", repo, "", [], title, why, evidence, expected, at)
        aid = f"{lane}-{_taken(lane, nothing) + 1}"
        line: dict[str, object] = {"at": at, "kind": "gate", "gate": "notice", "ask": aid}
        line |= {"event": "raised", "answer": "", "by": "kit", "fields": fields.json()}
        line["effects"] = {"tracker": "", "issue": "", "repo": repo}
        _append(lane, line)
        return Raised(Ask(aid, lane, "notice", fields, Effects("", "", repo)), new=True, pane="")

    with _locked():
        yield raise_one


def _taken(lane: str, nothing: str) -> int:
    """How many ask ids LANE's log holds, read or not (an id is never reused)."""
    p = lanes_dir() / f"{lane}{LOG}"
    try:
        lines = read_log(p)[0] if p.is_file() else []
    except (OSError, ValueError) as e:
        msg = f"cannot read {p} ({e}): fix it, then rerun; {nothing}"
        raise Refuse(msg) from e
    return len(
        {d["ask"] for d in lines if d.get("kind") == "gate" and isinstance(d.get("ask"), str)}
    )


def _agent_declared() -> str:
    """The agent variable this process's environment sets (AGENT_DECLARED's check), else ""."""
    return next((f"{k}={os.environ[k]}" for k in AGENT_DECLARED if os.environ.get(k)), "")


@dataclass(frozen=True)
class Answered:
    """What an answer that passed did (inbox #answering): its comment's link, whether
    the supervisor was woken (pane) or why not, and whether the director was told or why not."""

    ask: Ask
    comment: str
    woken: str
    not_reached: str
    director: str


def _one_line(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _comment_text(a: Ask, words: str, at: dt.datetime) -> str:
    """The comment on the ask's issue, as a ruling is written (issue-lifecycle #gates-tier-ruling):
    the time, what the ask was about, the owner's words quoted line by line."""
    quoted = "\n".join(f"> {ln}".rstrip() for ln in words.splitlines())
    return (
        f"Owner answer ({at:%Y-%m-%d %H:%M} UTC, in the terminal), to ask {a.id}, the question "
        f"raised for lane {a.lane}: {a.fields.title}\n\n{quoted}\n\n"
        "Recorded with `octo-feather-inbox answer`.\n"
    )


def _comment(a: Ask, text: str) -> tuple[str, str]:
    """TEXT posted on A's issue with the tracker skill recorded at the raise: (link, "") or ("",
    why not)."""
    try:
        out = tracker_calls.tracker(
            "issue-comment",
            a.effects.issue,
            "--body-file",
            "-",
            err=Refuse,
            skill=a.effects.tracker,
            env={"GH_REPO": a.effects.repo},
            stdin=text,
        )
    except Refuse as e:
        return "", str(e)
    link = out.strip()
    if not re.fullmatch(r"https?://\S+", link):
        return "", f"issue-comment printed {out[:200]!r}, no link"
    return link, ""


def _send(pane: str, msg: str) -> str:
    """MSG to PANE with this kit's herdr-say, bounded as the post-merge routine's sends
    (post_merge._say); "" when delivered, else why not."""
    import post_merge  # noqa: PLC0415 (heavy: only an answer that passed sends)

    path = os.environ.get("PATH", "")
    if not path.startswith(f"{ASSETS}{os.pathsep}"):
        os.environ["PATH"] = f"{ASSETS}{os.pathsep}{path}"
    try:
        p = post_merge._say(pane, msg)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage] (reused)
    except FileNotFoundError:
        return "herdr-say not found"
    if p is None:
        return f"herdr-say gave no answer within {post_merge.TELL_BOUND + post_merge.TELL_GRACE}s"
    if p.returncode:
        said = (p.stderr or p.stdout).strip().splitlines()
        return said[-1][:300] if said else f"herdr-say exit {p.returncode}"
    return ""


def _supervisor(lane: str) -> tuple[str, str]:
    """LANE's supervisor pane, read from its record now (it moves on a resume): (pane, "") or
    ("", why none)."""
    try:
        pane = _lane_record(lane, "not woken").get("supervisor")
    except Refuse as e:
        return "", str(e)
    if isinstance(pane, str) and pane:
        return pane, ""
    return "", f"lane {lane} names no supervisor"


def _director() -> tuple[str, str]:
    """The director's pane (director.toml): (pane, "") or ("", why none)."""
    p = lanes_dir().parent / "director.toml"
    try:
        pane = tomllib.loads(p.read_text(encoding="utf-8")).get("pane")
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        return "", f"{p} unread ({type(e).__name__})"
    return (pane, "") if isinstance(pane, str) and pane else ("", f"{p} names no pane")


def answer_words(aid: str, words: str) -> Answered:
    """The owner's WORDS as the answer to question AID (inbox #answering): refused from an agent's
    pane, once AID is not open, or when the comment fails, nothing recorded. Else, under the lock,
    the comment posted and the answer recorded; then the supervisor woken and the director told,
    one fixed line each."""
    _owner_only(aid)
    with _locked():
        a = _still_open(aid)
        if a.gate != "question":
            msg = f"ask {aid} is a {a.gate} ask, answered by name, not in words; nothing recorded"
            raise Refuse(msg)
        at = now()
        link, why = _comment(a, _comment_text(a, words, at))
        if why:  # the answer's one fixed thing (inbox #answering) holds the comment, or nothing
            msg = (
                f"the comment on issue {a.effects.issue} failed ({why}); ask {aid} is still open, "
                "nothing recorded"
            )
            raise Refuse(msg)
        line: dict[str, object] = {"at": _stamp(at), "kind": "gate", "gate": a.gate, "ask": aid}
        line |= {"event": "answered", "answer": words, "by": "owner", "via": "terminal"}
        line |= {"how": "words", "comment": link}
        _append(a.lane, line)
        a.state, a.answer = "answered", line
    pane, not_reached = _supervisor(a.lane)
    wake = (
        f"inbox: the owner answered ask {aid} ({a.fields.kind}: {_one_line(a.fields.title)}) in "
        f'words: "{_one_line(words)}"; check the live state before acting on it; the whole ask: '
        f"octo-feather-inbox show {aid}"
    )
    not_reached = not_reached or _send(pane, wake)
    woke = "woken" if not not_reached else f"not reached ({not_reached})"
    director, told = _director()
    line_d = (
        f"inbox: the owner answered ask {aid}, the question for lane {a.lane}; supervisor {woke}"
    )
    told = told or _send(director, line_d)
    return Answered(a, link, "" if not_reached else pane, not_reached, told)


def _owner_only(aid: str) -> None:
    """Refused when this pane declares an agent (AGENT_DECLARED), naming ask AID's state."""
    a = find(asks()[0], aid)
    who = _agent_declared()
    if who:
        msg = (
            f"only the owner answers an ask: this pane declares an agent ({who}); ask {aid} is "
            f"{'still open' if a.state == 'open' else a.state}, nothing recorded"
        )
        raise Refuse(msg)


def _still_open(aid: str) -> Ask:
    """Ask AID read again under the lock; refused, showing the answer on record, once not open."""
    a = find(asks()[0], aid)
    if a.state != "open":
        said = _one_line(str(a.answer.get("answer") or a.answer.get("reason") or ""))
        msg = f"ask {aid} is {a.state} already ({a.answer.get('at')}: {said}); nothing recorded"
        raise Refuse(msg)
    return a


@dataclass(frozen=True)
class Valid:
    """What a merge ask is valid for: PR at HEAD (full sha) in REPO."""

    pr: int
    head: str
    repo: str


def _valid(a: Ask) -> Valid | None:
    v = a.fields.valid_for
    pr, head, repo = v.get("pr"), v.get("head"), v.get("repo")
    if isinstance(pr, int) and isinstance(head, str) and isinstance(repo, str):
        return Valid(pr, head, repo)
    return None


def head_moved(a: Ask) -> str:
    """For an ask valid for a PR at a head: "" when the PR is still at that head, else what a client
    marks instead of showing it as current: `head not checked (<why>)` with the forge unread, or
    `head moved since the ask (now <sha12>)`. "" for an ask valid for no head."""
    v = _valid(a)
    if v is None:
        return ""
    try:
        now_at = str(tracker_calls.pr_view(v.pr, "headRefOid", v.repo, err=Refuse)["headRefOid"])
    except Refuse as e:
        return f"head not checked ({_one_line(str(e))[:200]})"
    if now_at.lower() != v.head.lower():
        return f"head moved since the ask (now {now_at[:12]})"
    return ""


def raise_merge(pr: int, head: str, why: list[str], evidence: list[str], deny: list[str]) -> Raised:
    """The merge ask of PR at HEAD (full sha), sorted to tier 3 for the reasons WHY, raised in the
    name of the supervisor of the open lane whose record has `pr = PR` (inbox #kinds, #who-raises),
    or the same ask (PR and head) already open. EVIDENCE: links, or paths in the PR's repo read at
    HEAD (made links); the PR's own link goes first. DENY: each spec call the owner may deny.
    Refused, nothing raised, with no such lane or one lacking supervisor, issue or repository."""
    import post_merge  # noqa: PLC0415 (heavy: only a passing tier 3 merge ask raises)

    nothing = "no ask raised"
    lane, rec = post_merge.merge_lane(pr, nothing)
    got = {k: rec.get(k) for k in ("supervisor", "issue", "repository")}
    miss = [k for k, v in got.items() if not isinstance(v, str) or not v]
    if miss:
        msg = f"lane record {lane}.toml has no {', '.join(miss)} (comms #lane-record); {nothing}"
        raise Refuse(msg)
    repo, pane = str(got["repository"]), str(got["supervisor"])
    effects = Effects(
        tracker_calls.tracker_skill(Refuse),
        tracker_calls.parent_key(str(got["issue"]), err=Refuse),
        repo,
    )
    web = f"https://github.com/{repo}"
    links = [f"{web}/pull/{pr}"]
    links += [e if re.match(r"https?://", e) else f"{web}/blob/{head}/{e}" for e in evidence]
    goal = rec.get("goal")
    title = _one_line(f"merge PR #{pr}: {goal if isinstance(goal, str) and goal else lane}")
    choices = ["merge", "send back", "more info", *(f"deny {d}" for d in deny)]
    with _locked():
        for a in asks()[0]:
            v = _valid(a)
            if a.lane == lane and a.state == "open" and v and (v.pr, v.head) == (pr, head):
                return Raised(a, new=False, pane=pane)  # the same ask raised twice is one ask
        at = _stamp(now())
        fields = Fields(
            "approval",
            repo,
            lane,
            [lane],
            title,
            why,
            links,
            {"choices": choices},
            at,
            {"pr": pr, "head": head, "repo": repo},
        )
        aid = f"{lane}-{_taken(lane, nothing) + 1}"
        line: dict[str, object] = {"at": at, "kind": "gate", "gate": "merge", "ask": aid}
        line |= {"event": "raised", "answer": "", "by": "kit", "fields": fields.json()}
        line["effects"] = {"tracker": effects.tracker, "issue": effects.issue, "repo": effects.repo}
        _append(lane, line)
        return Raised(Ask(aid, lane, "merge", fields, effects), new=True, pane=pane)


def choices(a: Ask) -> list[str]:
    """The answers A offers by name (its expected answer's choices); [] when answered in words."""
    return _strs(a.fields.expected.get("choices")) or []


# The offered answers this inbox takes by name; more info and deny come with their own effects.
TAKEN = ("merge", "send back")


def answer_choice(aid: str, choice: str) -> Answered:
    """The owner's CHOICE, one of the answers ask AID offers (inbox #answering): refused, nothing
    recorded, from an agent's pane, once AID is not open, for a choice it does not offer or this
    inbox does not take (TAKEN), when its PR's head cannot be read or moved since the ask, or when
    the comment fails. Else, under the lock, the comment posted on the lane's issue and the answer
    recorded; then the supervisor woken and the director told, one fixed line each."""
    _owner_only(aid)
    with _locked():
        a = _still_open(aid)
        if a.gate == "notice":
            msg = f"{aid} is a notice: octo-feather-inbox dismiss {aid}; nothing recorded"
            raise Refuse(msg)
        offered = choices(a)
        if choice not in offered and choice.replace("-", " ") in offered:
            choice = choice.replace("-", " ")  # send-back, more-info: one shell word
        if choice not in offered:
            msg = f"ask {aid} offers {', '.join(offered) or 'no choice'}, not {choice!r}"
            msg += "; nothing recorded"
            raise Refuse(msg)
        if choice not in TAKEN:
            msg = f"{choice} is not taken by this inbox yet: answer {' or '.join(TAKEN)}"
            msg += f"; ask {aid} is still open, nothing recorded"
            raise Refuse(msg)
        v = _valid(a)
        if v is None:
            msg = f"ask {aid} names no PR and head it is valid for; nothing recorded"
            raise Refuse(msg)
        moved = head_moved(a)
        if moved:  # the answer checks the head itself (inbox #answering)
            msg = f"PR #{v.pr}: {moved}, asked at {v.head[:12]}; ask {aid} is still open"
            msg += ", nothing recorded"
            raise Refuse(msg)
        at = now()
        link, why = _comment(a, _choice_text(a, v, choice, at))
        if why:  # the answer's one fixed thing (inbox #answering) holds the comment, or nothing
            msg = f"the comment on issue {a.effects.issue} failed ({why}); ask {aid} is still open"
            msg += ", nothing recorded"
            raise Refuse(msg)
        line: dict[str, object] = {"at": _stamp(at), "kind": "gate", "gate": a.gate, "ask": aid}
        line |= {"event": "answered", "answer": choice, "by": "owner", "via": "terminal"}
        line |= {"how": "picked", "pr": v.pr, "head": v.head, "comment": link}
        _append(a.lane, line)
        a.state, a.answer = "answered", line
    pane, not_reached = _supervisor(a.lane)
    wake = (
        f"inbox: the owner answered ask {aid} ({a.fields.kind}: {a.fields.title}): {choice}, for "
        f"PR #{v.pr} at head {v.head}; check the live state before acting on it (merge still asks "
        f"before it merges); the whole ask: octo-feather-inbox show {aid}"
    )
    not_reached = not_reached or _send(pane, wake)
    woke = "woken" if not not_reached else f"not reached ({not_reached})"
    director, told = _director()
    line_d = (
        f"inbox: the owner answered {choice} on PR #{v.pr} at head {v.head[:12]} (ask {aid}, lane "
        f"{a.lane}); supervisor {woke}"
    )
    told = told or _send(director, line_d)
    return Answered(a, link, "" if not_reached else pane, not_reached, told)


@dataclass(frozen=True)
class Ruled:
    """What a ruling's record did to the inbox: the ask it answered and the notice of the reading,
    or why no ask was answered (`none`); the supervisor woken (pane) or why not."""

    ask: Ask | None
    notice: Ask | None
    none: str
    woken: str = ""
    not_reached: str = ""


def answer_ruling(pr: int, head: str, pr_head: str, words: str, comment: str) -> Ruled:
    """The owner's WORDS, said in the director's pane and posted by the director's ruling as
    COMMENT, on PR at HEAD (full sha; PR_HEAD the PR's head as the ruling read it), read by the
    director as merge (inbox #answering, #ask-life; issue-lifecycle #gates-tier-ruling). Only when
    exactly one open merge ask matches PR and HEAD (tracker_calls.head_matches), and the PR is
    still at its head: under the lock, that ask answered (merge, how `read`, by the director,
    COMMENT its comment: no second one), a notice quoting the words and naming merge as the
    director's reading raised, then its supervisor woken with one fixed line. Else nothing is
    recorded and `none` says why: no guessing (the director, #1672). The caller (octo-feather-lane
    ruling) has checked the director's pane and that HEAD is on PR; the director, who ran it, is
    told by its output."""

    def match(found: list[Ask]) -> tuple[Ask | None, str]:
        hits = [
            a
            for a in found
            if a.gate == "merge"
            and a.state == "open"
            and (v := _valid(a))
            and v.pr == pr
            and tracker_calls.head_matches(v.head, head)
        ]
        if len(hits) != 1:
            some = f"{len(hits)} open merge asks ({', '.join(a.id for a in hits)})" if hits else ""
            return None, f"{some or 'no open merge ask'} for PR #{pr} at head {head[:12]}"
        if not tracker_calls.head_matches(head, pr_head):
            return None, f"PR #{pr}'s head moved since ask {hits[0].id} (now {pr_head[:12]})"
        return hits[0], ""

    a, none = match(asks()[0])
    if a is None:
        return Ruled(None, None, none)
    with notices(a.lane, "no ask answered") as raise_notice:
        a, none = match(asks()[0])  # again under the lock: the first answer wins
        if a is None:
            return Ruled(None, None, none)
        line: dict[str, object] = {"at": _stamp(now()), "kind": "gate", "gate": a.gate}
        line |= {"ask": a.id, "event": "answered", "answer": "merge", "by": "director"}
        line |= {"via": "director's pane", "how": "read", "words": words, "pr": pr}
        line |= {"head": head, "comment": comment}
        _append(a.lane, line)
        a.state, a.answer = "answered", line
        title = (
            f"the owner's words \"{_one_line(words)}\", said in the director's pane, read by the "
            f"director as merge (PR #{pr} at head {head[:12]}, ask {a.id})"
        )
        why = ["recorded by the director with octo-feather-lane ruling (issue-lifecycle ruling)"]
        notice = raise_notice(title, why, [comment]).ask
    pane, not_reached = _supervisor(a.lane)
    wake = (
        f"inbox: ask {a.id} ({a.fields.kind}: {a.fields.title}) answered by the owner's words in "
        f'the director\'s pane, read by the director as merge: "{_one_line(words)}", for PR #{pr} '
        f"at head {head}; check the live state before acting on it (merge still asks before it "
        f"merges); the whole ask: octo-feather-inbox show {a.id}"
    )
    not_reached = not_reached or _send(pane, wake)
    return Ruled(a, notice, "", "" if not_reached else pane, not_reached)


def _choice_text(a: Ask, v: Valid, choice: str, at: dt.datetime) -> str:
    """The comment on a merge ask's issue, as a ruling is written (issue-lifecycle
    #gates-tier-ruling): the time, the PR and the full head the answer holds for, the answer
    quoted."""
    return (
        f"Owner answer ({at:%Y-%m-%d %H:%M} UTC, in the terminal), to ask {a.id}, the merge ask of "
        f"lane {a.lane}, on PR #{v.pr} (https://github.com/{v.repo}/pull/{v.pr}) at head "
        f"{v.head}:\n\n> {choice}\n\nRecorded with `octo-feather-inbox answer`.\n"
    )


def dismiss(aid: str) -> Ask:
    """The owner's dismiss of notice AID, its one answer (inbox #ask-life): refused from an agent's
    pane, for an ask that is no notice, or once AID is not open, nothing recorded. Else, under the
    lock, recorded, and the notice leaves the list; nobody waits on it, so nothing else is done."""
    a = find(asks()[0], aid)
    who = _agent_declared()
    if who:
        msg = (
            f"only the owner dismisses a notice: this pane declares an agent ({who}); {aid} is "
            f"{'still open' if a.state == 'open' else a.state}, nothing recorded"
        )
        raise Refuse(msg)
    with _locked():
        a = find(asks()[0], aid)
        if a.gate != "notice":
            msg = (
                f"ask {aid} is a {a.fields.kind}, not a notice: it is answered, not dismissed "
                f"(octo-feather-inbox show {aid}); nothing recorded"
            )
            raise Refuse(msg)
        if a.state != "open":
            msg = f"notice {aid} is dismissed already ({a.answer.get('at')}); nothing recorded"
            raise Refuse(msg)
        line: dict[str, object] = {"at": _stamp(now()), "kind": "gate", "gate": a.gate, "ask": aid}
        line |= {"event": "answered", "answer": "dismiss", "by": "owner", "via": "terminal"}
        line["how"] = "dismissed"
        _append(a.lane, line)
        a.state, a.answer = "answered", line
    return a
