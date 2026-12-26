"""An eval-backed criterion judged from pinned stored eval runs (spec quality
#acceptance-qc-eval-verdict; the --verdict rules: scripts/octo-feather-qa --help, Verdict; the
sandbox's qa runs bind: docs/adr/0022, sandbox paragraph), at the seams posted on #992: a scratch
target holding a kit's role, launch, skill, case and fixture files, a stored run under
OCTO_FEATHER_QA_DIR at its first commit, judged through octo-feather-qc running a qc.toml demo of
`octo-feather-qa --verdict RUN/s1/c1`. No model, no live Herdr. --verdict's freshness rules, run
as the command in the judged repo (verdict_freshness, verdict_insufficient; seam on #1365): a
target holding the implementer's role, launched by the kit's pi-role, its stored runs produced on
its own suite as the command does (testkit/qa_box.py, Qa.evaluation), at its first commit. A role
file's model line moved (quality#acceptance-qc-eval-stale-model, seams on #1865): --verdict
(verdict_stale_model) and qc's demo and status row (qc_stale_model), on runs stored by hand."""

from __future__ import annotations

import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, cast

from testkit import ROOT, Scratch, kit, main, tool_homes
from testkit.opens import opens_whole
from testkit.qa_box import Config, Qa
from testkit.qc import STATUS, qc, reports, target

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

RUN = "20260101T000000Z-abc123"
PIN = f"{RUN}/s1/c1"
CASE = {"id": "c1", "role": "worker", "fixture": "fx", "task": "Do it."}
FACTS = [{"fact": "skill_read", "skill": "s"}]
QC_TOML = f"""format = 2
[entry]
command = "true"
[services]
[fixture]
[values]
[demo."demo#acceptance-a"]
command = "{kit("octo-feather-qa")} --verdict {PIN}"
covers = ["agents"]
"""
# The launcher at the target's boundary: answers `--launch-set agents/<role>.md` in the form
# scripts/pi-role --help, Launch set, gives, its launch holding skill s and extension e.ts in the
# repo and one external skill outside it.
PI_ROLE = """#!/bin/sh
top=$(cd "$(dirname "$0")/.." && pwd -P)
printf '{"files": {"%s": "", "%s/scripts/pi-role": "", "%s/web-mcp.json": "",\
 "%s/extensions/e.ts": "", "%s/.agents/skills/s/": "", "/opt/external/x/": ""}}\\n'\
 "$2" "$top" "$top" "$top" "$top"
"""
FILES = {
    "qc.toml": QC_TOML,
    "agents/worker.md": "the worker role\n",
    "scripts/pi-role": PI_ROLE,
    ".agents/skills/s/SKILL.md": "the skill\n",
    ".agents/skills/other/SKILL.md": "a skill the role does not launch\n",
    "extensions/e.ts": "the extension\n",
    "evals/s1/cases.json": json.dumps([CASE]),
    "evals/s1/reference/expectations.json": json.dumps({"c1": {"facts": FACTS}}),
    "evals/fixtures/fx/a.txt": "fixture\n",
    "README.md": "target\n",
}


