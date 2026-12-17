"""The scenarios of tests/gate/kit/test_inbox_call.py (its items), this file their command
(testkit.main): a spec call that adds or weakens, linking no ruling of the owner, logged with
`octo-feather-spec-status call`, raises an approval ask in the owner's inbox at once; a ruled call
raises nothing; a lane's fourth call stays a notice; a call whose spec text changed after its ask
has that ask withdrawn and one ask for it as it now reads (what each command does: their --help;
issue-lifecycle #gates-call-loudness, #gates-call-decision; inbox #kinds, #ask-life, #answering;
issue 1788). Offline and with no forge: neither command reads GitHub or a pane here, and the
testkit's gh records any call it gets.

The world: inbox_notice's World (its docstring): lane gh98's record, the director, a scratch
target repo whose docs/specs/x.spec.html holds acceptance-a and acceptance-b. What the tests
observe: the commands' output only.
"""

from __future__ import annotations

from inbox_notice import EMPTY, REPO, SPEC, SPEC_STATUS, World
from testkit import Ran, Scratch, main

ANSWERS = "answers: approve, deny, more info"
RULING = "https://github.com/0xTomDaniel/octo-feather-realcase/issues/20"


def title(kind: str, criterion: str, what: str) -> str:
    return f"lane gh98 logged a spec call that {kind} criterion {criterion} of x.spec.html: {what}"


def call(w: World, kind: str, criterion: str, what: str, *more: str) -> Ran:
    """Lane gh98's supervisor logs a call of KIND on CRITERION, with MORE arguments (--ruling)."""
    args = [SPEC, "--lane", "gh98", "--kind", kind, "--anchor", criterion]
    args += ["--criterion", criterion, "--what", what, "--why", f"why {what}"]
    args += ["--evidence", f"a failing command for {what}", *more]
    r = w.s.run([SPEC_STATUS, "call", *args], cwd=w.repo)
    return w.show(f"octo-feather-spec-status call {' '.join(args)}", r)


def asked(w: World, kind: str, criterion: str, what: str) -> None:
    """Lane gh98's call of KIND, no ruling: its ask gh98-1 raised, and the list's one line names
    the lane and the call, its supervisor waiting and nothing blocked (the lane keeps working:
    issue-lifecycle #gates-call-decision), offering approve, deny and more info."""
    want = title(kind, criterion, what)
    r = call(w, kind, criterion, what)
    assert r.out.splitlines()[1:] == [f"inbox: ask gh98-1 is in the owner's inbox: {want}"], r.out
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith(
        f"gh98-1  approval  {REPO}  waits: lane gh98's supervisor  blocks: nothing  "
    ), line
    assert line.endswith(f"  {want}  {ANSWERS}"), line


def call_weakens(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-weakens: a weakens call linking no ruling: the list shows
    an ask naming lane gh98 and the call, offering approve, deny and more info."""
    w = World(s)
    asked(w, "weakens", "acceptance-b", "drop b")
    assert s.gh.log() == [], s.gh.log()


def call_adds_asked(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-adds-asked: the same for a call that adds a criterion."""
    w = World(s)
    asked(w, "adds", "acceptance-a", "a second case")
    assert s.gh.log() == [], s.gh.log()


def call_ruled_no_ask(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-ruled-no-ask: an adds call linking the owner's written
    ruling, nothing else in the inbox: logged, nothing raised, and the list says nothing needs the
    owner."""
    w = World(s)
    r = call(w, "adds", "acceptance-a", "a second case", "--ruling", RULING)
    assert r.out == f"logged: {SPEC.replace('.spec.html', '.calls.jsonl')} (commit it)", r.out
    assert w.inbox("list").out == EMPTY
    assert s.gh.log() == [], s.gh.log()


def call_many(s: Scratch) -> None:
    """issue-lifecycle#acceptance-call-many: lane gh98 logs four clarifying calls, no merge ask:
    the list shows one notice saying the lane made more than three calls, and no ask from it."""
    w = World(s)
    for n in (1, 2, 3):
        assert len(call(w, "clarifies", "acceptance-a", f"word a {n}").out.splitlines()) == 1
    assert w.inbox("list").out == EMPTY
    call(w, "clarifies", "acceptance-a", "word a 4")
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
    assert "ask gh98-1: call changed since the ask (now ask gh98-2)" in r.err, r.err
    assert "ask gh98-1 is withdrawn (changed), the answer not recorded" in r.err, r.err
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
    assert "ask gh98-1: call changed since the ask (now ask gh98-2)" in r.err, r.err
    assert "ask gh98-1 is withdrawn (changed), the answer not recorded" in r.err, r.err
    spec = w.repo / SPEC
    spec.write_text(spec.read_text().replace("for one case", "for two cases"))
    r = w.inbox("answer", "gh98-2", "more-info", want=1)
    assert "ask gh98-2: call changed since the ask (now ask gh98-3)" in r.err, r.err
    assert "ask gh98-2 is withdrawn (changed), the answer not recorded" in r.err, r.err
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-3  approval  "), line
    assert line.endswith(ANSWERS), line
    assert s.gh.log() == [], s.gh.log()


if __name__ == "__main__":
    main(
        call_weakens,
        call_adds_asked,
        call_ruled_no_ask,
        call_many,
        call_ask_replaced,
        call_ask_changed,
        call_ask_changed_words,
    )
