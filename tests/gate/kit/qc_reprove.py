"""A lane proves again what its own commits make stale (quality spec #qc-reprove), through `just
qc` on a scratch target lane: its gate the kit's runner (tests/gate/ copied unchanged), its spec's
two criteria built on main by PR 5 (`just qc` there): acceptance-a by a demo covering src/a,
acceptance-b by a tagged test (tests/b.sh) its entry covering the folder lib.

reproved: a lane branch whose one commit changes src/a and lib/b, claiming nothing. Its final full
gate, told an empty claims list, captures b's tagged test (the stale set joins the claims:
tests/gate/conftest.py); `just qc STATUS 9` with no id then judges both at the head, a from its
demo, b from that gate's record, and its report and output mark each made stale by this lane,
naming the changed path.

failed_again: a lane whose commit breaks src/a: `just qc` fails acceptance-a, its row now
planned; the next `just qc`, after an unrelated commit, still judges it made stale by this lane
(the built rows read as the default branch has them), and once a commit fixes src/a it passes.

kept: a lane whose one commit changes src/a: `just qc STATUS 9` passes a again, and its row, read
through `octo-feather-spec-status show`, is built with PR 5, the new record and the lane head.

claimed: a lane whose commit breaks src/a, claiming acceptance-a: `just qc STATUS 9 acceptance-a`
fails it and its row reads planned, never PR 9; once a commit fixes src/a it passes, its row
built with the lane's PR 9, the new record and head (quality spec #qc-results).

carried: that lane's next own commit changes only notes: `just qc STATUS 9` carries a's pass from
the lane's own report at the earlier head (quality spec #qc-carry), its row still PR 5 with that
record and head.

main_merge: a lane whose only change to a covered path (src/a) came by a merge of main: `just qc`
with no id judges nothing and writes no report. Its next own commit changes lib/b: qc judges b
alone, marked with lib/b; a, whose path only the merge changed, is not in the report.

shared: another target whose two criteria declare the same demo command, one printing a random
token (a run of its own prints its own), acceptance-a covering src/a and acceptance-b src/b, both
built on main by PR 5. A lane commit changing both: `just qc STATUS 9` judges both from one run
of that command, the report naming that run for each and both records holding its one token. The
fake herdr, a pi that only logs: no model."""

from __future__ import annotations

import json
import re
import subprocess
from typing import TYPE_CHECKING, Any, cast

from testkit import ROOT, Ran, Scratch, kit, main, tool_homes
from testkit.qc import LIMIT_S, STATUS, qc, reports, target

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

CLAIMS = "OCTO_FEATHER_QC_CLAIMS"
JUSTFILE = """set positional-arguments
export GATE_RECIPES := "check-ok"
export OCTO_FEATHER_CHECK_RUN := `check-gate-free --run`
check: check-tests
check-ok:
    @true
check-tests *args:
    uv run --project "$KIT" --locked --offline --no-sync pytest -n 2 "$@"
"""
QC_TOML = """format = 2
[entry]
command = "true"
[capture]
prefix_env = "GATE_CASE_PREFIX"
results_env = "GATE_RESULTS"
[services]
[fixture]
[values]
[demo."demo#acceptance-a"]
command = "cat src/a && ! grep -q broken src/a"
covers = ["src/a"]
[demo."demo#acceptance-b"]
covers = ["lib/"]
"""
B = "#!/usr/bin/env bash\n# criterion: demo#acceptance-b\ncat lib/b\n"
SHARED = "cat src/a src/b; echo token $(od -An -N8 -tx8 /dev/urandom)"
SHARED_TOML = f"""format = 2
[entry]
command = "true"
[services]
[fixture]
[values]
[demo."demo#acceptance-a"]
command = "{SHARED}"
covers = ["src/a"]
[demo."demo#acceptance-b"]
command = "{SHARED}"
covers = ["src/b"]
"""


