"""The qc capture through any runner (quality spec #qc-capture; #acceptance-capture-any-runner,
#acceptance-capture-results-unread), through commands: a scratch target the kit ships no plugin
for (tests/fixtures/sh-runner: no pytest, no Vitest, no kit code), its full gate `just check` its
own plain sh runner with two hooks under its own names, FX_TEST_WRAP and FX_TEST_RESULTS, which
its qc.toml [capture] declares beside its `tags` collector; tests/tagged.sh tagged
demo#acceptance-a, tests/plain.sh untagged. Lane gh7's worktree, worker branches w1 (a file) and
w2 (a test whose name holds a double quote, which the runner's printf writes into its results line
unescaped).

any_runner: `octo-feather-integrate --full 7 w1` told OCTO_FEATHER_QC_CLAIMS=demo#acceptance-a
integrates green through `octo-feather-gate full`: one record for the criterion, naming
tests/tagged.sh passed, run once in the qc sandbox (HOME read-only there), the untagged test run
as before; then `octo-feather-qc` on the lane's head judges it PASS from that record, nothing
rerun (no new record, no model). results_unread: integrating w2 the same way is red, naming the
results line it cannot read, its number and its text; no record; the lane reset."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from testkit import FIXTURES, Scratch, kit, main
from testkit.qc import RID, qc, target

CLAIMS = "OCTO_FEATHER_QC_CLAIMS"
CRITERION = "demo#acceptance-a"
IDENT = {
    f"GIT_{w}_{k}": v
    for w in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))
}
QUOTED = 'tests/say-"hi".sh'


def world(s: Scratch) -> tuple[Path, Path]:
    """S's target from the fixture (its specs and status files: testkit.qc.target), a pi that only
    logs, lane worktree gh7 and worker branches w1 and w2. Returns the repo and the lane."""
    src = FIXTURES / "sh-runner"
    files = {p.relative_to(src).as_posix(): p.read_text() for p in src.rglob("*") if p.is_file()}
    r = target(s, files, exe=("scripts/run-tests", "scripts/test-tags"))
    (s.bin / "pi").unlink()
    (s.bin / "pi").write_text(f'#!/bin/sh\necho "$*" >> {s.root}/pi.log\nexit 2\n')
    (s.bin / "pi").chmod(0o755)
    s.env.pop(CLAIMS, None)
    lane = s.root / "lane"
    s.git(r, "worktree", "add", "-q", "-b", "gh7", str(lane))
    for w, f, text in (("w1", "notes.txt", "w1\n"), ("w2", QUOTED, "echo hi\n")):
        s.git(r, "worktree", "add", "-q", "-b", w, str(s.root / w))
        (s.root / w / f).write_text(text)
        s.git(s.root / w, "add", "-A")
        s.git(s.root / w, "commit", "-qm", w)
    return r, lane


def integrate(s: Scratch, repo: Path, ref: str, want: int) -> str:
    env = {**IDENT, CLAIMS: CRITERION}
    ran = s.run(
        ["timeout", "-k", "5", "300", kit("octo-feather-integrate"), "--full", "7", ref],
        cwd=repo,
        want=want,
        env=env,
    )
    return ran.out + "\n" + ran.err


def records(s: Scratch, repo: Path) -> list[dict[str, Any]]:
    got = s.run([kit("octo-feather-evidence"), "read", "--repo", ".", "--json"], cwd=repo)
    return json.loads(got.out)


def any_runner(s: Scratch) -> None:
    repo, lane = world(s)
    out = integrate(s, repo, "w1", 0)
    m = re.search(
        rf"^qc capture: {CRITERION}: record ({RID}), 1 case\(s\): tests/tagged.sh passed$",
        out,
        re.MULTILINE,
    )
    assert m, f"want one record naming tests/tagged.sh passed: {out}"
    assert "ok tests/plain.sh" in out, f"the untagged test did not run: {out}"
    head = s.git(lane, "rev-parse", "HEAD")
    [x] = records(s, lane)
    assert x["record"]["id"] == m.group(1), x
    assert x["record"]["revision"] == head, x
    o = Path(x["dir"]) / "outputs"
    cap = json.loads((o / "test.capture.json").read_text())
    [c] = cap["cases"]
    assert (c["case"], c["test"], c["outcome"]) == ("tests/tagged.sh", "tests/tagged.sh", "passed")
    assert c["sandbox"]["proof"], c  # it ran in the qc sandbox: the proof came back
    assert cap["gate"]["command"] == "just check", cap
    text = (o / "test.output").read_text()
    assert text.count("RAN-tagged") == 1, text  # once
    assert "home writable: no" in text, text  # HOME read-only: the qc sandbox
    q = qc(s, lane, "9", "acceptance-a", want=0)
    ls = q.out.splitlines()
    n = next(i for i, ln in enumerate(ls) if ln.startswith("PASS acceptance-a: "))
    want = f"  evidence complete; decision tagged test assertions; record {m.group(1)}"
    assert want in ls[n + 1 : n + 3], q.out
    assert f"in the gate's run at {head[:12]}, not rerun" in ls[n + 1], q.out
    assert len(records(s, lane)) == 1, "qc reran something"
    assert not (s.root / "pi.log").exists(), (s.root / "pi.log").read_text()


def results_unread(s: Scratch) -> None:
    repo, lane = world(s)
    start = s.git(lane, "rev-parse", "HEAD")
    out = integrate(s, repo, "w2", 2)
    bad = '{"case":"tests/say-"hi".sh","outcome":"passed"'
    lines = [ln for ln in out.splitlines() if "results.jsonl line 2: not JSON" in ln]
    assert lines, f"want the unreadable results line named: {out}"
    assert bad in lines[0], out
    assert lines[0].endswith("; no record written"), out
    assert "red: just check, the full tier " in out, out
    assert records(s, lane) == [], "a record from an unread results file"
    assert s.git(lane, "rev-parse", "HEAD") == start, f"{lane} not reset"


if __name__ == "__main__":
    main(any_runner, results_unread)