def store(  # noqa: PLR0913  # a stored run's own fields
    s: Scratch,
    sha: str,
    verdicts: tuple[str, ...] = ("PASS", "PASS"),
    case: Mapping[str, object] = CASE,
    run: str = RUN,
    *,
    opened: tuple[str, ...] = (),
    model: str | None = None,
) -> None:
    """A stored run RUN of s1/CASE at kit SHA, one run per VERDICTS (--runs), as
    octo-feather-qa writes it, each run's open record whole: OPENED, the kit files it opened
    beyond its launch (testkit/opens.py); MODEL, the model each run's result.json records."""
    d = s.root / "qa" / run / "s1" / str(case["id"])
    runs: list[dict[str, object]] = []
    for k, v in enumerate(verdicts, 1):
        rd = d / f"run-{k}"
        rd.mkdir(parents=True)
        kits = {"kit_ref": "HEAD", "kit_sha": sha, "run": k, "of": len(verdicts), "config": ""}
        (rd / "input.json").write_text(
            json.dumps(
                {
                    "suite": "s1",
                    **case,
                    "model": "m",
                    "fixture_head": "f" * 40,
                    "max_tool_calls": 12,
                    "timeout_s": 600,
                    **kits,
                }
            )
        )
        facts = (
            []
            if "review" in case
            else [dict(f, status="pass" if v == "PASS" else "fail", evidence="e") for f in FACTS]
        )
        (rd / "grading.json").write_text(json.dumps({"facts": facts, "deciding": []}))
        (rd / "result.json").write_text(
            json.dumps(
                {
                    "suite": "s1",
                    "id": case["id"],
                    "verdict": v,
                    **kits,
                    **({"model": model} if model else {}),
                }
            )
        )
        runs.append({"run": k, "dir": f"run-{k}", "verdict": v})
    top: dict[str, object] = {
        "suite": "s1",
        "id": case["id"],
        "verdict": verdicts[0],
        "role": "worker",
        "kit_ref": "HEAD",
        "kit_sha": sha,
        "runs": runs,
        "runs_passed": verdicts.count("PASS"),
        **({"review": case["review"]} if "review" in case else {}),
    }
    (d / "result.json").write_text(json.dumps(top))
    opens_whole(d, s.root, opened)


def world(s: Scratch, opened: tuple[str, ...] = ()) -> tuple[Path, str]:
    """The target and its stored run at its first commit, its runs having opened OPENED; (repo,
    that head with status planned)."""
    r = target(s, FILES, exe=("scripts/pi-role",))
    store(s, s.git(r, "rev-parse", "HEAD~1"), opened=opened)
    s.env["OCTO_FEATHER_QA_DIR"] = str(s.root / "qa")
    s.env |= tool_homes()
    return r, s.git(r, "rev-parse", "HEAD")


def judged(s: Scratch, r: Path, want: int) -> dict[str, object]:
    """One qc run of acceptance-a at R's head, exiting WANT; its result, from the sandboxed demo."""
    head = s.git(r, "rev-parse", "HEAD")
    ran = qc(s, r, "5", "acceptance-a", want=want)
    qa = s.root / "qa"
    line = f"qc sandbox: ok   qa runs read-only: {qa} at "
    assert any(x.startswith(line) for x in ran.err.splitlines()) or (
        not qa.exists() and f"qa runs none: {qa} absent, nothing bound" in ran.err
    ), f"no qa runs proof line: {ran.err}"
    results = cast("list[dict[str, object]]", reports(s, head)[-1]["results"])
    [res] = [x for x in results if x["id"] == "acceptance-a"]
    return res


SIBLING = (
    ("evals/s1/cases.json", json.dumps([CASE, dict(CASE, id="c2")])),
    (
        "evals/s1/reference/expectations.json",
        json.dumps({"c1": {"facts": FACTS}, "c2": {"facts": FACTS}}),
    ),
)


def change(s: Scratch, r: Path, base: str, files: tuple[tuple[str, str], ...]) -> None:
    """R reset to BASE, then FILES written and committed."""
    s.git(r, "reset", "-q", "--hard", base)
    for path, text in files:
        (r / path).write_text(text)
    s.git(r, "commit", "-qam", f"change {' '.join(p for p, _ in files)}")


def same_verdict(s: Scratch) -> None:
    """The demo run twice at one head and at heads differing only in files the run does not read
    (README.md, a skill the role does not launch, a sibling case added): the same pass, decision
    source the demo's checks, read from the stored runs."""
    r, h1 = world(s)
    seen = [judged(s, r, 0)]
    s.git(r, "reset", "-q", "--hard", h1)
    seen.append(judged(s, r, 0))
    for files in (
        (("README.md", "target, changed\n"),),
        ((".agents/skills/other/SKILL.md", "changed\n"),),
        SIBLING,
    ):
        change(s, r, h1, files)
        seen.append(judged(s, r, 0))
    for res in seen:
        assert (res["verdict"], res["decision"], res["evidence"]) == (
            "pass",
            "demo checks",
            "complete",
        ), res
        assert re.search(
            r"PASS s1/c1: stored PASS, run \S+, kit \w+, runs 2/2 passed; fresh at HEAD",
            str(res["output"]),
        ), res


