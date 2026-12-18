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

What an open merge or call ask was asked about is checked live by one check (_subject), which
every owner-facing entry point passes before it shows or records anything (_holds: answer,
words, more info, show, read, explain, reply, the director's ruling; the list reads its mark; a
takeover its replacement): unread, a list marks the ask `<subject> not checked (<why>)`, never
showing it as current, and every other entry point is refused, nothing recorded (director,
#1672); moved, the ask is withdrawn as soon as found (inbox #ask-life), so a list leaves it out
and every other entry point is refused, naming what moved and where a fresh ask comes from
(owner ruling 2026-12-07, #1586: a precondition before recovery machinery).

A merge ask (raise_merge) is `valid_for` its PR at a head, checked against the PR's head now:
moved, withdrawn, reason `head moved`; the fresh ask is merge-ask's, rerun. A merge ask raised
first checks the lane's open merge asks by that check, so one at another head of the PR is
withdrawn, `head moved`: one open ask per PR. It offers deny for each spec call in it the owner
has not answered on the call's own ask, and takes over each such ask still open whose subject key
is that call's at its head: withdrawn, reason `taken over by the merge ask <id>`
(issue-lifecycle #gates-call-decision). An open call ask of the lane whose key is no call's at
the head (another version, or the head's text unread) refuses the merge ask before anything is
written (CallAskOpen; owner ruling 2026-12-07, #1586). Withdrawing is a `withdrawn` line, `by`
kit, with its `reason` (`withdraw(id, reason)`); a withdrawn ask never opens again.

A notice (gate `notice`, kind notice: inbox #kinds) is an ask nobody waits on: `waits` empty,
`blocks` empty, `expected` {"choices": ["dismiss"]}; its one answer is the owner's dismiss, which
does nothing more than close it (inbox #ask-life), so its effects hold only the repository.
Raised by the command that logs what it is about, under the lock with that write (`notices`).
A notice about no lane's work, the day's merge digest (inbox #kinds), is lane-less: its lines go to
the director log, `$(octo-feather-state)/director.handoffs.jsonl` (correction_lanes.DIRECTOR_LOG),
read here as the log of lane DIRECTOR, its ids `director-<n>` (`director_notices`); the same
record and lines as a lane's, so a lane named `director` would share it.

A call ask (gate `call`, kind approval: inbox #kind-call-weakens) is raised the same way, by the
call logger with the call (`notices`, its raiser's `call`): a spec call that adds or weakens and
links no ruling of the owner, offering approve, deny and more info. Its lane's supervisor waits
on it, and it blocks nothing: the lane keeps working (issue-lifecycle #gates-call-decision). It is
`valid_for` that call (its identity: the complete call as logged, why and evidence included), in
the spec at an absolute path, its anchors' text there read at the raise (spec_anchors: their
content, and their words as `show` prints them), and the lane's repository. Checked by the one
check (_subject, _call_subject): the call gone from its log as asked, it is withdrawn, reason
`changed` (the call as logged anew has its own ask, the call logger's); the text changed, one
ask for the call as it now reads is raised and the old one withdrawn, reason `changed` (inbox
#ask-life), so a list shows only the new one and every other entry point on the old one is
refused naming the new one. Its approve or deny
(_record_call) also finds the call's line in the call log as asked (octo-feather-spec-status,
asked_call): the comment names the call as logged, and an approval is linked from that line as its
ruling (link_ruling), the owner's ruling for the call as logged (issue-lifecycle
#gates-tier-ruling).

Messages on an open ask (inbox #ask-life, #answering; issue 1676) are `replied` lines, each with
`by` (owner or supervisor), `how` and `says` (the text). The owner's `more info` (words optional)
leaves the ask waiting for its supervisor's explanation; the owner's `words` on an ask that is no
question (words picking none of its answers) leave it waiting for the reading; the supervisor's
`explanation` or `reply` ends that wait, and the ask offers its answers again (Ask.waiting_for).
The owner's message wakes the supervisor; it is no answer, so no comment and no director line.
Words read as an offered answer are an `answered` line, `how` read, `by` the reader, the `words`
and the reading as `answer`, written under the lock with the notice quoting the words and naming
the reading (inbox #answering). Read by the supervisor who waits (`read`): the effects of the
owner's pick, on a merge ask (its deny of a call too) and a call ask alike (_record: what it was
asked about checked, the comment, an approval's ruling linked; the director's line), but the wake
(the reader is who waits). Read by the director (the ruling it posted, answer_ruling): that
ruling is the comment, and the supervisor is woken. Only the waiting lane's supervisor explains,
reads or replies: HERDR_PANE_ID its lane record's `supervisor`, a check on a declaration as
raise_review's.

The director is told of each new call or merge ask (TELLS), a replacement and a takeover's merge
ask included, in one fixed line once the lock it was raised under is released (_locked,
_tell_raised; inbox #raise-director-told): the kit tells it, so nobody carries the ask up. TOLD
keeps each telling's result for the command to name one that failed.

Interface: `asks()` (every ask on record), `waiting(asks)` (the open ones in list order),
`find(asks, id)`, `current(id, ...)` (an ask as show prints it, checked first), `choices(ask)`,
`raise_question(...)`, `raise_review(...)`,
`raise_merge(...)`, `notices(lane, ...)` (call asks too: `Call`), `director_notices(...)`,
`listed()` (the open asks each checked, as a list shows them), `about(ask)` (what an ask was asked
about), `answer_words(...)`, `answer_choice(...)`,
`answer_ruling(...)` (the director's ruling read as merge), `merge_answers(lane, pr)` (the
answers merge the merge command proves a tier 3 merge by), `call_approval(comment, key)` (the
owner's approve merge-ask lowers a call's tier by), `subject_key(...)` and `key_of(ask)` (the one
comparison of what an ask is about), `bound_lane(pr, repo)` (a merge ask's lane, in its
repository), `dismiss(id)`,
`more_info(id, words)`, `explain(id, text)`, `reply(id, text)`, `read(id, answer)`, `now()` (the
clock ages are read against). An ask's `expected` answer is one flat form (ADR 0037):
`{"words": true}` (the owner's words), `{"link": URL}` (taken on the page URL opens, as a spec
review's Accept, ADR 0021), `{"choices": [...]}` (named answers, as a merge ask's) or a
notice's `{"choices": ["dismiss"]}`; every open ask but a notice offers more info besides (inbox
#answering). Standard library only (AGENTS.md Rules, kit scripts); how a command finds this
module: scripts/correction_lanes.py.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import fcntl
import json
import os
import re
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

import tomllib  # stdlib since 3.11; ruff, at the 3.10 floor, sorts it as third-party
import tracker_calls
from correction_lanes import DIRECTOR_LOG
from handoff_log import encode, read_log
from lane_cli import KIT, NAME, SPEC_PR, Refuse, SpecPr, SpecPrs, director_only, gh, lanes_dir

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

LOG = ".handoffs.jsonl"
DIRECTOR = "director"  # the lane name lane-less asks are read under: their log is the director log
ASSETS = KIT / ".agents" / "skills" / "herdr-comms" / "assets"  # this kit's herdr-say
# A client lists approvals above questions above notices (inbox #ask).
KIND_ORDER = {"approval": 0, "question": 1, "notice": 2}
# What a call ask offers (inbox #kind-call-weakens).
CALL_CHOICES = ["approve", "deny", "more info"]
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
    # a merge ask's {pr, head, repo}; a call ask's {call, spec, anchors, text, words, repo}
    valid_for: dict[str, object] = field(default_factory=dict)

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
    """What an answer's effects need, read at the raise: tracker skill, issue key, repository. A
    spec PR's merge ask (no tracker issue, #1614) has tracker "" and its PR number as issue: its
    comments go on the PR itself through gh (_comment), whatever the target's tracker."""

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
    replies: list[dict[str, object]] = field(default_factory=list)  # its `replied` lines, in order

    def waiting_for(self) -> str:
        """What this open ask waits for after its last message (inbox #ask-life): "explanation"
        after the owner's more info, "reading" after the owner's words, else ""."""
        last = self.replies[-1] if self.replies and self.state == "open" else {}
        if last.get("by") != "owner":
            return ""
        return {"more info": "explanation", "words": "reading"}.get(str(last.get("how")), "")


@dataclass(frozen=True)
class Key:
    """An ask's subject key (subject_key): what makes two asks one, an answer hold, a takeover
    or a ruling match and a tier lower. REPO the effective repository (owner/name, lowercased:
    GitHub's case is not significant), LANE, GATE (merge or call); WHERE and WHAT the subject (a
    merge ask's PR and nothing; a call ask's spec file name and complete call as logged, JSON);
    AT the version it holds for (a merge ask's full head, lowercased; a call ask's anchors' text,
    JSON)."""

    repo: str
    lane: str
    gate: str
    where: str
    what: str
    at: str


def subject_key(  # noqa: PLR0913, PLR0917  the key's parts
    repo: str, lane: str, gate: str, where: object, what: object, at: object
) -> Key:
    """The one subject key every raise, dedup, list check, answer, read, takeover, ruling, merge
    read and tier lookup compares (Key): a merge ask's (repo, lane, "merge", PR, None, head), a
    call ask's (repo, lane, "call", spec file name, the call, its anchors' text). The call as
    logged (octo-feather-spec-status, as_logged: its ruling and denial dropped) and a head
    lowercased here, so no caller normalizes."""
    if gate == "call" and isinstance(what, dict):
        what = json.loads(_spec_status().as_logged(cast("dict[str, object]", what)))
    if gate == "merge" and isinstance(at, str):
        at = at.lower()
    return Key(
        repo.lower(),
        lane,
        gate,
        json.dumps(where, sort_keys=True),
        json.dumps(what, sort_keys=True),
        json.dumps(at, sort_keys=True),
    )


def key_of(a: Ask) -> Key | None:
    """Ask A's subject key as raised: None for an ask with no subject (a question, review or
    notice), one whose record names none, or one bound to two repositories (its valid_for's
    and its effects' differ): no key matches it, so nothing is answered, taken over or counted
    on it."""
    v = a.fields.valid_for
    repo = v.get("repo")
    if not isinstance(repo, str) or repo.lower() != a.effects.repo.lower():
        return None
    if a.gate == "merge" and (m := _valid(a)):
        return subject_key(repo, a.lane, a.gate, m.pr, None, m.head)
    spec, call, text = v.get("spec"), v.get("call"), v.get("text")
    if a.gate == "call" and isinstance(spec, str) and isinstance(call, dict):
        return subject_key(repo, a.lane, a.gate, Path(spec).name, cast("object", call), text)
    return None


def call_anchors(call: dict[str, object]) -> list[str]:
    """The ids a call ask holds the text of: the call's anchors, then its criteria, once each."""
    ids = [*(_strs(call.get("anchors")) or []), *(_strs(call.get("criteria")) or [])]
    return list(dict.fromkeys(ids))


def call_text(html: str, call: dict[str, object]) -> dict[str, str]:
    """Each of CALL's anchors' (call_anchors) content in spec HTML (spec_anchors; "" for one not
    there): a call ask's version, at the raise and at a PR's head alike."""
    from spec_anchors import anchors_words  # noqa: PLC0415 (only a call ask reads a spec)

    now_at = anchors_words(html)[0]
    return {k: now_at.get(k, "") for k in call_anchors(call)}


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
        elif aid in by and by[aid].state == "open" and event == "replied":
            by[aid].replies.append(d)
        elif event not in ("raised", "replied", "answered", "withdrawn") or aid not in by:
            bad += 1
    return list(by.values()), bad


def asks() -> tuple[list[Ask], list[str]]:
    """Every ask in the open lanes' logs, and a note for each log holding ask lines not read."""
    out: list[Ask] = []
    notes: list[str] = []
    logs = [(p, p.name.removesuffix(LOG)) for p in sorted(lanes_dir().glob(f"*{LOG}"))]
    if _log(DIRECTOR).is_file():
        logs.append((_log(DIRECTOR), DIRECTOR))
    for p, lane in logs:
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


# The asks raised under the lock that the director is told of once it is released (_locked), and
# what each telling gave, by ask id: "" told, else why not (inbox #raise-director-told).
_UNTOLD: list[Ask] = []
TOLD: dict[str, str] = {}
TELLS = ("call", "merge")  # the gates told at the raise: the approvals the kit raises itself


@contextlib.contextmanager
def _locked() -> Generator[None]:
    """The inbox's one lock, held around a read-check-append; once released, the director told
    of each ask raised under it still open (_tell_raised)."""
    lanes_dir().parent.mkdir(parents=True, exist_ok=True)  # a factory with no state yet
    try:
        with (lanes_dir().parent / "inbox.lock").open("a") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            yield
    finally:
        _tell_raised()


def _tell_raised() -> None:
    """The director told one fixed line per new ask of TELLS raised under the lock just released
    and still open, outside the lock (inbox #raise-director-told): the kit tells it, so nobody
    carries the ask up; TOLD keeps each result."""
    raised, _UNTOLD[:] = list(_UNTOLD), []
    for a in raised:
        if a.state != "open":
            continue
        director, why = _director()
        line = (
            f"inbox: ask {a.id} raised in the owner's inbox for lane {a.lane} ({a.gate} "
            f"{a.fields.kind}): {_one_line(a.fields.title)}; the owner answers it, nothing to relay"
        )
        TOLD[a.id] = why or _send(director, line)


def _log(lane: str) -> Path:
    """LANE's hand-off log; DIRECTOR's, the director log (lane-less asks)."""
    return lanes_dir().parent / DIRECTOR_LOG if lane == DIRECTOR else lanes_dir() / f"{lane}{LOG}"


def _append(lane: str, line: dict[str, object]) -> None:
    with _log(lane).open("a", encoding="utf-8") as log:
        log.write(encode(line) + "\n")


def _lane_record(lane: str, nothing: str) -> dict[str, object]:
    """LANE's open record (lanes/LANE.toml); refused, saying NOTHING, when absent or unreadable."""
    p = lanes_dir() / f"{lane}.toml"
    if NAME.fullmatch(lane) and not p.is_file() and lane.startswith(SPEC_PR):
        spec = SpecPrs(lanes_dir().parent, Refuse).open_named(lane)  # a spec PR's record (#1614)
        if spec is not None:
            return dict(asdict(spec))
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
    effects = _effects(lane, rec, nothing)
    title, pane = _one_line(r.title), str(rec["supervisor"])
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
        return Raised(
            _raise_line(lane, r.gate, fields, effects, nothing, r.by), new=True, pane=pane
        )


class Raiser(Protocol):
    """notices' raiser: a notice, or with CALL a call ask."""

    def __call__(
        self, title: str, why: list[str], evidence: list[str], call: Call | None = None
    ) -> Raised: ...


@dataclass(frozen=True)
class Call:
    """What a call ask is about: the CALL (its identity), in the spec at absolute path SPEC, on
    the ANCHORS whose text it is valid for."""

    call: dict[str, object]
    spec: str
    anchors: list[str]


def _effects(lane: str, rec: dict[str, object], nothing: str) -> Effects:
    """What an answer's effects need, from LANE's open record REC (and this checkout's tracker
    skill); refused, saying NOTHING, when it lacks supervisor, issue or repository."""
    got = {k: rec.get(k) for k in ("supervisor", "issue", "repository")}
    miss = [k for k, v in got.items() if not isinstance(v, str) or not v]
    if miss:
        msg = f"lane record {lane}.toml has no {', '.join(miss)} (comms #lane-record); {nothing}"
        raise Refuse(msg)
    return Effects(
        tracker_calls.tracker_skill(Refuse),
        tracker_calls.parent_key(str(got["issue"]), err=Refuse),
        str(got["repository"]),
    )


def _call_text(spec: str, anchors: list[str]) -> tuple[dict[str, str] | None, dict[str, str], str]:
    """Each of ANCHORS' text in SPEC now, its content and its words as a reader sees them
    (spec_anchors, one pass; "" for one not there): (text, words, ""), or (None, {}, why
    unread)."""
    from spec_anchors import anchors_words  # noqa: PLC0415 (only a call ask reads a spec)

    try:
        now_at, said = anchors_words(Path(spec).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as e:
        return None, {}, f"{spec} unread ({type(e).__name__})"
    return {k: now_at.get(k, "") for k in anchors}, {k: said.get(k, "") for k in anchors}, ""


def _raise_line(  # noqa: PLR0913, PLR0917  the raised line's parts
    lane: str, gate: str, fields: Fields, effects: Effects, nothing: str, by: str = "kit"
) -> Ask:
    """LANE's ask of GATE with FIELDS and EFFECTS raised by BY (the kit's unless named): every
    raise's one encoder, the director told of a gate of TELLS (_tell_raised); the caller holds
    the lock."""
    aid = f"{lane}-{_taken(lane, nothing) + 1}"
    line: dict[str, object] = {"at": fields.raised_at, "kind": "gate", "gate": gate, "ask": aid}
    line |= {"event": "raised", "answer": "", "by": by, "fields": fields.json()}
    line["effects"] = {"tracker": effects.tracker, "issue": effects.issue, "repo": effects.repo}
    _append(lane, line)
    a = Ask(aid, lane, gate, fields, effects)
    if gate in TELLS:
        _UNTOLD.append(a)
    return a


def _raise_call(lane: str, effects: Effects, r: Raise, c: Call, nothing: str) -> Raised:
    """The call ask R about C for LANE, raised (the caller holds the lock), or the one open for
    that call; refused, saying NOTHING, when C's spec cannot be read."""
    text, words, why = _call_text(c.spec, c.anchors)
    if text is None:
        msg = f"{why}; {nothing}"
        raise Refuse(msg)
    key = subject_key(effects.repo, lane, "call", Path(c.spec).name, c.call, text)
    for a in asks()[0]:
        if a.state == "open" and key_of(a) == key:
            return Raised(a, new=False, pane="")  # the same ask raised twice is one ask
    valid: dict[str, object] = {"call": c.call, "spec": c.spec, "anchors": c.anchors}
    valid |= {"text": text, "words": words, "repo": effects.repo}
    expected: dict[str, object] = {"choices": CALL_CHOICES}
    fields = Fields(  # its supervisor waits; it blocks nothing: the lane keeps working
        r.kind,
        effects.repo,
        lane,
        [],
        r.title,
        r.why,
        r.evidence,
        expected,
        _stamp(now()),
        valid,
    )
    return Raised(_raise_line(lane, r.gate, fields, effects, nothing), new=True, pane="")


def _call_subject(a: Ask, then: Key) -> tuple[str, Ask | None]:
    """_subject's check of open call ask A, its subject key THEN: "" when its call log still
    holds its call as asked (octo-feather-spec-status, asked_call: the complete call) and its
    anchors read as at the raise; `call not checked (<why>)` with the log or spec unread, A left
    open; the call gone from its log as asked, A withdrawn, reason `changed`, and `call changed
    since the ask (<why>)`; else one ask for the call as it now reads raised (returned), A
    withdrawn, reason `changed`, and `call changed since the ask (now ask <id>)`."""
    v = a.fields.valid_for
    spec, anchors, about = v.get("spec"), _strs(v.get("anchors")), v.get("call")
    if not isinstance(spec, str) or anchors is None:
        return "call not checked (its ask names no spec text)", None
    ss = _spec_status()
    try:
        ss.asked_call(
            Path(spec), cast("dict[str, object]", about if isinstance(about, dict) else {})
        )
    except ss.CallRefusedError as e:
        _withdraw(a, "changed")
        return f"call changed since the ask ({e})", None
    except (OSError, UnicodeDecodeError) as e:
        return f"call not checked (its call log unread: {type(e).__name__})", None
    text, words, why = _call_text(spec, anchors)
    if text is None:
        return f"call not checked ({why})", None
    if subject_key(then.repo, a.lane, a.gate, Path(spec).name, cast("object", about), text) == then:
        return "", None
    f = a.fields
    fields = Fields(
        f.kind,
        f.factory,
        f.waits,
        f.blocks,
        f.title,
        f.why,
        f.evidence,
        f.expected,
        _stamp(now()),
        v | {"text": text, "words": words},
    )
    new = _raise_line(a.lane, a.gate, fields, a.effects, "the call's ask not replaced")
    _withdraw(a, "changed", replaced_by=new.id)
    return f"call changed since the ask (now ask {new.id})", new


@contextlib.contextmanager
def notices(lane: str, nothing: str) -> Generator[Raiser]:
    """Notices about LANE's work (inbox #kinds): LANE's open record read first, refused saying
    NOTHING when absent or naming no repository, so the caller writes nothing either; then, under
    the inbox lock, the caller writes what the notices are about and raises each with the function
    yielded, f(title, why, evidence) (title one line); the same notice still open is one. A call
    ask is raised with f(title, why, evidence, call): its first one reads what its answer's effects
    need (_effects), refused saying NOTHING, before it writes, when the record lacks them; so a
    caller raising one raises it before what it writes."""
    rec = _lane_record(lane, nothing)
    repo = rec.get("repository")
    if not isinstance(repo, str) or not repo:
        msg = f"lane record {lane}.toml has no repository (comms #lane-record); {nothing}"
        raise Refuse(msg)
    read: list[Effects] = []  # the call asks' effects, read once, at the first

    def raise_one(
        title: str, why: list[str], evidence: list[str], call: Call | None = None
    ) -> Raised:
        title = _one_line(title)
        if call is not None:
            read[:] = read or [_effects(lane, rec, nothing)]
            return _raise_call(
                lane,
                read[0],
                Raise("call", "approval", "kit", {}, title, why, evidence),
                call,
                nothing,
            )
        return _raise_notice(lane, repo, (title, why, evidence), nothing)

    with _locked():
        yield raise_one


@contextlib.contextmanager
def director_notices(
    factory: str, nothing: str
) -> Generator[Callable[[str, list[str], list[str]], Raised]]:
    """Lane-less notices (the module docstring), of FACTORY (the repository they are about), as
    notices(): under the inbox lock, the caller raises each with the function yielded."""

    def raise_one(title: str, why: list[str], evidence: list[str]) -> Raised:
        return _raise_notice(DIRECTOR, factory, (_one_line(title), why, evidence), nothing)

    with _locked():
        yield raise_one


def _raise_notice(
    lane: str, repo: str, notice: tuple[str, list[str], list[str]], nothing: str
) -> Raised:
    """NOTICE (title, why, evidence), a notice of LANE about REPO (notices), under the inbox lock;
    the same one still open is one."""
    title, why, evidence = notice
    found, _ = asks()
    for a in found:
        if a.lane == lane and a.state == "open" and a.gate == "notice" and a.fields.title == title:
            return Raised(a, new=False, pane="")
    expected: dict[str, object] = {"choices": ["dismiss"]}
    fields = Fields("notice", repo, "", [], title, why, evidence, expected, _stamp(now()))
    ask = _raise_line(lane, "notice", fields, Effects("", "", repo), nothing)
    return Raised(ask, new=True, pane="")


def _taken(lane: str, nothing: str) -> int:
    """How many ask ids LANE's log holds, read or not (an id is never reused)."""
    p = _log(lane)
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
    """TEXT posted on A's issue with the tracker skill recorded at the raise, or for a spec PR's
    ask (tracker "", Effects) on its PR through `gh pr comment`: (link, "") or ("", why not)."""
    if not a.effects.tracker:
        try:
            said = gh(
                ["pr", "comment", a.effects.issue, "-R", a.effects.repo, "--body-file", "-"],
                "no comment posted; check gh auth status, then rerun",
                stdin=text,
            )
        except Refuse as e:
            return "", str(e)
        if not re.fullmatch(r"https?://\S+", said.strip()):
            return "", f"gh pr comment printed {said[:200]!r}, no link"
        return said.strip(), ""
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
    one fixed line each. On an ask that is no question the words pick none of its answers: a
    message (_owner_says), the ask left open waiting for the reading."""
    _owner_only(aid)
    if find(asks()[0], aid).gate != "question":
        return _owner_says(aid, "words", words)
    with _locked():
        a = _still_open(aid)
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


def listed() -> tuple[list[tuple[Ask, str]], list[str]]:
    """The open asks in list order (waiting), each with its mark from _subject, and asks()'
    notes: every open ask checked first, under the lock, so one whose subject changed is withdrawn
    and left out and a call ask's replacement listed in its place (inbox #ask-life: at the latest
    when listed); one whose subject is unread is marked so, never shown as current."""
    with _locked():
        marks = {a.id: _subject(a)[0] for a in waiting(asks()[0])}
        found, notes = asks()
    return [(a, marks.get(a.id, "")) for a in waiting(found)], notes


def _subject(a: Ask) -> tuple[str, Ask | None]:
    """The one live check of what open ask A was asked about (inbox #life-stale), the caller
    holding the lock; every owner-facing entry point passes it, through _holds (list reads its
    mark): ("", None) while it holds, and for an ask about no subject (a question, review or
    notice). A merge ask's PR read at its head now: unread, `head not checked (<why>)`, A left
    open; moved, A withdrawn, reason `head moved`, and `PR #<n>'s head moved since the ask (asked
    at <sha12>, now <sha12>)`. A call ask's call and text: _call_subject (its replacement
    returned). A merge or call ask whose record names two repositories (key_of None) is withdrawn,
    reason `two repositories`: no key matches it."""
    if a.gate not in ("merge", "call"):
        return "", None
    key = key_of(a)
    if key is None:
        _withdraw(a, "two repositories")
        return "its record names two repositories, or no subject", None
    if a.gate == "call":
        return _call_subject(a, key)
    v = _valid(a)
    assert v is not None, "a merge ask's key is its PR at its head"
    try:
        now_at = str(tracker_calls.pr_view(v.pr, "headRefOid", v.repo, err=Refuse)["headRefOid"])
    except Refuse as e:
        return f"head not checked ({_one_line(str(e))[:200]})", None
    if subject_key(v.repo, a.lane, a.gate, v.pr, None, now_at) != key:
        _withdraw(a, "head moved", now=now_at)
        return (
            f"PR #{v.pr}'s head moved since the ask (asked at {v.head[:12]}, now {now_at[:12]})",
            None,
        )
    return "", None


def _holds(a: Ask, nothing: str) -> None:
    """Refused, saying NOTHING, unless what open ask A was asked about holds (_subject; the
    caller holds the lock): its subject unread, A left open; moved, A withdrawn, the refusal
    naming what moved and where a fresh ask comes from (a merge ask: merge-ask rerun at the PR's
    head; a call ask: the one raised for the call as it now reads, or the call logger's)."""
    moved, new = _subject(a)
    if not moved:
        return
    if a.state == "open":
        msg = f"ask {a.id}: {moved}; ask {a.id} is still open, {nothing}"
        raise Refuse(msg)
    if new is not None:
        fresh = f"answer ask {new.id}, the call as it now reads"
    elif a.gate == "merge":
        pr = a.fields.valid_for.get("pr")
        fresh = f"a fresh ask: rerun octo-feather-lane merge-ask {pr} at the PR's head"
    else:
        fresh = (
            "a call logged anew has its own ask, raised by octo-feather-spec-status call "
            "(octo-feather-inbox list)"
        )
    msg = f"ask {a.id}: {moved}; ask {a.id} is withdrawn ({a.answer.get('reason')}): {fresh}"
    msg += f"; {nothing}"
    raise Refuse(msg)


def current(aid: str, nothing: str) -> Ask:
    """Ask AID, its subject checked first while it is open (_holds, under the lock; refused saying
    NOTHING): what `show` prints, never an open ask whose subject moved."""
    with _locked():
        a = find(asks()[0], aid)
        if a.state == "open":
            _holds(a, nothing)
    return a


def about(a: Ask) -> list[str]:
    """What ask A was asked about, as `show` prints it: a merge ask's PR and head; a call ask's
    call and each of its anchors' spec text then, its words as a reader sees them (spec_anchors,
    recorded at the raise)."""
    v = a.fields.valid_for
    said, c = v.get("words"), v.get("call")
    if a.gate == "call" and isinstance(said, dict) and isinstance(c, dict):
        said, c = cast("dict[str, object]", said), cast("dict[str, object]", c)
        call = f"the {c.get('kind')} call of lane {c.get('lane')} at {c.get('at')}"
        lines = [f"asked about: {call} in {v.get('spec')}, its spec text then:"]
        lines += [f"  {k}: {t or '(not in the spec)'}" for k, t in said.items()]
        return lines
    if v:
        return [f"asked about: PR #{v.get('pr')} at head {v.get('head')} ({v.get('repo')})"]
    return []


def withdraw(aid: str, reason: str) -> Ask:
    """Open ask AID withdrawn by the kit with REASON (inbox #ask-life: whoever waited no longer
    needs it, `replaced by <id>`, `head moved`), under the lock; refused, nothing recorded, once
    AID is not open: a withdrawn ask never opens again."""
    with _locked():
        a = _still_open(aid)
        _withdraw(a, reason)
    return a


def _withdraw(a: Ask, reason: str, **more: object) -> None:
    """A's `withdrawn` line appended, MORE beside its reason; the caller holds the lock."""
    line: dict[str, object] = {"at": _stamp(now()), "kind": "gate", "gate": a.gate, "ask": a.id}
    line |= {"event": "withdrawn", "answer": "", "by": "kit", "reason": reason, **more}
    _append(a.lane, line)
    a.state, a.answer = "withdrawn", line


@dataclass(frozen=True)
class MergeCall:
    """A spec call in a merge ask: its NAME (`spec call <slug> <at> <kind> <anchors>`; as raised,
    the name its deny is offered by), the path of its call LOG in the PR's repo, the CALL as that
    log holds it at the asked head, each of its anchors' TEXT there (call_text), N its number in
    the calls listing the merge ask prints (octo-feather-spec-status, numbers) and UNREAD why
    that text could not be read at the head ("" when read; TEXT then empty)."""

    name: str
    log: str
    call: dict[str, object]
    text: dict[str, str] = field(default_factory=dict)
    n: int = 0
    unread: str = ""

    def key(self, repo: str, lane: str) -> Key:
        """This call's subject key in REPO for LANE, its text at the asked head."""
        spec = Path(self.log).name.removesuffix(".calls.jsonl") + ".spec.html"
        return subject_key(repo, lane, "call", spec, self.call, self.text)


def _merge_calls(a: Ask) -> list[MergeCall]:
    """The calls merge ask A offers deny for, as raised (raise_merge)."""
    got = a.fields.valid_for.get("calls")
    out: list[MergeCall] = []
    for x in cast("list[object]", got) if isinstance(got, list) else []:
        d = cast("dict[str, object]", x) if isinstance(x, dict) else {}
        name, log, c, text = d.get("name"), d.get("log"), d.get("call"), d.get("text")
        if isinstance(name, str) and isinstance(log, str) and isinstance(c, dict):
            said = cast("dict[str, str]", text) if isinstance(text, dict) else {}
            out.append(MergeCall(name, log, cast("dict[str, object]", c), said))
    return out


def _take_over(found: list[Ask], merge: Ask) -> None:
    """Each call ask still open whose subject key is that of a call MERGE offers deny for, at its
    head, withdrawn, reason `taken over by the merge ask <id>` (issue-lifecycle
    #gates-call-decision); the caller holds the lock."""
    keys = {c.key(merge.effects.repo, merge.lane) for c in _merge_calls(merge)}
    for a in found:
        if a.state == "open" and key_of(a) in keys:
            _withdraw(a, f"taken over by the merge ask {merge.id}")


class CallAskOpen(Refuse):
    """A merge ask refused: an open call ask of its lane is on a version of a call its head does
    not carry, or whose text there is unread (_open_call_asks)."""


def _version(c: dict[str, object], text: object) -> str:
    """A call's version as a refusal names it: the call as logged and its anchors' text."""
    logged = _spec_status().as_logged(c)
    return f"{logged} with text {json.dumps(text, sort_keys=True)}"


def _open_call_asks(  # noqa: PLR0913, PLR0917  the merge ask's facts
    found: list[Ask], lane: str, repo: str, pr: int, head: str, calls: list[MergeCall]
) -> None:
    """Refused (CallAskOpen), before anything is written, when an open call ask of LANE has a
    subject key that is no call's of CALLS at HEAD (each read there, MergeCall.key): the head
    carries another version of the call, or its text is unread there. The refusal names each such
    ask, its version and the head's (each call of that spec at HEAD, or `unreadable at <head>`),
    and how to settle it; nothing raised or withdrawn."""
    keys = {c.key(repo, lane) for c in calls if not c.unread}
    held = [a for a in found if a.lane == lane and a.gate == "call" and a.state == "open"]
    off = [a for a in held if (k := key_of(a)) is not None and k not in keys]
    if not off:
        return
    said: list[str] = []
    for a in off:
        v = a.fields.valid_for
        spec = Path(str(v.get("spec"))).name
        mine = cast("dict[str, object]", v.get("call") if isinstance(v.get("call"), dict) else {})
        log = spec.removesuffix(".spec.html") + ".calls.jsonl"
        there = [c for c in calls if Path(c.log).name == log]
        at = [
            f"{c.name}, unreadable at {head[:12]} ({c.unread})"
            if c.unread
            else _version(c.call, c.text)
            for c in there
        ] or [f"no call of {spec}"]
        said.append(
            f"call ask {a.id} is open on {_version(mine, v.get('text'))}; PR #{pr}'s head "
            f"{head[:12]} has {'; '.join(at)}"
        )
    msg = (
        f"merge ask of PR #{pr} refused: {'; '.join(said)}. Settle it first: recheck with "
        "octo-feather-inbox list (its one subject check withdraws an ask its call's worktree no "
        "longer holds as asked), that worktree holding the call meant, and push the matching call "
        "log and spec so the PR's head carries them; then rerun octo-feather-lane merge-ask "
        f"{pr}; nothing raised or withdrawn"
    )
    raise CallAskOpen(msg)


def bound_lane(
    pr: int, repo: str | None, nothing: str
) -> tuple[str, dict[str, object], SpecPr | None]:
    """The open lane whose record has `pr = PR` (post_merge.merge_lane: none or two refuse, saying
    NOTHING) and its record, bound to the effective repository: REPO, else this directory's as gh
    names it (start_lane.repository); with no lane record, the open spec PR record of PR (named
    spec-<slug>, its fields, and itself; else None). Refused, saying NOTHING and naming both, when
    the record's repository is another: a merge ask, its answers and its takeovers hold in the
    lane's repository alone (issue-lifecycle #gates-merge-guard)."""
    import post_merge  # noqa: PLC0415 (heavy: only a merge ask's raise or check reads it)
    import start_lane  # noqa: PLC0415

    lane, rec, spec = post_merge.merge_lane(pr, nothing)
    _bound(pr, lane, rec, repo or start_lane.repository(Refuse), nothing)
    return lane, rec, spec


def check_bound(pr: int, repo: str, nothing: str) -> None:
    """Refused, saying NOTHING and naming both, when the one open lane whose record has `pr = PR`
    is in another repository than REPO, a merge ask's --repo: checked before anything is read
    (bound_lane's rule). Nothing when no lane, or two, has `pr = PR`: the raise refuses those."""
    import post_merge  # noqa: PLC0415

    try:
        lane, rec, _ = post_merge.merge_lane(pr, nothing)
    except Refuse:
        return
    _bound(pr, lane, rec, repo, nothing)


def _bound(pr: int, lane: str, rec: dict[str, object], where: str, nothing: str) -> None:
    own = rec.get("repository")
    if not isinstance(own, str) or own.lower() != where.lower():
        msg = (
            f"lane {lane}'s record and its asks are in {own or 'no repository'}, this merge ask "
            f"reads PR #{pr} in {where}: rerun in the lane's worktree with --repo {own} or none; "
            f"{nothing}"
        )
        raise Refuse(msg)


def raise_merge(  # noqa: PLR0913, PLR0917  the ask's facts
    pr: int,
    head: str,
    repo: str | None,
    why: list[str],
    evidence: list[str],
    calls: list[MergeCall],
) -> Raised:
    """The merge ask of PR at HEAD (full sha) read in REPO (None: this directory's), sorted to tier
    3 for the reasons WHY, raised in the name of the supervisor of the open lane whose record has
    `pr = PR` in that repository, else of the open spec PR record of PR, its lane spec-<slug>
    and its answers' comments on the PR itself (bound_lane, Effects; #1614; inbox #kinds,
    #who-raises), or the same ask (its
    subject key) already open; one open for PR at another head is withdrawn, replaced by the new
    one (inbox #ask-life). EVIDENCE: links, or paths in the PR's repo read at HEAD (made links);
    the PR's own link goes first. CALLS: the spec calls in it not denied, each with its text at
    HEAD; it offers deny for each the owner has not answered on its own call ask as it reads at
    HEAD (inbox #kind-merge), two calls of one name told apart by their listing number, and takes
    over each such ask still open (_take_over). Refused, nothing raised, with no such lane, one in
    another repository or one lacking supervisor, issue or repository; refused, nothing raised
    or withdrawn, with an open call ask of the lane on no version of a call at HEAD
    (_open_call_asks), or an open merge ask of the lane whose head is unread (_subject). The
    lane's other open merge asks pass that one check first: one at another head of the PR is
    withdrawn, `head moved`."""
    nothing = "no ask raised"
    lane, rec, spec = bound_lane(pr, repo, nothing)
    effects = (  # a spec PR has no tracker issue: its answers' comments go on the PR (Effects)
        _effects(lane, rec, nothing) if spec is None else Effects("", str(pr), spec.repository)
    )
    repo, pane = effects.repo, str(rec["supervisor"])
    web = f"https://github.com/{repo}"
    links = [f"{web}/pull/{pr}"]
    links += [e if re.match(r"https?://", e) else f"{web}/blob/{head}/{e}" for e in evidence]
    goal = rec.get("goal")
    title = _one_line(f"merge PR #{pr}: {goal if isinstance(goal, str) and goal else lane}")
    with _locked():
        found = asks()[0]
        answered = {key_of(a) for a in found if a.state == "answered"}
        deny = [c for c in calls if c.key(repo, lane) not in answered]
        names = [c.name for c in deny]
        deny = [
            replace(c, name=f"{c.name} (call {c.n})") if names.count(c.name) > 1 else c
            for c in deny
        ]
        choices = ["merge", "send back", "more info", *(f"deny {c.name}" for c in deny)]
        valid: dict[str, object] = {"pr": pr, "head": head, "repo": repo}
        valid["calls"] = [
            {"name": c.name, "log": c.log, "call": c.call, "text": c.text, "n": c.n} for c in deny
        ]
        key = subject_key(repo, lane, "merge", pr, None, head)
        _open_call_asks(found, lane, repo, pr, head, calls)
        mine = [a for a in found if a.lane == lane and a.gate == "merge" and a.state == "open"]
        for a in mine:
            if key_of(a) == key:
                _take_over(found, a)
                return Raised(a, new=False, pane=pane)  # the same ask raised twice is one ask
        for a in mine:  # one open ask per PR: an earlier head's is withdrawn, head moved
            moved = _subject(a)[0]
            if moved and a.state == "open":
                msg = f"open merge ask {a.id}: {moved}; {nothing}"
                raise Refuse(msg)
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
            valid,
        )
        merge = _raise_line(lane, "merge", fields, effects, nothing)
        _take_over(found, merge)
        return Raised(merge, new=True, pane=pane)


@dataclass(frozen=True)
class MergeAnswer:
    """The owner's answer merge on a merge ask, as on record: the ASK's id, the full HEAD it holds
    for, its time AT, and HOW it came (picked by the owner, or his words read)."""

    ask: str
    head: str
    at: str
    how: str


def merge_answers(lane: str, pr: int, repo: str) -> tuple[list[MergeAnswer], list[str]]:
    """Each merge answer on lane LANE's merge asks for PR in REPO (OWNER/NAME, as gh names it; case
    not significant, as GitHub's), oldest first, and the notes of asks()
    (a log unread): the record the merge command proves a tier 3 merge by (issue-lifecycle
    #gates-merge-guard-owner). Read from the record alone: an answer checked its head when given
    (answer_choice, read, answer_ruling)."""
    found, notes = asks()
    out = list[MergeAnswer]()
    for a in found:
        k, said = key_of(a), a.answer
        head = said.get("head")
        if (
            a.state == "answered"
            and said.get("answer") == "merge"
            and isinstance(head, str)
            and k == subject_key(repo, lane, "merge", pr, None, head)
        ):
            out.append(
                MergeAnswer(a.id, head.lower(), str(said.get("at", "")), str(said.get("how")))
            )
    return sorted(out, key=lambda m: m.at), notes


def call_approval(comment: str, key: Callable[[], Key]) -> tuple[str | None, list[str]]:
    """Whether COMMENT (the link the tracker skill's issue-comment printed, of any tracker) is the
    owner's approve, picked or his words read, on the call ask of KEY() (KEY called only once an
    approve with COMMENT is on record): `approved` when that ask's subject key is KEY() (the call
    and its anchors' text as they read now), else None; and the notes of asks() (a log unread).
    The record merge-ask reads a call's approval by (scripts/merge_ask.py, _approval), read from
    the record alone."""
    found, notes = asks()
    said = [
        k
        for a in found
        if a.state == "answered"
        and a.answer.get("answer") == "approve"
        and a.answer.get("comment") == comment
        and (k := key_of(a))
    ]
    if not said:
        return None, notes
    return ("approved" if key() in said else None), notes


def choices(a: Ask) -> list[str]:
    """The answers A offers by name (its expected answer's choices); [] when answered in words."""
    return _strs(a.fields.expected.get("choices")) or []


# The offered answers this inbox takes on a merge ask, by name or as the owner's words read; a
# merge ask's deny of a call is taken too, and a call ask's approve and deny; more info is
# more_info's (_record).
TAKEN = ("merge", "send back")
CALL_TAKEN = ("approve", "deny")


def answer_choice(aid: str, choice: str) -> Answered:
    """The owner's CHOICE, one of the answers ask AID offers (inbox #answering): refused, nothing
    recorded, from an agent's pane, once AID is not open, for a choice it does not offer or this
    inbox does not take, when what it was asked about changed (_record: a merge ask's PR head
    moved, a call ask's call or its text changed, AID then withdrawn) or cannot be read, or when
    the comment fails. Else, under the lock, the comment posted on the lane's issue and the answer
    recorded (_record); then the supervisor woken and the director told, one fixed line each; a
    deny of a call, on its own ask or on a merge ask, wakes the supervisor to send the call back as
    rework (_call_told), and records no merge. More info, which every open ask offers, is
    more_info's (no words)."""
    if choice.replace("-", " ") == "more info":
        return more_info(aid, "")
    _owner_only(aid)
    with _locked():
        a = _still_open(aid)
        if a.gate == "notice":
            msg = f"{aid} is a notice: octo-feather-inbox dismiss {aid}; nothing recorded"
            raise Refuse(msg)
        r = _record(a, choice, Said("picked", "owner"))
    if a.gate == "call" or r.denied is not None:
        return _call_told(a, r.choice, r.link, r.act)
    v = r.at
    assert v is not None, "a merge answer holds for its PR at its head"
    pane, not_reached = _supervisor(a.lane)
    wake = (
        f"inbox: the owner answered ask {aid} ({a.fields.kind}: {a.fields.title}): {r.choice}, "
        f"for PR #{v.pr} at head {v.head}; check the live state before acting on it (merge still "
        f"asks before it merges); the whole ask: octo-feather-inbox show {aid}"
    )
    not_reached = not_reached or _send(pane, wake)
    woke = "woken" if not not_reached else f"not reached ({not_reached})"
    director, told = _director()
    line_d = (
        f"inbox: the owner answered {r.choice} on PR #{v.pr} at head {v.head[:12]} (ask {aid}, "
        f"lane {a.lane}); supervisor {woke}"
    )
    told = told or _send(director, line_d)
    return Answered(a, r.link, "" if not_reached else pane, not_reached, told)


@dataclass(frozen=True)
class Said:
    """How an answer came: HOW `picked` by the owner, or `read`, his last words on the ask read by
    BY, the supervisor who waits (inbox #answering, #answer-words)."""

    how: str
    by: str


@dataclass(frozen=True)
class Recorded:
    """What _record did: the CHOICE as offered, its comment's LINK, the PR and head a merge ask's
    answer holds for (AT), the call a deny took back (DENIED), and what the supervisor does (ACT,
    a call's answer's)."""

    choice: str
    link: str
    at: Valid | None
    denied: MergeCall | None
    act: str


def _record(a: Ask, choice: str, said: Said) -> Recorded:
    """Open ask A, a merge or call ask, answered CHOICE as SAID: an answer's one fixed thing
    (inbox #answer-fixed), the picked answer and the read words alike; the caller holds the lock.
    Refused, nothing recorded, for a choice A does not offer or this inbox does not take (_picked),
    when what A was asked about changed or is unread (_holds), or when the comment fails. Else
    the comment on the lane's issue, quoting the answer (or the words and their reading) with what
    it holds for and the time, each call it approves or denies as logged; the `answered` line; a
    call ask's approval linked from the call as its ruling (link_ruling)."""
    choice, denied = _picked(a, choice)
    _holds(a, "nothing recorded")
    if a.gate == "call":
        return _record_call(a, choice, said)
    v = _valid(a)
    assert v is not None, "_holds passed: a merge ask holds for its PR at its head"
    at = now()
    if said.how == "read":
        text = _read_text(a, v, choice, str(a.replies[-1].get("says")), at)
    else:
        text = _choice_text(a, v, choice, at)
    link = _commented(a, text + _calls_said(a, choice))
    line = _answered_line(a, choice, said, at)
    line |= {"pr": v.pr, "head": v.head, "comment": link}
    if denied is not None:
        line["call"] = denied.call
    _append(a.lane, line)
    a.state, a.answer = "answered", line
    act = _rework(denied.log) if denied is not None else ""
    return Recorded(choice, link, v, denied, act)


def _record_call(a: Ask, choice: str, said: Said) -> Recorded:
    """_record's for call ask A, its call held (_holds): its call's line read from the call log
    as asked (asked_call), the comment quoting the call as logged, the approval linked."""
    ss = _spec_status()
    v = a.fields.valid_for
    about, spec = cast("dict[str, object]", v.get("call")), Path(str(v.get("spec")))
    try:
        c = ss.asked_call(spec, about)
    except (ss.CallRefusedError, OSError, UnicodeDecodeError) as e:
        msg = f"ask {a.id}: its call log read ({e}); ask {a.id} is still open, nothing recorded"
        raise Refuse(msg) from e
    at = now()
    said_line = (ss.APPROVES if choice == "approve" else "Denies call: ") + ss.as_logged(c)
    words = str(a.replies[-1].get("says")) if said.how == "read" else None
    link = _commented(a, _call_text_answer(a, c, choice, at, said_line, words))
    act = _rework(str(spec.with_suffix("").with_suffix(".calls.jsonl")))
    if choice == "approve":
        try:
            log = ss.link_ruling(spec, c, link)
            linked = f"the call now links it as its ruling in {log}: commit it"
        except (ss.CallRefusedError, OSError) as e:
            linked = f"its ruling NOT linked from the call ({e}): set the line's ruling to it"
        act = f"his approval {link} is the call's ruling; {linked}"
    line = _answered_line(a, choice, said, at)
    line |= {"call": about, "comment": link}
    _append(a.lane, line)
    a.state, a.answer = "answered", line
    return Recorded(choice, link, None, None, act)


def _answered_line(a: Ask, choice: str, said: Said, at: dt.datetime) -> dict[str, object]:
    """A's `answered` line for CHOICE as SAID, at AT: a reading carries the words it read."""
    line: dict[str, object] = {"at": _stamp(at), "kind": "gate", "gate": a.gate, "ask": a.id}
    line |= {"event": "answered", "answer": choice, "by": said.by, "via": "terminal"}
    line["how"] = said.how
    if said.how == "read":
        line["words"] = str(a.replies[-1].get("says"))
    return line


def _commented(a: Ask, text: str) -> str:
    """TEXT posted as the comment on A's issue: its link; refused, nothing recorded, when it
    fails (the answer's one fixed thing holds the comment, or nothing: inbox #answering)."""
    link, why = _comment(a, text)
    if why:
        msg = f"the comment on issue {a.effects.issue} failed ({why}); ask {a.id} is still open"
        msg += ", nothing recorded"
        raise Refuse(msg)
    return link


def _readable(a: Ask) -> list[str]:
    """The answers ask A offers that this inbox takes, by name or as words read (TAKEN; a call
    ask's CALL_TAKEN; a merge ask's deny of each of its calls)."""
    deny = [f"deny {c.name}" for c in _merge_calls(a)]
    take = CALL_TAKEN if a.gate == "call" else (*TAKEN, *deny)
    return [c for c in choices(a) if c in take]


def _picked(a: Ask, choice: str) -> tuple[str, MergeCall | None]:
    """CHOICE on open ask A as offered (send-back read as send back) and the call it denies, if
    any; refused, nothing recorded, for a choice A does not offer or this inbox does not take."""
    aid, offered = a.id, choices(a)
    if choice not in offered and choice.replace("-", " ") in offered:
        choice = choice.replace("-", " ")  # send-back, more-info: one shell word
    if choice not in offered:
        msg = f"ask {aid} offers {', '.join(offered) or 'no choice'}, not {choice!r}"
        msg += "; nothing recorded"
        raise Refuse(msg)
    denied = next((c for c in _merge_calls(a) if choice == f"deny {c.name}"), None)
    if choice not in _readable(a):
        taken = " or ".join(_readable(a)) or "more info"
        msg = (
            f"{choice} is not taken by this inbox yet: answer {taken}; ask {aid} is still "
            "open, nothing recorded"
        )
        raise Refuse(msg)
    return choice, denied


def _rework(log: str) -> str:
    """What the supervisor does on the owner's deny of a call in call log LOG."""
    return (
        "send the call back as rework: revert its spec edit and set its `denied` field "
        f'({{"at": ..., "note": ...}}) in {log} (issue-lifecycle #gates-call-decision)'
    )


def _calls_said(a: Ask, choice: str) -> str:
    """What the comment of merge ask A's answer CHOICE says of its calls, each as logged (the form
    of a call ask's answer, _record_call): merge, an `Approves call:` line for every call it
    offers deny for (the owner's merge approves every call not denied: issue-lifecycle
    #gates-call-decision); its deny of a call, that call's `Denies call:` line; else ""."""
    calls = _merge_calls(a)
    if choice == "merge" and calls:
        ss = _spec_status()
        return "\n" + "".join(f"{ss.APPROVES}{ss.as_logged(c.call)}\n" for c in calls)
    denied = [c for c in calls if choice == f"deny {c.name}"]
    return f"\nDenies call: {_spec_status().as_logged(denied[0].call)}\n" if denied else ""


def _call_told(a: Ask, choice: str, link: str, act: str) -> Answered:
    """After call ask A's answer CHOICE (its comment LINK): its supervisor woken with one fixed
    line naming the ask, the answer and what to do (ACT), and the director told one line."""
    pane, not_reached = _supervisor(a.lane)
    wake = (
        f"inbox: the owner answered ask {a.id} ({a.fields.kind}: {a.fields.title}): {choice}; "
        f"{act}; the whole ask: octo-feather-inbox show {a.id}"
    )
    not_reached = not_reached or _send(pane, wake)
    woke = "woken" if not not_reached else f"not reached ({not_reached})"
    director, told = _director()
    line_d = (
        f"inbox: the owner answered {choice} on lane {a.lane}'s spec call (ask {a.id}): "
        f"{_one_line(a.fields.title)}; supervisor {woke}"
    )
    told = told or _send(director, line_d)
    return Answered(a, link, "" if not_reached else pane, not_reached, told)


def _call_text_answer(  # noqa: PLR0913, PLR0917  the answer's facts
    a: Ask, c: dict[str, object], choice: str, at: dt.datetime, line: str, words: str | None
) -> str:
    """The comment on a call ask's issue, as a ruling is written (issue-lifecycle
    #gates-tier-ruling): the time, the call, the answer quoted (or the owner's WORDS quoted with
    their time and their reading), and LINE, the call as logged."""
    call = (
        f"The {c.get('kind')} call of lane {c.get('lane')} at {c.get('at')} in "
        f"{Path(str(a.fields.valid_for.get('spec'))).name}, as logged:\n\n{line}\n\n"
    )
    if words is None:
        return (
            f"Owner answer ({at:%Y-%m-%d %H:%M} UTC, in the terminal), to ask {a.id}, the call ask "
            f"of lane {a.lane}: {a.fields.title}\n\n> {choice}\n\n{call}"
            "Recorded with `octo-feather-inbox answer`.\n"
        )
    quoted = "\n".join(f"> {ln}".rstrip() for ln in words.splitlines())
    said = str(a.replies[-1].get("at"))[:16].replace("T", " ")  # its minute, as the reading's
    return (
        f"Owner's words ({said} UTC, in the terminal) on ask {a.id}, the call ask of lane "
        f"{a.lane}: {a.fields.title}\n\n{quoted}\n\n"
        f"Read as {choice} by lane {a.lane}'s supervisor ({at:%Y-%m-%d %H:%M} UTC). {call}"
        "Recorded with `octo-feather-inbox read`.\n"
    )


def _spec_status() -> _SpecStatus:
    """scripts/octo-feather-spec-status, the call log's owner, as a module: merge_ask's one
    loader."""
    import merge_ask  # noqa: PLC0415 (only a call's answer, check or approval reads the call log)

    return cast("_SpecStatus", merge_ask._spec_status())  # noqa: SLF001  # pyright: ignore[reportPrivateUsage] (reused)


class _SpecStatus(Protocol):
    APPROVES: str
    CallRefusedError: type[Exception]

    def as_logged(self, c: dict[str, object]) -> str: ...
    def asked_call(self, spec: Path, about: dict[str, object]) -> dict[str, object]: ...
    def link_ruling(self, spec: Path, c: dict[str, object], url: str) -> Path: ...


@dataclass(frozen=True)
class Ruled:
    """What a ruling did: its comment's LINK, the ask it answered and the notice of the reading,
    or why no ask was answered (`none`); the supervisor woken (pane) or why not."""

    link: str
    ask: Ask | None
    notice: Ask | None
    none: str
    woken: str = ""
    not_reached: str = ""


def answer_ruling(lane: str, at: Valid, words: str, post: Callable[[], str]) -> Ruled:
    """The owner's WORDS, said in the director's pane, on lane LANE's PR at HEAD (full sha) in
    REPO (AT), posted by the director's ruling with POST (its comment's link, or Refuse, nothing
    posted) and read by the director as merge (inbox #answering, #ask-life; issue-lifecycle
    #gates-tier-ruling). Under the lock, with exactly one open merge ask whose subject key is
    LANE's PR at HEAD in REPO: that ask's subject checked first (_holds; moved, the ask withdrawn
    and the ruling refused, nothing posted), then POST, that ask answered (merge, how `read`, by
    the director, the ruling its comment: no second one) and a notice quoting the words and naming
    merge as the director's reading raised; then its supervisor woken with one fixed line. With
    none or several, POST alone and `none` says why: no guessing (the director, #1672). The caller
    (octo-feather-lane ruling) has checked the director's pane and that HEAD is on PR; the
    director, who ran it, is told by its output."""
    pr, head = at.pr, at.head
    key = subject_key(at.repo, lane, "merge", pr, None, head)
    with notices(lane, "no comment posted") as raise_notice:
        hits = [a for a in asks()[0] if a.state == "open" and key_of(a) == key]
        if len(hits) != 1:
            some = f"{len(hits)} open merge asks ({', '.join(a.id for a in hits)})" if hits else ""
            where = f"for PR #{pr} at head {head[:12]} in {at.repo or 'no repository'}"
            return Ruled(post(), None, None, f"{some or 'no open merge ask'} {where}")
        a = hits[0]
        _holds(a, "no comment posted")
        link = post()
        title = (
            f"the owner's words \"{_one_line(words)}\", said in the director's pane, read by the "
            f"director as merge (PR #{pr} at head {head[:12]}, ask {a.id})"
        )
        why = ["recorded by the director with octo-feather-lane ruling (issue-lifecycle ruling)"]
        reading = Reading("merge", "director", "director's pane", words, at, link)
        notice = _read_as(a, reading, raise_notice, title, why)
    pane, not_reached = _supervisor(a.lane)
    wake = (
        f"inbox: ask {a.id} ({a.fields.kind}: {a.fields.title}) answered by the owner's words in "
        f'the director\'s pane, read by the director as merge: "{_one_line(words)}", for PR #{pr} '
        f"at head {head}; check the live state before acting on it (merge still asks before it "
        f"merges); the whole ask: octo-feather-inbox show {a.id}"
    )
    not_reached = not_reached or _send(pane, wake)
    return Ruled(link, a, notice, "", "" if not_reached else pane, not_reached)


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


def more_info(aid: str, words: str) -> Answered:
    """The owner's more info on open ask AID, with WORDS or "" (inbox #answering): a message
    (_owner_says), the ask left open waiting for its supervisor's explanation."""
    return _owner_says(aid, "more info", words)


def _owner_says(aid: str, how: str, words: str) -> Answered:
    """The owner's message HOW ("more info", or "words" picking none of the answers) on open ask
    AID, with WORDS (the docstring's messages): refused from an agent's pane, for a notice, once
    AID is not open, or when what it was asked about changed or is unread (_holds), nothing
    recorded. Else recorded under the lock, then the supervisor woken with
    one fixed line naming the ask, the message and what to run. No comment, no director line: it
    is no answer."""
    _owner_only(aid)
    with _locked():
        a = _still_open(aid)
        if a.gate == "notice":
            msg = f"{aid} is a notice: octo-feather-inbox dismiss {aid}; nothing recorded"
            raise Refuse(msg)
        _holds(a, "nothing recorded")
        line: dict[str, object] = {"at": _stamp(now()), "kind": "gate", "gate": a.gate, "ask": aid}
        line |= {"event": "replied", "answer": "", "by": "owner", "via": "terminal", "how": how}
        line["says"] = words
        _append(a.lane, line)
        a.replies.append(line)
    said = f': "{_one_line(words)}"' if words.strip() else ""
    about = f"ask {aid} ({a.fields.kind}: {_one_line(a.fields.title)})"
    if how == "more info":
        wake = (
            f"inbox: the owner asks more info on {about}{said}; explain on the ask: "
            f"octo-feather-inbox explain {aid} TEXT|-; the whole ask: octo-feather-inbox show {aid}"
        )
    else:
        readable = _readable(a)
        read = (
            f"read them as one ({', '.join(readable)}): octo-feather-inbox read {aid} ANSWER, or "
        )
        wake = (
            f"inbox: the owner's words on {about} pick none of its answers{said}; "
            f"{read if readable else ''}reply on the ask: octo-feather-inbox reply {aid} TEXT|-; "
            "check the live state before acting on them; the whole ask: "
            f"octo-feather-inbox show {aid}"
        )
    pane, not_reached = _supervisor(a.lane)
    not_reached = not_reached or _send(pane, wake)
    return Answered(a, "", "" if not_reached else pane, not_reached, "")


def _waiter_only(a: Ask, does: str, nothing: str) -> None:
    """Refused, saying NOTHING, unless this pane is the supervisor's of the lane ask A waits on:
    HERDR_PANE_ID its lane record's `supervisor`, a check on a declaration as raise_review's."""
    lane = a.fields.waits
    if not lane:
        msg = f"{a.id} is a notice, nobody waits on it; {nothing}"
        raise Refuse(msg)
    sup = _lane_record(lane, nothing).get("supervisor")
    me = os.environ.get("HERDR_PANE_ID", "")
    if not me or me != sup:
        msg = (
            f"only lane {lane}'s supervisor {does} ask {a.id}: this pane is "
            f"{me or 'unset (no HERDR_PANE_ID)'}, the lane record's supervisor is "
            f"{sup or 'unset'}; {nothing}"
        )
        raise Refuse(msg)


def _waiting(aid: str, does: str, waits: str) -> Ask:
    """Open ask AID read again under the lock, refused unless it waits for WAITS."""
    a = _still_open(aid)
    if a.waiting_for() != waits:
        w = a.waiting_for()
        now_waits = f"the {w}" if w else "no message (none of the owner's is open)"
        msg = f"ask {aid} {does} only while it waits for the {waits}; it waits for {now_waits}"
        msg += "; nothing recorded"
        raise Refuse(msg)
    return a


def _supervisor_says(aid: str, how: str, text: str) -> Ask:
    """The supervisor's message HOW ("explanation" while ask AID waits for one, "reply" while it
    waits for the reading) with TEXT, recorded under the lock; the ask then offers its answers
    again. Refused, nothing recorded, outside that supervisor's pane, not so waiting, or when
    what it was asked about changed or is unread (_holds)."""
    nothing = "nothing recorded"
    does, done, waits = {
        "explanation": ("explains", "is explained", "explanation"),
        "reply": ("replies on", "is replied on", "reading"),
    }[how]
    _waiter_only(find(asks()[0], aid), does, nothing)
    with _locked():
        a = _waiting(aid, done, waits)
        _holds(a, nothing)
        line: dict[str, object] = {"at": _stamp(now()), "kind": "gate", "gate": a.gate, "ask": aid}
        line |= {"event": "replied", "answer": "", "by": "supervisor", "via": "terminal"}
        line |= {"how": how, "says": text}
        _append(a.lane, line)
        a.replies.append(line)
    return a


def explain(aid: str, text: str) -> Ask:
    """The supervisor's explanation TEXT on ask AID, which waits for it (_supervisor_says)."""
    return _supervisor_says(aid, "explanation", text)


def reply(aid: str, text: str) -> Ask:
    """The supervisor's reply TEXT on ask AID, its owner's words read as a question
    (_supervisor_says)."""
    return _supervisor_says(aid, "reply", text)


@dataclass(frozen=True)
class Reading:
    """Words read as an offered answer: the reading (ANSWER), who read them (BY, VIA), the owner's
    WORDS, the PR and head it holds for (AT), the COMMENT that records it."""

    answer: str
    by: str
    via: str
    words: str
    at: Valid
    comment: str


def _read_as(
    a: Ask,
    r: Reading,
    raise_notice: Callable[[str, list[str], list[str]], Raised],
    title: str,
    why: list[str],
) -> Ask:
    """Open ask A answered as R reads its words, and the notice of that reading (TITLE, WHY, R's
    comment as evidence) raised with RAISE_NOTICE: both under the lock `notices` holds (the
    docstring's messages). Returns the notice."""
    line: dict[str, object] = {"at": _stamp(now()), "kind": "gate", "gate": a.gate, "ask": a.id}
    line |= {"event": "answered", "answer": r.answer, "by": r.by, "via": r.via, "how": "read"}
    line |= {"words": r.words, "pr": r.at.pr, "head": r.at.head, "comment": r.comment}
    _append(a.lane, line)
    a.state, a.answer = "answered", line
    return raise_notice(title, why, [r.comment]).ask


@dataclass(frozen=True)
class Read:
    """What a reading that passed did: the answer read (CHOICE), its comment's link, the notice of
    the reading raised, whether the director was told or why not, and what the reader does (ACT:
    a call's approval to commit, a deny's rework; "" else)."""

    ask: Ask
    choice: str
    comment: str
    notice: Ask
    director: str
    act: str


def read(aid: str, choice: str) -> Read:
    """The owner's words on ask AID read as CHOICE, one of the answers it offers that this inbox
    takes (_taken: a merge ask's merge, send back or deny of a call; a call ask's approve or deny),
    by the supervisor of the lane it waits on (the docstring's messages). Refused, nothing recorded,
    outside that pane, unless AID waits for the reading, or as an answer picked is (_record). Else,
    under the lock, the answer recorded as picked would be, with the words and their reading
    (_record), and the notice of the reading raised; then the director told one fixed line."""
    nothing = "nothing recorded"
    a = find(asks()[0], aid)
    _waiter_only(a, "reads the owner's words on", nothing)
    with notices(a.lane, nothing) as raise_notice:
        a = _waiting(aid, "is read", "reading")
        offered = _readable(a)
        if choice not in offered and choice.replace("-", " ") in offered:
            choice = choice.replace("-", " ")
        if choice not in offered:
            msg = f"ask {aid}'s words read as {', '.join(offered) or 'no answer'}, not {choice!r}"
            msg += f" (or reply: octo-feather-inbox reply {aid} TEXT|-); {nothing}"
            raise Refuse(msg)
        words = str(a.replies[-1].get("says"))
        r = _record(a, choice, Said("read", "supervisor"))
        title = (
            f'the owner\'s words on ask {aid}, "{_one_line(words)}", read as {choice} by lane '
            f"{a.lane}'s supervisor"
        )
        notice = raise_notice(title, [f"ask {aid}: {a.fields.title}"], [r.link]).ask
    director, told = _director()
    on = f"PR #{r.at.pr} at head {r.at.head[:12]}" if r.at else "its spec call"
    line_d = (
        f"inbox: lane {a.lane}'s supervisor read the owner's words on {on} as {choice} "
        f"(ask {aid}); notice {notice.id} raised to the owner"
    )
    return Read(a, choice, r.link, notice, told or _send(director, line_d), r.act)


def _read_text(a: Ask, v: Valid, choice: str, words: str, at: dt.datetime) -> str:
    """The comment on a merge ask's issue for a reading, as a ruling is written (issue-lifecycle
    #gates-tier-ruling): the owner's words quoted with their time, the PR and full head, the
    reading and its time."""
    quoted = "\n".join(f"> {ln}".rstrip() for ln in words.splitlines())
    said = str(a.replies[-1].get("at"))[:16].replace("T", " ")  # its minute, as the reading's
    return (
        f"Owner's words ({said} UTC, in the terminal) on ask {a.id}, the merge ask of lane "
        f"{a.lane}, on PR #{v.pr} (https://github.com/{v.repo}/pull/{v.pr}) at head {v.head}:"
        f"\n\n{quoted}\n\n"
        f"Read as {choice} by lane {a.lane}'s supervisor ({at:%Y-%m-%d %H:%M} UTC). Recorded with "
        "`octo-feather-inbox read`.\n"
    )
