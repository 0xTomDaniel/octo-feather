"""The scenarios of tests/gate/kit/test_prototype_state.py (its items), this file their command
(testkit.main): `octo-feather-prototype state` (issue #1441; what it reads and its rule:
`octo-feather-prototype --help`), through its CLI, Spec Chat's HTTP and git only, in the world of
tests/gate/kit/prototype_freeze.py (its Target: the fixture target, the pinned Spec Chat on
loopback, the session started; every process stopped when the scenario ends).

unfreeze: prototyping#acceptance-unfreeze on the candidate's screen, the owner's note posted
first as a draft, then handed off (which of the two is a note sent while frozen: --help, state).
disposable: state on a spike's session (`start spike q`, a scratch repo) refuses, exit 2.
"""

from __future__ import annotations

from prototype_freeze import MOCKUP, SLUG, P, Target, target
from testkit import Scratch, main, shaper_pane


def state(t: Target) -> str:
    return t.s.run([P, "state", SLUG], cwd=t.shape).out


def unfreeze(s: Scratch) -> None:
    """prototyping#acceptance-unfreeze (this file's docstring)."""
    with target(s) as t:
        assert state(t) == "state: live", state(t)  # started, never frozen
        t.prototype("Candidate one")
        out, _ = t.freeze()
        candidate = out.splitlines()[0].removeprefix("candidate: ")
        assert len(candidate) == 40, out
        assert state(t) == f"state: frozen\ncandidate: {candidate}", state(t)

        t.post(
            {
                "id": "u1",
                "event": "comment",
                "anchorId": "value",
                "target": None,
                "quote": None,
                "text": "Make the value bold",
            }
        )
        assert state(t) == f"state: frozen\ncandidate: {candidate}", f"a draft: {state(t)}"

        t.post(
            {
                "id": "h1",
                "event": "handoff",
                "events": ["u1"],
                "anchorId": "",
                "target": None,
                "text": "",
            }
        )
        page = MOCKUP.split("/docs/specs/", 1)[1]
        note = f"note: {page}: u1 on #value: 'Make the value bold'"
        want = f"state: live\nwithdrawn: {candidate}\n{note}"
        assert state(t) == want, state(t)


def disposable(s: Scratch) -> None:
    """A spike's session has no live or frozen state (this file's docstring)."""
    repo = s.root / "target"
    repo.mkdir()
    s.git(repo, "init", "-q", "-b", "main")
    s.git(repo, "commit", "-q", "--allow-empty", "-m", "main")
    shaper_pane(s)
    s.run([P, "start", "spike", "q", "--question", "Can it work?"], cwd=repo)
    try:
        r = s.run([P, "state", "q"], cwd=repo, want=2)
        assert "spike session: live and frozen are an evolutionary prototype's" in r.err, r.err
    finally:
        s.run([P, "end", "q"], cwd=repo)


if __name__ == "__main__":
    main(unfreeze, disposable)