def insufficient(s: Scratch) -> None:
    """A head changing the run's role file, one changing a skill the role launches, and a pinned
    run gone: insufficient evidence naming the file, then the run."""
    r, h1 = world(s)
    for path in ("agents/worker.md", ".agents/skills/s/SKILL.md"):
        change(s, r, h1, ((path, "changed\n"),))
        res = judged(s, r, 2)
        assert res["verdict"] == "insufficient evidence", res
        assert f"{path} changed" in str(res["why"]), res
    s.git(r, "reset", "-q", "--hard", h1)
    shutil.move(s.root / "qa" / RUN, s.root / "gone")
    res = judged(s, r, 2)
    assert res["verdict"] == "insufficient evidence", res
    assert f"run {RUN} has no readable s1/c1/result.json" in str(res["why"]), res


def carry(s: Scratch) -> None:
    """The demo passed at one head, its runs having opened README.md: at a later head changing
    another file, and at one changing README.md, a file outside the launch set, it is carried as
    on main (quality #qc-carry): the open record decides no carry (owner ruling on #1229)."""
    r, _ = world(s, ("README.md",))
    judged(s, r, 0)
    s.git(r, "commit", "-q", "--allow-empty", "-m", "another change")
    ran = qc(s, r, "5", "acceptance-a", want=0)
    assert "qc: carried demo#acceptance-a" in ran.err, ran.err
    (r / "README.md").write_text("target, changed\n")
    s.git(r, "commit", "-qam", "README.md changed")
    ran = qc(s, r, "5", "acceptance-a", want=0)
    assert "qc: carried demo#acceptance-a" in ran.err, ran.err
    assert "judging demo#acceptance-a again" not in ran.err, ran.err


# The --verdict command's world: the implementer's role (the kit's pi-role launches it), its case
# read by the Pi stand-in (STUB-READ-TDD reads skill tdd).
INSUFFICIENT = 77  # --verdict's not-fresh exit (octo-feather-qa --help, Verdict)
IMP = {"id": "c1", "role": "implementer", "fixture": "fx", "task": "Do it. STUB-READ-TDD"}
IMP_FACTS = [{"fact": "skill_read", "skill": "tdd"}]
EXPS = "evals/s1/reference/expectations.json"
SUITE = {"suite": "s1", "kind": "role-transcript", "description": "verdict", "timeout_s": 60}
WORLD = {
    **{k: v for k, v in FILES.items() if k != "agents/worker.md"},
    "agents/implementer.md": "the implementer role\n",
    "evals/s1/suite.json": json.dumps(SUITE),
    "evals/s1/cases.json": json.dumps([IMP]),
    EXPS: json.dumps({"c1": {"facts": IMP_FACTS}}),
}
IMP_SIBLING = (
    ("evals/s1/cases.json", json.dumps([IMP, dict(IMP, id="c2")])),
    (EXPS, json.dumps({"c1": {"facts": IMP_FACTS}, "c2": {"facts": IMP_FACTS}})),
)


def stored(q: Qa, d: Path, sha: str, *, runs: int = 2) -> str:
    """The cases of the suite in D run RUNS times on this kit, recorded at kit SHA, each run's open
    record whole and empty (testkit/opens.py); its run id."""
    rd = q.evaluation(d, runs=runs, configs=[Config("", ROOT, None, sha)]).run_dir
    for c in (rd / d.name).iterdir():
        opens_whole(c, ROOT)
    return rd.name


