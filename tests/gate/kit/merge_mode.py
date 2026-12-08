"""The scenarios of tests/gate/kit/test_merge_mode.py (its items), this file their command
(testkit.main): the kickoff check's merge mode (prototyping #to-main-merge-mode,
#acceptance-merge-mode; ADR 0032 Consequences; #1464). scripts/octo-feather-accepted, on a spec
accepted at a prototype candidate, reads the target's setting as gh reports it (`gh repo view
--json mergeCommitAllowed`) and refuses a repository that does not allow merge commits, naming
GitHub's "Allow merge commits"; scripts/octo-feather-spec-pr, whose accepted step runs it, stops
there with nothing pushed. A spec accepted without a prototype reads no setting.

Driven only as commands, in a scratch clone of a bare local origin (spec_pr.py's Target), the
candidate built with plain git by testkit/prototype.py (lane 1's layout). GitHub answers only
real gh's, unmodified, replayed from tapes testkit/capture.py recorded (reads only):
- merge-mode-forbidden.json: the answer in a clone of public projects we do not own whose merge
  commits are off (its scenario lists two, so a refresh survives one changing; when both have, the
  refresh fails naming them). The refusal is asserted given that recorded answer, never that the
  project keeps its setting.
- merge-mode-allowed.json: the realcase repository's own answer, merge commits allowed (also
  replayed by spec_pr.py's realcase prototype demo).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from spec_pr import OVERLAP, RECORDINGS, V1, Target, acc, fixture
from testkit import kit, main
from testkit.prototype import freeze

if TYPE_CHECKING:
    from testkit import Scratch

ACCEPTED = kit("octo-feather-accepted")
SPEC = "docs/specs/a.spec.html"
READ = "repo view --json mergeCommitAllowed"
SETTING = 'GitHub\'s "Allow merge commits"'
FORBIDDEN = RECORDINGS / "merge-mode-forbidden.json"
ALLOWED = RECORDINGS / "merge-mode-allowed.json"
OFF = '{"mergeCommitAllowed":false}\n'


def recorded(tape: str, *answers: dict[str, object]) -> list[dict[str, object]]:
    """The open PR list the spec PR's overlap step reads (the realcase demo's answer), then
    ANSWERS: the recordings gh replays (tape.json)."""
    overlap = json.loads((RECORDINGS / tape).read_text())
    return [*(r for r in overlap if r["request"] == OVERLAP), *answers]


def off() -> dict[str, object]:
    """A recording of merge-mode-forbidden.json whose project still answered merge commits off."""
    return next(r for r in json.loads(FORBIDDEN.read_text()) if r["out"] == OFF)


def target(s: Scratch, *, prototype: bool) -> tuple[Target, str]:
    """A scratch target on spec/p: a.spec.html seeded, and when PROTOTYPE a prototype (app.py,
    outside docs/) frozen into a candidate; the owner's Accept of the spec at the branch's tip,
    which it returns."""
    t = Target(s, "spec/p")
    t.scratch("spec/p", {"README": "r\n"})
    base = t.commit("spec(a): seed", {SPEC: fixture("a.spec.html")})
    if prototype:
        t.git("checkout", "-q", "-b", "prototype/p")
        proto = t.commit("prototype: v1", {"app.py": "v1\n"})
        t.git("checkout", "-q", "spec/p")
        freeze(t.git, "p", base, proto)
    c = t.git("rev-parse", "HEAD")
    t.accept(SPEC, "p", "spec:p:p::" + SPEC, c, acc("acc1", V1))
    return t, c


def refused(s: Scratch) -> None:
    """prototyping#acceptance-merge-mode, the refusal: spec/p accepted at a prototype candidate, gh
    answering as recorded in a clone of a public project with merge commits off. The kickoff check
    exits 1, naming GitHub's "Allow merge commits" setting and the candidate; its one gh call the
    setting's read. octo-feather-spec-pr (no --dry-run) exits 1 at its accepted step, with that
    reason: only overlap ok before it, no strip commit (HEAD the candidate), origin holding no
    spec/p, no gh call but the open PR list and the setting's read (no PR opened)."""
    t, c = target(s, prototype=True)
    s.gh.store("tape.json", recorded("spec-pr-realcase.json", off()))
    r = s.run([ACCEPTED, SPEC, "--slug", "p"], want=1, cwd=t.w)
    assert SETTING in r.out, r.out
    assert c[:12] in r.out, r.out
    assert s.gh.log() == [READ], s.gh.log()
    s.gh.store("tape.json", recorded("spec-pr-realcase.json", off()))
    n = len(s.gh.log())
    r = t.run(1, "--notes", str(t.notes))
    lines = r.out.splitlines()
    assert [x.split(": ", 1)[0] for x in lines] == ["overlap", "accepted"], r.out
    assert lines[-1].startswith("accepted: refused: "), r.out
    assert SETTING in lines[-1], r.out
    assert t.git("rev-parse", "HEAD") == c, "a refused run committed"
    assert "refs/heads/spec/p" not in t.on_origin(), t.on_origin()
    assert s.gh.log()[n:] == [OVERLAP, READ], s.gh.log()


def allowed(s: Scratch) -> None:
    """prototyping#acceptance-merge-mode, the pass: the same target, gh answering as the realcase
    repository did (merge commits allowed): the kickoff check exits 0, `accepted <candidate> ...`,
    its one gh call the setting's read."""
    t, c = target(s, prototype=True)
    s.gh.store("tape.json", json.loads(ALLOWED.read_text()))
    r = s.run([ACCEPTED, SPEC, "--slug", "p"], want=0, cwd=t.w)
    assert r.out.startswith(f"accepted {c} slug=p "), r.out
    assert s.gh.log() == [READ], s.gh.log()


def no_prototype(s: Scratch) -> None:
    """prototyping#acceptance-merge-mode, the rule's scope: spec/p accepted at a commit that is no
    prototype candidate, gh holding no recording (any call fails): the kickoff check exits 0,
    `accepted <commit> ...`, and makes no gh call: no setting read."""
    t, c = target(s, prototype=False)
    s.gh.store("tape.json", [])
    r = s.run([ACCEPTED, SPEC, "--slug", "p"], want=0, cwd=t.w)
    assert r.out.startswith(f"accepted {c} slug=p "), r.out
    assert s.gh.log() == [], s.gh.log()


if __name__ == "__main__":
    main(refused, allowed, no_prototype)