def build(p: Scratch) -> None:
    """The target on main, both criteria built by PR 5 through its claims gate and `just qc`."""
    r = world(p, prepared=False)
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
            "tests/b.sh": B,
            "src/a": "a v1\n",
            "lib/b": "b v1\n",
        },
        exe=("tests/b.sh",),
    )
    gate(p, "demo#acceptance-b")
    qc(p, r, "5", "acceptance-a", "acceptance-b", want=0)


def built_shared(p: Scratch) -> None:
    """The shared target on main, both criteria built by PR 5 through `just qc`."""
    r = world(p, prepared=False)
    target(p, {"qc.toml": SHARED_TOML, "src/a": "a v1\n", "src/b": "b v1\n"})
    qc(p, r, "5", "acceptance-a", "acceptance-b", want=0)


def world(
    s: Scratch,
    *,
    prepared: bool = True,
    name: str = "reprove",
    make: Callable[[Scratch], None] = build,
) -> Path:
    """S's world, filled with the prepared target NAME (MAKE fills it) when PREPARED: a pi that
    only logs (any model call shows in pi.log), the box's uv cache kept while HOME moves; its
    repo."""
    if prepared:
        s.prepare(name, make)
    (s.bin / "pi").unlink(missing_ok=True)
    (s.bin / "pi").write_text(
        f'#!/usr/bin/env bash\n[[ "${{1:-}}" == --version ]] && exit 0\n'
        f'echo "$*" >> {s.root}/pi.log\nexit 2\n'
    )
    (s.bin / "pi").chmod(0o755)
    s.env["KIT"] = str(ROOT)
    s.env |= tool_homes()
    s.env.pop(CLAIMS, None)
    return s.root / "repo"


def gate(s: Scratch, claims: str) -> str:
    """The target's full gate (octo-feather-gate full) told CLAIMS (set even when empty), green;
    its output."""
    cmd = ["timeout", "-k", "5", "300", kit("octo-feather-gate"), "full"]
    p = subprocess.run(
        cmd,
        cwd=s.root / "repo",
        env={**s.env, CLAIMS: claims},
        capture_output=True,
        text=True,
        check=False,
    )
    assert p.returncode == 0, f"gate told {claims!r}: exit {p.returncode}: {p.stdout}{p.stderr}"
    return p.stdout + p.stderr


def just_qc(s: Scratch, r: Path, *args: str, want: int) -> Ran:
    """`just qc STATUS ARGS...` through the kit's justfile in R, bounded."""
    return s.run(
        [
            "timeout",
            "-k",
            "5",
            LIMIT_S,
            "just",
            "--justfile",
            str(ROOT / "justfile"),
            "qc",
            STATUS,
            *args,
        ],
        want=want,
        cwd=r,
    )


def change(s: Scratch, r: Path, msg: str, files: dict[str, str]) -> str:
    """FILES written in R and committed with MSG; the new head."""
    for name, text in files.items():
        (r / name).write_text(text)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", msg)
    return s.git(r, "rev-parse", "HEAD")


def results(s: Scratch, head: str) -> dict[str, dict[str, Any]]:
    """The one qc report at HEAD's results, by id."""
    [rep] = reports(s, head)
    return {str(x["id"]): x for x in cast("list[dict[str, Any]]", rep["results"])}


def row(r: Path, i: str) -> dict[str, Any]:
    return json.loads((r / STATUS).read_text())["criteria"][f"acceptance-{i}"]