def verdict(q: Qa, r: Path, *pins: str, want: int) -> str:
    """`octo-feather-qa --verdict PINS` run in R, exiting WANT; its stdout, then its stderr."""
    ran = q.s.run([kit("octo-feather-qa"), "--verdict", *pins], cwd=r, want=want)
    if want == INSUFFICIENT:
        last = ran.err.splitlines()[-1]  # after the open record's information lines
        assert last.startswith("octo-feather-qa: insufficient evidence: "), ran.err
    return f"{ran.out}\n{ran.err}"


def verdict_freshness(s: Scratch) -> None:
    """--verdict in the judged repo: fresh PASS 0; a stored FAIL 1; each file the run reads
    changed (a fixture, a launched skill and extension, the case's own entry in cases.json and in
    expectations.json) 77 naming it; fresh 0 at heads changing only an unlaunched skill or adding a
    sibling case, or rebasing the fixture onto a base with the same tree."""
    q = Qa(s)
    r = target(s, WORLD, exe=("scripts/pi-role",))
    sha, h1 = s.git(r, "rev-parse", "HEAD~1"), s.git(r, "rev-parse", "HEAD")
    # The runs at kit sha: c1 (PASS twice), and c1 as its stub alternates (run 2 skips the read:
    # a stored FAIL); produced at once.
    alt = q.t / "alt" / "s1"
    s.run(["cp", "-r", str(r / "evals"), str(q.t / "alt")])
    task = "Do it. STUB-READ-TDD STUB-ALTERNATE"
    (alt / "cases.json").write_text(json.dumps([dict(IMP, task=task)]))
    with ThreadPoolExecutor() as pool:
        made = [pool.submit(stored, q, d, sha) for d in (r / "evals" / "s1", alt)]
        run, fa = (m.result() for m in made)
    pin = f"{run}/s1/c1"
    out = verdict(q, r, pin, want=0)
    want = f"PASS s1/c1: stored PASS, run {run}, kit {sha[:12]}, runs 2/2 passed; fresh at HEAD"
    assert f"{want} {h1[:12]}" in out, out
    out = verdict(q, r, pin, f"{fa}/s1/c1", want=1)
    assert f"FAIL s1/c1: stored FAIL, run {fa}, kit" in out, out
    assert "runs 1/2 passed" in out, out
    for files, named in (
        ((("evals/fixtures/fx/a.txt", "fixture, changed\n"),), "evals/fixtures/fx tree changed"),
        (
            ((".agents/skills/s/SKILL.md", "the skill, changed\n"),),
            ".agents/skills/s/SKILL.md changed",
        ),
        ((("extensions/e.ts", "changed\n"),), "extensions/e.ts changed"),
        (
            (("evals/s1/cases.json", json.dumps([dict(IMP, task="Other.")])),),
            "evals/s1/cases.json case c1 changed",
        ),
        (
            ((EXPS, json.dumps({"c1": {"facts": [*IMP_FACTS, *IMP_FACTS]}})),),
            f"{EXPS} case c1 changed",
        ),
    ):
        change(s, r, h1, files)
        out = verdict(q, r, pin, want=INSUFFICIENT)
        assert f"INSUFFICIENT s1/c1: stored PASS, run {run}" in out, out
        assert named in out.splitlines()[-1], out
    for files in (((".agents/skills/other/SKILL.md", "changed\n"),), IMP_SIBLING):
        change(s, r, h1, files)
        assert want in verdict(q, r, pin, want=0)
    # fx rewritten as base fixture `bs` plus a manifest (schema.md, Fixtures): the same tree, fresh;
    # a byte of the base changed: fx's tree changed.
    s.git(r, "reset", "-q", "--hard", h1)
    (r / "evals/fixtures/bs").mkdir()
    s.git(r, "mv", "evals/fixtures/fx/a.txt", "evals/fixtures/bs/a.txt")
    (r / "evals/fixtures/fx/.eval-fixture.json").write_text(json.dumps({"base": "bs"}))
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "fx onto base bs")
    assert want in verdict(q, r, pin, want=0)
    (r / "evals/fixtures/bs/a.txt").write_text("fixture, changed\n")
    s.git(r, "commit", "-qam", "base byte")
    out = verdict(q, r, pin, want=INSUFFICIENT)
    assert "evals/fixtures/fx tree changed" in out.splitlines()[-1], out


