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
results line it cannot read, its number and its text; no record; the lane reset.
leftover (#acceptance-capture-leftover-error): w3 adds tests/leaves.sh, tagged demo#acceptance-a,
which leaves `sleep 300` running; integrating it the same way is green, and the record names that
case error with the process it left (the qc sandbox's own Herdr session server never counted);
`octo-feather-qc` then gives the criterion insufficient evidence naming both, no judge run.
browser (#acceptance-capture-browser-any-runner): w4's qc.toml states once that its captured tests
drive a headless browser ([capture] browser = true, [browser] playwright pin) and adds
tests/browser.sh, tagged, which screenshots a page with the pin's headless shell found by
PLAYWRIGHT_BROWSERS_PATH; no caller passes that path or OCTO_FEATHER_QC_PATH. Integrated the same
way it passes in the qc sandbox, its screenshot in the record, and `octo-feather-qc` judges the
criterion PASS from that record. Browser: the box's real headless shell where one is installed,
else a planted one writing a PNG (tests/qc-browser.sh's rule)."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import tomllib
from testkit import FIXTURES, ROOT, Scratch, kit, main
from testkit.qc import RID, qc, target

CLAIMS = "OCTO_FEATHER_QC_CLAIMS"
CRITERION = "demo#acceptance-a"
IDENT = {
    f"GIT_{w}_{k}": v
    for w in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))
}
QUOTED = 'tests/say-"hi".sh'
TAG = "#!/bin/sh\n# Criterion: demo#acceptance-a\n"
LEAVES = TAG + "sleep 300 >/dev/null 2>&1 &\necho RAN-leaves\n"
# The pin's headless shell, found as a browser demo finds it, screenshots a page of the repo.
BROWSER = (
    TAG
    + """set -eu
[ -n "${PLAYWRIGHT_BROWSERS_PATH:-}" ] || { echo "no PLAYWRIGHT_BROWSERS_PATH" >&2; exit 1; }
b=$PLAYWRIGHT_BROWSERS_PATH
shell=$(ls -d "$b"/chromium_headless_shell-*/*/chrome-headless-shell | head -1)
"$shell" --no-sandbox --user-data-dir="$TMPDIR/profile" --window-size=320,200 \\
  --screenshot="$QC_SCREENSHOTS/page.png" "file://$PWD/tests/page.html" >/dev/null 2>&1
echo "RAN-browser: $shell"
"""
)
PIN = tomllib.loads((ROOT / "qc.toml").read_text())["browser"]["playwright"]
PLANTED = """#!/usr/bin/env python3
import base64, sys
out = next(a.split("=", 1)[1] for a in sys.argv if a.startswith("--screenshot="))
open(out, "wb").write(base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYPgPAAEDAQAIicLsAAAAAElFTkSuQmCC"))
"""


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
    contract = (src / "qc.toml").read_text().replace(
        'results_env = "FX_TEST_RESULTS"\n', 'results_env = "FX_TEST_RESULTS"\nbrowser = true\n'
    ) + f'\n[browser]\nplaywright = "{PIN}"\n'
    page = "<!doctype html><title>t</title><h1>captured browser test</h1>\n"
    for w, made in (
        ("w1", {"notes.txt": "w1\n"}),
        ("w2", {QUOTED: "echo hi\n"}),
        ("w3", {"tests/leaves.sh": LEAVES}),
        ("w4", {"qc.toml": contract, "tests/browser.sh": BROWSER, "tests/page.html": page}),
    ):
        s.git(r, "worktree", "add", "-q", "-b", w, str(s.root / w))
        for f, text in made.items():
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
    assert "runner hooks: ." in text, text  # the runner's two hooks are not the case's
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


def leftover(s: Scratch) -> None:
    repo, lane = world(s)
    out = integrate(s, repo, "w3", 0)
    cases = "tests/leaves.sh error, tests/tagged.sh passed"
    want = rf"^qc capture: {CRITERION}: record ({RID}), 2 case\(s\): {cases}$"
    m = re.search(want, out, re.MULTILINE)
    assert m, f"want the record naming tests/leaves.sh error: {out}"
    [x] = records(s, lane)
    cap = json.loads((Path(x["dir"]) / "outputs" / "test.capture.json").read_text())
    c = next(c for c in cap["cases"] if c["case"] == "tests/leaves.sh")
    assert re.fullmatch(
        r"left running when it ended, killed by the qc sandbox: \d+ sleep 300", c["why"]
    ), c
    assert "herdr" not in c["why"], c  # the sandbox's own session server is not the case's
    q = qc(s, lane, "9", "acceptance-a", want=2)
    ls = q.out.splitlines()
    n = next(i for i, ln in enumerate(ls) if ln.startswith("INSUFFICIENT EVIDENCE acceptance-a"))
    said = "\n".join(ls[n : n + 4])
    assert "case tests/leaves.sh (tests/leaves.sh) error: left running when it ended" in said, q.out
    assert " sleep 300" in said, q.out
    assert len(records(s, lane)) == 1, "qc reran something"
    assert not (s.root / "pi.log").exists(), (s.root / "pi.log").read_text()


def shell(s: Scratch) -> str:
    """The pin's folder in S's box data dir (where `just install-check` names it), holding the box's
    real headless shell when one is installed, else a planted one; which."""
    box = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    s.env["XDG_DATA_HOME"] = str(s.root / "data")
    folder = s.root / "data" / "octo-feather" / "ms-playwright" / PIN
    folder.mkdir(parents=True)
    exe = "chrome-headless-shell-linux64/chrome-headless-shell"
    found = [
        d
        for d in [
            *box.glob("octo-feather/ms-playwright/*/chromium_headless_shell-*"),
            *cache.glob("ms-playwright/chromium_headless_shell-*"),
        ]
        if (d / "INSTALLATION_COMPLETE").is_file() and os.access(d / exe, os.X_OK)
    ]
    if found:
        (folder / found[0].name).symlink_to(found[0])
        return f"real headless shell {found[0]}"
    d = folder / "chromium_headless_shell-0"
    (d / exe).parent.mkdir(parents=True)
    (d / "INSTALLATION_COMPLETE").touch()
    (d / exe).write_text(PLANTED)
    (d / exe).chmod(0o755)
    return "planted shell (no headless shell on this box)"


def browser(s: Scratch) -> None:
    for k in ("PLAYWRIGHT_BROWSERS_PATH", "OCTO_FEATHER_QC_PATH"):  # none passed by the caller
        s.env.pop(k, None)
    which = shell(s)
    repo, lane = world(s)
    out = integrate(s, repo, "w4", 0)
    cases = "tests/browser.sh passed, tests/tagged.sh passed"
    want = rf"^qc capture: {CRITERION}: record ({RID}), 2 case\(s\): {cases}$"
    m = re.search(want, out, re.MULTILINE)
    assert m, f"want the browser case passed in its record ({which}): {out}"
    [x] = records(s, lane)
    o = Path(x["dir"]) / "outputs"
    cap = json.loads((o / "test.capture.json").read_text())
    c = next(c for c in cap["cases"] if c["case"] == "tests/browser.sh")
    assert c["sandbox"]["proof"], c  # it ran in the qc sandbox
    assert any(
        f"browser: PLAYWRIGHT_BROWSERS_PATH={s.root / 'data'}" in p for p in c["sandbox"]["proof"]
    ), c
    assert (o / c["screenshots"][0]).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", c
    q = qc(s, lane, "9", "acceptance-a", want=0)
    ls = q.out.splitlines()
    n = next(i for i, ln in enumerate(ls) if ln.startswith("PASS acceptance-a: "))
    assert f"decision tagged test assertions; record {m.group(1)}" in "\n".join(
        ls[n + 1 : n + 3]
    ), q.out
    assert len(records(s, lane)) == 1, "qc reran something"


if __name__ == "__main__":
    main(any_runner, results_unread, leftover, browser)