def reproved(s: Scratch) -> None:
    """One own commit changing src/a and lib/b, nothing claimed: both judged again at the head,
    each marked made stale by this lane with its changed path."""
    r = world(s)
    before = {i: row(r, i)["record"] for i in "ab"}
    s.git(r, "checkout", "-qb", "lane")
    head = change(s, r, "lane: a and b", {"src/a": "a v2\n", "lib/b": "b v2\n"})
    out = gate(s, "")
    captured = r"^qc capture: demo#acceptance-b: record (\S+), 1 case\(s\): tests/b.sh passed$"
    m = re.search(captured, out, re.MULTILINE)
    assert m, f"the gate told no claim captured no record of b, its own commit staled: {out}"
    q = just_qc(s, r, "9", want=0)
    res = results(s, head)
    assert set(res) == {"acceptance-a", "acceptance-b"}, res
    for i, path, decision in (
        ("a", "src/a", "demo checks"),
        ("b", "lib/b", "tagged test assertions"),
    ):
        x = res[f"acceptance-{i}"]
        assert (x["verdict"], x["head"], x["decision"]) == ("pass", head, decision), x
        assert x["reprove"] == {"paths": [path]}, x
        assert x["record"] != before[i], f"{i} not judged again: {x}"
        lines = q.out.splitlines()
        n = next(k for k, ln in enumerate(lines) if ln.startswith(f"PASS acceptance-{i}: "))
        assert f"  made stale by this lane: {path}" in lines[n + 1 : n + 5], q.out
        assert (row(r, i)["status"], row(r, i)["commit"]) == ("built", head), row(r, i)
    assert res["acceptance-b"]["record"] == m.group(1), res


def failed_again(s: Scratch) -> None:
    """A reproved criterion that failed reads planned at the lane head, yet the next `just qc`
    judges it again, as long as the lane's commits make it stale; a fix makes it pass."""
    r = world(s)
    s.git(r, "checkout", "-qb", "lane")
    head = change(s, r, "lane: a broken", {"src/a": "a broken\n"})
    qc(s, r, "9", want=1)
    x = results(s, head)["acceptance-a"]
    assert (x["verdict"], x["reprove"]) == ("fail", {"paths": ["src/a"]}), x
    assert row(r, "a") == {"status": "planned", "pr": None}, row(r, "a")
    head = change(s, r, "lane: notes", {"notes": "lane notes\n"})
    qc(s, r, "9", want=1)
    x = results(s, head)["acceptance-a"]
    assert (x["verdict"], x["reprove"]) == ("fail", {"paths": ["src/a"]}), x
    head = change(s, r, "lane: a fixed", {"src/a": "a fixed\n"})
    qc(s, r, "9", want=0)
    x = results(s, head)["acceptance-a"]
    assert (x["verdict"], x["reprove"]) == ("pass", {"paths": ["src/a"]}), x
    a = row(r, "a")
    assert (a["status"], a["pr"], a["commit"]) == ("built", 5, head), a


def shown(s: Scratch, r: Path, i: str) -> str:
    """Criterion I's line in `octo-feather-spec-status show STATUS` in R."""
    out = s.run([str(ROOT / "scripts" / "octo-feather-spec-status"), "show", STATUS], cwd=r).out
    return next(ln for ln in out.splitlines() if ln.startswith(f"  acceptance-{i}: "))


def reproved_a(s: Scratch, r: Path) -> tuple[str, str]:
    """On a lane from main, one own commit changing src/a, then `just qc STATUS 9` with no id:
    the lane head and a's new record, its row read back built with PR 5, that record and head."""
    before = row(r, "a")["record"]
    s.git(r, "checkout", "-qb", "lane")
    head = change(s, r, "lane: a", {"src/a": "a v2\n"})
    just_qc(s, r, "9", want=0)
    rid = results(s, head)["acceptance-a"]["record"]
    assert rid != before, f"a not judged again: record {rid}"
    line = shown(s, r, "a")
    assert line.startswith(
        f"  acceptance-a: built (PR #5), current: record {rid} captured at {head[:12]}"
    ), line
    return head, rid


def kept(s: Scratch) -> None:
    """A reproved pass keeps the PR that built a on main, taking the new record and head."""
    reproved_a(s, world(s))


def carried(s: Scratch) -> None:
    """A reproved pass carried at a later head of the lane by its own earlier report."""
    r = world(s)
    at, rid = reproved_a(s, r)
    head = change(s, r, "lane: notes", {"notes": "lane notes\n"})
    q = just_qc(s, r, "9", want=0)
    x = results(s, head)["acceptance-a"]
    assert (x["verdict"], x.get("carried"), x["head"], x["record"]) == ("pass", True, at, rid), (
        x,
        q.err,
    )
    line = shown(s, r, "a")
    assert line.startswith(
        f"  acceptance-a: built (PR #5), current: record {rid} captured at {at[:12]}"
    ), line