def verdict_insufficient(s: Scratch) -> None:
    """--verdict in the judged repo: a run at a kit sha that is no commit there 77; a review case
    with no recorded verdict 77, then its recorded fail (`octo-feather-qa --review`) 1; usage
    refused 64."""
    q = Qa(s)
    r = target(s, WORLD, exe=("scripts/pi-role",))
    # A kit sha that is no commit here.
    bad = stored(q, r / "evals" / "s1", "0" * 40, runs=1)
    out = verdict(q, r, f"{bad}/s1/c1", want=INSUFFICIENT)
    assert f"kit sha {'0' * 40} of run {bad} is not a commit" in out, out
    # A review case: no verdict recorded, then a recorded fail.
    rv = dict(IMP, id="rv", review={"question": "Good?"})
    (r / "evals" / "s1" / "cases.json").write_text(json.dumps([IMP, rv]))
    (r / EXPS).write_text(json.dumps({"c1": {"facts": IMP_FACTS}, "rv": {"facts": []}}))
    s.git(r, "commit", "-qam", "review case")
    rid = q.evaluation(
        r / "evals" / "s1",
        ["rv"],
        configs=[Config("", ROOT, None, s.git(r, "rev-parse", "HEAD"))],
    ).run_dir
    opens_whole(rid / "s1" / "rv", ROOT)
    rpin = f"{rid.name}/s1/rv"
    out = verdict(q, r, rpin, want=INSUFFICIENT)
    assert f"no maintainer verdict recorded for review case s1/rv in run {rid.name}" in out, out
    s.run([kit("octo-feather-qa"), "--review", str(rid), "s1/rv", "fail", "n"])
    out = verdict(q, r, rpin, want=1)
    assert f"FAIL s1/rv: stored FAIL, run {rid.name}" in out, out
    assert "review; fresh at HEAD" in out, out
    for bad_pins in ((), ("x/y",), ("--runs", "2")):
        out = verdict(q, r, *bad_pins, want=64)
        assert "--verdict takes one or more RUN_ID/SUITE/CASE" in out, out


def verdict_overlay(s: Scratch) -> None:
    """--verdict in the judged repo on a stored run of a case whose history fixture has an overlay
    (schema.md, Case): fresh 0; a byte of the overlay dir changed 77, naming its tree."""
    ov = dict(CASE, fixture={"repo": "self", "commit": "0" * 40, "overlay": {"spec.review": "ov"}})
    files = {
        **FILES,
        "evals/s1/cases.json": json.dumps([ov]),
        "evals/fixtures/ov/draft.txt": "spool\n",
    }
    r = target(s, files, exe=("scripts/pi-role",))
    store(s, s.git(r, "rev-parse", "HEAD~1"), case=ov)
    q = Qa(s)
    s.env["OCTO_FEATHER_QA_DIR"] = str(s.root / "qa")
    assert "fresh at HEAD" in verdict(q, r, PIN, want=0)
    (r / "evals/fixtures/ov/draft.txt").write_text("spool, changed\n")
    s.git(r, "commit", "-qam", "overlay byte")
    out = verdict(q, r, PIN, want=INSUFFICIENT)
    assert "evals/fixtures/ov tree changed" in out.splitlines()[-1], out


# The model world (quality#acceptance-qc-eval-stale-model): the worker's role file names a model
# and thinking level, its runs recorded on that model (OLD); a head moving only its model line.
OLD, NEW = "p/old-model", "p/new-model"
RUN2 = "20260101T000001Z-def456"
ROLE_FILE = "---\nname: worker\nmodel: {model}\nthinking: {thinking}\n---\n\nthe worker role\n"


