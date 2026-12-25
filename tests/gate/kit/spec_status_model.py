"""The scenario of tests/gate/kit/test_spec_status_model.py (its item), this file its command
(testkit.main): `octo-feather-spec-status check` on a lane row stale by model against the default
branch's copy (issue-lifecycle #spec-status-model, #acceptance-status-model-falls; #1866). Driven
only through the CLI, on a scratch git repo (spec_revision_init.Repo): main, the default branch,
holds the accepted spec (criteria a, b, c), role files agents/worker.md and agents/reviewer.md and
the status file with a built, not stale by model, b prior and c planned; the lane branches off
it. What check reads: `octo-feather-spec-status` usage.

  model_falls  a lane marking a stale by model for worker, no role file changed: check fails
           naming the status file, acceptance-a and worker; the lane changing worker's model line:
           passes; a row naming reviewer and worker, only worker's model changed: fails naming
           reviewer, never worker; a lane off a main whose copy already holds a stale by model for
           worker: passes. The same lane marking b (prior on main) and c (planned on main) stale by
           model for worker: fails naming each; a lane adding criterion d, built stale by model for
           worker (no row on main): fails naming d.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from spec_revision_init import S
from spec_status_prior import OK, on_main
from testkit import main

if TYPE_CHECKING:
    from spec_revision_init import Repo
    from testkit import Scratch

LINK = ("--record", "20261205T100000Z-0a0a0a0a", "--commit")


def role(r: Repo, name: str, model: str) -> None:
    """agents/NAME.md, its frontmatter naming MODEL."""
    p = r.root / "agents" / f"{name}.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text(f"---\nname: {name}\nmodel: {model}\nthinking: high\n---\n\n# {name}\n")


def built_a(r: Repo, base: str, *roles: str, cid: str = "acceptance-a") -> None:
    """CID built in PR 7 with an evidence link, stale by model for each of ROLES."""
    moved = [x for ro in roles for x in ("--stale-by-model", ro)]
    r.built("7", cid, *LINK, base, *moved)


def fails(r: Repo, *roles: str, cid: str = "acceptance-a") -> str:
    """check exits 1 naming the status file, CID and each of ROLES; its stderr."""
    err = r.s.run([S, "check", str(r.dir)], want=1).err
    lines = [ln for ln in err.splitlines() if ln.startswith(f"{r.st}: {cid}: ")]
    for ro in roles:
        assert any(f"stale by model for {ro}" in ln for ln in lines), f"no line on {ro}: {err}"
    return err


def model_falls(s: Scratch) -> None:
    """issue-lifecycle#acceptance-status-model-falls (the module docstring)."""
    r, base = on_main(s)
    role(r, "worker", "m-old")
    role(r, "reviewer", "m-rev")
    r.init(base)
    built_a(r, base)
    r.with_row("acceptance-c", {"status": "planned", "pr": None})
    r.commit("main: a built, not stale by model; b prior; c planned")
    s.git(r.root, "checkout", "-q", "main")
    s.git(r.root, "merge", "-q", "--ff-only", "lane2")
    s.git(r.root, "checkout", "-q", "-b", "lane3")
    assert r.s.run([S, "check", str(r.dir)]).out == OK

    built_a(r, base, "worker")
    r.commit("a stale by model for worker")
    fails(r, "worker")

    role(r, "worker", "m-new")
    r.commit("worker's model changed")
    assert r.s.run([S, "check", str(r.dir)]).out == OK, "a lane that changed worker's model"

    built_a(r, base, "reviewer", "worker")
    r.commit("a stale by model for reviewer and worker")
    err = fails(r, "reviewer")
    assert "stale by model for worker" not in err, err

    s.git(r.root, "checkout", "-q", "main")
    built_a(r, base, "worker")
    r.commit("main: a stale by model for worker")
    s.git(r.root, "checkout", "-q", "-b", "lane4")
    assert r.s.run([S, "check", str(r.dir)]).out == OK, "the default copy already held it"

    for cid in ("acceptance-b", "acceptance-c"):  # main holds b prior, c planned
        built_a(r, base, "worker", cid=cid)
    r.commit("b and c built, stale by model for worker")
    for cid in ("acceptance-b", "acceptance-c"):
        fails(r, "worker", cid=cid)

    s.git(r.root, "checkout", "-q", "-b", "lane5", "main")
    r.spec.write_text(r.spec.read_text().replace("</section>", (
        '<p data-acceptance-criterion data-anchor="acceptance-d"><span data-acceptance-scenario>'
        "Given a user, When acceptance-d runs,</span> <span data-acceptance-outcome>then it prints "
        "ok.</span></p>\n</section>")))  # fmt: skip
    rev = r.commit("revision: d added")
    r.init(rev)
    built_a(r, base, "worker", cid="acceptance-d")
    r.commit("d built, stale by model for worker: main holds no row d")
    fails(r, "worker", cid="acceptance-d")


if __name__ == "__main__":
    main(model_falls)
