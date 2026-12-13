"""A lane's `just qc` proves prior criteria too (quality spec #qc-prior), on a scratch target lane:
its gate the kit's runner (tests/gate/ copied unchanged). Its spec, on main before tracking began,
holds acceptance-a (a passing tagged test, tests/a.sh), acceptance-b (a declared demo that fails)
and acceptance-c (neither); the lane adds acceptance-n (a passing demo) and initializes the status
file off main, as a spec PR does, so a, b and c read prior and n planned (issue-lifecycle
#spec-status-prior). Each criterion's contract entry declares its covered paths.

cheap: the lane's final full gate, claiming n, captures a's tagged test too (the prior rows join
the claims: tests/gate/conftest.py); `just qc STATUS 9 acceptance-n` then builds n and a with PR 9,
a with that gate's record and the head; b fails, a gap: it reads planned, its result marked prior
and naming its demo as what failed, and qc's exit is n's alone (0); c, neither, is not judged and
its row stays prior.

unproved: no claims gate at the head: `just qc STATUS 9 acceptance-n` gives a insufficient
evidence, marked prior, and its row stays prior, byte for byte; the exit is still n's (0).

withdrawn (lane gh1715, #1722): main holds the status file (a prior), the claims gate claims
a, `just qc STATUS 9 acceptance-n acceptance-a` builds a with PR 9; the lane then drops a's tag,
so no test or demo claims it, and `just qc STATUS 9 acceptance-n acceptance-a` gives a
insufficient evidence: its row reads prior again, as main has it, not planned.
The fake herdr, a pi that only logs: no model."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING

from qc_reprove import JUSTFILE, change, gate, just_qc, results, world
from testkit import ROOT, Scratch, kit, main
from testkit.qc import STATUS

if TYPE_CHECKING:
    from pathlib import Path

QC_TOML = """format = 2
[entry]
command = "true"
[capture]
prefix_env = "GATE_CASE_PREFIX"
results_env = "GATE_RESULTS"
[services]
[fixture]
[values]
[demo."demo#acceptance-n"]
command = "cat src/n"
covers = ["src/n"]
[demo."demo#acceptance-a"]
covers = ["src/a"]
[demo."demo#acceptance-b"]
command = "grep -q fixed src/b"
covers = ["src/b"]
[demo."demo#acceptance-c"]
covers = ["src/c"]
"""


def spec(*anchors: str) -> str:
    """The demo spec holding one criterion per anchor in ANCHORS."""
    rows = "".join(
        f'<p data-acceptance-criterion data-anchor="acceptance-{a}"><span data-acceptance-scenario>'
        f"Given a user, When acceptance-{a} runs,</span> <span data-acceptance-outcome>then it "
        "prints ok.</span></p>\n"
        for a in anchors
    )
    return (
        '<!doctype html>\n<html><body>\n<article data-spec-contract="shaped-sections-v1">\n'
        '<section data-spec-section="acceptance" data-anchor="acceptance" id="acceptance">\n'
        f"<h2>Acceptance criteria</h2>\n{rows}</section>\n</article>\n</body></html>\n"
    )


def build(p: Scratch) -> None:
    """Main: the spec with a, b and c, the gate, the contract and the code; then the lane: n added
    and the status file initialized there, committed (a, b and c prior, n planned)."""
    world(p, prepared=False)
    r = p.root / "repo"
    files = {
        "docs/specs/demo.spec.html": spec("a", "b", "c"),
        "tests/gate/conftest.py": (ROOT / "tests" / "gate" / "conftest.py").read_text(),
        "tests/gate/test_gate.py": (ROOT / "tests" / "gate" / "test_gate.py").read_text(),
        ".gitignore": ".pytest_cache/\n__pycache__/\n",
        "pytest.ini": "[pytest]\ntestpaths = tests/gate\n"
        "addopts = --strict-markers --junitxml=.pytest_cache/junit.xml\n",
        "qc.toml": QC_TOML,
        "justfile": JUSTFILE,
        "tests/a.sh": "#!/usr/bin/env bash\n# criterion: demo#acceptance-a\ncat src/a\n",
        "src/a": "a v1\n",
        "src/b": "b broken\n",
        "src/c": "c v1\n",
    }
    p.git(p.root, "init", "-q", "-b", "main", str(r))
    for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false")):
        p.git(r, "config", k, v)
    for name, text in files.items():
        (r / name).parent.mkdir(parents=True, exist_ok=True)
        (r / name).write_text(text)
    (r / "tests" / "a.sh").chmod(0o755)
    p.git(r, "add", "-A")
    p.git(r, "commit", "-qm", "main: a, b and c, before tracking")
    p.git(r, "checkout", "-qb", "lane")
    (r / "docs" / "specs" / "demo.spec.html").write_text(spec("n", "a", "b", "c"))
    (r / "src" / "n").write_text("n v1\n")
    p.git(r, "add", "-A")
    p.git(r, "commit", "-qm", "lane: n")
    short = p.git(r, "rev-parse", "--short", "HEAD")
    p.run([kit("octo-feather-spec-status"), "init", "docs/specs/demo.spec.html", short], cwd=r)
    p.git(r, "add", "-A")
    p.git(r, "commit", "-qm", "status")


def rows(r: Path) -> dict[str, dict[str, object]]:
    return json.loads((r / STATUS).read_text())["criteria"]


def lane(s: Scratch) -> tuple[Path, str]:
    """The prepared lane, its rows as init wrote them checked; (repo, head)."""
    r = world(s, name="qc-prior", make=build)
    got = {k: v["status"] for k, v in rows(r).items()}
    assert got == {
        "acceptance-n": "planned",
        "acceptance-a": "prior",
        "acceptance-b": "prior",
        "acceptance-c": "prior",
    }, got
    return r, s.git(r, "rev-parse", "HEAD")


def cheap(s: Scratch) -> None:
    """The gate captures prior a's tagged test; qc builds n and a in PR 9, b a gap, c untouched."""
    r, head = lane(s)
    c_row = json.dumps(rows(r)["acceptance-c"])
    out = gate(s, "demo#acceptance-n")
    m = re.search(
        r"^qc capture: demo#acceptance-a: record (\S+), 1 case\(s\): tests/a.sh passed$",
        out,
        re.MULTILINE,
    )
    assert m, f"the gate claiming n captured no record of prior a: {out}"
    q = just_qc(s, r, "9", "acceptance-n", want=0)
    res = results(s, head)
    assert set(res) == {"acceptance-n", "acceptance-a", "acceptance-b"}, res
    a, b, n = res["acceptance-a"], res["acceptance-b"], res["acceptance-n"]
    assert (a["verdict"], a.get("prior"), a["record"]) == ("pass", True, m.group(1)), a
    assert (b["verdict"], b.get("prior"), b.get("proof")) == ("fail", True, "demo"), b
    assert (n["verdict"], n.get("prior")) == ("pass", None), n
    now = rows(r)
    assert now["acceptance-a"] == {
        "status": "built",
        "pr": 9,
        "record": m.group(1),
        "commit": head,
        "tests": ["tests/a.sh"],
    }, now["acceptance-a"]
    assert (now["acceptance-n"]["status"], now["acceptance-n"]["pr"]) == ("built", 9), now
    assert now["acceptance-b"] == {"status": "planned", "pr": None}, now["acceptance-b"]
    assert json.dumps(now["acceptance-c"]) == c_row, now["acceptance-c"]
    assert re.search(r"^PASS acceptance-a: ", q.out, re.MULTILINE), q.out
    assert re.search(r"^  prior criterion: built with PR #9", q.out, re.MULTILINE), q.out
    assert re.search(r"^  prior criterion: a gap, its demo failed", q.out, re.MULTILINE), q.out