def role(model: str = OLD, thinking: str = "high", body: str = "") -> tuple[tuple[str, str], ...]:
    """The worker's role file naming MODEL and THINKING, BODY added to its text."""
    return (("agents/worker.md", ROLE_FILE.format(model=model, thinking=thinking) + body),)


def model_world(s: Scratch) -> tuple[Path, str]:
    """The target, its worker role file naming OLD, and runs RUN (on OLD) and RUN2 (on NEW: made
    with --model before the default moved) stored at its first commit; (repo, its head)."""
    r = target(s, {**FILES, **dict(role())}, exe=("scripts/pi-role",))
    sha = s.git(r, "rev-parse", "HEAD~1")
    store(s, sha, model=OLD)
    store(s, sha, run=RUN2, model=NEW)
    s.env["OCTO_FEATHER_QA_DIR"] = str(s.root / "qa")
    s.env |= tool_homes()
    return r, s.git(r, "rev-parse", "HEAD")


def said(
    s: Scratch, r: Path, *pins: str, want: int
) -> tuple[list[str], str, list[dict[str, object]]]:
    """`octo-feather-qa --verdict PINS` in R, exiting WANT, then with --json: (stdout lines, the
    last stderr line, the --json records)."""
    q = kit("octo-feather-qa")
    ran = s.run([q, "--verdict", *pins], cwd=r, want=want)
    sys.stdout.write(f"{ran.out}\n{ran.err}\n")
    js = json.loads(s.run([q, "--verdict", "--json", *pins], cwd=r, want=want).out)
    return ran.out.splitlines(), (ran.err.splitlines() or [""])[-1], js


def verdict_stale_model(s: Scratch) -> None:
    """--verdict, line and --json, in the judged repo on the model world: RUN and RUN2 at a head
    moving the worker role file's model line, RUN at heads moving its thinking line and its body
    with its model (the rule: quality #qc-fallback; what each gives: the asserts)."""
    r, h1 = model_world(s)
    lines, _, js = said(s, r, PIN, want=0)
    assert lines[0].endswith(f"; fresh at HEAD {h1[:12]}"), lines
    assert js[0]["stale_by_model"] == [], js
    sha = s.git(r, "rev-parse", "HEAD~1")[:12]  # the runs' kit
    change(s, r, h1, role(model=NEW))
    h2 = s.git(r, "rev-parse", "HEAD")[:12]
    lines, _, js = said(s, r, PIN, f"{RUN2}/s1/c1", want=0)
    assert lines[0] == (
        f"PASS s1/c1: stored PASS, run {RUN}, kit {sha}, "
        f"runs 2/2 passed; fresh at HEAD {h2}; stale by model: ran {OLD}, agents/worker.md "
        f"at HEAD {h2} names {NEW}"
    ), lines
    assert lines[1].endswith(f"; fresh at HEAD {h2}"), lines
    assert (js[0]["verdict"], js[0]["stale"], js[0]["insufficient"]) == ("PASS", [], []), js
    assert js[0]["stale_by_model"] == [{"role": "worker", "ran": OLD, "named": NEW}], js
    assert js[1]["stale_by_model"] == [], js
    for files in (role(thinking="max"), role(model=NEW, body="a new rule\n")):
        change(s, r, h1, files)
        lines, err, js = said(s, r, PIN, want=INSUFFICIENT)
        assert lines[0].startswith(f"INSUFFICIENT s1/c1: stored PASS, run {RUN}"), lines
        assert "stale by model" not in lines[0], lines
        assert lines[0].endswith(": agents/worker.md changed"), lines
        assert err.startswith("octo-feather-qa: insufficient evidence: "), err
        assert err.endswith("agents/worker.md changed"), err
        assert js[0]["stale_by_model"] == [], js


