"""The scenarios of tests/gate/kit/test_inbox_call.py (its items), this file their command
(testkit.main): a spec call that adds or weakens, linking no ruling of the owner, logged with
`octo-feather-spec-status call`, raises an approval ask in the owner's inbox at once; a ruled call
raises nothing; a lane's fourth call stays a notice; a call whose spec text changed after its ask
has that ask withdrawn and one ask for it as it now reads (what each command does: their --help;
issue-lifecycle #gates-call-loudness, #gates-call-decision; inbox #kinds, #ask-life, #answering;
issue 1788). Offline and with no forge: neither command reads GitHub or a pane here, and the
testkit's gh records any call it gets.

The world: testkit/inbox_world.py's World (its docstring): lane gh98's record, the director, a
scratch target repo whose docs/specs/x.spec.html holds acceptance-a and acceptance-b. What the
tests observe: the commands' output only.

The owner's deny on a weakens call's ask (issue 1791; issue-lifecycle #gates-call-decision):
Answering, that world with Herdr's supervisor and director panes (testkit/herdr.py, FAKE_HERDR)
and gh answering only real gh's recorded answers, unmodified (TAPES, group `denied`): the comment
the deny posted on realcase #98, recorded (2026-12-17) by this file's own run, `OCTO_FEATHER_RECORD=
<log> python3 tests/gate/kit/inbox_call.py call_ask_denied`, then `testkit/recorder.py
inbox-call-98.json denied <log> <about>` (testkit/recorder.py). The supervisor's act on the denial
(the spec edit reverted, the call's `denied` set) is by hand (#gates-call-decision): the test does
it as he would, then reads the calls listing and the diff check. The supervisor's read of the
owner's words on the call's ask as approve (call_words_read, inbox #answer-words) reads gh only
from group `read_approved`, recorded (2026-12-17) the same way.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import cast

from herdr_messaging import ASSETS, agent
from testkit import Ran, Scratch, main, recorder
from testkit.inbox_world import DIRECTOR, EMPTY, REPO, SPEC, SPEC_STATUS, World

ANSWERS = "answers: approve, deny, more info"
RULING = "https://github.com/0xTomDaniel/octo-feather-realcase/issues/20"
TAPES = Path(__file__).parent / "testkit" / "recordings" / "inbox-call-98.json"
SUPERVISOR = "zs1:p1"
DENIED_COMMENT = (
    "https://github.com/0xTomDaniel/octo-feather-realcase/issues/98#issuecomment-7802127177"
)


def title(kind: str, criterion: str, what: str) -> str:
    return f"lane gh98 logged a spec call that {kind} criterion {criterion} of x.spec.html: {what}"


def asked(w: World, kind: str, criterion: str, what: str) -> None:
    """Lane gh98's call of KIND, no ruling: its ask gh98-1 raised, and the list's one line names
    the lane and the call, its supervisor waiting and nothing blocked (the lane keeps working:
    issue-lifecycle #gates-call-decision), offering approve, deny and more info."""
    want = title(kind, criterion, what)
    r = w.call("gh98", kind, criterion, what)
    assert r.out.splitlines()[1:] == [f"inbox: ask gh98-1 is in the owner's inbox: {want}"], r.out
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith(
        f"gh98-1  approval  {REPO}  waits: lane gh98's supervisor  blocks: nothing  "
    ), line
    assert line.endswith(f"  {want}  {ANSWERS}"), line


def added(w: World) -> None:
    """Lane gh98's supervisor adds criterion acceptance-c to the spec, after acceptance-b, planned
    in its status file."""
    spec = w.repo / SPEC
    c = '<p data-acceptance-criterion data-anchor="acceptance-c">C holds.</p>\n'
    spec.write_text(spec.read_text().replace("</article>", f"{c}</article>"))
    status = w.repo / SPEC.replace(".spec.html", ".status.json")
    st = json.loads(status.read_text())
    st["criteria"]["acceptance-c"] = {"status": "planned", "pr": None}
    status.write_text(json.dumps(st, indent=2) + "\n")


def call_weakens(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-weakens: acceptance-b weakened in the spec and a weakens
    call on it linking no ruling: the list shows an ask naming lane gh98 and the call, offering
    approve, deny and more info."""
    w = World(s)
    weakened(w)
    asked(w, "weakens", "acceptance-b", "drop b")
    assert s.gh.log() == [], s.gh.log()


def call_adds_asked(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-adds-asked: the same for a call that adds a criterion:
    acceptance-c added to the spec, an adds call on it linking no ruling."""
    w = World(s)
    added(w)
    asked(w, "adds", "acceptance-c", "adds c")
    assert s.gh.log() == [], s.gh.log()


def call_ruled_no_ask(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-ruled-no-ask: acceptance-c added to the spec, an adds call
    on it linking the owner's written ruling, nothing else in the inbox: logged, nothing raised,
    and the list says nothing needs the owner."""
    w = World(s)
    added(w)
    r = w.call("gh98", "adds", "acceptance-c", "adds c", "--ruling", RULING)
    assert r.out == f"logged: {SPEC.replace('.spec.html', '.calls.jsonl')} (commit it)", r.out
    assert w.inbox("list").out == EMPTY
    assert s.gh.log() == [], s.gh.log()


# The link a Linear target's tracker skill's issue-comment prints for the owner's approval.
LINEAR = "https://linear.app/acme/issue/ENG-123/b-holds#comment-7f3c2a1e"


def call_ruled_linear(s: Scratch) -> None:
    """A call's ruling is any tracker's comment link, not only GitHub's (issue-lifecycle
    #gates-tier-ruling, built for any target): an adds call linking a Linear comment is logged,
    nothing raised, and `octo-feather-spec-status check` passes it."""
    w = World(s)
    r = w.call("gh98", "adds", "acceptance-a", "a second case", "--ruling", LINEAR)
    assert r.out == f"logged: {SPEC.replace('.spec.html', '.calls.jsonl')} (commit it)", r.out
    w.show(
        "octo-feather-spec-status check", s.run([SPEC_STATUS, "check", "docs/specs"], cwd=w.repo)
    )
    assert w.inbox("list").out == EMPTY
    assert s.gh.log() == [], s.gh.log()


def call_many(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-many: lane gh98 logs four clarifying calls, no merge ask:
    the list shows one notice saying the lane made more than three calls, and no ask from it."""
    w = World(s)
    for n in (1, 2, 3):
        assert len(w.call("gh98", "clarifies", "acceptance-a", f"word a {n}").out.splitlines()) == 1
    assert w.inbox("list").out == EMPTY
    w.call("gh98", "clarifies", "acceptance-a", "word a 4")
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith(f"gh98-1  notice  {REPO}  nothing to answer  "), line
    want = "  lane gh98 made more than three spec calls: its fourth, of kind clarifies"
    assert want in line, line
    assert s.gh.log() == [], s.gh.log()


def changed(w: World) -> None:
    """Lane gh98's supervisor changes acceptance-b's spec text again, literal text in it written
    as HTML writes it (`&lt;slug&gt;`, as issue-lifecycle.spec.html's)."""
    spec = w.repo / SPEC
    spec.write_text(spec.read_text().replace("B holds.", "B holds for one case, &lt;slug&gt;."))


def call_ask_replaced(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-ask-replaced: the weakens call's ask gh98-1 raised, then
    the call's spec text changed: the list shows one ask for that call, gh98-2, as it now reads
    (show), and none for it as it read before (gh98-1 withdrawn, changed); listed again, the
    same."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    changed(w)
    for _ in (1, 2):
        (line,) = w.inbox("list").out.splitlines()
        assert line.startswith(f"gh98-2  approval  {REPO}  waits: lane gh98's supervisor  "), line
        assert line.endswith(f"  {title('weakens', 'acceptance-b', 'drop b')}  {ANSWERS}"), line
    now = w.inbox("show", "gh98-2").out
    assert "  acceptance-b: B holds for one case, <slug>.\n" in now, now
    old = w.inbox("show", "gh98-1").out
    assert old.startswith("ask gh98-1: approval, withdrawn\n"), old
    assert "  acceptance-b: B holds.\n" in old, old
    assert old.rstrip().endswith("> changed"), old
    assert s.gh.log() == [], s.gh.log()


def replaced(old: int, new: int) -> str:
    """The refusal on ask gh98-OLD once its call's text changed and gh98-NEW was raised for the
    call as it now reads (scripts/inbox.py, _holds), less its last word."""
    return (
        f"ask gh98-{old}: call changed since the ask (now ask gh98-{new}); ask gh98-{old} is "
        f"withdrawn (changed): answer ask gh98-{new}, the call as it now reads; nothing "
    )


def call_ask_changed_show(s: Scratch) -> None:
    """show on the weakens call's ask gh98-1 once its spec text changed, before any list (inbox
    #life-stale): refused, naming gh98-2, the ask raised for the call as it now reads, gh98-1
    withdrawn; then show gh98-1 prints its history (withdrawn, changed) and the list gh98-2
    alone."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    changed(w)
    r = w.inbox("show", "gh98-1", want=1)
    assert f"octo-feather-inbox show: {replaced(1, 2)}shown" in r.err.splitlines(), r.err
    old = w.inbox("show", "gh98-1").out
    assert old.startswith("ask gh98-1: approval, withdrawn\n"), old
    assert old.rstrip().endswith("> changed"), old
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-2  approval  "), line
    assert s.gh.log() == [], s.gh.log()


def call_ask_changed(s: Scratch) -> None:
    """The refusal of issue-lifecycle#acceptance-call-ask-changed through the terminal client (the
    criterion is Telegram's, a named gap: untagged): the weakens call's ask gh98-1, the call's spec
    text changed, then the owner's approve on gh98-1 is refused because the call changed since the
    ask, gh98-1 withdrawn, nothing posted; the list shows gh98-2 alone, and approve on gh98-1 again
    is refused as withdrawn."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    changed(w)
    r = w.inbox("answer", "gh98-1", "approve", want=1)
    assert f"octo-feather-inbox answer: {replaced(1, 2)}recorded" in r.err.splitlines(), r.err
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-2  approval  "), line
    r = w.inbox("answer", "gh98-1", "approve", want=1)
    assert "ask gh98-1 is withdrawn already" in r.err, r.err
    assert s.gh.log() == [], s.gh.log()


def call_ask_changed_words(s: Scratch) -> None:
    """The same refusal for the owner's messages (untagged, as call_ask_changed): the weakens
    call's ask gh98-1, its spec text changed, then the owner's words on gh98-1 are refused because
    the call changed since the ask, gh98-1 withdrawn; the text changed again, his more info on
    gh98-2 the same, gh98-2 withdrawn; the list shows gh98-3 alone, waiting for nobody's reply."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    changed(w)
    r = w.inbox("answer", "gh98-1", "--words", "why drop it?", want=1)
    assert f"octo-feather-inbox answer: {replaced(1, 2)}recorded" in r.err.splitlines(), r.err
    spec = w.repo / SPEC
    spec.write_text(spec.read_text().replace("for one case", "for two cases"))
    r = w.inbox("answer", "gh98-2", "more-info", want=1)
    assert f"octo-feather-inbox answer: {replaced(2, 3)}recorded" in r.err.splitlines(), r.err
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-3  approval  "), line
    assert line.endswith(ANSWERS), line
    assert s.gh.log() == [], s.gh.log()


def log_changed(w: World) -> None:
    """Lane gh98's supervisor edits the logged call's why in the call log by hand: the same anchors
    and text, another call (its identity is the complete call, why and evidence included)."""
    log = w.repo / SPEC.replace(".spec.html", ".calls.jsonl")
    (line,) = log.read_text().splitlines()
    log.write_text(json.dumps(json.loads(line) | {"why": "another reason"}) + "\n")


def call_ask_log_changed(s: Scratch) -> None:
    """The weakens call's ask gh98-1, then its call's why edited in the log (its spec text as
    asked): the list shows nothing for it, gh98-1 withdrawn (changed) and no ask raised in its
    place; an approve on gh98-1 is refused as withdrawn, nothing posted (inbox #life-stale)."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    log_changed(w)
    assert w.inbox("list").out == EMPTY
    old = w.inbox("show", "gh98-1").out
    assert old.startswith("ask gh98-1: approval, withdrawn\n"), old
    assert old.rstrip().endswith("> changed"), old
    r = w.inbox("answer", "gh98-1", "approve", want=1)
    assert "ask gh98-1 is withdrawn already" in r.err, r.err
    assert s.gh.log() == [], s.gh.log()


def call_ask_log_changed_answer(s: Scratch) -> None:
    """The same edit, then the owner's approve on gh98-1 before any list: refused because the call
    changed since the ask (the log holds no call as asked), gh98-1 withdrawn, nothing posted."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    log_changed(w)
    r = w.inbox("answer", "gh98-1", "approve", want=1)
    assert "ask gh98-1: call changed since the ask (" in r.err, r.err
    assert "holds no call as asked" in r.err, r.err
    want = (
        "; ask gh98-1 is withdrawn (changed): a call logged anew has its own ask, raised by "
        "octo-feather-spec-status call (octo-feather-inbox list); nothing recorded"
    )
    assert r.err.rstrip().endswith(want), r.err
    assert w.inbox("list").out == EMPTY
    assert s.gh.log() == [], s.gh.log()


def call_ask_two_specs(s: Scratch) -> None:
    """A call ask's subject is its spec's call (inbox #ask-life; the subject key: the repository,
    the lane, the spec, the complete call and its anchors' text): lane gh98 logs one weakens call
    on acceptance-b, field for field and in the same second, in x.spec.html and then in
    y.spec.html (a copy of x, accepted at its own commit): each raises its own ask, gh98-1 and
    gh98-2, and the list shows both, each naming its spec."""
    w = World(s)
    specs = w.repo / "docs" / "specs"
    (specs / "y.spec.html").write_text((specs / "x.spec.html").read_text())
    s.git(w.repo, "add", "-A")
    s.git(w.repo, "commit", "-qm", "spec y")
    status = json.loads((specs / "x.status.json").read_text()) | {"spec": "y.spec.html"}
    status["accepted_commit"] = s.git(w.repo, "rev-parse", "HEAD")
    (specs / "y.status.json").write_text(json.dumps(status, indent=2) + "\n")
    s.env["TESTKIT_NOW_FROZEN"] = "1"  # both calls in the same second: one call, field for field
    asked(w, "weakens", "acceptance-b", "drop b")
    r = w.call("gh98", "weakens", "acceptance-b", "drop b", spec="docs/specs/y.spec.html")
    want = title("weakens", "acceptance-b", "drop b").replace("x.spec.html", "y.spec.html")
    assert r.out.splitlines()[1:] == [f"inbox: ask gh98-2 is in the owner's inbox: {want}"], r.out
    (x, y) = w.inbox("list").out.splitlines()
    assert x.startswith("gh98-1  approval  "), x
    assert x.endswith(f"  {title('weakens', 'acceptance-b', 'drop b')}  {ANSWERS}"), x
    assert y.startswith("gh98-2  approval  "), y
    assert y.endswith(f"  {want}  {ANSWERS}"), y
    logged = [(specs / f"{n}.calls.jsonl").read_text() for n in ("x", "y")]
    assert logged[0] == logged[1], logged
    assert s.gh.log() == [], s.gh.log()


class Answering(World):
    """World with Herdr's supervisor and director panes (testkit/herdr.py, FAKE_HERDR: `prompts`
    the lines delivered) and gh answering only GROUP's real recordings (TAPES), or, recording
    (testkit/recorder.py), the real gh logging each call as GROUP; with no GROUP, gh answers
    nothing (it records any call it gets)."""

    def __init__(self, s: Scratch, group: str = "") -> None:
        recording = recorder.use(s)
        super().__init__(s)
        self.herdr = s.root / "herdr"
        self.herdr.mkdir()
        panes = {SUPERVISOR: agent(SUPERVISOR, "gh98", "idle")}
        panes[DIRECTOR] = agent(DIRECTOR, "director", "idle")
        (self.herdr / "agents.json").write_text(json.dumps(panes))
        s.env |= {"FAKE_HERDR": str(self.herdr), "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}"}
        if not group:
            return
        if recording:
            recorder.group(s, group)
        else:
            tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
            s.gh.store("tape.json", tapes[group])

    def prompts(self, pane: str) -> list[str]:
        p = self.herdr / "prompts"
        got = p.read_text().splitlines() if p.exists() else []
        return [x.split("\t", 1)[1] for x in got if x.startswith(f"{pane}\t")]


def told(kind: str, aid: str) -> str:
    """The director's line for lane gh98's call ask AID on its weakens call of acceptance-b."""
    want = title(kind, "acceptance-b", "drop b")
    return (
        f"inbox: ask {aid} raised in the owner's inbox for lane gh98 (call approval): {want}; the "
        "owner answers it, nothing to relay"
    )


def call_ask_told(s: Scratch) -> None:
    """inbox #raise-director-told: the weakens call's ask gh98-1 raised tells the director one
    fixed line; its spec text changed, the list's replacement gh98-2 one more; listed again,
    nothing more. The supervisor gets no line: nobody carries the ask."""
    w = Answering(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    assert w.prompts(DIRECTOR) == [told("weakens", "gh98-1")], w.prompts(DIRECTOR)
    changed(w)
    w.inbox("list")
    w.inbox("list")
    assert w.prompts(DIRECTOR) == [told("weakens", "gh98-1"), told("weakens", "gh98-2")]
    assert w.prompts(SUPERVISOR) == [], w.prompts(SUPERVISOR)
    assert s.gh.log() == [], s.gh.log()


def weakened(w: World) -> None:
    """Lane gh98's supervisor weakens acceptance-b in the spec."""
    spec = w.repo / SPEC
    spec.write_text(spec.read_text().replace("B holds.", "B holds for one case."))


def deny(w: Answering) -> Ran:
    """Lane gh98's supervisor weakens acceptance-b and logs that call (its ask gh98-1); the owner
    answers it deny in the terminal."""
    weakened(w)
    asked(w, "weakens", "acceptance-b", "drop b")
    return w.inbox("answer", "gh98-1", "deny")


def call_ask_denied(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-ask-denied: the owner's deny on the weakens call's ask says
    the answer recorded, its comment on the lane's issue (realcase #98) and lane gh98's supervisor
    woken, who gets one line naming the ask, deny and the rework; the director told; the ask is
    answered, out of the list."""
    w = Answering(s, "denied")
    lines = deny(w).out.splitlines()
    assert lines[0] == "inbox: answer to gh98-1 recorded: deny", lines
    assert lines[1] == f"comment: {DENIED_COMMENT}", lines
    assert lines[2] == f"lane gh98's supervisor woken ({SUPERVISOR})", lines
    (wake,) = w.prompts(SUPERVISOR)
    assert "ask gh98-1 " in wake, wake
    assert ": deny; send the call back as rework: revert its spec edit and set its `denied`" in wake
    raised, told = w.prompts(DIRECTOR)
    assert raised.startswith("inbox: ask gh98-1 raised in the owner's inbox for lane gh98 "), raised
    assert "answered deny on lane gh98's spec call (ask gh98-1)" in told, told
    assert w.inbox("list").out == EMPTY


def call_words_read(s: Scratch) -> None:
    """The owner's words on the weakens call's ask, read by lane gh98's supervisor as approve
    (inbox #answer-words): his read says the words read as approve and the ask answered, the
    comment on the lane's issue (realcase #98) quoting the words with the call as logged, its
    `Approves call:` line, the notice of the reading raised, and what to do: the call's line now
    links the comment as its ruling; the list shows only that notice. The one gh call is the
    recorded one (group read_approved), its body as recorded: the words, the reading and the
    call's `Approves call:` line as logged then."""
    w = Answering(s, "read_approved")
    weakened(w)
    asked(w, "weakens", "acceptance-b", "drop b")
    w.inbox("answer", "gh98-1", "--words", "fine, drop it")
    sup = {"HERDR_PANE_ID": SUPERVISOR}
    lines = w.inbox("read", "gh98-1", "approve", env=sup).out.splitlines()
    assert lines[0] == "inbox: the owner's words on gh98-1 read as approve; ask answered", lines
    link = lines[1].removeprefix("comment: ")
    assert link.startswith(f"https://github.com/{REPO}/issues/98#issuecomment-"), lines
    assert lines[2].startswith("notice gh98-2 raised: the owner's words on ask gh98-1, "), lines
    assert lines[3].startswith(f"do: his approval {link} is the call's ruling; the call now "), (
        lines
    )
    log = w.repo / SPEC.replace(".spec.html", ".calls.jsonl")
    (line,) = log.read_text().splitlines()
    assert json.loads(line)["ruling"] == link, line
    tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
    assert s.gh.log() == [r["request"] for r in tapes["read_approved"]], s.gh.log()
    (listed,) = w.inbox("list").out.splitlines()
    assert listed.startswith("gh98-2  notice  "), listed


def call_denied(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-denied: after the owner's deny, the supervisor acts on it:
    while the spec still carries the weakened text, the call set denied leaves that change named by
    no call (check fails naming acceptance-b); the spec edit reverted, check passes, and the calls
    listing shows the call DENIED with the role that made it."""
    w = Answering(s, "denied")
    deny(w)
    log = w.repo / SPEC.replace(".spec.html", ".calls.jsonl")
    (line,) = log.read_text().splitlines()
    c = json.loads(line) | {"denied": {"at": "2026-12-11T00:20:00Z", "note": "the owner denied"}}
    log.write_text(json.dumps(c) + "\n")
    r = s.run([SPEC_STATUS, "check", "docs/specs"], cwd=w.repo, want=1)
    assert "anchor acceptance-b changed since accepted_commit" in r.out + r.err, r.out + r.err
    spec = w.repo / SPEC
    spec.write_text(spec.read_text().replace("B holds for one case.", "B holds."))
    s.run([SPEC_STATUS, "check", "docs/specs"], cwd=w.repo)
    listed = w.calls().splitlines()
    (head,) = [x for x in listed if x.startswith("1. weakens")]
    assert head.startswith("1. weakens DENIED (2026-12-11T00:20:00Z: the owner denied): "), head
    assert ", lane gh98, role supervisor, " in head, head
    assert "1 call (1 weakens, 0 adds, 0 clarifies; 1 denied)." in listed, listed


if __name__ == "__main__":
    main(
        call_weakens,
        call_adds_asked,
        call_ruled_no_ask,
        call_ruled_linear,
        call_many,
        call_ask_replaced,
        call_ask_changed,
        call_ask_changed_show,
        call_ask_changed_words,
        call_ask_log_changed,
        call_ask_log_changed_answer,
        call_ask_two_specs,
        call_ask_told,
        call_words_read,
        call_ask_denied,
        call_denied,
    )
