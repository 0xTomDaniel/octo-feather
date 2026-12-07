"""Built needs covered paths (quality spec #qc-results, #acceptance-built-needs-paths), through
`just qc` on a scratch target lane: its gate the kit's runner (tests/gate/ copied unchanged), two
criteria each with a passing tagged test (tests/a.sh, tests/b.sh), its contract (qc.toml)
declaring covered paths for acceptance-b alone (lib/), none for acceptance-a.

bare: the lane's final full gate, claiming both, captures both tests' records; `just qc STATUS 7
acceptance-a acceptance-b` then gives a insufficient evidence naming the covered paths as missing
(exit 2), its row planned, while b passes and reads built. The fake herdr, a pi that only logs: no
model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from qc_reprove import JUSTFILE, change, gate, just_qc, results, row, world
from testkit import ROOT, Scratch, main
from testkit.qc import target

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
[demo."demo#acceptance-b"]
covers = ["lib/"]
"""


def build(p: Scratch) -> None:
    """The target on main: both criteria tagged, b's paths declared, nothing built."""
    world(p, prepared=False)
    target(
        p,
        {
            "tests/gate/conftest.py": (ROOT / "tests" / "gate" / "conftest.py").read_text(),
            "tests/gate/test_gate.py": (ROOT / "tests" / "gate" / "test_gate.py").read_text(),
            ".gitignore": ".pytest_cache/\n__pycache__/\n",
            "pytest.ini": "[pytest]\ntestpaths = tests/gate\n"
            "addopts = --strict-markers --junitxml=.pytest_cache/junit.xml\n",
            "qc.toml": QC_TOML,
            "justfile": JUSTFILE,
            "tests/a.sh": "#!/usr/bin/env bash\n# criterion: demo#acceptance-a\ncat src/a\n",
            "tests/b.sh": "#!/usr/bin/env bash\n# criterion: demo#acceptance-b\ncat lib/b\n",
            "src/a": "a v1\n",
            "lib/b": "b v1\n",
        },
        exe=("tests/a.sh", "tests/b.sh"),
    )


def bare(s: Scratch) -> None:
    """A claimed criterion whose tagged test passes and whose contract declares no covered path:
    insufficient evidence naming the covered paths, planned; the one with paths passes."""
    r: Path = world(s, name="built-needs-paths", make=build)
    s.git(r, "checkout", "-qb", "lane")
    head = change(s, r, "lane: a and b", {"src/a": "a v2\n", "lib/b": "b v2\n"})
    gate(s, "demo#acceptance-a demo#acceptance-b")
    q = just_qc(s, r, "7", "acceptance-a", "acceptance-b", want=2)
    res = results(s, head)
    a, b = res["acceptance-a"], res["acceptance-b"]
    assert (a["verdict"], a["decision"], a["head"]) == (
        "insufficient evidence",
        "tagged test assertions",
        head,
    ), a
    assert a["record"], f"a's tagged test left no record: {a}"
    assert any("covered paths" in m for m in a["missing"]), a
    assert "covered paths" in q.out, q.out
    assert row(r, "a") == {"status": "planned", "pr": None}, row(r, "a")
    assert (b["verdict"], row(r, "b")["status"], row(r, "b")["pr"]) == ("pass", "built", 7), (
        b,
        row(r, "b"),
    )


if __name__ == "__main__":
    main(bare)