def qc_stale_model(s: Scratch) -> None:
    """`octo-feather-qc` on the model world: `qc 5 acceptance-a` on main, then on a lane branch
    whose one commit moves the worker role file's model line `qc 9` with no id, its report and
    status row read back, then `octo-feather-spec-status check` and `show` (the rules: quality
    #qc-reprove, issue-lifecycle #spec-status-model; where qc reads the roles: octo-feather-qc
    --help; what each gives: the asserts)."""
    r, _ = model_world(s)
    qc(s, r, "5", "acceptance-a", want=0)
    row = json.loads((r / STATUS).read_text())["criteria"]["acceptance-a"]
    assert (row["status"], row["pr"], "stale_by_model" in row) == ("built", 5, False), row
    s.git(r, "checkout", "-q", "-b", "lane")
    (r / "agents/worker.md").write_text(role(model=NEW)[0][1])
    s.git(r, "commit", "-qam", "worker model")
    head = s.git(r, "rev-parse", "HEAD")
    ran = qc(s, r, "9", want=0)
    sys.stdout.write(f"{ran.out}\n{ran.err}\n")
    assert "\n  made stale by this lane: agents/worker.md\n  stale by model: worker\n" in ran.out, (
        ran.out
    )
    rep = reports(s, head)[-1]
    [res] = cast("list[dict[str, object]]", rep["results"])
    assert (res["verdict"], res["evidence"], res["stale_by_model"]) == (
        "pass",
        "complete",
        ["worker"],
    ), res
    # read from the --json records the demo's --verdict wrote to its capture dir, never its line
    [cap] = cast("list[dict[str, object]]", rep["captures"])
    assert cap["screenshots"] == ["qa-verdict.jsonl"], cap
    assert res["reprove"] == {"paths": ["agents/worker.md"]}, res
    assert f"stale by model: ran {OLD}, agents/worker.md at HEAD {head[:12]} names {NEW}" in str(
        res["output"]
    ), res
    row = json.loads((r / STATUS).read_text())["criteria"]["acceptance-a"]
    got = (row["status"], row["pr"], row["commit"], row["stale_by_model"])
    assert got == ("built", 5, head, ["worker"]), row
    st = kit("octo-feather-spec-status")
    s.run([st, "check", "docs/specs"], cwd=r)
    shown = s.run([st, "show", STATUS], cwd=r).out
    row_line = r"acceptance-a: built \(PR #5\), .*, stale by model: worker$"
    assert re.search(row_line, shown, re.MULTILINE), shown


# The launcher world (quality#acceptance-qc-eval-verdict, its launcher clause: spec quality
# #qc-fallback; seam on #1867): a launcher at the target's boundary answering --launch-set as
# PI_ROLE does, and --json and --print-env in pi-role's forms (scripts/pi-role --help), each
# naming its kit root, its --json naming {model}, the model the fixture gives it. {extra} adds to
# its --json args, {more} a line to its script.
LAUNCHER = r"""#!/bin/sh
top=$(cd "$(dirname "$0")/.." && pwd -P)
{more}case $1 in
--launch-set) printf '{{"files": {{"%s": "", "%s/scripts/pi-role": "", '\
'"%s/extensions/e.ts": ""}}}}\n' \
  "$2" "$top" "$top";;
--json) printf '{{"args": ["--model", "{model}", "--extension", "%s/extensions/e.ts"{extra}], '\
'"path": "%s/bin:/usr/bin"}}\n' "$top" "$top";;
--print-env) printf 'GIT_CONFIG_VALUE_0=%s/scripts/merge %%O\n' "$top";;
*) exit 64;;
esac
"""


def launcher(model: str = OLD, extra: str = "", more: str = "") -> tuple[tuple[str, str], ...]:
    """The launcher, its --json naming MODEL, EXTRA added to its --json args, MORE a line of its
    script."""
    return (("scripts/pi-role", LAUNCHER.format(model=model, extra=extra, more=more)),)


