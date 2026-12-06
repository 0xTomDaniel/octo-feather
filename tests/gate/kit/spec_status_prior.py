"""The `prior` row status of `octo-feather-spec-status` (issue-lifecycle #spec-status-prior,
#acceptance-status-prior-revision, -check, -text, -never-up, -set-built; #1486), as scenarios
(testkit.main). Driven only through the CLI, on scratch git repos (spec_revision_init.Repo):
the accepted spec (criteria a, b, c: tests/fixtures/spec-status/revision/accepted.spec.html) is
committed on main, the default branch, and the status file is written on branch lane off it. What
init, check and show do with prior rows: `octo-feather-spec-status` usage."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from spec_revision_init import PLANNED, Repo, S, row
from testkit import main

if TYPE_CHECKING:
    from testkit import Scratch

PRIOR = '{\n      "status": "prior",\n      "pr": null\n    }'
OK = "spec-status: ok (1 status files)"
A_TEXT = "When acceptance-a runs,"


def on_main(s: Scratch) -> tuple[Repo, str]:
    """A repo whose main holds the accepted spec and no status file, checked out on a new branch
    lane2 off it; main's sha."""
    r = Repo(s)
    s.git(r.root, "checkout", "-q", "main")
    sha = r.spec_from("accepted.spec.html", "spec on main")
    s.git(r.root, "checkout", "-q", "-b", "lane2")
    return r, sha


def changed_a(r: Repo, msg: str) -> str:
    """The spec with criterion a's text changed, committed: its sha."""
    r.spec.write_text(r.spec.read_text().replace(A_TEXT, "When acceptance-a runs twice,"))
    return r.commit(msg)


def check_fails(r: Repo, cid: str, *said: str) -> str:
    """check exits 1, a line naming the status file and CID with each SAID; its stderr."""
    err = r.s.run([S, "check", str(r.dir)], want=1).err
    line = next((ln for ln in err.splitlines() if ln.startswith(f"{r.st}: {cid}: ")), None)
    assert line is not None, f"check named no {r.st}: {cid}: {err}"
    for w in said:
        assert w in line, f"check's line on {cid} did not say {w!r}: {line}"
    return err


def first_init(s: Scratch) -> None:
    """The demo: the default branch holds the spec, no status file; on a lane the owner accepts
    a revision changing a and adding d. init writes b and c prior, a and d planned, prior_at main's
    commit; check passes; show counts planned, prior and built apart."""
    r, base = on_main(s)
    r.spec.write_text(r.spec.read_text().replace("</section>", (
        '<p data-acceptance-criterion data-anchor="acceptance-d"><span data-acceptance-scenario>'
        "Given a user, When acceptance-d runs,</span> <span data-acceptance-outcome>then it prints "
        "ok.</span></p>\n</section>")))  # fmt: skip
    c = changed_a(r, "revision: a changed, d added")
    r.init(c)
    want = (
        f'{{\n  "spec": "demo.spec.html",\n  "accepted_commit": "{c}",\n  "prior_at": "{base}",\n'
        f'  "criteria": {{\n    "acceptance-a": {PLANNED},\n    "acceptance-b": {PRIOR},\n'
        f'    "acceptance-c": {PRIOR},\n    "acceptance-d": {PLANNED}\n  }}\n}}\n'
    )
    assert r.st.read_text() == want, f"first init wrote:\n{r.st.read_text()}"
    r.commit("status")
    assert r.s.run([S, "check", str(r.dir)]).out == OK
    out = r.s.run([S, "show", str(r.st)]).out
    said = (
        f"  acceptance-b: prior (neither owed nor proven: the default branch had it at {base[:12]})"
    )
    assert said in out, out
    assert "  acceptance-a: planned" in out, out
    assert "  2 planned, 2 prior, 0 built: " in out, out


def revision(s: Scratch) -> None:
    """#acceptance-status-prior-revision: a, b, c prior; a lane builds b; an accepted revision
    changes a's text: init makes a planned, keeps b built and c prior byte for byte, prior_at
    unmoved."""
    r, base = on_main(s)
    c1 = base
    r.init(c1)
    assert list(r.criteria().values()) == [{"status": "prior", "pr": None}] * 3, r.st.read_text()
    r.built("7", "acceptance-b", "--record", "20261205T100000Z-0b0b0b0b", "--commit", c1)
    r.commit("status; b built")
    text = r.st.read_text()
    c2 = changed_a(r, "revision accepted: a changed")
    r.init(c2)
    got = r.st.read_text()
    assert row(got, "acceptance-a") == f'    "acceptance-a": {PLANNED}', got
    assert row(got, "acceptance-b") == row(text, "acceptance-b"), f"b not kept:\n{got}"
    assert row(got, "acceptance-c") == f'    "acceptance-c": {PRIOR}', got
    assert json.loads(got)["prior_at"] == base, got