def unproved(s: Scratch) -> None:
    """No claims gate at the head: prior a is insufficient evidence and stays prior."""
    r, head = lane(s)
    before = (r / STATUS).read_text()
    a_row = re.search(r'"acceptance-a": \{[^}]*\}', before)
    just_qc(s, r, "9", "acceptance-n", want=0)
    a = results(s, head)["acceptance-a"]
    assert (a["verdict"], a.get("prior")) == ("insufficient evidence", True), a
    after = (r / STATUS).read_text()
    assert a_row, before
    assert a_row.group(0) in after, after


def withdrawn(s: Scratch) -> None:
    """A prior criterion claimed, built, then its claim withdrawn: named again, it reads prior."""
    r, _ = lane(s)
    s.git(r, "branch", "-f", "main", "HEAD")  # the status file on main, a prior there
    was = rows(r)["acceptance-a"]
    gate(s, "demo#acceptance-n demo#acceptance-a")
    just_qc(s, r, "9", "acceptance-n", "acceptance-a", want=0)
    built = rows(r)["acceptance-a"]
    assert (built["status"], built["pr"]) == ("built", 9), built
    head = change(s, r, "lane: drop a's tag", {"tests/a.sh": "#!/usr/bin/env bash\ncat src/a\n"})
    just_qc(s, r, "9", "acceptance-n", "acceptance-a", want=2)
    a = results(s, head)["acceptance-a"]
    assert a["verdict"] == "insufficient evidence", a
    now = rows(r)["acceptance-a"]
    assert now == was == {"status": "prior", "pr": None}, now


if __name__ == "__main__":
    main(cheap, unproved, withdrawn)