def claimed(s: Scratch) -> None:
    """A claimed criterion main built by PR 5: not passed at the head, never built with the lane's
    PR (planned); passed at the head, built with PR 9, with that head's record."""
    r = world(s)
    s.git(r, "checkout", "-qb", "lane")
    change(s, r, "lane: a broken", {"src/a": "a broken\n"})
    just_qc(s, r, "9", "acceptance-a", want=1)
    assert row(r, "a") == {"status": "planned", "pr": None}, row(r, "a")
    head = change(s, r, "lane: a fixed", {"src/a": "a v2\n"})
    just_qc(s, r, "9", "acceptance-a", want=0)
    rid = results(s, head)["acceptance-a"]["record"]
    line = shown(s, r, "a")
    assert line.startswith(
        f"  acceptance-a: built (PR #9), current: record {rid} captured at {head[:12]}"
    ), line


def main_merge(s: Scratch) -> None:
    """src/a changed only by a merge of main: nothing judged, no report. An own commit changing
    lib/b then: b alone judged, marked lib/b; a not in the report."""
    r = world(s)
    s.git(r, "checkout", "-qb", "lane")
    change(s, r, "lane: notes", {"notes": "lane notes\n"})
    s.git(r, "checkout", "-q", "main")
    change(s, r, "main: src/a", {"src/a": "a v2 from main\n"})
    s.git(r, "checkout", "-q", "lane")
    s.git(r, "merge", "-q", "--no-edit", "main")
    head = s.git(r, "rev-parse", "HEAD")
    q = just_qc(s, r, "9", want=0)
    assert "no built criterion made stale by this lane's own commits" in q.out, q.out
    assert reports(s, head) == [], "qc wrote a report with nothing to judge"
    assert s.git(r, "rev-parse", "HEAD") == head, "qc committed with nothing judged"
    head = change(s, r, "lane: lib/b", {"lib/b": "b v2\n"})
    q = qc(s, r, "9", want=2)  # b has no claims gate record at this head: insufficient evidence
    res = results(s, head)
    assert set(res) == {"acceptance-b"}, (
        f"want b alone judged, a's path changed only by main: {res}"
    )
    assert res["acceptance-b"]["reprove"] == {"paths": ["lib/b"]}, res
    assert "src/a" not in q.out + q.err, q.out + q.err


def shared(s: Scratch) -> None:
    """One lane commit making stale two criteria of one demo command: both judged from one run."""
    r = world(s, name="reprove-once", make=built_shared)
    s.git(r, "checkout", "-qb", "lane")
    head = change(s, r, "lane: a and b", {"src/a": "a v2\n", "src/b": "b v2\n"})
    just_qc(s, r, "9", want=0)
    [rep] = reports(s, head)
    res = {str(x["id"]): x for x in cast("list[dict[str, Any]]", rep["results"])}
    a, b = res["acceptance-a"], res["acceptance-b"]
    for x, path in ((a, "src/a"), (b, "src/b")):
        assert (x["verdict"], x["head"], x["command"]) == ("pass", head, SHARED), x
        assert x["reprove"] == {"paths": [path]}, x
    assert a["record"] != b["record"], "one evidence record per criterion"
    tokens = {re.findall(r"^token .+$", x["output"], re.MULTILINE)[0] for x in (a, b)}
    assert len(tokens) == 1, f"want both judged from one run, got {tokens}"
    runs = cast("list[dict[str, Any]]", rep["runs"])
    assert [(x["command"], x["criteria"]) for x in runs] == [
        (SHARED, ["demo#acceptance-a", "demo#acceptance-b"])
    ], runs
    assert a["run"] == b["run"] == runs[0]["run"], (a, b, runs)


if __name__ == "__main__":
    main(reproved, failed_again, kept, carried, claimed, main_merge, shared)