def prior_check(s: Scratch) -> None:
    """#acceptance-status-prior-check: a prior row with a pr, then one with an evidence link:
    check fails naming the file and that criterion."""
    r, _ = on_main(s)
    r.init(r.s.git(r.root, "rev-parse", "HEAD"))
    r.commit("status")
    assert r.s.run([S, "check", str(r.dir)]).out == OK
    good = r.st.read_bytes()
    r.with_row("acceptance-a", {"status": "prior", "pr": 7})
    check_fails(r, "acceptance-a", "a prior criterion has pr null")
    r.st.write_bytes(good)
    tests: list[str] = []
    link = {"record": "20261205T100000Z-0b0b0b0b", "commit": "0" * 40, "tests": tests}
    r.with_row("acceptance-b", {"status": "prior", "pr": None, **link})
    check_fails(r, "acceptance-b", "a prior criterion names no evidence")


def prior_text(s: Scratch) -> None:
    """#acceptance-status-prior-text: a prior, its text changed since prior_at and accepted with
    no init after it: check fails naming the file and a, it is planned now; b and c pass."""
    r, base = on_main(s)
    r.init(r.s.git(r.root, "rev-parse", "HEAD"))
    r.commit("status")
    c2 = changed_a(r, "a changed")
    r.st.write_text(json.dumps({**r.status(), "accepted_commit": c2}, indent=2) + "\n")
    err = check_fails(r, "acceptance-a", f"text changed since prior_at {base[:12]}", "planned now")
    assert "acceptance-b" not in err, err
    assert "acceptance-c" not in err, err


def never_up(s: Scratch) -> None:
    """#acceptance-status-prior-never-up: main's copy has its prior set and holds a planned; a
    lane marks a prior: check fails naming the file and a. A moved prior_at fails too. In a clone
    with no default branch, check skips the rule and says so on stdout."""
    r, _ = on_main(s)
    changed_a(r, "a changed")
    head = r.s.git(r.root, "rev-parse", "HEAD")
    r.init(head)
    assert r.criteria()["acceptance-a"] == {"status": "planned", "pr": None}, r.st.read_text()
    r.commit("status")
    s.git(r.root, "checkout", "-q", "main")
    s.git(r.root, "merge", "-q", "--ff-only", "lane2")
    s.git(r.root, "checkout", "-q", "-b", "lane3")
    assert r.s.run([S, "check", str(r.dir)]).out == OK
    good = r.st.read_bytes()
    r.with_row("acceptance-a", {"status": "prior", "pr": None})
    r.st.write_text(json.dumps({**r.status(), "prior_at": head}, indent=2) + "\n")
    r.commit("a prior, its text from head")
    err = check_fails(r, "acceptance-a", "prior only falls", "holds it planned, not prior")
    assert "prior_at is written once" in err, err
    s.git(r.root, "branch", "-q", "-m", "main", "trunk")
    out = r.s.run([S, "check", str(r.dir)]).out
    assert "no default branch readable" in out, out
    assert out.endswith(OK), out
    r.st.write_bytes(good)


def set_built(s: Scratch) -> None:
    """#acceptance-status-prior-set-built: main's copy, from before prior sets, holds a built and
    b planned, no prior_at; a lane gives it its first set marking a and b prior: check fails
    naming the file and a, never b."""
    r, base = on_main(s)
    r.init(base)
    r.built("7", "acceptance-a", "--record", "20261205T100000Z-0a0a0a0a", "--commit", base)
    data = r.status()
    data.pop("prior_at")
    data["criteria"] = {**r.criteria(), "acceptance-b": {"status": "planned", "pr": None},
                        "acceptance-c": {"status": "planned", "pr": None}}  # fmt: skip
    r.st.write_text(json.dumps(data, indent=2) + "\n")
    r.commit("status before prior sets")
    s.git(r.root, "checkout", "-q", "main")
    s.git(r.root, "merge", "-q", "--ff-only", "lane2")
    s.git(r.root, "checkout", "-q", "-b", "lane3")
    assert r.s.run([S, "check", str(r.dir)]).out == OK
    r.st.write_text(json.dumps({**data, "prior_at": base}, indent=2) + "\n")
    r.with_row("acceptance-b", {"status": "prior", "pr": None})
    assert r.s.run([S, "check", str(r.dir)]).out == OK, "a first set marking b prior is refused"
    r.with_row("acceptance-a", {"status": "prior", "pr": None})
    first = "a first prior set marks prior only a row"
    err = check_fails(r, "acceptance-a", first, "holds it built with PR #7")
    assert f"{r.st}: acceptance-b" not in err, err


if __name__ == "__main__":
    main(first_init, revision, prior_check, prior_text, never_up, set_built)