def verdict_launcher(s: Scratch) -> None:
    """--verdict in the judged repo (the launcher clause: quality #qc-fallback) on runs stored at
    a kit whose launcher answers, at heads: the launcher reworded (fresh, 0); one answering --args
    and refusing --json (fresh, 0); its --json adding an
    extension (77, naming it); the role file's model line moved, the launcher naming the new model
    (stale by model, 0); and runs stored at a kit whose launcher refuses --print-env (77, naming
    it)."""
    r = target(s, {**FILES, **dict(role()), **dict(launcher())}, exe=("scripts/pi-role",))
    sha = s.git(r, "rev-parse", "HEAD~1")
    store(s, sha, model=OLD)
    s.env["OCTO_FEATHER_QA_DIR"] = str(s.root / "qa")
    s.env |= tool_homes()
    h1 = s.git(r, "rev-parse", "HEAD")
    edit = "# the launcher, reworded\n"
    change(s, r, h1, launcher(more=edit))
    h2 = s.git(r, "rev-parse", "HEAD")[:12]
    lines, _, js = said(s, r, PIN, want=0)
    assert lines == [
        f"PASS s1/c1: stored PASS, run {RUN}, kit {sha[:12]}, runs 2/2 passed; fresh at HEAD {h2}"
    ], lines
    assert (js[0]["stale"], js[0]["insufficient"]) == ([], []), js
    # the head's launcher answers --args as --json and refuses --json (a launch it cannot start
    # offline); the runs' kit's has no --args
    offline = (
        '[ "$1" = --json ] && { echo "no proof, offline" >&2; exit 1; }\n'
        '[ "$1" = --args ] && shift && set -- --json "$@"\n'
    )
    change(s, r, h1, launcher(more=offline))
    h4 = s.git(r, "rev-parse", "HEAD")[:12]
    lines, _, js = said(s, r, PIN, want=0)
    assert lines == [
        f"PASS s1/c1: stored PASS, run {RUN}, kit {sha[:12]}, runs 2/2 passed; fresh at HEAD {h4}"
    ], lines
    change(s, r, h1, launcher(extra=', "--extension", "f.ts"'))
    lines, err, js = said(s, r, PIN, want=INSUFFICIENT)
    assert lines[0].startswith(f"INSUFFICIENT s1/c1: stored PASS, run {RUN}"), lines
    assert "scripts/pi-role changed" in lines[0], lines
    assert "f.ts" in lines[0], lines
    assert "scripts/pi-role changed" in err, err
    stale = cast("list[dict[str, object]]", js[0]["stale"])
    assert [x["path"] for x in stale] == ["scripts/pi-role"], js
    change(s, r, h1, (*role(model=NEW), *launcher(model=NEW, more=edit)))
    h3 = s.git(r, "rev-parse", "HEAD")[:12]
    lines, _, js = said(s, r, PIN, want=0)
    assert lines == [
        (
            f"PASS s1/c1: stored PASS, run {RUN}, kit {sha[:12]}, runs 2/2 passed; fresh at HEAD "
            f"{h3}; stale by model: ran {OLD}, agents/worker.md at HEAD {h3} names {NEW}"
        )
    ], lines
    assert js[0]["stale"] == [], js
    # the runs' kit: a launcher refusing --print-env; the head's answers
    s.git(r, "reset", "-q", "--hard", h1)
    change(s, r, h1, launcher(more='[ "$1" = --print-env ] && exit 2\n'))
    old = s.git(r, "rev-parse", "HEAD")
    (r / "scripts/pi-role").write_text(launcher(more=edit)[0][1])
    s.git(r, "commit", "-qam", "the launcher answers --print-env")
    shutil.rmtree(s.root / "qa")
    store(s, old, model=OLD)
    lines, err, js = said(s, r, PIN, want=INSUFFICIENT)
    assert lines[0].startswith(f"INSUFFICIENT s1/c1: stored PASS, run {RUN}"), lines
    assert "scripts/pi-role changed" in lines[0], lines
    assert f"at kit {old[:12]}" in lines[0], lines
    assert "scripts/pi-role changed" in err, err


if __name__ == "__main__":
    main(
        same_verdict,
        insufficient,
        carry,
        verdict_freshness,
        verdict_insufficient,
        verdict_overlay,
        verdict_stale_model,
        qc_stale_model,
        verdict_launcher,
    )
