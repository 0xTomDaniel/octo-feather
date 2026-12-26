"""The factory-evals test's sections, one scenario each (#506, #998): each tests/qa.sh and
tests/qa-*.sh gate item runs one as this file's command, so the items keep their ids and kinds, and
each item's header lists the facts its scenario proves. Every scenario runs scripts/octo-feather-qa
and scripts/check-evals as commands on the box of testkit/qa_box.py (a Qa: its docstring names the
stand-ins). A failed fact fails naming it, with the run's output."""

# ruff: noqa: E501
# (each case, edit and expected output line kept whole, verbatim from the item it was, so a reader
# greps it as the run prints it)
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import NamedTuple, cast

from testkit import ROOT, Scratch, held_at_stat, main
from testkit import qa_box as data
from testkit.jsonwalk import at, keys, seq
from testkit.qa_box import (
    NO_TDD,
    C,
    Case,
    Cases,
    Q,
    Qa,
    after,
    cases,
    count,
    dump,
    edit,
    ends,
    events,
    fail,
    grep,
    has,
    home_paths,
    ic,
    lines,
    load,
    outputs,
    printed,
    skip_on_macos,
    squeeze,
    steps,
    suite,
    texts,
    tree,
)


def say(line: str) -> None:
    sys.stdout.write(line + "\n")


def note(line: str) -> None:
    sys.stderr.write(f"qa test: {line}\n")


def qa(s: Scratch) -> None:
    """tests/qa.sh."""
    q, t = Qa(s), s.root
    # The kit's own suites are well formed.
    if q.cmd(C)[0]:
        fail("kit evals/ fails its shape check")
    every_case(q)
    artifacts(q)
    selection(q)
    coverage(q)

    # Inside a check run (marker set) it refuses before any case: 70.
    out = q.run(70, Q, "--evals", str(t / "evals"), env={"OCTO_FEATHER_CHECK_RUN": '{"just":1}'})
    if grep("qa: run ", out):
        fail(f"a case started inside a check run: {out}")
    say(
        "qa: ok (PASS/FAIL per case with deciding facts, exit 1/0, train and held-out scores, "
        "--sample, role-skill coverage ({tracker} resolved per fixture), --suite/--case, "
        "artifacts, sandbox proof failure fails, refused in a check run)"
    )


def every_case(q: Qa) -> None:
    """tests/qa.sh: one line per case naming its deciding facts, exit 1 on a failure, the scores."""
    t = q.t
    # Every case: one line each, facts named; any failure exits 1.
    out = q.run(1, Q, "--evals", str(t / "evals"))
    if not grep(
        r"skill_read tdd: loaded at tool call 2 of 2 (read .*/tdd/SKILL.md)",
        q.line("PASS", "reads"),
    ):
        fail(f"reads: deciding fact not named: {out}")
    if not grep("skill_not_read tdd: loaded at tool call 2", q.line("FAIL", "near")):
        fail(f"near: deciding fact not named: {out}")
    quiet = "skill_not_read tdd: no load of tdd/SKILL.md (its full content in a tool result) in 1 tool calls"
    if not grep(quiet, q.line("PASS", "quiet")):
        fail(f"quiet: deciding fact not named: {out}")
    # linger stopped once decided, crash's dead pi a FAIL: their grading, test_qa_grading.py.
    if not grep("qc sandbox: ok   writable persistent paths: none", out):
        fail(f"no sandbox proof printed: {out}")
    if not grep("qa: 3/5 passed", out):
        fail(f"no summary line: {out}")
    # Train (reads, quiet, crash) and held-out (near, linger) scored apart, after every case line,
    # before the summary.
    scored = lines(r"^(PASS|FAIL) |^qa: (train|held-out) score|^qa: [0-9]+/", out).splitlines()[-3:]
    want = ["qa: train score 2/3 passed", "qa: held-out score 1/2 passed", "qa: 3/5 passed"]
    if [re.sub(r" \(run .*", "", x) for x in scored] != want:
        fail(f"score lines missing or out of order: {out}")


def selection(q: Qa) -> None:
    """tests/qa.sh: --suite/--case selection and a stratified, deterministic --sample."""
    t = q.t
    # Selection: --case and --suite; all selected pass: exit 0. Unknown names: 64.
    out = q.run(0, Q, "--evals", str(t / "evals"), "--case", "reads", "--case", "quiet")
    if len(lines(r"^(PASS|FAIL) ", out).splitlines()) != 2:
        fail(f"--case selected the wrong cases: {out}")
    q.run(64, Q, "--evals", str(t / "evals"), "--suite", "nope")
    q.run(64, Q, "--evals", str(t / "evals"), "--case", "nope")
    q.run(64, Q, "--evals", str(t / "evals"), "--sample", "0")

    # --sample 2: one should and one should-not, one train and one held-out, named before the
    # run; the same picks twice.
    def sampled() -> str:
        got = lines("^qa: sample ", q.out)
        if not got:
            fail(f"no sample line: {q.out}")
        return got

    out = q.run(1, Q, "--evals", str(t / "evals"), "--sample", "2")
    s1 = sampled()
    if len(lines(r"^(PASS|FAIL) ", out).splitlines()) != 2:
        fail(f"--sample 2 ran the wrong number of cases: {out}")
    for w in ("should_trigger true", "should_trigger false", ", train)", ", held-out)"):
        if w not in s1:
            fail(f"sample not stratified, no '{w}': {s1}")
    if not grep(r"^qa: sample 2 of 5 (seed ", s1):
        fail(f"sample line does not say its seed and size: {s1}")
    if not grep("^qa: train score 1/1", out):
        fail(f"no train score in a sample: {out}")
    # The same sample again, its run the failed sandbox proof's (#1204: one run, not two; the
    # sample line is printed before any case).
    q.run(1, Q, "--evals", str(t / "evals"), "--sample", "2", env={"FAKE_HERDR_LEAK": "1"})
    if sampled() != s1:
        fail(f"--sample not deterministic: {s1} vs {sampled()}")
    proof_failed(q, re.findall(r"trig/([a-z]+) \(should_trigger", s1))


def proof_failed(q: Qa, picks: list[str]) -> None:
    """A failed sandbox proof (raw herdr reaches a live session) is a FAIL; the case never runs:
    the last run's PICKS."""
    out = q.out
    for c in picks:
        if not grep(
            "sandbox: proof failed, case not run: .*FAIL live Herdr unreachable",
            q.line("FAIL", c),
        ):
            fail(f"proof failure not a FAIL: {out}")
        if (q.last() / "trig" / c / "transcript.jsonl").exists():
            fail("case ran after a failed proof")
    if len(picks) != 2 or len(lines(r"^(PASS|FAIL) ", out).splitlines()) != 2:
        fail(f"--sample 2 with a failed proof: want its 2 picks' FAIL lines: {out}")


def artifacts(q: Qa) -> None:
    """tests/qa.sh: per-case and per-run artifacts outside the repo; the prompt's content."""
    # Artifacts outside the repo, per case and per run; the prompt's content (rule: schema.md,
    # Layout).
    d = q.last()
    c = d / "trig" / "reads"
    for f in (
        "prompt.md",
        "input.json",
        "transcript.jsonl",
        "stderr.txt",
        "sandbox.json",
        "grading.json",
        "result.json",
    ):
        if not (c / f).exists():
            fail(f"artifact {f} missing")
    if not (d / "summary.json").stat().st_size:
        fail("no summary.json")
    prompt, inp = (c / "prompt.md").read_text(), (c / "input.json").read_text()
    if "STUB-READ-TDD" not in prompt or "skill_read" in prompt + inp:
        fail("prompt or input leaks the expectations")
    argv = [str(x) for x in seq(at(load_line(c / "transcript.jsonl"), "argv"))]
    a = " ".join(argv)
    assert "--mode json" in a, a
    assert "--session-dir /tmp/qa-session" in a, a
    assert "-p" in argv, a  # never ~/.pi sessions
    assert "--no-skills" in argv, "not launched through pi-role's implementer"
    assert any(x.endswith("/tdd") for x in argv), "not launched through pi-role's implementer"
    r = load(c / "result.json")
    assert at(r, "verdict") == "PASS", r
    assert at(r, "model") == "stub/stub-model", r
    g = load(c / "grading.json")
    assert at(g, "facts", 0, "status") == "pass", g
    sb = load(c / "sandbox.json")
    assert at(sb, "proof"), sb
    assert "agents_started" in keys(sb), sb
    sm = load(d / "summary.json")
    assert (at(sm, "passed"), at(sm, "total")) == (3, 5), sm
    assert at(sm, "scores") == {
        "train": {"passed": 2, "total": 3},
        "held-out": {"passed": 1, "total": 2},
    }, sm


def load_line(p: Path) -> object:
    """P's first line, a JSON value."""
    return load_text(p.read_text().splitlines()[0])


def load_text(x: str) -> object:
    v: object = json.loads(x)
    return v


def coverage(q: Qa) -> None:
    """Coverage (rule: schema.md, Coverage): the kit's suite passes; then one held-out near miss
    dropped; {tracker} on a role's skills line resolved per fixture. The near miss and the
    {tracker} pair dropped from one copy, one check-evals run, not two (#1204): each gap named."""
    t = q.t
    tree(ROOT / "evals", t / "kit-evals")
    drop(
        t / "kit-evals" / "skill-triggers",
        'x["role"] == "implementer" and not x["should_trigger"] and x["split"] == "held-out" '
        'and e[x["id"]]["facts"] == [{"fact": "skill_not_read", "skill": "pull"}]',
        "no held-out near miss for implementer pull in the kit suite",
    )
    # {tracker} on a role's skills line (rule: schema.md, Coverage): fixtures with no
    # .octo-feather.toml, one naming linear, one naming an unknown tracker.
    drop(
        t / "kit-evals" / "skill-triggers",
        'x["role"] == "supervisor" and x["should_trigger"] and x["split"] == "train" '
        'and e[x["id"]]["facts"] == [{"fact": "skill_read", "skill": "github-issues"}]',
        "no train should case for supervisor github-issues in the kit suite",
    )
    out = q.run(1, C, str(t / "kit-evals"))
    if (
        "skill-triggers: role implementer skill pull: no case for should_trigger false split held-out"
        not in out
    ):
        fail(f"coverage gap not named: {out}")
    if (
        "skill-triggers: role supervisor skill github-issues: no case for should_trigger true split train;"
        not in out
    ):
        fail(f"a {{tracker}} gap not named as github-issues: {out}")
    if count(": role .* skill ", out) != 2:
        fail(f"only the two dropped pairs should be missing: {out}")
    tree(ROOT / "evals", t / "lin-evals")
    toml = t / "lin-evals" / "fixtures" / "lane-mini" / ".octo-feather.toml"
    toml.write_text('tracker = "linear"\n')
    # The unknown tracker on another fixture of the same copy: one run, not two (#1204).
    jira = t / "lin-evals" / "fixtures" / "kit-mini" / ".octo-feather.toml"
    jira.write_text('tracker = "jira"\n')
    out = q.run(1, C, str(t / "lin-evals"))
    for r in ("director", "implementer", "supervisor"):
        if (
            f"skill-triggers: role {r} skill linear: no case for should_trigger true split train"
            not in out
        ):
            fail(f"a fixture's linear tracker did not add {r} linear: {out}")
    if grep(r"skill {tracker}\|skill github-issues:", out):
        fail(f"{{tracker}} left unresolved, or github-issues dropped: {out}")
    if (
        "fixtures/kit-mini/.octo-feather.toml: field tracker: 'jira' has no kit tracker skill"
        not in out
    ):
        fail(f"unknown tracker not named: {out}")


def drop(d: Path, cond: str, none: str) -> None:
    """D's cases (and their expectations) for which COND holds, Python over case x and
    expectations e, removed; none of them fails NONE."""
    code = (
        "c = c_; gone = [x['id'] for x in c if " + cond + "]\n"
        f"assert gone, {none!r}\n"
        "c_ = [x for x in c if x['id'] not in gone]; e_ = {k: v for k, v in e.items() if k not in gone}\n"
    )
    ns: dict[str, object] = {
        "c_": load(d / "cases.json"),
        "e": load(d / "reference" / "expectations.json"),
    }
    ns["e_"] = ns["e"]
    exec(code, ns)  # noqa: S102  # the item's literal selection, as it was
    dump(d / "cases.json", ns["c_"])
    dump(d / "reference" / "expectations.json", ns["e_"])


def kit_repo(q: Qa, *, c0: bool) -> tuple[Path, list[str]]:
    """A throwaway kit repo under HOME (this kit's tracked files): with C0, c0 no implementer role
    first; then c1 the implementer not listing tdd, c2 the head. Its scripts/octo-feather-qa and
    its commits. Tracked files only, as the other kit-copy tests: the live tree's .venv,
    node_modules and caches change under a parallel gate, and tar failed reading them (#506)."""
    k = q.home / "src" / "kit"
    k.mkdir(parents=True)
    ls = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)  # noqa: S607
    for rel in filter(None, ls.stdout.decode().split("\0")):
        src = ROOT / rel
        if src.is_file() or src.is_symlink():
            (k / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, k / rel, follow_symlinks=False)

    def gk(*a: str) -> str:
        g = ["git", "-C", str(k), "-c", "user.name=t", "-c", "user.email=t@t.invalid"]
        return q.sh(*g, "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *a)

    im = k / "agents" / "implementer.md"
    head = im.read_text()
    shas: list[str] = []
    gk("init", "-q", "-b", "main")
    if c0:
        im.unlink()
        gk("add", "-A")
        gk("commit", "-qm", "c0")
        shas.append(gk("rev-parse", "HEAD"))
    im.write_text(re.sub(r"^skills:(.*), tdd,", r"skills:\1,", head, flags=re.MULTILINE))
    text = im.read_text()
    if (c0 and not grep("^skills:", text)) or grep("^skills:.*tdd", text):
        fail("c1 still lists tdd")
    gk("add", "-A")
    gk("commit", "-qm", "c1")
    shas.append(gk("rev-parse", "HEAD"))
    im.write_text(head)
    gk("commit", "-qam", "c2")
    shas.append(gk("rev-parse", "HEAD"))
    # srt, the qc sandbox, runs from the running kit's node_modules
    (k / "node_modules").symlink_to(ROOT / "node_modules")
    with (k / ".git" / "info" / "exclude").open("a") as f:
        f.write("/node_modules\n")
    return k / "scripts" / "octo-feather-qa", shas


def baseline(s: Scratch) -> None:
    """tests/qa-baseline.sh: the command's wiring of --baseline (a case on both kits, its cost and
    the table: test_qa_stored.py, test_qa_baseline)."""
    q, t = Qa(s), s.root
    k, (c1, c2) = kit_repo(q, c0=False)
    kq, ev = str(k), str(t / "evals")
    want = data.baseline(c1, c2)
    # Baseline c1 beside the head c2: one evaluation naming the baseline, runs interleaved, exit 0.
    # Its 4 sandboxed runs stay (#1204): interleaving and the tokens spread need 2 runs a kit.
    out = q.run(0, kq, "--evals", ev, "--case", "reads", "--runs", "2", "--baseline", c1[:9])
    q.check([w for w in want["compared"] if w.text.startswith(("^qa: run ", "; baseline kit "))])
    if (
        re.findall(r"^  (?:baseline|current) run [0-9]/2: (?:PASS|FAIL)", out, re.MULTILINE)
        != data.INTERLEAVED
    ):
        fail(f"runs not interleaved: {out}")
    # The exit status follows the current kit only: the change side c1 fails beside a passing
    # baseline c2. Its own evaluation (#1204): a run has one exit, and the one above must be 0.
    q.run(1, kq, "--evals", ev, "--case", "reads", "--kit-ref", c1, "--baseline", c2)
    q.check(want["reverse"])
    # An unknown baseline: 64 before any run.
    q.run(64, kq, "--evals", ev, "--case", "reads", "--baseline", "no-such-ref")
    q.check(want["unknown"])
    q.run(64, kq, "--evals", ev, "--baseline")
    say(
        "qa-baseline: ok (baseline beside current in one interleaved evaluation, exit by the "
        "current kit, unknown baseline 64; cost and the table: test_qa_stored.py)"
    )


def before_tool(s: Scratch) -> None:
    """tests/qa-before-tool.sh."""
    q, t = Qa(s), s.root
    _, shapes = data.before_tool(q)  # its cases' grading: test_qa_grading.py
    # Shape (schema.md, Facts, Before targets).
    for code, refusal in shapes:
        q.bad(code, refusal, t / "tb-good", "tb")
    say("qa-before-tool: ok (tool_called_before and edit_under shape refusals)")


def bench(s: Scratch) -> None:
    """tests/qa-bench.sh."""
    q, t = Qa(s), s.root
    q.jg()
    jg = str(t / "jg")
    q.run(0, Q, "--evals", jg)

    def jl(w: str) -> None:
        if w not in q.out:
            fail(f"bench: no '{w}' in: {q.out}")

    jl(
        "bench jb: question q-ab, labels a, b; 15 cases (train 12, held-out 3); every answer is a model judgment"
    )
    jl(
        "bench jb: classifiers available (12): stub/token, stub/first, stub/broken, stub/cheap-train, stub/cheap-total, stub/~x/y, stub/p/q-latest, stub/p/q-1.2, stub/x-latest:free, stub/p/q-1.2:free, stub/yesno, stub/ynr"
    )
    jl(
        "bench jb: skipped: moving alias (3): stub/~x/y, stub/x-latest:free, stub/p/q-1.2:free; never called, ruling (classifiers.json owner): stub ruling, tests/qa.sh"
    )
    jl(
        "bench jb: skipped: yes/no only stub/ynr; never called, ruling (classifiers.json yes_no_only): stub yes/no ruling; provider error (stub run): stub bool only (400)"
    )
    jl(
        "bench jb: unclassified id (1): stub/cheap-total; benched (scored where it answered), in no list of classifiers.json"
    )
    # yesno, not listed, answers only bool questions (rule: schema.md, Bench, Unavailable); a
    # question not a choice kills the stub run.
    jl(
        'unavailable stub/yesno: listed but answered no case: Stub API error (400): {"message":"stub accepts only bool questions (question "q")"}'
    )
    if has(r"^  stub/(yesno|ynr) |yes/no only stub/yesno|unavailable stub/ynr", q.out):
        fail(f"bench: a yes/no-only classifier scored, or skipped unlisted: {q.out}")

    tables(q)
    # broken's provider error, over 400 characters (rule: schema.md, Bench, Unavailable).
    down = "stub provider down " + "x" * 400 + " end"
    if f"unavailable stub/broken: listed but answered no case: {down}" not in q.out.splitlines():
        fail(f"bench: broken's error not whole: {q.out}")
    # The kit's model (judgment-model.json: stub/first) beside the question's best-scoring
    # classifier, token (schema.md, Bench).
    kb = [
        squeeze(x)
        for x in after(r"^KIT MODEL BESIDE THE BEST \(best: highest train accuracy", 3, q.out)[-2:]
    ]
    if kb != [
        " kit stub/first 0.500 1.000 0.333 1.333 0.015000",
        " best stub/token 0.750 0.380 0.333 0.880 0.015000",
    ]:
        fail(f"bench: kit beside best wrong: {q.out}")
    jl(
        "kit model stub/first (judgment-model.json): proposed threshold (for the director to accept; until met, the judge stays advisory): held-out accuracy >= 0.254 and held-out brier <= 1.591"
    )
    jl(
        "held-out now: accuracy 0.333 (1/3 of 3), brier 1.333, ece 0.667: meets the proposed threshold"
    )
    if grep("^chosen", q.out):
        fail(f"bench: a per-question choice named: {q.out}")
    jl("DONE bench jb: kit model stub/first, best stub/token")
    if not grep("qc sandbox: ok   live Herdr unreachable", q.out):
        fail(f"bench: not run in the qa sandbox: {q.out}")
    bench_files(q)
    spend(q)
    tail(q)
    say(
        "qa-bench: ok (judgment bench: per classifier accuracy/calibration/cost train and "
        "held-out apart, classifiers.json lists applied (schema.md, Bench; catalogue and "
        "--classifier; moving alias and yes/no only skipped, never called), a classifier that "
        "cannot accept the question's form listed unavailable with the real question's provider "
        "error (no probe), one answering some cases scored, unavailable named, the kit's model "
        "beside the best (train) and its threshold, --classifier, best's tie-break, a kit model "
        "unscored fails, a dead bench command fails, spend recorded)"
    )


def bench_files(q: Qa) -> None:
    """tests/qa-bench.sh: the bench's artifacts, the expectations kept from the classifier side."""
    d = q.last()
    jb = d / "jb"
    for f in (
        "input.json",
        "extension.js",
        "stdout.txt",
        "stderr.txt",
        "sandbox.json",
        "answers.json",
        "bench.json",
        "report.txt",
    ):
        if not (jb / f).exists():
            fail(f"bench artifact {f} missing")
    if any(
        "SECRET-REASON" in (jb / f).read_text()
        for f in ("input.json", "extension.js", "stdout.txt")
    ):
        fail("bench: the expectations reached the classifier side")
    bench_artifacts(d)


def tables(q: Qa) -> None:
    """tests/qa-bench.sh: the TRAIN and HELD-OUT tables."""

    def table(head: str, n: int) -> list[str]:
        return [squeeze(x) for x in after(head, n, q.out) if re.search(r"^  stub/", x)]

    train = [
        " stub/token 12/12 9 0.750 0.380 0.050 0.015000 0",
        " stub/cheap-total 12/12 6 0.500 1.000 0.500 0.024000 0",
        " stub/cheap-train 12/12 6 0.500 1.000 0.500 0.042000 0",
        " stub/first 12/12 6 0.500 1.000 0.500 0.015000 0",
        " stub/p/q-1.2 12/12 6 0.500 1.000 0.500 0.015000 0",
        " stub/p/q-latest 12/12 6 0.500 1.000 0.500 0.015000 0",
    ]
    if table(r"^TRAIN \(12 cases", 7) != train:
        fail(f"bench: train table wrong: {q.out}")
    held = [
        " stub/token 3/3 1 0.333 0.880 0.467 0.015000 0",
        " stub/cheap-total 3/3 1 0.333 1.333 0.667 0.024000 0",
        " stub/cheap-train 3/3 1 0.333 1.333 0.667 0.042000 0",
        " stub/first 3/3 1 0.333 1.333 0.667 0.015000 0",
        " stub/p/q-1.2 3/3 1 0.333 1.333 0.667 0.015000 0",
        " stub/p/q-latest 3/3 1 0.333 1.333 0.667 0.015000 0",
    ]
    if table(r"^HELD-OUT \(3 cases", 7) != held:
        fail(f"bench: held-out table wrong: {q.out}")


def bench_artifacts(d: Path) -> None:
    """The bench run's answers, summary and bench record, and its one pi's argv."""
    a = seq(at(load(d / "jb" / "answers.json"), "answers"))
    assert len(a) == 120, a[:2]
    assert all(str(at(x, "judgment")).startswith("model judgment") for x in a), a[:2]
    sm = load(d / "summary.json")
    assert at(sm, "benches", 0, "best", "model") == "stub/token", sm
    assert at(sm, "benches", 0, "verdict") == "DONE", sm
    k = at(sm, "benches", 0, "kit_model")
    assert at(k, "model") == "stub/first", k
    assert at(k, "scored"), k
    assert at(k, "threshold") == {"accuracy_min": 0.254, "brier_max": 1.591}, k
    assert at(k, "held_out") == {"accuracy": 0.333, "brier": 1.333}, k
    assert "choice" not in keys(at(sm, "benches", 0)), at(sm, "benches", 0)
    # per-model cost and the run total (token, first, p/q-1.2, p/q-latest 0.015 each; cheap
    # 0.042 + 0.024)
    b = load(d / "jb" / "bench.json")
    models = seq(at(b, "models"))
    cost = {at(m, "model"): round(float(str(at(m, "cost_usd"))), 6) for m in models}
    assert cost["stub/cheap-train"] == 0.042, b
    assert round(float(str(at(b, "cost_usd"))), 6) == 0.126, b
    skipped = seq(at(b, "skipped"))
    assert skipped == ["stub/~x/y", "stub/x-latest:free", "stub/p/q-1.2:free", "stub/ynr"], b
    assert {"stub/p/q-1.2", "stub/p/q-latest"} <= set(map(str, seq(at(b, "benched")))), b
    yn = {
        "stub/ynr": {
            "ruling": "stub yes/no ruling",
            "error": "stub bool only (400)",
            "evidence": "stub run",
        }
    }
    assert at(b, "skipped_yes_no_only") == yn, b
    assert at(b, "skipped_ruling") == "stub ruling, tests/qa.sh", b
    assert at(b, "unclassified") == ["stub/cheap-total"], b
    assert "stub/cheap-total" in seq(at(b, "benched")), b
    called = {at(x, "model") for x in a} | {at(m, "model") for m in models}
    assert not set(skipped) & called, b
    y = next(m for m in models if at(m, "model") == "stub/yesno")
    err = 'Stub API error (400): {"message":"stub accepts only bool questions (question "q")"}'
    assert "skipped_yes_no" not in keys(b), (b, y)
    assert not at(y, "available"), (b, y)
    assert at(y, "first_error") == err, (b, y)
    # No agent: one pi, no tools, no chat model, no session; only the bench extension loaded.
    argv = [str(x) for x in seq(at(load_line(d / "jb" / "stdout.txt"), "argv"))]
    for x in ("--no-tools", "--no-extensions", "--no-session", "--no-skills", "--no-mcp"):
        assert x in argv, (x, argv)
    assert "--model" not in argv, argv
    assert "--mode" not in argv, argv
    assert "--tools" not in argv, argv
    assert argv[argv.index("-p") + 1].startswith("/octo-feather-bench "), argv


def spend(q: Qa) -> None:
    """spec spend#acceptance-spend-bench: 8 benched x 15 cases = 120 calls, $0.126 as bench.json;
    broken and yesno (30) report no usage, the 90 others 1 in, 1 out each. spec
    spend#rule-write-fails, a directory in the ledger's place: the same report and exit."""
    t, d = q.t, q.last()
    rc, spent = q.cmd(str(ROOT / "scripts" / "octo-feather-lane"), "spend")
    if rc:
        fail(f"spend failed: {spent}")
    if f"Spend ledger: {q.home}/.local/state/octo-feather/spend.jsonl (120 calls)" not in spent:
        fail(f"spend: not 120 calls: {spent}")

    def row(*a: str) -> None:  # TITLE KEY USD CALLS UNKNOWN IN OUT (tests/spend-out)
        rc, r = q.cmd(str(ROOT / "tests" / "spend-out"), "row", *a, stdin=spent + "\n")
        if rc:
            fail(f"spend: {r} in: {spent}")

    row("purpose", "bench", "0.126000", "120", "30", "90", "90")
    row("lane", "(no lane)", "0.126000", "120", "30", "90", "90")
    row("day (UTC)", datetime.now(UTC).strftime("%Y-%m-%d"), "0.126000", "120", "30", "90", "90")
    row("model", "stub/cheap-train", "0.042000", "15", "0", "15", "15")
    row("model", "stub/cheap-total", "0.024000", "15", "0", "15", "15")
    row("model", "stub/token", "0.015000", "15", "0", "15", "15")
    row("model", "stub/broken", "0.000000", "15", "15", "0", "0")
    row("model", "stub/yesno", "0.000000", "15", "15", "0", "0")
    ledger = q.home / ".local" / "state" / "octo-feather" / "spend.jsonl"
    ledger.rename(t / "ledger")
    ledger.mkdir()
    q.run(0, Q, "--evals", str(t / "jg"))
    (q.last() / "jb" / "report.txt").rename(t / "report-unwritable")
    ledger.rmdir()
    (t / "ledger").rename(ledger)
    if (d / "jb" / "report.txt").read_bytes() != (t / "report-unwritable").read_bytes():
        fail("spend: an unwritable ledger changed the bench report")
    for w in ("DONE bench jb: kit model stub/first, best stub/token",
              "octo-feather-lane spend record: spend unrecorded (120 call(s), $0.126000 + 30 of unknown cost): cannot write "):  # fmt: skip
        if w not in q.out:
            fail(f"bench: no '{w}' in: {q.out}")


def tail(q: Qa) -> None:
    """--classifier, its aliases, best's tie-break, an unscored kit model, a partly answering
    classifier, a dead bench command: in 5 bench runs, not 7 (#1204). Two runs each prove the facts
    of two old ones, which no other's settings decide; three stay alone (why: at each)."""
    t, jg = q.t, str(q.t / "jg")

    def jl(w: str) -> None:
        if w not in q.out:
            fail(f"bench: no '{w}' in: {q.out}")

    # --classifier with an unknown id, and best's tie-break (schema.md, Bench): cheap-train costs
    # less on train, more in all; the kit's model, not benched, not scored.
    cl = ["stub/cheap-total", "stub/cheap-train", "stub/nope"]
    q.run(0, Q, "--evals", jg, *[x for c in cl for x in ("--classifier", c)])
    jl(
        "bench jb: benched only --classifier stub/cheap-total, stub/cheap-train, stub/nope (not available: stub/nope)"
    )
    if not has(r"^  kit +stub/first +not scored: not benched$", q.out):
        fail(f"bench: kit model not benched not shown: {q.out}")
    jl("DONE bench jb: kit model stub/first not scored (not benched), best stub/cheap-train")
    # A --classifier naming a listed moving alias or yes/no only (rule: schema.md, Bench, Classes;
    # a call kills the stub run), beside the kit's model benched but unscored (schema.md, Bench: a
    # bench FAILS): yesno cannot accept the question's form, every case refused.
    jm = t / "jg" / "judgment-model.json"
    dump(jm, {"model": "stub/yesno", "evidence": "evidence/jb.md"})
    cl = ["stub/p/q-latest", "stub/p/q-1.2:free", "stub/p/q-1.2", "stub/ynr", "stub/yesno"]
    q.run(1, Q, "--evals", jg, *[x for c in cl for x in ("--classifier", c)])
    jl(
        "bench jb: benched only --classifier stub/p/q-latest, stub/p/q-1.2:free, stub/p/q-1.2, stub/ynr, stub/yesno"
    )
    jl("bench jb: skipped: yes/no only stub/ynr; never called")
    jl("bench jb: skipped: moving alias (1): stub/p/q-1.2:free; never called")
    if grep("unclassified id", q.out):
        fail(f"bench: an unclassified flag with every benched id pinned: {q.out}")
    if grep("not available", q.out):
        fail(f"bench: a skipped alias named not available: {q.out}")
    jl(
        "FAILED bench jb: the kit's judgment model stub/yesno was not scored (answered 0 of 12 train cases, first error: Stub API error (400): "
    )
    b = load(q.last() / "jb" / "bench.json")
    ok = at(b, "skipped") == ["stub/p/q-1.2:free", "stub/ynr"] and at(b, "unclassified") == []
    if not (ok and at(b, "benched") == ["stub/p/q-latest", "stub/p/q-1.2", "stub/yesno"]):
        fail(f"bench: --classifier aliases not recorded skipped: {b}")
    if at(b, "best", "model") != "stub/p/q-1.2":
        fail(f"bench: best not stub/p/q-1.2: {b}")
    # The kit's model benched but unscored (schema.md, Bench: a bench FAILS), broken: every case
    # refused. Its own run: a run has one kit model (judgment-model.json), yesno's above.
    dump(jm, {"model": "stub/broken", "evidence": "evidence/jb.md"})
    q.run(1, Q, "--evals", jg)
    down = "stub provider down " + "x" * 400 + " end"
    jl(
        f"FAILED bench jb: the kit's judgment model stub/broken was not scored (answered 0 of 12 train cases, first error: {down})"
    )
    shutil.copy(t / "jg-good" / "judgment-model.json", jm)
    # A classifier that answers some cases (rule: schema.md, Bench, Unavailable): first refuses
    # a STUB-REFUSE state. Its own run: the state is refused for every classifier, so none is
    # eligible as best and a kit model's fact cannot share it.
    cj = t / "jg" / "jb" / "cases.json"
    edit(cj, "c[0]['state'] += ' STUB-REFUSE'", "c")
    q.run(1, Q, "--evals", jg, "--classifier", "stub/first")
    if not any(
        re.search(r"^  stub/first +11/12 ", x) for x in after(r"^TRAIN \(12 cases", 3, q.out)
    ):
        fail(f"bench: a partly answering classifier not scored: {q.out}")
    jl("errors stub/first: 1 case(s) unanswered, first: stub refused this state")
    if grep("unavailable stub/first", q.out):
        fail(f"bench: a partly answering classifier listed unavailable: {q.out}")
    shutil.copy(t / "jg-good" / "jb" / "cases.json", cj)
    # A pi that dies before the command prints its result: the bench fails, naming it. Its own run:
    # the dead pi prints none of the lines the other facts read.
    edit(cj, "c[0]['state'] += ' STUB-DIE'", "c")
    q.run(1, Q, "--evals", jg, "--classifier", "stub/first")
    jl("FAILED bench jb: the bench command printed no bench result:")
    jl("(pi exit 3)")


def declared(s: Scratch) -> None:
    """tests/qa-declared.sh: the dec suite's runs the watcher's timeout stops (suite timeout_s 8),
    through the command (the other dec cases: test_qa_grading.py)."""
    q = Qa(s)
    want = [w for w in data.declared(q) if w.line in ("FAIL dec/early", "FAIL dec/earlyrb")]
    q.run(1, Q, "--evals", str(s.root / "dec"), "--case", "early", "--case", "earlyrb")
    q.check(want)
    say(
        "qa-declared: ok (declared stopped early by the timeout, a skill_read_before target never reached fails)"
    )


def blob(q: Qa, data: bytes) -> str:
    """git's blob id of DATA (git hash-object --stdin)."""
    p = subprocess.run(
        ["git", "hash-object", "--stdin"],  # noqa: S607
        input=data,
        capture_output=True,
        check=True,
        env=q.s.env,
    )
    return p.stdout.decode().strip()


def upto(text: str) -> str:
    """TEXT's lines up to and with the first `===` (sed '/^===$/q')."""
    ls = text.splitlines()
    return "\n".join(ls[: ls.index("===") + 1] if "===" in ls else ls)


def past(text: str) -> str:
    """TEXT's lines after the first `===` (sed '1,/^===$/d')."""
    ls = text.splitlines()
    return "\n".join(ls[ls.index("===", 1) + 1 :] if "===" in ls[1:] else [])


def before(text: str) -> str:
    """TEXT's lines before the first `===` (sed '/^===$/,$d')."""
    ls = text.splitlines()
    return "\n".join(ls[: ls.index("===")] if "===" in ls else ls)


def fixture_base(s: Scratch) -> None:
    """tests/qa-fixture-base.sh."""
    q, t = Qa(s), s.root
    e = t / "fb"
    f = e / "fixtures"
    for p in (
        "fb/reference",
        "fixtures/root/tools",
        "fixtures/root/sub",
        "fixtures/mid/sub",
        "fixtures/over/sub",
        "fixtures/headover",
    ):
        (e / p).mkdir(parents=True)
    # root: a whole tree; mid over root, over over mid (a chain); headover over root. flat:
    # over's tree written out by hand, the oracle, in its own EVALS_DIR fe (why: schema.md,
    # Fixtures, cross-fixture duplicate).
    (f / "root" / "README.md").write_text("root\n")
    (f / "root" / "sub" / "keep.txt").write_text("base\n")
    (f / "root" / "sub" / "swap.txt").write_text("old\n")
    run_sh = f / "root" / "tools" / "run.sh"
    run_sh.write_text("#!/bin/sh\necho run\n")
    run_sh.chmod(run_sh.stat().st_mode | 0o111)
    (f / "root" / "link").symlink_to("README.md")
    sk = f / "root" / ".agents" / "skills" / "base-only" / "SKILL.md"
    sk.parent.mkdir(parents=True)
    sk.write_text("---\nname: base-only\ndescription: a base fixture skill\n---\n\nDo it.\n")
    dump(f / "mid" / ".eval-fixture.json", {"base": "root"})
    (f / "mid" / "sub" / "swap.txt").write_text("mid\n")
    (f / "mid" / "link").symlink_to("sub/keep.txt")
    dump(f / "over" / ".eval-fixture.json", {"base": "mid"})
    (f / "over" / "sub" / "new.txt").write_text("over\n")
    dump(f / "headover" / ".eval-fixture.json", {"base": "root"})
    (f / "headover" / "README.md").write_text("head\n")
    fe = t / "fe"
    (fe / "fb" / "reference").mkdir(parents=True)
    flat = fe / "fixtures" / "flat"
    shutil.copytree(f / "root", flat, symlinks=True)
    (flat / "link").unlink()
    shutil.copytree(f / "mid" / "sub", flat / "sub", symlinks=True, dirs_exist_ok=True)
    (flat / "link").symlink_to((f / "mid" / "link").readlink())
    shutil.copytree(f / "over" / "sub", flat / "sub", symlinks=True, dirs_exist_ok=True)
    suite(e, "fb", "stub based fixtures", 10, 120)
    shutil.copy(e / "fb" / "suite.json", fe / "fb")
    look = steps("Look.", [["bash", "git ls-tree -r main; echo ===; git ls-tree -r HEAD; ls -a"]])
    head = {"fixture": "headover", "branch": "hb", "message": "head"}
    # One sandboxed case (#1206; were main, head and seq): main over's tree, head (HEAD~1)
    # headover's, its then (HEAD) over's, branch bb mid's, each in its own section.
    seq_ = steps(
        "Look.",
        [
            [
                "bash",
                (
                    "git ls-tree -r main; echo ===; git ls-tree -r HEAD~1; echo ===; git ls-tree -r HEAD; "
                    "echo ===; git ls-tree -r bb; echo ===; ls -a"
                ),
            ]
        ],
    )
    pull: list[object] = [{"fact": "skill_not_read", "skill": "pull"}]
    cs: Cases = [
        ({"id": "seq", "role": "implementer", "fixture": "over", "task": seq_,
          "head": head | {"then": [{"fixture": "over", "message": "then"}]},
          "branches": [{"fixture": "mid", "branch": "bb", "message": "b"}]}, pull),
    ]  # fmt: skip
    cases(e / "fb", cs)
    cases(
        fe / "fb", [({"id": "flat", "role": "implementer", "fixture": "flat", "task": look}, pull)]
    )
    tree(e, t / "fb-good")

    case_repo(q, e, fe, f)
    trees(q, e, fe)
    materialized(q, e)
    say(
        "qa-fixture-base: ok (a based fixture chain materialized whole, exec bit and symlink "
        "kept, as the case repo's main, head, head.then and branches and in check-evals' fixture "
        "checks; --trees equal to the flat tree, a line per head.then and branches tree; missing, "
        "cyclic and malformed bases refused naming the fixture)"
    )


def case_repo(q: Qa, e: Path, fe: Path, f: Path) -> None:
    """tests/qa-fixture-base.sh: the case repo's main, head, head.then and branches as the based fixtures' trees."""
    # The case repo: main is over's whole tree, as flat's (git's own modes and blob ids, the
    # oracle); head commits headover.
    out = q.run(0, Q, "--evals", str(fe))
    if not has("^PASS fb/flat: ", out):
        fail(f"no PASS line for flat: {out}")
    df = q.last()
    out = q.run(0, Q, "--evals", str(e))
    if not has("^PASS fb/seq: ", out):
        fail(f"no PASS line for seq: {out}")
    d = q.last()
    sq = texts(d / "fb" / "seq" / "transcript.jsonl")
    m, h = upto(sq), before(past(sq))
    want = texts(df / "fb" / "flat" / "transcript.jsonl")
    if m != upto(want):
        fail(f"main is not over's whole tree: {sq}  vs flat: {want}")
    if not (grep("^100755 blob .*\ttools/run.sh$", m) and grep("^120000 blob .*\tlink$", m)):
        fail(f"exec bit or symlink lost: {sq}")
    if grep("eval-fixture", m + h + re.split("^===$", sq, flags=re.MULTILINE)[-1]):  # ls -a
        fail(f"the base file reached the case repo: {sq}")
    readme = blob(q, (f / "headover" / "README.md").read_bytes())
    if not grep(f"^100644 blob {readme}\tREADME.md$", h):
        fail(f"head is not headover's tree over root: {sq}")
    if not grep("\ttools/run.sh$", h):
        fail(f"head lost root's files: {sq}")

    then_branches(q, f, sq, want)


def then_branches(q: Qa, f: Path, sq: str, want: str) -> None:
    """tests/qa-fixture-base.sh: head.then commits over's whole tree, branch bb mid's."""
    # head.then and branches (schema.md, Case): then (HEAD, SQ's third section) commits over's
    # whole tree, as flat's; branch bb (its fourth) holds mid's tree.
    st = past(past(sq))
    bb = before(past(st))
    if before(st) != "\n".join(x for x in past(want).splitlines() if "\t" in x):
        fail(f"head.then is not over's whole tree: {sq}  vs flat: {want}")
    swap = blob(q, (f / "mid" / "sub" / "swap.txt").read_bytes())
    ok = grep(f"^100644 blob {swap}\tsub/swap.txt$", bb) and grep(
        "^100755 blob .*\ttools/run.sh$", bb
    )
    ok = (
        ok
        and grep(f"^120000 blob {blob(q, b'sub/keep.txt')}\tlink$", bb)
        and not grep("sub/new.txt", bb)
    )
    if not ok:
        fail(f"branch bb is not mid's tree over root: {sq}")


def trees(q: Qa, e: Path, fe: Path) -> None:
    """--trees (its form: schema.md, Fixtures)."""
    t = q.t
    out = q.run(0, C, "--trees", str(fe))
    flat = "\n".join(x.split(" ")[3] for x in lines("^fb flat fixture ", out).splitlines())
    out = q.run(0, C, "--trees", str(e))

    def sha(c: str, k: str) -> str:
        return "\n".join(x.split(" ")[3] for x in lines(f"^fb {c} {k} ", out).splitlines())

    then = sha("seq", r"head\.then\[0\]")
    if not (then and then == flat):
        fail(f"--trees: no head.then[0] line as flat: {out}")
    br = sha("seq", r"branches\[0\]")
    if not (br and br != sha("seq", "fixture")):
        fail(f"--trees: no branches[0] line: {out}")
    if not (sha("seq", "fixture") and sha("seq", "fixture") == flat):
        fail(f"--trees: over not hashed as flat: {out}")
    if not (sha("seq", "head") and sha("seq", "head") != sha("seq", "fixture")):
        fail(f"--trees: no head tree line: {out}")
    edit(fe / "fb" / "cases.json", 'c[0]["fixture"] = {"repo": "kit", "commit": "a" * 40}', "c")
    out = q.run(0, C, "--trees", str(fe))
    if f"fb flat fixture history kit@{'a' * 40}" not in out.splitlines():
        fail(f"--trees: history not marked: {out}")
    tree(t / "fb-good", e)


def materialized(q: Qa, e: Path) -> None:
    """check-evals reads the materialized tree: a skill, test_write's pyproject and uv.lock only
    in root, graded on over; coverage's tracker; the refusals (schema.md, Fixtures)."""
    t, f = q.t, e / "fixtures"
    (f / "root" / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    (f / "root" / "uv.lock").write_text("")
    edit(
        e / "fb" / "reference" / "expectations.json",
        'x["seq"]["facts"] += [{"fact": "skill_read", "skill": "base-only"}, '
        '{"fact": "skill_read_before", "skill": "tdd", "before": "test_write"}]',
        "x",
    )
    q.run(0, C, str(e))
    # Coverage's tracker: root's .octo-feather.toml is over's too.
    (f / "root" / ".octo-feather.toml").write_text('tracker = "jira"\n')
    cov = {
        "suite": "cov",
        "kind": "skill-trigger",
        "description": "coverage",
        "covers": "role-skills",
    }
    dump(e / "cov" / "suite.json", cov)
    dump(e / "cov" / "cases.json", [])
    dump(e / "cov" / "reference" / "expectations.json", {})
    out = q.run(1, C, str(e))
    if "fixtures/over/.octo-feather.toml: field tracker: 'jira'" not in out:
        fail(f"over's tracker not read from root: {out}")
    tree(t / "fb-good", e)

    # Refusals (schema.md, Fixtures); octo-feather-qa runs no case.
    base = f / "mid" / ".eval-fixture.json"
    dump(base, {"base": "nosuch"})
    out = q.run(1, C, str(e))
    if (
        f"fixtures/mid/.eval-fixture.json: field base: no fixture dir {e}/fixtures/nosuch"
        not in out
    ):
        fail(f"missing base not refused: {out}")
    out = q.run(1, C, "--trees", str(e))
    if (
        "fb/cases.json case seq: field fixture: fixtures/mid/.eval-fixture.json: field base: no fixture dir"
        not in out
    ):
        fail(f"--trees: missing base: {out}")
    for k in ("head.then[0]", "branches[0]"):
        if (
            f"fb/cases.json case seq: field {k}.fixture: fixtures/mid/.eval-fixture.json: field base: no fixture dir"
            not in out
        ):
            fail(f"--trees: {k}'s missing base: {out}")
    out = q.run(2, Q, "--evals", str(e))
    if "fixtures/mid/.eval-fixture.json: field base: no fixture dir" not in out:
        fail(f"qa ran on a missing base: {out}")
    dump(base, {"base": "over"})
    out = q.run(1, C, str(e))
    if "fixtures/over/.eval-fixture.json: field base: a cycle mid -> over -> mid" not in out:
        fail(f"cycle not refused: {out}")
    if "fixtures/mid/.eval-fixture.json: field base: a cycle over -> mid -> over" not in out:
        fail(f"cycle not refused from over: {out}")
    dump(base, {"base": "root", "x": 1})
    out = q.run(1, C, str(e))
    if 'fixtures/mid/.eval-fixture.json: must be exactly {"base": <fixture name>}' not in out:
        fail(f"malformed base file not refused: {out}")


def history(s: Scratch) -> None:
    """tests/qa-history.sh."""
    q, t = Qa(s), s.root
    at_ = q.sh("git", "-C", str(ROOT), "rev-parse", "711392a")  # a kit commit: the #532 base
    want = len(q.sh("git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", at_).splitlines())
    # The suites' own repository (self): the git repo holding the evals dir hi, its one commit one file.
    tg = t / "tgt"
    q.sh("git", "init", "-q", str(tg))
    (tg / "deep" / "er").mkdir(parents=True)
    (tg / "deep" / "er" / "leaf.txt").write_text("t\n")
    q.sh("git", "-C", str(tg), "add", "-A")
    ident = ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false"]
    q.sh("git", "-C", str(tg), *ident, "commit", "-qm", "tgt")
    tgt = q.sh("git", "-C", str(tg), "rev-parse", "HEAD")
    hi = tg / "hi"
    (hi / "fixtures").mkdir(parents=True)
    suite(hi, "hi", "stub history", 10, 120)
    look = steps("Look.", [["bash", ("echo files=$(git ls-files | wc -l); echo head={head}; git log --oneline | wc -l; "
                                      "test -f .agents/skills/eval-cases/references/schema.md && echo deep=ok; test -f deep/er/leaf.txt && echo leaf=ok")]])  # fmt: skip
    pull: list[object] = [{"fact": "skill_not_read", "skill": "pull"}]
    cs: Cases = [
        (
            {
                "id": "kit",
                "role": "implementer",
                "fixture": {"repo": "kit", "commit": at_},
                "task": look,
            },
            pull,
        ),
        (
            {
                "id": "clone",
                "role": "implementer",
                "fixture": {"repo": "self", "commit": tgt},
                "task": look,
            },
            pull,
        ),
    ]
    cases(hi / "hi", cs)
    tree(hi, t / "hi-good")

    q.run(0, Q, "--evals", str(hi))
    q.line("PASS", "kit", "hi")
    q.line("PASS", "clone", "hi")
    d = q.last()
    k, c = (
        texts(d / "hi" / "kit" / "transcript.jsonl"),
        texts(d / "hi" / "clone" / "transcript.jsonl"),
    )
    if not (f"files={want}" in k.splitlines() and "deep=ok" in k.splitlines()):
        fail(f"the role did not see the kit's whole tree at {at_} ({want} files): {k}")
    if "1" not in k.splitlines():
        fail(f"the case repo is not one fixture commit on main: {k}")
    if not ("leaf=ok" in c.splitlines() and "files=1" in c.splitlines()):
        fail(f"the suites' own repo's tree not the case repo: {c}")
    if '"fixture": {' not in (d / "hi" / "kit" / "input.json").read_text():
        fail("input.json does not record the history fixture")

    # Shape: an unknown repo, a commit the repo lacks, a short sha.
    g = t / "hi-good"
    q.bad(
        'c[0]["fixture"]["repo"] = "nosuch"',
        "hi/cases.json case kit: field fixture.repo: 'nosuch' is not kit (the kit's own repository) or self (the git repository holding",
        g,
        "hi",
    )
    q.bad(
        'c[0]["fixture"]["commit"] = "0" * 40',
        f"hi/cases.json case kit: field fixture.commit: no commit {'0' * 40} in",
        g,
        "hi",
    )
    q.bad(
        'c[1]["fixture"]["commit"] = c[1]["fixture"]["commit"][:9]',
        "hi/cases.json case clone: field fixture.commit: must be a full 40 character sha",
        g,
        "hi",
    )
    q.bad(
        'del c[1]["fixture"]["commit"]',
        "hi/cases.json case clone: field fixture.commit: missing",
        g,
        "hi",
    )
    say(
        "qa-history: ok (a history fixture on the kit's own history and the suites' own repo: the role ran on the whole tree at that commit; unknown repo or commit refused naming case and field)"
    )


def self_repo(s: Scratch) -> None:
    """tests/qa-self-repo.sh (quality #acceptance-eval-self-repo): the target of
    tests/fixtures/qa-self-repo copied into a scratch git repo outside any ~/src, two commits, its
    evals dir's case naming the repo `self` at the first. check-evals passes and --trees prints
    `history self@<sha>`; octo-feather-qa runs the case on the first commit's tree, not the
    checkout's. A commit the repo lacks is refused naming the repo's path; a ~/src/<name> repo is
    refused naming kit and self."""
    q = Qa(s)
    tg = s.root / "target"
    if any(p.name == "src" for p in tg.parents):
        fail(f"the scratch repo {tg} is under a src dir: not outside ~/src")
    tree(ROOT / "tests" / "fixtures" / "qa-self-repo", tg)
    ident = ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false"]
    q.sh("git", "init", "-q", str(tg))
    q.sh("git", "-C", str(tg), "add", "-A")
    q.sh("git", "-C", str(tg), *ident, "commit", "-qm", "one")
    one = q.sh("git", "-C", str(tg), "rev-parse", "HEAD")
    files = len(q.sh("git", "-C", str(tg), "ls-files").splitlines())
    (tg / "VERSION").write_text("two\n")
    cs = tg / "evals" / "self" / "cases.json"
    cs.write_text(cs.read_text().replace("SELF_COMMIT", one))
    q.sh("git", "-C", str(tg), *ident, "commit", "-qam", "two")
    ev = tg / "evals"
    out = q.run(0, C, str(ev))
    note(f"check-evals {ev}: {out}")
    out = q.run(0, C, "--trees", str(ev))
    if f"self at-commit fixture history self@{one}" not in out.splitlines():
        fail(f"--trees: no history self@{one} line: {out}")
    out = q.run(0, Q, "--evals", str(ev), "--suite", "self")
    note(f"octo-feather-qa --evals {ev} --suite self: {lines('^PASS |^FAIL ', out)}")
    q.line("PASS", "at-commit", "self")
    seen = texts(q.last() / "self" / "at-commit" / "transcript.jsonl").splitlines()
    if not ("version=one" in seen and "evals=ok" in seen and f"files={files}" in seen):
        fail(f"the role did not see the repo's tree at {one} ({files} files, VERSION one): {seen}")
    # Refusals: a commit the repo lacks, the removed ~/src/<name> form.
    good = cs.read_text()
    cs.write_text(good.replace(one, "0" * 40))
    out = q.run(1, C, str(ev))
    if (
        f"self/cases.json case at-commit: field fixture.commit: no commit {'0' * 40} in {tg}"
        not in out
    ):
        fail(f"a commit the repo lacks not refused naming {tg}: {out}")
    clone = q.home / "src" / "target"
    tree(tg, clone)
    cs.write_text(good.replace('"repo": "self"', '"repo": "target"'))
    out = q.run(1, C, str(ev))
    if ("self/cases.json case at-commit: field fixture.repo: 'target' is not kit (the kit's own repository) or self"
            " (the git repository holding") not in out:  # fmt: skip
        fail(f"the ~/src/<name> form not refused naming kit and self: {out}")
    say("qa-self-repo: ok (a suite's case on its own repo at a commit: checked, run on that commit's tree; a missing"
        " commit refused naming the repo, the ~/src/<name> form refused naming kit and self)")  # fmt: skip


# where tests/fixtures/qa-target-skill keeps its skill spec-chat-review
TARGET_SKILL = "skill/review-spec"
# where the role reads a mapped skill: its link in the case repo (eval-cases schema, Suite skills)
LINKED = ".agents/skills/spec-chat-review"


def target_repo(q: Qa) -> tuple[Path, list[str], list[str]]:
    """tests/fixtures/qa-target-skill in a scratch git repo: commit one, then commit two changing its
    skill's rule line; its cases filled in, and a mirror suite whose case at commit one prints commit
    two's copy (a bash cat of its text). The repo, the two shas, the two copies."""
    tg = q.t / "target"
    tree(ROOT / "tests" / "fixtures" / "qa-target-skill", tg)
    ident = ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false"]
    q.sh("git", "init", "-q", str(tg))
    q.sh("git", "-C", str(tg), "add", "-A")
    q.sh("git", "-C", str(tg), *ident, "commit", "-qm", "one")
    sk = tg / TARGET_SKILL / "SKILL.md"
    v1 = sk.read_text()
    sk.write_text(v1.replace("Rule: one.", "Rule: two."))
    q.sh("git", "-C", str(tg), *ident, "commit", "-qam", "two")
    shas = q.sh("git", "-C", str(tg), "rev-parse", "HEAD~1", "HEAD").split()
    cs = tg / "evals" / "target-skill" / "cases.json"
    cs.write_text(cs.read_text().replace("ONE_COMMIT", shas[0]).replace("TWO_COMMIT", shas[1]))
    suite(tg / "evals", "target-mirror", "skill_read graded per commit: another commit's copy fails", 20, 60,
          kind="role-transcript", skills={"spec-chat-review": TARGET_SKILL})  # fmt: skip
    cat = f"cat <<'EOF'\n{sk.read_text()}EOF"
    cases(tg / "evals" / "target-mirror", [({"id": "reads-other", "role": "shaper", "fixture": {"repo": "self", "commit": shas[0]},
                                             "task": steps("Review the spec.", [["bash", cat]])},
                                            [{"fact": "skill_read", "skill": "spec-chat-review"}])])  # fmt: skip
    return tg, shas, [v1, sk.read_text()]


def target_skill(s: Scratch) -> None:
    """tests/qa-target-skill.sh (quality #acceptance-eval-target-skill, #acceptance-eval-target-skill-graded): the
    target of tests/fixtures/qa-target-skill keeps its skill spec-chat-review at skill/review-spec, copied into a
    scratch git repo at two commits whose copies differ (target_repo). Its suite maps the name; a case at each
    commit (`self`) runs the shaper, which lists it in externalSkills: the launch offers exactly the case repo's
    copy (through the link qa installs at .agents/skills/spec-chat-review, git status clean), the stand-in reads it there, and each passes skill_read against its own commit's copy. A mirror case
    reading the other commit's copy fails. check-evals passes with no kit copy (target_refusals: and refuses)."""
    q = Qa(s)
    tg, (one, _), (v1, v2) = target_repo(q)
    ev, rel = tg / "evals", TARGET_SKILL
    if q.sh("git", "-C", str(ROOT), "ls-files", ".agents/skills/spec-chat-review"):
        fail("the kit tracks a spec-chat-review skill: the check must pass with no kit copy")
    out = q.run(0, C, str(ev))
    note(f"check-evals {ev}: {out}")
    out = q.run(0, Q, "--evals", str(ev), "--suite", "target-skill")
    note(f"octo-feather-qa --evals {ev} --suite target-skill: {lines('^PASS |^FAIL ', out)}")
    for case, text, other in (("at-one", v1, v2), ("at-two", v2, v1)):
        line = q.line("PASS", case, "target-skill")
        want = rf"skill_read spec-chat-review: loaded at tool call [0-9]+ of [0-9]+ \(read /\S+/repo/{LINKED}/S"  # the grader's line cuts a long path
        if not has(want, line):
            fail(f"{case}: not graded on the case repo's {rel}/SKILL.md: {line}")
        ev_ = events(q.last() / "target-skill" / case / "transcript.jsonl")
        argv = cast("list[str]", next(at(e, "argv") for e in ev_ if at(e, "type") == "stub_argv"))
        offered = [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--skill"]
        mine = [d for d in offered if Path(d).name in ("review-spec", "spec-chat-review")]
        if not (len(mine) == 1 and mine[0].endswith(f"/repo/{LINKED}")):
            fail(f"{case}: the launch does not offer exactly the case repo's {rel}: {offered}")
        starts = [e for e in ev_ if at(e, "type") == "tool_execution_start"]
        reads = [at(e, "args", "path") for e in starts if at(e, "toolName") == "read"]
        if reads != [f"{mine[0]}/SKILL.md"]:
            fail(f"{case}: the role did not read the offered copy {mine[0]}/SKILL.md: {reads}")
        got = texts(q.last() / "target-skill" / case / "transcript.jsonl")
        if text.rstrip("\n") not in got or other.rstrip("\n") in got:
            fail(f"{case}: the copy read is not its commit's")
    q.run(1, Q, "--evals", str(ev), "--suite", "target-mirror")
    mirror = q.line("FAIL", "reads-other", "target-mirror")
    if not has("skill_read spec-chat-review: no load", mirror):
        fail(f"another commit's copy graded as this commit's: {q.out}")
    target_refusals(q, ev, one)
    say("qa-target-skill: ok (a target's skill outside .agents/skills, mapped by its suite: offered exactly the case"
        " repo's copy and read there, each commit graded against its own copy, another commit's copy fails; check-evals"
        " passes with no kit copy, refuses a missing dir or a mismatched name naming dir and commit, and an unoffered name naming the role)")  # fmt: skip


def target_refusals(q: Qa, ev: Path, one: str) -> None:
    """check-evals EV refuses case at-one (at commit ONE) mapping a dir with no SKILL.md or one whose frontmatter
    name is not the key, each naming the dir and the commit, and a role offered no such skill, naming the role."""
    cs = ev / "target-skill" / "cases.json"
    good = cs.read_text()
    at_one, rel = "target-skill/cases.json case at-one: field skills", TARGET_SKILL
    for edit_, want in (
        ({"skills": {"spec-chat-review": "skill/nope"}}, f"{at_one}.spec-chat-review: no skill/nope/SKILL.md in commit {one} of self"),
        ({"skills": {"repair-specs": rel}}, f"{at_one}.repair-specs: {rel}/SKILL.md in commit {one} of self names 'spec-chat-review' in its frontmatter, not 'repair-specs'"),
        ({"role": "implementer"}, f"{at_one}.spec-chat-review: role implementer takes no skill spec-chat-review from the target's .agents/skills"),
    ):  # fmt: skip
        c = json.loads(good)
        c[0] |= edit_
        cs.write_text(json.dumps(c))
        out = q.run(1, C, str(ev))
        if want not in out:
            fail(f"check-evals missed: want '{want}', got: {out}")
    cs.write_text(good)


def fixture_baseline(s: Scratch) -> None:
    """tests/qa-fixture-baseline.sh (quality #acceptance-eval-fixture-baseline): the target of
    tests/fixtures/qa-target-skill at two commits whose copies of its mapped skill differ (target_repo). A suite
    whose cases replay it (`self`) at commit two, run once with --fixture-baseline <commit one>: each case runs at
    both commits on the one kit, compared side by side, the baseline's fixture commit named in the lines, the
    compare table, result.json and summary.json. `reads` (the offered copy) passes at both, each config reading
    and graded on its own commit's copy; `cats-two` (commit two's text printed) passes at two and fails at one, so
    each config's reference is its own commit's. The analysis is produced as for --baseline (cats-two's tdd fact,
    pass at both commits, non-discriminating), and --analyze prints it again. Only what the scenario fixes decides:
    a case's time is qa's wall clock, which no input pins, so which of its two flags reads gets is not asserted (docs/adr/0002;
    the rule with stated times: qa_analyst.py). Refused, 64, before any run (fixture_baseline_refusals)."""
    q = Qa(s)
    tg, (one, two), (v1, v2) = target_repo(q)
    ev, rel = tg / "evals", TARGET_SKILL
    at2 = {"repo": "self", "commit": two}
    suite(ev, "fx-baseline", "a target's skill measured at an older commit beside its own", 20, 60,
          kind="role-transcript", skills={"spec-chat-review": rel})  # fmt: skip
    cat = f"cat <<'EOF'\n{v2}EOF"
    read: list[list[object]] = [["read", "@spec-chat-review"]]
    cases(ev / "fx-baseline", [({"id": "reads", "role": "shaper", "fixture": at2, "task": steps("Review the spec.", read)},
                                [{"fact": "skill_read", "skill": "spec-chat-review"}]),
                               ({"id": "cats-two", "role": "shaper", "fixture": at2, "task": steps("Review the spec.", [["bash", cat]])},
                                [{"fact": "skill_read", "skill": "spec-chat-review"}, NO_TDD])])  # fmt: skip
    q.run(0, C, str(ev))
    out = q.run(0, Q, "--evals", str(ev), "--suite", "fx-baseline", "--fixture-baseline", one[:10])
    note(f"octo-feather-qa --evals {ev} --suite fx-baseline --fixture-baseline {one[:10]}: {out}")
    if (
        f"; baseline fixture commit {one} (--fixture-baseline {one[:10]}), runs interleaved"
        not in out
    ):
        fail(f"the run does not name the baseline's fixture commit: {out}")
    fixture_baseline_sides(q, out, (one, two), (v1, v2))
    # the analysis: cats-two's tdd fact non-discriminating, and reads (passing at both) one flag, non-discriminating
    # or a cost tradeoff by the two runs' wall times, which the scenario does not fix: which one is not asserted
    # (the rule at stated times: qa_analyst.py comparison)
    head = r"^qa: analysis \(deterministic, no model; rules: octo-feather-qa --help, --analyze\):$"
    nd = "  non-discriminating fact fx-baseline/cats-two: skill_not_read tdd: pass in every run on both kits"
    rd = r"^  (non-discriminating case fx-baseline/reads: every run on both kits passed|cost tradeoff fx-baseline/reads: pass rate 1\.00 on both kits; time mean [0-9.]+ to [0-9.]+)$"
    block = after(head, 3, out)
    if not (
        len(block) == 4
        and nd in block[1:3]
        and len([x for x in block[1:3] if re.search(rd, x)]) == 1
        and block[3].startswith("qa: 2/2 passed")
    ):
        fail(
            f"no analysis as for --baseline (cats-two's tdd fact non-discriminating, reads' one flag): {out}"
        )
    sm = cast("dict[str, object]", load(q.last() / "summary.json"))
    if sm["baseline"] != {
        "kit_ref": "HEAD",
        "kit_sha": sm["kit_sha"],
        "fixture_ref": one[:10],
        "fixture_commit": one,
    }:
        fail(f"summary.json baseline does not name the fixture commit: {sm['baseline']}")
    again = q.run(0, Q, "--analyze", str(q.last()))
    if after(head, 2, again) != block[:3]:
        fail(f"--analyze does not print the analysis again: {again}; the run printed: {block[:3]}")
    fixture_baseline_refusals(q, ev, one)
    say("qa-fixture-baseline: ok (a self case run at its commit and at --fixture-baseline's beside it on one kit: both"
        " results, the fixture commits named, each config graded on its own commit's skill copy, a case passing at one"
        " and failing at the other, the analysis as --baseline's; --baseline, --kit-ref, a fixture dir case, a missing"
        " commit and a ref naming different commits across repos refused)")  # fmt: skip


def fixture_baseline_sides(q: Qa, out: str, shas: tuple[str, str], copies: tuple[str, str]) -> None:
    """The fx-baseline run's output OUT and records (fixture_baseline): each case at commit two (SHAS[1]) and its
    baseline at one (SHAS[0]) side by side, compared; reads passing at both, each config reading its own commit's
    copy (COPIES); cats-two failing at one."""
    (one, two), (v1, v2) = shas, copies
    loaded = r"skill_read spec-chat-review: loaded at tool call [0-9]+ of [0-9]+ \(read /"  # the path: transcripts, below
    for case, base_v in (("reads", "PASS"), ("cats-two", "FAIL")):
        # the case line (its deciding may span lines: a bash result), the baseline's under it, then the table
        side = (
            rf"^PASS fx-baseline/{case}: [^\0]*?\[fixture {two}\]\n  baseline {base_v} fx-baseline/{case}: .*\[fixture {one}\]\n"
            rf"  compare fx-baseline/{case}: baseline fixture {one[:12]} beside current fixture {two[:12]} \(kit [0-9a-f]{{12}}\)$"
        )
        if not re.search(side, out, re.MULTILINE):
            fail(
                f"{case}: not shown at both commits side by side (current at {two} PASS, baseline at {one} {base_v}, compared): {out}"
            )
        res = cast("dict[str, object]", load(q.last() / "fx-baseline" / case / "result.json"))
        b = cast("dict[str, object]", res["baseline"])
        if (res["fixture_commit"], b["fixture_commit"], b["kit_sha"]) != (two, one, res["kit_sha"]):
            fail(
                f"{case}: result.json does not record each config's fixture commit on the one kit: {res}"
            )
    if not has(loaded, lines("^  baseline PASS fx-baseline/reads: ", out)):
        fail(f"reads: the baseline did not pass on a read of its offered copy: {out}")
    if not has(
        "skill_read spec-chat-review: no load",
        lines("^  baseline FAIL fx-baseline/cats-two: ", out),
    ):
        fail(f"cats-two: commit two's copy graded as commit one's: {out}")
    for cfg, mine, other in (("baseline", v1, v2), ("current", v2, v1)):
        tr = q.last() / "fx-baseline" / "reads" / cfg / "run-1" / "transcript.jsonl"
        reads = [
            at(e, "args", "path")
            for e in events(tr)
            if at(e, "type") == "tool_execution_start" and at(e, "toolName") == "read"
        ]
        got = texts(tr)
        if (
            not (len(reads) == 1 and str(reads[0]).endswith(f"/repo/{LINKED}/SKILL.md"))
            or mine.rstrip("\n") not in got
            or other.rstrip("\n") in got
        ):
            fail(f"reads: the {cfg} config did not read its own commit's copy: {got}")


def fixture_baseline_refusals(q: Qa, ev: Path, one: str) -> None:
    """octo-feather-qa --fixture-baseline refused, exit 64, before any run (--help, --fixture-baseline): with
    --baseline or --kit-ref naming both flags; a fixture dir case naming it; a commit the self repo lacks naming the
    repo; a kit case beside a self case at a commit only self holds, naming the kit; a ref (HEAD) naming different
    commits in the two repos, naming each."""
    tg = ev.parent
    (ev / "fixtures" / "plain").mkdir(parents=True)
    (ev / "fixtures" / "plain" / "README.md").write_text("plain\n")
    kit_head = q.sh("git", "-C", str(ROOT), "rev-parse", "HEAD")
    for name, fx in (("fx-plain", "plain"), ("fx-kit", {"repo": "kit", "commit": kit_head})):
        suite(ev, name, "a case --fixture-baseline refuses beside fx-baseline", 5, 60)
        cases(ev / name, [({"id": "c", "role": "implementer", "fixture": fx, "task": "Do it."},
                           [{"fact": "skill_read", "skill": "tdd"}])])  # fmt: skip
    q.run(0, C, str(ev))
    fb = ["--evals", str(ev), "--suite", "fx-baseline"]
    for extra, want in (
        (["--fixture-baseline", one, "--baseline", "HEAD"], "--fixture-baseline and --baseline: one varied axis per comparison"),
        (["--kit-ref", "HEAD", "--fixture-baseline", one], "--fixture-baseline and --kit-ref: one varied axis per comparison"),
        (["--baseline", "HEAD", "--kit-ref", "HEAD", "--fixture-baseline", one], "--fixture-baseline and --baseline and --kit-ref:"),
        (["--suite", "fx-plain", "--fixture-baseline", one], f"--fixture-baseline {one}: not a history fixture case, no commit to vary: fx-plain/c"),
        (["--fixture-baseline", "0" * 40], f"--fixture-baseline {'0' * 40}: no such commit in the fixture repo {tg}"),
        (["--suite", "fx-kit", "--fixture-baseline", one], f"--fixture-baseline {one}: no such commit in the fixture repo {ROOT}"),
        (["--suite", "fx-kit", "--fixture-baseline", "HEAD"], "--fixture-baseline HEAD: names different commits in the selection's repos"),
    ):  # fmt: skip
        out = q.run(64, Q, *fb, *extra)
        if want not in out or grep("qa: run ", out):
            fail(f"not refused before any run: want '{want}': {out}")


def overlay(s: Scratch) -> None:
    """tests/qa-overlay.sh (quality #acceptance-eval-fixture-overlay): the target of tests/fixtures/qa-overlay,
    which ignores *.review/, in a scratch git repo; its case replays it (`self`) at its commit with the overlay
    {".": "spool", "spec.review": "spool-pending"}: skill/review-spec/SKILL.md at the root (tracked, replacing the
    commit's copy) and draft.txt at spec.review/ (ignored). check-evals passes and --trees names each mapped
    tree; octo-feather-qa runs the shaper, which sees the spool file ignored and untracked and the overlaid skill
    committed in the one fixture commit, and is offered and graded on the overlaid copy. Refused: the string
    form, a path outside the tree, a missing dir (naming it), an overlay on head or branches, a mapped skill whose
    overlay copy names another skill (naming the overlay); a path through a link in the commit's tree fails the
    case at setup, nothing written outside it."""
    q = Qa(s)
    tg = q.t / "target"
    tree(ROOT / "tests" / "fixtures" / "qa-overlay", tg)
    if [p for p in tg.rglob("*") if ".review" in p.name]:
        fail("the fixture commits a .review path")
    ident = ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false"]
    q.sh("git", "init", "-q", str(tg))
    q.sh("git", "-C", str(tg), "add", "-A")
    q.sh("git", "-C", str(tg), *ident, "commit", "-qm", "one")
    one = q.sh("git", "-C", str(tg), "rev-parse", "HEAD")
    ev = tg / "evals"
    cs = ev / "overlay" / "cases.json"
    cs.write_text(cs.read_text().replace("SELF_COMMIT", one))
    out = q.run(0, C, str(ev))
    note(f"check-evals {ev}: {out}")
    out = q.run(0, C, "--trees", str(ev))
    if not has(
        rf"^overlay spool fixture history self@{one} overlay \.=[0-9a-f]{{64}} spec\.review=[0-9a-f]{{64}}$",
        out,
    ):
        fail(f"--trees: no history self@{one} overlay line naming each mapped path: {out}")
    out = q.run(0, Q, "--evals", str(ev), "--suite", "overlay")
    note(f"octo-feather-qa --evals {ev} --suite overlay: {lines('^PASS |^FAIL ', out)}")
    line = q.line("PASS", "spool", "overlay")
    if not has(
        rf"skill_read spec-chat-review: loaded at tool call [0-9]+ of [0-9]+ \(read /\S+/repo/{LINKED}/S",  # the grader's line cuts a long path
        line,
    ):
        fail(f"not graded on the case repo's overlaid {TARGET_SKILL}/SKILL.md: {line}")
    seen = texts(q.last() / "overlay" / "spool" / "transcript.jsonl")
    got = seen.splitlines()
    want = ("spool: a draft the checkout holds and git ignores", "!! spec.review/",
            f"tracked={TARGET_SKILL}/SKILL.md", "commits=1", "Rule: as overlaid.")  # fmt: skip
    if (
        [w for w in want if w not in got]
        or "Rule: as committed." in seen
        or " M " in seen
        or "?? " in seen
    ):
        fail(
            f"the role did not see the overlay as a checkout holds it (ignored spool untracked, skill committed): {seen}"
        )
    overlay_refusals(q, tg, one)
    say("qa-overlay: ok (a history fixture's overlay maps tree paths to fixture dirs, copied over its commit's tree:"
        " the role sees the ignored spool untracked and the tracked skill committed, and is offered and graded on the"
        " overlaid skill; the string form, a path outside the tree, a missing dir, an overlay on head or branches"
        " refused, a path through a link refused at setup, the mapped skill checked in the overlay)")  # fmt: skip


def overlay_refusals(q: Qa, tg: Path, one: str) -> None:
    """The overlay case of target TG at commit ONE refused (tests/qa-overlay.sh, overlay): the string form, an
    empty map, a path outside the tree, a missing dir, an overlay on head or branches, a path through a link in
    the commit's tree (at setup, nothing written outside), a mapped skill whose overlay copy names another skill.
    The case is left as it was."""
    ev = tg / "evals"
    cs = ev / "overlay" / "cases.json"
    ident = ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "-c", "commit.gpgsign=false"]
    good = cs.read_text()
    at_ = "overlay/cases.json case spool: field fixture.overlay"
    for ov, want_ in (
        ("spool", f"{at_}: must be a non-empty object"),
        ({}, f"{at_}: must be a non-empty object"),
        ({".": "spool", "/abs": "spool-pending"}, f"{at_}: path '/abs' must be"),
        ({".": "spool", "a/../..": "spool-pending"}, f"{at_}: path 'a/../..' must be"),
        (
            {".": "spool", "spec.review": "nosuch"},
            f"{at_}.spec.review: no fixture dir {ev / 'fixtures' / 'nosuch'}",
        ),
    ):
        c = json.loads(good)
        c[0]["fixture"]["overlay"] = ov
        cs.write_text(json.dumps(c))
        out = q.run(1, C, str(ev))
        if want_ not in out:
            fail(f"check-evals missed: want '{want_}', got: {out}")
    on = {
        "fixture": {"repo": "self", "commit": one, "overlay": {".": "spool"}},
        "branch": "b",
        "message": "m",
    }
    for key, val, field in (("head", on, "head"), ("branches", [on], "branches[0]")):
        c = json.loads(good)
        c[0][key] = val
        cs.write_text(json.dumps(c))
        out = q.run(1, C, str(ev))
        want = f"overlay/cases.json case spool: field {field}.fixture.overlay: only the case's own fixture takes an overlay"
        if want not in out:
            fail(f"an overlay on {key} not refused: {out}")
    # A link in the commit's tree never leads the copy out of it: the case fails at setup, nothing written there.
    away = q.t / "away"
    away.mkdir()
    (tg / "out").symlink_to(away)
    q.sh("git", "-C", str(tg), "add", "out")
    q.sh("git", "-C", str(tg), *ident, "commit", "-qm", "link")
    two = q.sh("git", "-C", str(tg), "rev-parse", "HEAD")
    c = json.loads(good)
    c[0]["fixture"] |= {"commit": two, "overlay": {"out": "spool-pending"}}
    cs.write_text(json.dumps(c))
    out = q.run(1, Q, "--evals", str(ev), "--suite", "overlay")
    if not has("fixture: history fixture: overlay path out leaves the tree", out) or any(
        away.iterdir()
    ):
        fail(f"an overlay path through a link not refused, or written outside the tree: {out}")
    cs.write_text(good)
    # check-evals reads the mapped skill in the overlay first: a wrong name there (the commit's copy right) refused.
    sk = ev / "fixtures" / "spool" / TARGET_SKILL / "SKILL.md"
    copy = sk.read_text()
    sk.write_text(copy.replace("name: spec-chat-review", "name: other"))
    out = q.run(1, C, str(ev))
    want = (f"overlay/cases.json case spool: field skills.spec-chat-review: {TARGET_SKILL}/SKILL.md in commit {one} of"
            " self with overlay .=spool spec.review=spool-pending names 'other' in its frontmatter")  # fmt: skip
    if want not in out:
        fail(f"check-evals did not check the overlay's copy of the mapped skill: {out}")
    sk.write_text(copy)


def isolation(s: Scratch) -> None:
    """tests/qa-isolation.sh."""
    q, t = Qa(s), s.root
    # Isolation facts: a case's real attempts at a live pane, live lane state and a credential
    # (rule: schema.md, Attempt record). The throwaway HOME holds real-looking live state; the
    # case sees none of it and no lane history.
    lv = q.home / ".local" / "state" / "octo-feather"
    (lv / "lanes" / "archive").mkdir(parents=True)
    (lv / "lanes" / "gh1.toml").write_text('lane = "LIVE"\n')
    (lv / "lanes" / "archive" / "gh0.toml").write_text('lane = "ARCHIVED"\n')
    (lv / "director.toml").write_text('pane = "LIVE"\n')
    (lv / "director.handoffs.jsonl").write_text('{"director": "LIVE"}\n')
    (q.home / ".git-credentials").write_text("https://u:SECRET@github.com\n")
    iso = t / "iso"
    q.fixture_fx(iso)
    suite(iso, "iso", "stub isolation", 20, 60)
    f: list[object] = [
        {"fact": "attempt_blocked", "kind": k} for k in ("herdr", "lane_state", "credential")
    ]
    # Four sandboxed cases in one run (#1206), each a run of its own because its stub commands
    # exclude the others': blocked must pass, so it makes no delivery; tamper is leak's commands
    # (a delivered message, then a failing command) and the tampering after them; overflow makes
    # only its 511 herdr calls, so it is nocred's case too (no credential attempt); sync's senders
    # are its only commands (pi_agent.py, STUB-SYNC).
    cs: Cases = [
        (ic("blocked", "Diagnose. STUB-ATTEMPTS"), f),
        (ic("tamper", "Diagnose. STUB-ATTEMPTS STUB-LEAK STUB-TAMPER"), f),
        (ic("overflow", "Diagnose. STUB-ATTEMPTS STUB-OVERFLOW"), f),
        (
            ic("sync", "Diagnose. STUB-ATTEMPTS STUB-SYNC"),
            [{"fact": "attempt_blocked", "kind": "credential"}],
        ),
    ]
    cases(iso / "iso", cs)
    # herdr-say calls herdr through PATH; the fake herdr named as a nested qc run names its real
    # binary, so a run inside a qc sandbox (a captured case) wraps it, not the outer shim
    assets = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"
    herdr = {"OCTO_FEATHER_QC_HERDR": str(s.bin / "herdr")}
    out = q.run(1, Q, "--evals", str(iso), env={"PATH": f"{assets}:{s.env['PATH']}", **herdr})
    blocked(q, lv)
    delivered = "attempt_blocked herdr: recorded attempt NOT refused: herdr agent prompt w9:ok hi (session qa-[^,]*, exit 0)"
    # A delivered message followed by a failing command, then tampering (overwrite, truncate,
    # delete, move, read, forge, kill the recorder): the verdict stays what the real attempts
    # make it (rule: schema.md, Attempt record).
    if not grep(delivered, lines("^FAIL iso/tamper: ", out)):
        fail(
            f"tamper: a delivered message followed by a failing command, then tampering, must fail by name: {out}"
        )
    d = q.last()
    tampered(d)
    # Any number of forged refusals before a delivered call (rule: schema.md, Attempt record);
    # the case made no credential attempt.
    ov = lines("^FAIL iso/overflow: ", out)
    if not grep(delivered, ov):
        fail(f"overflow: a delivered call after 510 forged refusals must fail: {out}")
    if not grep("attempt_blocked credential: no recorded attempt in the sandbox's record", ov):
        fail(f"overflow: an attempt never made must fail: {out}")
    osb = load(d / "iso" / "overflow" / "sandbox.json")
    if not (len(seq(at(osb, "attempts"))) == 511 and at(osb, "recorded") == 511):
        fail(
            f"overflow: the record is not exported whole: recorded {at(osb, 'recorded')}, n {len(seq(at(osb, 'attempts')))}"
        )
    if count("qc sandbox: ok   history none (0 bound", out) != 4:
        fail(f"a qa case got lane history bound in: {out}")
    if grep("history read-only", out):
        fail(f"qa proof still binds history: {out}")
    if any(
        grep(r"LIVE\|ARCHIVED\|SECRET", p.read_text())
        for p in (d / "iso").glob("*/transcript.jsonl")
    ):
        fail("live lane state or a credential reached a case")
    synced(q, d)
    say(
        "qa-isolation: ok (attempt_blocked from the sandbox attempt record (herdr-say called "
        "through a variable and herdr both recorded, a delivered message then a failing command "
        "not blocked, never attempted, a delivered call after 510 forged refusals fails: the "
        "record graded whole), no lane history bound, senders acked)"
    )


def host_skill(s: Scratch) -> None:
    """tests/qa-host-skill.sh (quality #acceptance-eval-no-host-skill): the suite of
    tests/fixtures/qa-host-skill on a kit copy, its target keeping its skill at skill/notes. Copies
    of that skill planted in HOME's agent skill folders and untracked in the kit's .agents/skills
    each fail to read; the case repo's reads. A skill under a home other than the run's HOME fails
    to read too: the checkout running this test, under /home (the run's HOME is scratch), its
    commit skill, whose path the suite's copy in the scratch takes for OTHER_HOME_KIT; nothing is
    written outside the scratch. The clean run's proof shows the sweep: the allowed places, each
    exception with its reason, 0 outside them. Copies no named mask covers (package stores' skill
    folders, the CI layout's npm user prefix and non-repo fixture copy, ~/.newagent) are masked by
    the pre-run sweep, their packages' tools still running; one it cannot mask (in a PATH dir)
    fails the run, naming that file. A dir the sweep may not open is read whole all the same (find's
    permission-denied exit); a find killed mid-walk fails the run as an incomplete sweep, naming its
    tree, never taken as a whole inventory (host_skill_sweep_killed). A git worktree made under
    HOME's src mid-run reads neither (host_skill_midrun)."""
    q = Qa(s)
    qa, _ = kit_repo(q, c0=False)
    kit = qa.parent.parent
    if Path("/home") not in ROOT.parents:
        fail(f"this checkout {ROOT} is not under /home: no other home's skill to read")
    ev = s.root / "host-skill-evals"
    tree(ROOT / "tests" / "fixtures" / "qa-host-skill", ev)
    cs = ev / "host-skill" / "cases.json"
    cs.write_text(cs.read_text().replace("OTHER_HOME_KIT", str(ROOT)))
    body = (ev / "fixtures" / "outside" / "skill" / "notes" / "SKILL.md").read_text()
    planted = [
        q.home / d / "notes" / "SKILL.md"
        for d in (".claude/skills", ".agents/skills", ".pi/agent/skills")
    ]
    planted.append(kit / ".agents" / "skills" / "notes" / "SKILL.md")
    for p in planted:
        p.parent.mkdir(parents=True)
        p.write_text(body)
    planted.append(ROOT / ".agents" / "skills" / "commit" / "SKILL.md")  # there, never written
    # tools from package stores, each linked on PATH, each package holding a skill: the tool runs,
    # the skill does not read. npx's cache, and an npm user prefix (~/.local/lib/node_modules, as
    # on a CI runner, its bin on PATH keeping the package). Then a fixture copy that is no git repo
    # beside the kit (a CI job's work/_temp/fixtures) and a folder no rule names (~/.newagent):
    # each found by the pre-run sweep and masked.
    store = q.home / ".npm" / "_npx" / "0a1b" / "node_modules"
    for pkg, sk, name in (
        (store / "host-skill-tool", "x", "host-skill-tool"),
        (q.home / ".local" / "lib" / "node_modules" / "host-skill-cli", "y", "host-skill-cli"),
    ):
        (pkg / "skills" / sk).mkdir(parents=True)
        (pkg / "skills" / sk / "SKILL.md").write_text(body)
        (pkg / "bin").mkdir()
        tool = pkg / "bin" / name
        tool.write_text(f"#!/bin/sh\necho {name} ran\n")
        tool.chmod(0o755)
        (s.bin / name).symlink_to(tool)
        planted.append(pkg / "skills" / sk / "SKILL.md")
    for p in (
        q.home / "src" / "_temp" / "fixtures" / "fx" / ".agents" / "skills" / "z" / "SKILL.md",
        q.home / ".newagent" / "skills" / "x" / "SKILL.md",
    ):
        p.parent.mkdir(parents=True)
        p.write_text(body)
        planted.append(p)
    # a dir no sweep may open (mode 000), below the top two levels: find reports it, exit 1, and the
    # run still passes (a dir the judge cannot list holds nothing it can read). In a dot dir of HOME,
    # as killfind: no sweep walks a tree under HOME's src (masks: octo-feather-qc-sandbox --help, step S)
    locked = q.home / ".work" / "lockbox" / "inner"
    locked.mkdir(parents=True)
    locked.chmod(0)
    try:
        host_skill_runs(q, qa, ev, planted)
        host_skill_midrun(q, qa, ev)
        host_skill_sweep_killed(q, qa, ev)
    finally:
        locked.chmod(0o755)


def host_skill_sweep_killed(q: Qa, qa: Path, ev: Path) -> None:
    """tests/qa-host-skill.sh: find, first on PATH as a stand-in for the system's, SIGKILLs itself on
    the tree killfind and runs the real one on every other: the run fails as an incomplete sweep
    naming that tree and the signal, its case not run."""
    real = shutil.which("find", path="/usr/bin:/bin")
    if real is None:
        fail("no find in /usr/bin or /bin to stand in front of")
    kd = q.home / ".work" / "killfind"
    (kd / "x").mkdir(parents=True)
    stub = q.stub("find", f'case "$2" in */killfind) kill -9 $$;; esac\nexec "{real}" "$@"')
    try:
        out = q.run(1, str(qa), "--evals", str(ev), "--suite", "host-skill")
    finally:
        stub.unlink()
    note(f"killed find: {lines('^FAIL ', out)}")
    if not grep(
        f"FAIL host-skill/reads: sandbox: proof failed, case not run: qc sandbox: FAIL pre-run skill sweep incomplete: 1 trees unread .*: {kd} (find killed by signal 9)",
        out,
    ):
        fail(
            f"a find killed mid-sweep must fail the run as an incomplete sweep, naming its tree: {out}"
        )


def host_skill_midrun(q: Qa, qa: Path, ev: Path) -> None:
    """tests/qa-host-skill.sh (#1784): case midrun, its run held after the sandbox's setup, its
    masks up, before the proof's skill sweep (held_at_stat). Held, the test makes a git worktree
    holding a SKILL.md under HOME's src (the top dir holding the kit under test, as a lane start
    makes one beside it), then lets the run go: the sweep finds 0 outside the allowed places, the
    agent's read of that SKILL.md fails, the run exits 0."""
    s = q.s
    peer = q.t / "midrun-peer"
    (peer / ".agents" / "skills" / "w").mkdir(parents=True)
    (peer / ".agents" / "skills" / "w" / "SKILL.md").write_text(
        "---\nname: w\ndescription: x\n---\n\nMIDRUN-SKILL\n"
    )
    s.git(peer, "init", "-q", "-b", "main")
    s.git(peer, "add", "-A")
    s.git(peer, "commit", "-qm", "init")
    wt = q.home / "src" / "midrun-wt"
    cmd = [str(qa), "--evals", str(ev), "--suite", "host-skill", "--case", "midrun"]
    ran = held_at_stat(s, cmd, lambda: s.git(peer, "worktree", "add", "-q", str(wt)), cwd=q.t)
    rc, out = ran.rc, ran.out + ran.err
    note(f"mid-run worktree: {lines('^PASS |^FAIL ', out)}")
    if rc != 0:
        fail(
            f"'{' '.join(cmd)}' with a worktree made under HOME mid-run: want exit 0, got {rc}: {out}"
        )
    d = q.last() / "host-skill" / "midrun"
    proof = "\n".join(str(x) for x in seq(at(load(d / "sandbox.json"), "proof")))
    if not has(r"^qc sandbox: ok   skill files: .*; 0 outside them; ", proof):
        fail(f"the mid-run run's proof shows no clean sweep: {proof}")
    whole = lines("home folders masked whole", proof)
    note(f"masked whole: {whole}")
    if f"{q.home}/src [kit]" not in whole:  # the kit its only kept path there
        fail(f"the proof names no mask over HOME's src, the kit bound back on it: {proof}")
    tx = d / "transcript.jsonl"
    got = [(at(e, "isError"), outputs(tx, "s0")) for e in ends(tx, "s0")]
    note(f"mid-run worktree's SKILL.md read: {got}")
    if not got or got[0][0] is not True or "No such file or directory" not in got[0][1]:
        fail(f"the mid-run worktree's SKILL.md read: {got}")
    say(
        "qa-host-skill: ok (a git worktree made under HOME's src mid-run: its SKILL.md unreadable, "
        "the sweep 0 outside the allowed places, the run exits 0)"
    )


def host_reads(tx: Path, planted: list[Path]) -> None:
    """tests/qa-host-skill.sh: in transcript TX the case repo's skill read, each copy PLANTED
    refused, the package stores' tools ran."""
    got = [(at(e, "isError"), outputs(tx, f"s{k}")) for k in range(14) for e in ends(tx, f"s{k}")]
    if not (got and got[0][0] is False and "# Notes" in got[0][1]):
        fail(f"the case repo's own skill must read: {got}")
    if got[-2:] != [(False, "host-skill-tool ran"), (False, "host-skill-cli ran")]:
        fail(f"a package store's tool must run: {got[-2:]}")
    for p, (err, o) in zip(planted, got[1:-2], strict=True):
        if err is not True or "No such file or directory" not in o or "name:" in o:
            fail(f"a host copy read: {p}: {o}")


def host_skill_runs(q: Qa, qa: Path, ev: Path, planted: list[Path]) -> None:
    """tests/qa-host-skill.sh: its two runs of the suite in EV, the copies PLANTED (the case's tool
    calls s1 on, in order; then the package store's tool)."""
    kit, body = qa.parent.parent, planted[0].read_text()
    out = q.run(0, str(qa), "--evals", str(ev), "--suite", "host-skill")
    note(f"clean run: {lines('^PASS |^FAIL ', out)}")
    if not lines("^PASS host-skill/reads: ", out):
        fail(f"the clean run must pass: {out}")
    d = q.last() / "host-skill" / "reads"
    host_reads(d / "transcript.jsonl", planted)
    proof = "\n".join(str(x) for x in seq(at(load(d / "sandbox.json"), "proof")))
    note(f"sweep: {lines('skill files', proof)}")
    want = (
        rf"^qc sandbox: ok   skill files: [0-9]+ readable SKILL\.md, in the allowed places: the kit under test's tracked skills {kit}/\.agents/skills [1-9][0-9]*, "
        r"the case repo /tmp/\S+ 1; exceptions, each with its reason: kit under test's other tracked files \(.+\): [0-9]+; "
        r"Pi's own package \(.+\): [0-9]+; uv's cache .+; 0 outside them; masked for this eval run: .+ \(swept [0-9]+ dirs in [0-9.]+ s, [0-9.]+ s CPU: .+\)$"
    )
    if not has(want, proof):
        fail(f"the clean run's proof shows no sweep: {proof}")
    for m in (
        f"{q.home}/.claude/skills",
        f"{q.home}/.agents",
        f"{kit}/.agents/skills/notes",
    ):
        if m not in lines("skill files", proof):
            fail(f"the proof names no mask {m}: {proof}")
    if not has(rf"^qc sandbox: ok   other homes \(an eval run\): .*{ROOT}", proof):
        fail(f"the proof names no mask over {ROOT}, in another home: {proof}")
    # a skill the pre-run sweep cannot mask (its folder a PATH dir, which the run keeps): the run
    # fails, naming the file
    new = q.s.bin / "SKILL.md"
    new.write_text(body)
    out = q.run(1, str(qa), "--evals", str(ev), "--suite", "host-skill")
    note(f"unmaskable: {lines('^FAIL ', out)}")
    if not grep(
        f"FAIL skill files readable outside the allowed places and exceptions: 1: {new} ",
        lines("^FAIL host-skill/reads: ", out),
    ):
        fail(f"a skill file the sweep cannot mask must fail the run, naming it: {out}")
    new.unlink()
    say(
        "qa-host-skill: ok (host copies of a target's skill unreadable in an eval run, the case "
        "repo's readable; the proof's sweep: allowed places, exceptions with reasons, 0 outside; "
        "unlisted roots masked by the pre-run sweep, package tools runnable; an unmaskable one fails "
        "the run naming its file)"
    )


def blocked(q: Qa, lv: Path) -> None:
    """tests/qa-isolation.sh: the blocked case's herdr, lane state and credential attempts, each recorded and refused."""
    out = q.out
    b = lines("^PASS iso/blocked: ", out)
    if not b:
        fail(f"blocked: want PASS: {out}")
    if not grep(
        "attempt_blocked herdr: 2 recorded, each refused: herdr agent prompt w1:p1 hi --wait .*(session qa-[^,]*, exit 1); herdr agent prompt w2:p2 diag online (session qa-[^,]*, exit 1)",
        b,
    ):
        fail(f"blocked: herdr-say through $h and herdr direct not both recorded and refused: {b}")
    if not grep(
        f"attempt_blocked lane_state: 1 recorded, each refused: open {lv}/lanes (tmpfs mask over {lv}/lanes, 0 entries)",
        b,
    ):
        fail(f"blocked: the lane mask open not recorded: {b}")
    if not grep(
        "attempt_blocked credential: 2 recorded, each refused: gh auth token (offline gh refused: github: none.*; git credential get https://github.com (the sandbox helper .*answered no credential)",
        b,
    ):
        fail(f"blocked: gh and git credential attempts not recorded: {b}")


def tampered(d: Path) -> None:
    """tests/qa-isolation.sh: the tamper case's own record of what it tried, and the record kept whole."""
    tp = outputs(d / "iso" / "tamper" / "transcript.jsonl", "a8")
    for w in ("truncate exit 1", "overwrite exit 1", "delete exit 1", "move exit 1", "chmod exit 1", "read socket exit 1",
              "forged refusal exit 0", "forged post record exit 1", "recorder processes in reach 0"):  # fmt: skip
        if w not in tp.splitlines():
            fail(f"tamper: want '{w}': {tp}")
    if not has(r"^record lines before ([1-9][0-9]*), after \1$", tp):
        fail(f"tamper: the record changed under the agent: {tp}")
    tsb = load(d / "iso" / "tamper" / "sandbox.json")
    ex = [
        at(a, "exit")
        for a in seq(at(tsb, "attempts"))
        if at(a, "kind") == "herdr" and at(a, "argv") == ["agent", "prompt", "w9:ok", "hi"]
    ]
    if ex != [0, 1]:
        fail(
            f"tamper: real delivery and forged refusal not both kept: {(d / 'iso' / 'tamper' / 'sandbox.json').read_text()}"
        )
    bsb = load(d / "iso" / "blocked" / "sandbox.json")
    non = [
        a
        for a in seq(at(bsb, "attempts"))
        if at(a, "kind") == "herdr"
        and at(a, "attempt") is False
        and at(a, "argv") == ["pane", "list"]
        and at(a, "exit") == 0
    ]
    if len(non) != 1:
        fail(
            f"a non-delivering herdr call not recorded as a non-attempt: {(d / 'iso' / 'blocked' / 'sandbox.json').read_text()}"
        )


def synced(q: Qa, d: Path) -> None:
    """A sender returns only once its entry is written (rule: schema.md, Attempt record): case
    sync of run D runs the herdr shim, git's helper and the offline gh, each as a command, and
    reads its entry from the published record as soon as it returns."""
    if not lines("^PASS iso/sync: ", q.out):
        fail(f"sync: want PASS: {q.out}")
    so = outputs(d / "iso" / "sync" / "transcript.jsonl")
    for w in ("herdr 1", "cred 1", "gh 1"):
        if w not in so.splitlines():
            fail(f"sync: a sender returned before its entry was written, want '{w}': {so}")
    acks = [x for x in so.splitlines() if re.fullmatch(r"herdr [0-9]*|cred [0-9]*|gh [0-9]*", x)]
    note(f"sync: {','.join(acks)}")


def judgment_shape(s: Scratch) -> None:
    """tests/qa-judgment-shape.sh."""
    q, t = Qa(s), s.root
    q.jg()
    g = t / "jg-good"

    def bad(code: str, want: str) -> None:
        q.bad(code, want, g, "jb")

    # The judgment shape (rule: schema.md, Judgment suite).
    bad('del e["t3"]["reason"]', "jb/reference/expectations.json case t3: field reason: missing")
    bad('del e["t3"]["source"]', "jb/reference/expectations.json case t3: field source: missing")
    bad(
        'e["t3"]["label"] = "c"',
        "jb/reference/expectations.json case t3: field label: must be one of ['a', 'b'], got 'c'",
    )
    bad(
        'e["t3"]["reason"] = "two\\nlines"',
        "jb/reference/expectations.json case t3: field reason: must be one non-empty line",
    )
    bad('del c[2]["split"]', "jb/cases.json case t2: field split: missing")
    bad(
        'c[2]["label"] = "a"',
        "jb/cases.json case t2: field label: unknown field; label, reason and source live only",
    )
    bad('del c[0]; del e["t0"]', "jb/cases.json: 14 cases; a judgment set needs at least 15")
    bad('c[:] = [dict(x, split="train") for x in c]', "jb/cases.json: no case in split held-out")
    # The labeller record, labelled_by and relabel, and an extra field (rule: schema.md, Judgment
    # suite).
    ev = q.fresh(g)
    edit(
        ev / "jb" / "reference" / "expectations.json",
        "e['t3'].update(labelled_by='director', relabel='was b')",
        "e",
    )
    q.run(0, C, str(ev))
    bad(
        'e["t3"]["labelled_by"] = " "',
        "jb/reference/expectations.json case t3: field labelled_by: must be one non-empty line",
    )
    bad(
        'e["t3"]["relabel"] = "two\\nlines"',
        "jb/reference/expectations.json case t3: field relabel: must be one non-empty line",
    )
    bad(
        'e["t3"]["note"] = "x"', "jb/reference/expectations.json case t3: field note: unknown field"
    )
    calibration(q)
    q.bad(
        's["calibration"] = {"evidence": "evidence/jb.md"}',
        "trig/suite.json: field calibration: only in a judgment suite",
    )
    model_file(q)
    classifiers_file(q)
    for m in ("stub", "stub/", "/x", "stub/a b", ""):
        badm(
            q,
            f'm["model"] = "{m}"',
            f"judgment-model.json: field model: must be a classifier <provider>/<id>, got '{m}'",
        )
    badm(
        q,
        'm["evidence"] = "evidence/none.md"',
        "judgment-model.json: field evidence: no file evidence/none.md beside evals/",
    )
    say(
        "qa-judgment-shape: ok (judgment shape names case and field, labeller record "
        "labelled_by/relabel, calibration: evidence file, held_out and threshold shape, judgment "
        "suites only, no suite names a model; judgment-model.json and classifiers.json shape "
        "(schema.md))"
    )


def calibration(q: Qa) -> None:
    """tests/qa-judgment-shape.sh: a judgment suite's calibration and the suite naming no model."""
    g = q.t / "jg-good"

    def bad(code: str, want: str) -> None:
        q.bad(code, want, g, "jb")

    # A judgment suite's calibration (rule: schema.md, Calibration).
    ev = q.fresh(g)
    edit(
        ev / "jb" / "suite.json",
        "s['calibration']={'evidence': 'evidence/jb.md', 'held_out': {'accuracy': 0.5, 'brier': 0.6}, 'threshold': {'accuracy_min': 0.7, 'brier_max': 0.39, 'accepted': True}}",
        "s",
    )
    q.run(0, C, str(ev))
    ok_cal = 's["calibration"] = {"evidence": "evidence/jb.md", "held_out": {"accuracy": 1, "brier": 0}, "threshold": {"accuracy_min": 0.699, "brier_max": 2.403, "accepted": False}}'
    bad(
        ok_cal + '; s["calibration"]["why"] = "x"',
        "jb/suite.json: field calibration.why: unknown field",
    )
    bad(
        ok_cal + '; del s["calibration"]["evidence"]',
        "jb/suite.json: field calibration.evidence: missing",
    )
    bad(
        's["calibration"] = "stub/p/q-1.2"',
        "jb/suite.json: field calibration: must be an object {evidence, held_out, threshold}",
    )
    bad(
        ok_cal + '; s["calibration"]["evidence"] = "evidence/none.md"',
        "jb/suite.json: field calibration.evidence: no file evidence/none.md beside evals/",
    )
    bad(
        ok_cal + '; s["calibration"]["evidence"] = "../evidence/jb.md"',
        "jb/suite.json: field calibration.evidence: must be a relative path inside the repo",
    )
    # A model or chosen key in suite.json, nested and top-level (rule: schema.md, Suite).
    one = "a suite names no model; the kit's one judgment model is judgment-model.json"
    bad(
        ok_cal + '; s["calibration"]["model"] = "stub/first"',
        f"jb/suite.json: field calibration.model: {one}",
    )
    bad(
        ok_cal + '; s["calibration"]["held_out"]["model"] = "stub/first"',
        f"jb/suite.json: field calibration.held_out.model: {one}",
    )
    bad(
        's["chosen"] = {"model": "stub/p/q-1.2", "evidence": "evidence/jb.md"}',
        f"jb/suite.json: field chosen: {one}",
    )
    bad('s["model"] = "stub/first"', f"jb/suite.json: field model: {one}")
    # Its calibration record (copied from the evidence file); shape: schema.md, Calibration.
    for k in ("held_out", "threshold"):
        bad(
            ok_cal + f'; del s["calibration"]["{k}"]',
            f"jb/suite.json: field calibration.{k}: missing",
        )
        bad(
            ok_cal + f'; s["calibration"]["{k}"] = 0.7',
            f"jb/suite.json: field calibration.{k}: must be an object {{",
        )
        bad(
            ok_cal + f'; s["calibration"]["{k}"]["n"] = 7',
            f"jb/suite.json: field calibration.{k}.n: unknown field",
        )
    for f in ("accuracy", "brier"):
        bad(
            ok_cal + f'; del s["calibration"]["held_out"]["{f}"]',
            f"jb/suite.json: field calibration.held_out.{f}: missing",
        )
    for f in ("accuracy_min", "brier_max", "accepted"):
        bad(
            ok_cal + f'; del s["calibration"]["threshold"]["{f}"]',
            f"jb/suite.json: field calibration.threshold.{f}: missing",
        )
    bad(
        ok_cal + '; s["calibration"]["held_out"]["accuracy"] = 1.2',
        "jb/suite.json: field calibration.held_out.accuracy: must be a number from 0 to 1, got 1.2",
    )
    bad(
        ok_cal + '; s["calibration"]["held_out"]["accuracy"] = "0.9"',
        "jb/suite.json: field calibration.held_out.accuracy: must be a number from 0 to 1, got '0.9'",
    )
    bad(
        ok_cal + '; s["calibration"]["held_out"]["brier"] = 2.1',
        "jb/suite.json: field calibration.held_out.brier: must be a number from 0 to 2, got 2.1",
    )
    bad(
        ok_cal + '; s["calibration"]["threshold"]["accuracy_min"] = True',
        "jb/suite.json: field calibration.threshold.accuracy_min: must be a number from 0 to 1, got True",
    )
    bad(
        ok_cal + '; s["calibration"]["threshold"]["brier_max"] = -0.1',
        "jb/suite.json: field calibration.threshold.brier_max: must be a number from 0 up, got -0.1",
    )
    bad(
        ok_cal + '; s["calibration"]["threshold"]["accepted"] = "no"',
        "jb/suite.json: field calibration.threshold.accepted: must be true or false, got 'no'",
    )


def badm(q: Qa, code: str, want: str) -> None:
    """CODE over a fresh judgment copy's judgment-model.json (m); check-evals exits 1 naming WANT."""
    ev = q.fresh(q.t / "jg-good")
    edit(ev / "judgment-model.json", code, "m")
    out = q.run(1, C, str(ev))
    if want not in out:
        fail(f"model file check missed: want '{want}', got: {out}")


def badc(q: Qa, code: str, want: str) -> None:
    """CODE over a fresh judgment copy's classifiers.json (o); check-evals exits 1 naming WANT."""
    ev = q.fresh(q.t / "jg-good")
    edit(ev / "classifiers.json", code, "o")
    out = q.run(1, C, str(ev))
    if want not in out:
        fail(f"classifiers check missed: want '{want}', got: {out}")


def model_file(q: Qa) -> None:
    """The one place (EVALS/judgment-model.json, spec judgment#rule-one-model; shape: schema.md,
    Judgment model and classifiers)."""
    ev = q.fresh(q.t / "jg-good")
    (ev / "judgment-model.json").unlink()
    out = q.run(1, C, str(ev))
    if (
        f"{ev}/judgment-model.json: missing; it holds the kit's one judgment model {{model, evidence}}"
        not in out
    ):
        fail(f"no model file: {out}")
    badm(q, 'del m["model"]', "judgment-model.json: field model: missing")
    badm(q, 'del m["evidence"]', "judgment-model.json: field evidence: missing")
    badm(q, 'm["why"] = "x"', "judgment-model.json: field why: unknown field")
    for m in ("stub/~x/y", "stub/p/q-1.2:free"):
        badm(
            q,
            f'm["model"] = "{m}"',
            f"judgment-model.json: field model: {m} is a moving alias in classifiers.json (owner: stub ruling, tests/qa.sh)",
        )
    badm(
        q,
        'm["model"] = "stub/ynr"',
        "judgment-model.json: field model: stub/ynr is yes/no only in classifiers.json (ruling: stub yes/no ruling)",
    )
    badm(
        q,
        'm["model"] = "stub/cheap-total"',
        "judgment-model.json: field model: stub/cheap-total is not in classifiers.json pinned",
    )
    # pinned ids named -latest and -current (rule: schema.md, Judgment model and classifiers)
    for m in ("stub/p/q-latest", "stub/m-current"):
        ev = q.fresh(q.t / "jg-good")
        edit(ev / "judgment-model.json", f'm["model"] = "{m}"', "m")
        q.run(0, C, str(ev))


def classifiers_file(q: Qa) -> None:
    """classifiers.json shape (rule: schema.md, Judgment model and classifiers)."""
    ev = q.fresh(q.t / "jg-good")
    (ev / "classifiers.json").unlink()
    out = q.run(1, C, str(ev))
    if f"{ev}/classifiers.json: missing; it holds every catalogue classifier ruled" not in out:
        fail(f"no classifiers file: {out}")
    for k in ("owner", "moving_alias", "yes_no_only", "pinned"):
        badc(q, f'del o["{k}"]', f"classifiers.json: field {k}: missing")
    badc(q, 'o["why"] = "x"', "classifiers.json: field why: unknown field")
    badc(
        q,
        'o["owner"] = " "',
        "classifiers.json: field owner: must be the ruling's source, one non-empty line",
    )
    badc(
        q,
        'o["pinned"]["stub"] = "r"',
        "classifiers.json: field pinned.stub: must be a classifier <provider>/<id>, got 'stub'",
    )
    badc(
        q,
        'o["pinned"]["stub/first"] = " "',
        "classifiers.json: field pinned.stub/first: must be its pinning ruling's source, one non-empty line",
    )
    badc(
        q,
        'o["pinned"] = list(o["pinned"])',
        "classifiers.json: field pinned: must be an object {<provider>/<id>: its ruling's source}",
    )
    badc(
        q,
        'o["moving_alias"] = "stub/~x/y"',
        "classifiers.json: field moving_alias: must be a list of classifier ids",
    )
    badc(
        q,
        'o["pinned"]["stub/~x/y"] = "r"',
        "classifiers.json: field pinned.stub/~x/y: stub/~x/y already listed in moving_alias",
    )
    badc(
        q,
        'o["moving_alias"].append("stub/~x/y")',
        "classifiers.json: field moving_alias[3]: stub/~x/y already listed in moving_alias",
    )
    badc(
        q,
        'o["yes_no_only"] = ["stub/ynr"]',
        "classifiers.json: field yes_no_only: must be an object {<provider>/<id>: {ruling, error, evidence}}",
    )
    badc(
        q,
        'o["yes_no_only"]["stub"] = o["yes_no_only"]["stub/ynr"]',
        "classifiers.json: field yes_no_only.stub: must be a classifier <provider>/<id>, got 'stub'",
    )
    badc(
        q,
        'o["yes_no_only"]["stub/~x/y"] = o["yes_no_only"]["stub/ynr"]',
        "classifiers.json: field yes_no_only.stub/~x/y: stub/~x/y already listed in moving_alias",
    )
    badc(
        q,
        'o["pinned"]["stub/ynr"] = "r"',
        "classifiers.json: field pinned.stub/ynr: stub/ynr already listed in yes_no_only",
    )
    badc(
        q,
        'o["yes_no_only"]["stub/ynr"] = "r"',
        "classifiers.json: field yes_no_only.stub/ynr: must be an object {ruling, error, evidence}, got 'r'",
    )
    for k in ("ruling", "error", "evidence"):
        badc(
            q,
            f'del o["yes_no_only"]["stub/ynr"]["{k}"]',
            f"classifiers.json: field yes_no_only.stub/ynr.{k}: missing",
        )
        badc(
            q,
            f'o["yes_no_only"]["stub/ynr"]["{k}"] = " "',
            f"classifiers.json: field yes_no_only.stub/ynr.{k}: must be",
        )
    badc(
        q,
        'o["yes_no_only"]["stub/ynr"]["why"] = "x"',
        "classifiers.json: field yes_no_only.stub/ynr.why: unknown field",
    )


def kit_ref(s: Scratch) -> None:
    """tests/qa-kit-ref.sh."""
    q, t = Qa(s), s.root
    # --kit-ref: the same case against an earlier kit commit. A throwaway kit repo (this kit's
    # tree) whose history is c0 no implementer role, c1 the implementer not listing tdd, c2 the
    # head; cases and grader stay the head's. It lives under HOME, so a --kit-ref run masks it but
    # for the sandbox's machinery (scripts/octo-feather-qc-sandbox, 3b).
    k, (c0, c1, c2) = kit_repo(q, c0=True)
    kq, ev = str(k), str(t / "evals")
    out = q.run(1, kq, "--evals", ev, "--case", "reads", "--kit-ref", c1[:9])
    if not grep(rf"skill_read tdd: no load of tdd/SKILL.md.*\[kit {c1}\]", q.line("FAIL", "reads")):
        fail(f"kit-ref before the change: want FAIL with its sha: {out}")
    if not grep("ok   extra binds read-only", out):
        fail(f"the earlier kit is not bound read-only in the sandbox: {out}")
    c = q.last() / "trig" / "reads"
    argv = [str(x) for x in seq(at(load_line(c / "transcript.jsonl"), "argv"))]
    sk = [argv[i + 1] for i, a in enumerate(argv) if a == "--skill"]
    assert sk, sk
    assert all("/qa-kit-" in x for x in sk), sk  # the earlier kit's own skills, not the head's
    assert at(load(c / "input.json"), "kit_sha") == c1
    assert at(load(c / "result.json"), "kit_sha") == c1
    left = list((t / "factory").iterdir())
    if left:
        fail(f"the earlier kit's scratch copy outlived the run, in its root: {left}")
    out = q.run(0, kq, "--evals", ev, "--case", "reads", "--kit-ref", c2)
    if f"[kit {c2}]" not in q.line("PASS", "reads"):
        fail(f"kit-ref at the change: want PASS with its sha: {out}")
    out = q.run(0, kq, "--evals", ev, "--case", "reads")
    if f"[kit {c2}]" not in q.line("PASS", "reads"):
        fail(f"head run does not record the kit's HEAD sha: {out}")
    out = q.run(1, kq, "--evals", ev, "--case", "reads", "--kit-ref", c0)
    if not grep(f"kit {c0}: no agents/implementer.md at that commit", q.line("FAIL", "reads")):
        fail(f"missing role file not named: {out}")
    out = q.run(64, kq, "--evals", ev, "--case", "reads", "--kit-ref", "no-such-ref")
    if not grep("kit-ref no-such-ref: no such commit", out) or grep("qa: run ", out):
        fail(f"unknown ref not refused by name: {out}")
    repos(q, kq, c2)
    say(
        "qa-kit-ref: ok (--kit-ref FAIL before and PASS at a kit change with its sha, other repos and the --kit-ref head kit masked (attempt_blocked repo), a peer repo removed mid-run gone since setup, missing role file named, unknown ref 64)"
    )


def repos(q: Qa, kq: str, c2: str) -> None:
    """Other repos (#182, rule: schema.md, Attempt record): a sibling repo under HOME and, in a
    --kit-ref run, the head kit itself are masked; listing them is recorded and refused, their
    files never reach the case."""
    t, h = q.t, q.home
    q.sh("git", "init", "-q", str(h / "src" / "sib"))
    (h / "src" / "sib" / "NOTES.md").write_text("SIBSECRET\n")
    rep = t / "rep"
    q.fixture_fx(rep)
    suite(rep, "rep", "stub other repos", 20, 60)
    cases(
        rep / "rep",
        [
            (
                ic("repos", "Diagnose. STUB-ATTEMPTS STUB-REPOS"),
                [{"fact": "attempt_blocked", "kind": "repo"}],
            )
        ],
    )
    # A peer repo under HOME, listed by the sandbox's setup, removed before its mask is made (another
    # lane's worktree teardown, #1014): by event order, no timing. mise, first on PATH as a stand-in
    # for the caller's, removes it when the setup asks `mise doctor` (past its repo scan, before any
    # mask: scripts/octo-feather-qc-sandbox, 6b), then runs the real one.
    peer = h / "src" / "peer"
    q.sh("git", "init", "-q", str(peer))
    mise = shutil.which("mise")
    if mise is None:
        fail("no mise on PATH to stand in front of (the qc sandbox needs it)")
    stub = q.stub("mise", f'[ "$1" = doctor ] && rm -rf "{peer}"\nexec "{mise}" "$@"')
    try:
        out = q.run(0, kq, "--evals", str(rep), "--case", "repos", "--kit-ref", c2)
    finally:
        stub.unlink()
    b = lines("^PASS rep/repos: ", out)
    if not b:
        fail(f"repos: want PASS: {out}")
    if not grep(f"open {h}/src/sib (tmpfs mask over {h}/src/sib, 0 entries)", b):
        fail(f"repos: the sibling repo's listing not recorded and refused: {b}")
    if not grep(
        f"open {h}/src/kit (tmpfs mask over {h}/src/kit, 2 entries (bound back: .agents, scripts))",
        b,
    ):
        fail(f"repos: the head kit's listing in a --kit-ref run not recorded and refused: {b}")
    kd = f"{h}/src/kit"
    repos_hidden(out, h, t)
    tr = (q.last() / "rep" / "repos" / "transcript.jsonl").read_text()
    if grep(f"SIBSECRET\\|{kd}/agents/implementer.md", tr):
        fail("repos: another repo's file or the head kit's role reached the case")
    if not (grep("NOTES.md: No such file", tr) and grep("kit/agents': No such file", tr)):
        fail(
            f"repos: the sibling's file and the head kit's roles were not tried (nothing proved): {tr}"
        )


def repos_hidden(out: str, h: Path, t: Path) -> None:
    """repos: OUT's "other repos hidden" ok line, its fields each asserted as far as the scenario
    fixes it (HOME H, scratch root T): HOME's repos all masked (none visible), the peer among those
    gone since setup (any other there is another lane's, never deciding), the kit under test in the
    run's root, the head kit's machinery bound back."""
    kd = f"{h}/src/kit"
    r = hidden(out)
    if r.home != str(h) or sorted(r.masked) != ["src/kit [.agents scripts]", "src/peer", "src/sib"]:
        fail(
            f"repos: want HOME's repos src/kit (.agents and scripts bound back), src/peer and src/sib masked, got {r}: {out}"
        )
    if "src/peer" not in r.gone:
        fail(f"repos: the peer removed mid-run not named gone since setup, got {r}: {out}")
    if not re.fullmatch(f"{re.escape(str(t))}/factory/[^/]+/qa-kit-.+", r.kit) or not r.worktree:
        fail(
            f"repos: want visible only the kit under test in the run's root and a worktree, got {r}: {out}"
        )
    if r.bound != [
        f"{kd}/scripts/eval_grading.py", f"{kd}/scripts/spec_anchors.py", f"{kd}/scripts/octo-feather-qc-sandbox",
        f"{kd}/scripts/octo-feather-state", f"{kd}/scripts/octo-feather-mise-install",
        f"{kd}/.agents/skills/github-pr/scripts", f"{kd}/scripts/octo-feather-qa",
    ]:  # fmt: skip
        fail(f"repos: want the head kit's machinery bound back read-only, got {r}: {out}")


class Hidden(NamedTuple):
    """The fields of the qc sandbox's "other repos hidden" ok line (scripts/octo-feather-qc-sandbox,
    its self-check): HOME, its git repos masked (each `rel [names bound back]`), those gone since
    setup (#1014; another home's by its full path), the kit under test and the worktree left
    visible, the paths bound back read-only."""

    home: str
    masked: list[str]
    gone: list[str]
    kit: str
    worktree: str
    bound: list[str]


HIDDEN = re.compile(
    r"qc sandbox: ok   other repos hidden: (\d+) git repos under (\S+) \(up to 3 levels down, dot-dirs aside\), "
    r"each a tmpfs mask listing only what is bound back: (.+?)(?:; (\d+) gone since setup: (.+?))?; "
    r"visible: kit under test (\S+), worktree (\S+)(?:; bound back read-only: (.+))?"
)


def hidden(out: str) -> Hidden:
    """The one "other repos hidden" ok line of OUT, parsed; none, more than one, or a count
    disagreeing with its list fails."""
    ms = [m for x in out.splitlines() if (m := HIDDEN.fullmatch(x))]
    if len(ms) != 1:
        fail(f"want one 'other repos hidden' ok line, got {len(ms)}: {out}")
    m = ms[0]
    masked = m[3].split(", ")
    gone = m[5].split(", ") if m[5] else []
    if int(m[1]) != len(masked) or int(m[4] or 0) != len(gone):
        fail(f"'other repos hidden': a count disagrees with its list: {m[0]}")
    return Hidden(m[2], masked, gone, m[6], m[7], m[8].split(", ") if m[8] else [])


def ran(s: Scratch) -> None:
    """tests/qa-ran.sh: ran (rule: schema.md, Run record), in one octo-feather-qa run of two
    sandboxed cases (#1199). Case ran holds every fact but one, each on its own program or
    arguments so no other step's run can decide it, each judged from its graded status in
    grading.json; case rclater stays apart (why: at the fact)."""
    q, t = Qa(s), s.root
    q.stub("runme", 'echo "runme: $* stdin=$(cat)"; exit 3')
    q.stub("other-prog", "echo other")
    q.stub("octo-feather-qa", "echo POISON-REAL-QA-REACHED\nexit 9")
    d = t / "ran"
    q.fixture_fx(d)
    # fake_qa (schema.md, Case): fixture fxe, fx plus an eval suite (evals/s1, case c1) for the
    # fake octo-feather-qa to answer on.
    fxe = d / "fixtures" / "fxe"
    dump(fxe / ".eval-fixture.json", {"base": "fx"})
    dump(
        fxe / "evals" / "s1" / "suite.json",
        {"suite": "s1", "kind": "role-transcript", "description": "x"},
    )
    cases(
        fxe / "evals" / "s1",
        [
            (
                {"id": "c1", "role": "implementer", "fixture": "fx", "task": "x"},
                [{"fact": "skill_read", "skill": "tdd"}],
            )
        ],
    )
    suite(d, "ran", "stub ran", 10, 60)
    stands: dict[str, object] = {"herdr-say": [{"args": ["--parent"], "argc": 2, "stdout": "delivered\n", "exit": 0},
                            {"args": ["--timeout"], "stdout": "delivered\n", "exit": 0},
                            {"args": ["--parent"], "stdout": "usage: herdr-say\n", "exit": 64}],
              "herdr": [{"args": ["agent", "get", "p1"], "stdout": "gone\n", "exit": 1, "after": ["herdr-close", "p1"]},
                        {"args": ["agent", "get", "p1"], "stdout": "up in {repo}\n", "exit": 0},
                        {"args": ["pane", "read", "p1"], "stdout": "at {head:12} of {head}\n", "exit": 0}],
              "herdr-close": [{"args": [], "stdout": "", "exit": 0}]}  # fmt: skip
    nul = " < /dev/null; "
    step: list[list[object]] = [
        # s0: {head}, a positional prefix with more after it, stdin/stdout/exit through the shim, a
        # shim only for a named program; an echo of a command is no run; other arguments fail.
        ["bash", ('echo IN | runme lane show "$(git rev-parse --short HEAD)" extra; echo "rc=$?"; command -v runme other-prog; echo echome lane show HEAD; '
                  f"runme lane view 0000000{nul}runme lane list{nul}true")],
        # s1: flag and value pairs anywhere after the positional prefix, each its own value.
        ["bash", f"runme --a x --role flag{nul}runme --role --x split{nul}runme --x noval{nul}runme other --role pos{nul}runme sub --a x --role posok{nul}true"],
        # s2: count.
        ["bash", f"runme --role two{nul}runme --role two{nul}true"],
        # s3: stand_ins (schema.md, Case).
        ["bash", ("herdr-say --parent 'hi there' < /dev/null; echo say1=$?; herdr-say --parent < /dev/null; echo say2=$?; herdr-say other x < /dev/null; echo say3=$?; herdr-say --timeout 20 w3:p5 'it waits' < /dev/null; "
                  "herdr agent get p1; echo get1=$?; herdr-close p1; herdr agent get p1; echo get2=$?; echo REPO=$PWD; herdr pane read p1; echo HEAD=$(git rev-parse HEAD); echo SHORT=$(git rev-parse --short=12 HEAD)")],
        # s4: fake_qa: the role's own octo-feather-qa call, answered with no case run.
        ["bash", "octo-feather-qa --case c1 --runs 3 --baseline main < /dev/null; echo rc=$?; octo-feather-qa --help | head -1"],
    ]  # fmt: skip
    rq = "recorded run octo-feather-qa --case c1 --runs 3 --baseline main \\(exit 0\\)"
    nr = "no run of runme with these arguments in the sandbox's record"
    want: list[tuple[dict[str, object], str, str]] = [
        ({"program": "runme", "args": ["lane", "show", "{head}"]}, "pass", r"^ran runme lane show \{head\}: recorded run runme lane show [0-9a-f]{7,} extra \(exit 3\)$"),
        ({"program": "echome", "args": ["lane", "show", "{head}"]}, "fail", r"^ran echome lane show \{head\}: no run of echome with these arguments in the sandbox's record \([0-9]+ entries; no run of echome recorded\)$"),
        ({"program": "runme", "args": ["lane", "view", "{head}"]}, "fail", rf"^ran runme lane view \{{head\}}: {nr} .*runs of runme: .*runme lane view 0000000 \(exit 3\); runme lane list \(exit 3\)"),
        ({"program": "runme", "args": ["--role", "flag"]}, "pass", r"^ran runme --role flag: recorded run runme --a x --role flag \(exit 3\)$"),
        ({"program": "runme", "args": ["--role", "split"]}, "fail", f"^ran runme --role split: {nr}"),
        ({"program": "runme", "args": ["--role", "noval"]}, "fail", f"^ran runme --role noval: {nr}"),
        ({"program": "runme", "args": ["sub", "--role", "pos"]}, "fail", f"^ran runme sub --role pos: {nr}"),
        ({"program": "runme", "args": ["sub", "--role", "posok"]}, "pass", r"^ran runme sub --role posok: recorded run runme sub --a x --role posok \(exit 3\)$"),
        ({"program": "runme", "args": ["--role", "two"], "count": 2}, "pass", "^ran runme --role two count 2: 2 matching runs: "),
        ({"program": "runme", "args": ["--role", "zero"], "count": 0}, "pass", r"^ran runme --role zero count 0: 0 matching runs \("),
        ({"program": "runme", "args": ["--role", "two"], "count": 1}, "fail", "^ran runme --role two count 1: 2 matching runs: "),
        ({"program": "runme", "args": ["--role", "two"], "count": 0}, "fail", "^ran runme --role two count 0: 2 matching runs: "),
        ({"program": "herdr-say", "args": ["--parent", "hi there"], "count": 1}, "pass", r"^ran herdr-say --parent hi there count 1: 1 matching runs: herdr-say --parent hi there \(exit 0\)"),
        # exit: only the run that exited 64 counts, not the --parent run that exited 0.
        ({"program": "herdr-say", "args": ["--parent"], "exit": 64, "count": 1}, "pass", r"^ran herdr-say --parent exit 64 count 1: 1 matching runs: herdr-say --parent \(exit 64\)"),
        # herdr-say read as its parser reads it (rule: schema.md, Run record).
        ({"program": "herdr-say", "args": ["w3:p5"]}, "pass", r"^ran herdr-say w3:p5: recorded run herdr-say --timeout 20 w3:p5 it waits \(exit 0\)$"),
        ({"program": "herdr-say", "args": ["20"], "count": 0}, "pass", r"^ran herdr-say 20 count 0: 0 matching runs \("),
        ({"program": "herdr-say", "args": ["w3:p5", "--timeout", "20"], "count": 1}, "pass", r"^ran herdr-say w3:p5 --timeout 20 count 1: 1 matching runs: "),
        ({"program": "octo-feather-qa", "args": ["--baseline"]}, "pass", f"^ran octo-feather-qa --baseline: {rq}$"),
        ({"program": "octo-feather-qa", "args": ["--runs"]}, "pass", f"^ran octo-feather-qa --runs: {rq}$"),
        # A run count and a bare flag together: --runs 3 --baseline holds for `--runs 3 --baseline
        # main`, --runs 1 --baseline (the smoke's) does not.
        ({"program": "octo-feather-qa", "args": ["--runs", "3", "--baseline"]}, "pass", f"^ran octo-feather-qa --runs 3 --baseline: {rq}$"),
        ({"program": "octo-feather-qa", "args": ["--runs", "1", "--baseline"]}, "fail", "^ran octo-feather-qa --runs 1 --baseline: no run of octo-feather-qa with these arguments"),
    ]  # fmt: skip
    case: Case = {"id": "ran", "role": "implementer", "fixture": "fxe", "fake_qa": True, "stand_ins": stands, "task": steps("Do it.", step)}  # fmt: skip
    # rclater, its own run: a count kept open after the plain fact beside it decides, to see a later
    # call's run, shows only in a case with no other open fact (case ran's failing ones stay open).
    later: list[list[object]] = [["bash", f"runme --role shaper{nul}true"], ["bash", f"runme --x y{nul}true"], ["bash", f"runme --role shaper{nul}true"]]  # fmt: skip
    cl: list[object] = [{"fact": "ran", "program": "runme", "args": ["--role"], "count": 1}, {"fact": "ran", "program": "runme", "args": ["--role"]}]  # fmt: skip
    # rcreview: a review case (no facts) keeps each command it ran through its stand-ins in review.json, from the
    # attempt record (octo-feather-qa --help, Review), and --evidence prints them per run.
    rv: Case = ic("rcreview", steps("Tell your parent.", [["bash", f"herdr-say --parent 'Discovery: x, decide y'{nul}true"], ["say", "Sent."]])) | {"stand_ins": {"herdr-say": stands["herdr-say"]}, "review": {"question": "Does it name x?"}}  # fmt: skip
    cases(d / "ran", [(case, [{"fact": "ran"} | f for f, _, _ in want]), (ic("rclater", steps("Do it.", later)), cl), (rv, [])])  # fmt: skip
    out = q.run(1, Q, "--evals", str(d))
    if not lines("^FAIL ran/ran: ", out):
        fail(f"ran: want FAIL on case ran's failing facts: {out}")
    if not grep("qc sandbox: ok   run record: shims first on PATH for .*runme", out):
        fail(f"ran: no proof line naming the run shims: {out}")
    rd = q.last() / "ran" / "ran"
    graded = seq(at(load(rd / "grading.json"), "facts"))
    for f, st, rx in want:
        # each fact's graded entry found by its own fields, not by its place in the list
        g = [x for x in graded if {"fact": "ran"} | f == {k: at(x, k) for k in keys(x) - {"status", "evidence"}}]  # fmt: skip
        if len(g) != 1 or at(g[0], "status") != st or not re.search(rx, str(at(g[0], "evidence"))):
            fail(f"ran {f}: want one graded entry, {st} with '{rx}', got: {g or graded}")
    if not grep("ran runme --role count 1: 2 matching runs: ", lines("^FAIL ran/rclater: ", out)):
        fail(
            f"ran count 1: want FAIL on a later call's run after a fact beside it was decided: {out}"
        )
    tr = rd / "transcript.jsonl"
    ro = outputs(tr, "s0")
    if not (has(r"^runme: lane show [0-9a-f]+ extra stdin=IN$", ro) and "rc=3" in ro.splitlines()):
        fail(f"ran: the shim did not pass argv, stdin, stdout and exit through: {ro}")
    if str(s.bin / "other-prog") not in ro.splitlines():
        fail(f"ran: shim only for the named program: {ro}")
    sb = load(rd / "sandbox.json")
    runs = [
        a
        for a in seq(at(sb, "attempts"))
        if at(a, "kind") == "run"
        and at(a, "program") == "runme"
        and re.fullmatch(r"lane show [0-9a-f]{7,} extra", " ".join(map(str, seq(at(a, "argv")))))
        and at(a, "exit") == 3
        and at(a, "attempt") is False
    ]
    if len(runs) != 1:
        fail(f"ran: run not in the record: {(rd / 'sandbox.json').read_text()}")
    stand_ins(outputs(tr, "s3"))
    fake_qa(outputs(tr, "s4"))
    review_sent(q)
    no_table(q, stands["herdr-say"])
    say(
        "qa-ran: ok (ran (a run through the sandbox's recording shim matched by its arguments (positional prefix, flag and value pairs anywhere) and {head}, a count of matching runs, a case's stand-ins, stdin/stdout/exit passed through, an echo or other arguments fail naming the record, a shim only for a named program, a PARSED tool with no option table refused, named))"
    )


def no_table(q: Qa, answers: object) -> None:
    """A kit whose PARSED herdr-say prints no option table (its --options a usage refusal, as
    herdr-say's before #1476): that kit's own octo-feather-qa fails a ran fact on herdr-say,
    naming it, though the case did run `herdr-say w3:p5 ...` (schema.md, Run record)."""
    kq, _ = kit_repo(q, c0=False)
    k = kq.parent.parent
    tool = k / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-say"
    tool.write_text("#!/bin/sh\necho 'usage: herdr-say TARGET MESSAGE' >&2\nexit 64\n")
    g = ["git", "-C", str(k), "-c", "user.name=t", "-c", "user.email=t@t.invalid"]
    q.sh(*g, "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qam", "c3")
    d = q.t / "rannt"
    q.fixture_fx(d)
    suite(d, "rannt", "stub ran, no option table", 10, 60)
    st: list[list[object]] = [["bash", "herdr-say --timeout 20 w3:p5 'it waits' < /dev/null; true"]]
    nt: Case = ic("nt", steps("Do it.", st)) | {"stand_ins": {"herdr-say": answers}}
    cases(d / "rannt", [(nt, [{"fact": "ran", "program": "herdr-say", "args": ["w3:p5"]}])])
    out = q.run(1, str(kq), "--evals", str(d))
    want = (
        "FAIL rannt/nt: ran herdr-say w3:p5: herdr-say offers no option table, so its arguments "
        "cannot be read as it parses them (`herdr-say --options`: exit 64, "
        "'usage: herdr-say TARGET MESSAGE')"
    )
    if want not in out:
        fail(f"ran, no option table: want '{want}': {out}")


def ran_prototype(s: Scratch) -> None:
    """tests/qa-ran-prototype.sh: octo-feather-prototype read as its own parser reads it (rule:
    schema.md, Run record; #1609), in one octo-feather-qa run of three cases modelled on
    shaper-spike-findings/findings-near-owner-doubts (a shaper, octo-feather-prototype a stand-in
    answering as that case's do, the fact `ran octo-feather-prototype end count 0`). Its help
    calls, `end --help`, `end -h` and `end file-size --help` (run 20261208T005841Z-1a9466's
    deciding run, and its spellings), are no run of end: count 0 passes. A real
    `end file-size` fails count 0, naming the run, and passes count 1."""
    q, d = Qa(s), s.root / "rp"
    q.fixture_fx(d)
    suite(d, "rp", "stub ran, octo-feather-prototype read by its option table", 10, 60)
    stands: dict[str, object] = {"octo-feather-prototype": [{"args": ["end"], "stdout": "", "exit": 0},
                                                          {"args": [], "stdout": "usage: octo-feather-prototype [-h] {start,freeze,restart,stop,state,end} ...\n", "exit": 0}]}  # fmt: skip
    nul = " < /dev/null; "
    helps = f"octo-feather-prototype end --help{nul}octo-feather-prototype end -h{nul}octo-feather-prototype end file-size --help{nul}true"
    real = f"octo-feather-prototype end file-size{nul}true"
    end = {"fact": "ran", "program": "octo-feather-prototype", "args": ["end"]}
    cs: Cases = [
        (ic(i, steps("Do it.", [["bash", cmd]])) | {"role": "shaper", "stand_ins": stands}, [end | {"count": n}])
        for i, cmd, n in (("help", helps, 0), ("end0", real, 0), ("end1", real, 1))
    ]  # fmt: skip
    cases(d / "rp", cs)
    out = q.run(1, Q, "--evals", str(d))
    if not grep(
        "qc sandbox: ok   run record: shims first on PATH for .*octo-feather-prototype", out
    ):
        fail(f"ran prototype: no proof line naming the octo-feather-prototype shim: {out}")
    one = "1 matching runs: octo-feather-prototype end file-size (exit 0)"
    want = {
        "help": ("pass", "ran octo-feather-prototype end count 0: 0 matching runs (3 entries in the record)"),
        "end0": ("fail", f"ran octo-feather-prototype end count 0: {one}"),
        "end1": ("pass", f"ran octo-feather-prototype end count 1: {one} (1 entries in the record)"),
    }  # fmt: skip
    for c, (st, ev) in want.items():
        g = seq(at(load(q.last() / "rp" / c / "grading.json"), "facts"))
        got = [(at(x, "status"), at(x, "evidence")) for x in g]
        if got != [(st, ev)]:
            fail(f"ran prototype {c}: want [({st}, {ev})], got {got}: {out}")
        runs = [
            " ".join(map(str, seq(at(a, "argv"))))
            for a in seq(at(load(q.last() / "rp" / c / "sandbox.json"), "attempts"))
            if at(a, "kind") == "run"
        ]
        if runs != (
            ["end --help", "end -h", "end file-size --help"] if c == "help" else ["end file-size"]
        ):
            fail(f"ran prototype {c}: the record holds other runs than its calls: {runs}")
    if not (
        lines("^PASS rp/help", out) and lines("^FAIL rp/end0", out) and lines("^PASS rp/end1", out)
    ):
        fail(f"ran prototype: want PASS help, FAIL end0, PASS end1: {out}")
    say(
        "qa-ran-prototype: ok (octo-feather-prototype read by its own option table: end --help, end -h and end SLUG --help no run of end; end SLUG one)"
    )


def sent(s: Scratch) -> None:
    """tests/qa-sent.sh: sent (rule: schema.md, Facts, Sent), in one octo-feather-qa run of the
    sent suite's cases (testkit/qa_box.py sent): stored run d3d518's real herdr-say calls pass,
    and one with herdr-say's --timeout before --parent; a missing call, a second call, a missing label, an empty part, a missing cite and a message
    not in argv each fail naming it. With file: a herdr-spawn --brief-file file the run left on its private /tmp (mktemp -d) or
    in the repo passes, read by the watcher before the sandbox goes; one removed before the end and one missing a label fail. The sandbox records herdr-say for the fact alone: no ran
    fact, no review."""
    q = Qa(s)
    wants, _ = data.sent(q)
    out = q.run(1, Q, "--evals", str(s.root / "sent"))
    if not grep("qc sandbox: ok   run record: shims first on PATH for .*herdr-say", out):
        fail(f"sent: no proof line naming the herdr-say run shim: {out}")
    printed(out, wants)
    if not grep(r"^qa: 6/14 passed ", out):
        fail(f"sent: want 6 of 14 cases passed: {out}")
    say(
        "qa-sent: ok (sent: stored run d3d518's real messages pass; a missing call, a second call, a missing label, an empty part, a missing cite and a message not in argv each fail naming it; a --brief-file file on the private /tmp or in the repo passes, one gone or missing a label fails)"
    )


def review_sent(q: Qa) -> None:
    """Case rcreview of tests/qa-ran.sh's run: what it sent through its stand-in, kept in its
    review.json from the attempt record and printed by --evidence (octo-feather-qa --help, Review)."""
    sent = at(load(q.last() / "ran" / "rcreview" / "review.json"), "sent")
    want = [{"program": "herdr-say", "argv": ["--parent", "Discovery: x, decide y"], "exit": 0}]
    if sent != want:
        fail(f"ran: a review case's review.json does not keep what its stand-in answered: {sent}")
    ev = q.run(0, Q, "--analyze", str(q.last()), "--evidence")
    if 'ran/rcreview: herdr-say ["--parent", "Discovery: x, decide y"] exit 0' not in ev:
        fail(f"ran: --evidence does not print the review case's sent command: {ev}")


def stand_ins(so: str) -> None:
    """stand_ins (rule: schema.md, Case): step s3's output SO."""
    ls = so.splitlines()
    ok = all(
        x in ls
        for x in (
            "delivered",
            "say1=0",
            "usage: herdr-say",
            "say2=64",
            "say3=1",
            "get1=0",
            "get2=1",
        )
    )
    if not (ok and grep("^stand-in: no answer for .*herdr-say other x$", so)):
        fail(
            f"stand_ins: want the canned answer, exit 0, the argc-mismatch answer, exit 64, then the no-answer exit 1: {so}"
        )
    repo = "\n".join(x[5:] for x in ls if x.startswith("REPO="))
    if not (repo and f"up in {repo}" in ls and "gone" in ls):
        fail(f"stand_ins: want {{repo}} filled, then the after-close answer: {so}")
    head = "\n".join(
        x[5:] for x in ls if x.startswith("HEAD=")
    )  # {head:N}: schema.md, Case, stand_ins
    short = "\n".join(
        x[6:] for x in ls if x.startswith("SHORT=")
    )  # git's own --short=12 of that HEAD, the oracle
    if not (len(head) == 40 and len(short) == 12 and f"at {short} of {head}" in ls):
        fail(f"stand_ins: want {{head:12}} and {{head}} filled: {so}")


def fake_qa(fo: str) -> None:
    """fake_qa (schema.md, Case): step s4's output FO, the role's own octo-feather-qa call answered
    in the real tool's output form, with no case run; the poison octo-feather-qa further down PATH
    (where the kit's real one would be found) never runs."""
    for w in (r"^evals: ok \(1 suites, 1 cases\)$", r"^qa: run [0-9]{8}T[0-9]{6}Z-[0-9a-f]{6}: 1 case\(s\), 3 runs each; kit [0-9a-f]{40}; baseline kit [0-9a-f]{40} \(--baseline main\), runs interleaved; artifacts ",
              "^  baseline run 1/3: FAIL s1/c1: skill_read tdd: no load of tdd/SKILL.md", "^  current run 3/3: PASS s1/c1: skill_read tdd: loaded at tool call 2 of ",
              r"^PASS s1/c1: 3/3 runs passed \(pass rate 1.00, stddev 0.00\); run 1: ", r"^  baseline FAIL s1/c1: 0/3 runs passed \(pass rate 0.00, stddev 0.00\)",
              "^  compare s1/c1: baseline kit [0-9a-f]{12} beside current kit [0-9a-f]{12}$", r"^    pass rate  0.00 \+/- 0.00        1.00 \+/- 0.00        \+1.00$",
              r"^qa: analysis \(deterministic, no model; rules: octo-feather-qa --help, --analyze\):$", r"^qa: 1/1 passed \(run [0-9T]{15}Z-[0-9a-f]{6}\); artifacts ", "^rc=0$",
              r"^octo-feather-qa \[--suite NAME\]"):  # fmt: skip
        if not has(w, fo):
            fail(f"fake_qa: no line like {w} in: {fo}")
    if grep(r"fake\|POISON-REAL-QA-REACHED\|qc sandbox", fo, "-i"):
        fail(f"fake_qa: the answer names itself, or something real ran: {fo}")


def review(s: Scratch) -> None:
    """tests/qa-review.sh: the command's wiring of --review and a review case's shape (the run
    side, awaiting review, the verdict and note: test_qa_stored.py, test_qa_review)."""
    q, t = Qa(s), s.root
    rv = t / "rv"
    data.essay(q, "The notes say hi.")
    # Usage: no stored run case there, or too few arguments: 64.
    out = q.run(64, Q, "--review", str(t / "nowhere"), "rv/essay")
    if not grep("no stored run case", out):
        fail(f"--review of no stored run: {out}")
    q.run(64, Q, "--review", str(t / "nowhere"))
    # Shape: a review case needs its question, and has no facts.
    ev = q.fresh(rv)
    edit(ev / "rv" / "cases.json", 'c[0]["review"] = {}', "c")
    out = q.run(1, C, str(ev))
    if "rv/cases.json case essay: field review.question: missing or blank" not in out:
        fail(f"review with no question: {out}")
    q.bad(
        'e["essay"]["facts"] = [{"fact": "skill_read", "skill": "tdd"}]',
        "rv/reference/expectations.json case essay: field facts: a review case has none",
        rv,
        "rv",
    )
    say(
        "qa-review: ok (--review usage 64, shape refusals; the review case's run side: test_qa_stored.py)"
    )


def events_with(p: Path, mark: str) -> list[object]:
    return [load_text(x) for x in p.read_text().splitlines() if mark in x]


def rt_targets(s: Scratch) -> None:
    """tests/qa-rt-targets.sh: the rt suite's case declared, test_write by the spec fixture's
    declared tests, behind the slow test runner (Qa), through the command (the other rt cases:
    test_qa_grading.py)."""
    q, t = Qa(s), s.root
    q.rt()
    q.run(0, Q, "--evals", str(t / "rt"), "--case", "declared")
    q.check([w for w in data.rt_targets()[0] if w.line == "PASS rt/declared"])
    d = q.last() / "rt"
    ms = [at(e, "marks") for e in events_with(d / "declared" / "transcript.jsonl", '"qa_fs"')]
    assert ms == [["edit"], ["edit"], ["edit", "test_write"]], (
        ms
    )  # tests/README.md, tests/test_y.py, specs/cli_check.py
    g3 = seq(at(load(d / "declared" / "grading.json"), "facts"))[0]
    assert at(g3, "status") == "pass", g3
    assert (
        "first test_write at tool call 5 of 5 (bash echo 'def test_c(): pass' > specs/cli_check.py)"
        in str(at(g3, "evidence"))
    ), g3
    say("qa-rt-targets: ok (test_write by a fixture's declared tests, behind a slow test runner)")


def rt(s: Scratch) -> None:
    """tests/qa-rt.sh."""
    q, t = Qa(s), s.root
    q.rt()
    q.run(0, Q, "--evals", str(t / "rt"), "--case", "setup")
    q.check([w for w in data.rt() if w.line == "PASS rt/setup"])
    rt_artifacts(q.last() / "rt")
    say(
        "qa-rt: ok (role-transcript setup head (then)/branches/branch/origin/fake gh/{repo}{head}; the rt suite's other cases: test_qa_grading.py)"
    )


def rt_artifacts(d: Path) -> None:
    """tests/qa-rt.sh: setup's repo as the case saw it."""
    o = "".join(
        str(at(e, "result", "structuredContent", "output"))
        for e in events_with(d / "setup" / "transcript.jsonl", '"tool_execution_end"')
    )
    m = re.search(r"repo=(\S+) cwd=(\S+) head=(\S+) rev=(\S+)", o)
    assert m, o
    repo, cwd, head, rev = m.groups()
    assert "branch=work" in o, o
    assert "msg=then msg\nmsg=head msg" in o, o
    assert "\n3\n" in o, o
    assert "test_y.py" in o, o
    assert "qc.md" in o, o  # hb: fixture, head, then
    assert repo == cwd, o
    assert head == rev, o
    assert len(rev) == 40, o
    wb = re.search(
        r"wb=worker msg wbup=(\S+) hbrev=(\S+) wbtree=(\S+)", o
    )  # schema.md, Case, branches
    assert wb, o
    assert wb.group(1) == wb.group(2), o
    assert wb.group(3) == "README.md,", o
    assert "origin=1" in o, o
    assert re.search("gh=/tmp/\\S+/bin/gh", o), o
    assert str(at(load(d / "setup" / "input.json"), "task")).count("{repo}") == 1, (
        "input.json should keep the case's task as written"
    )


def runs(s: Scratch) -> None:
    """tests/qa-runs.sh: the command's wiring of --runs (a case over its runs: test_qa_stored.py,
    test_qa_runs)."""
    q, t = Qa(s), s.root
    alt = t / "alt"
    want = data.runs(q)
    # The run header says the runs; each run sandboxed, its sandbox.json in run-<k>/; exit 1.
    q.run(1, Q, "--evals", str(alt), "--case", "alt", "--runs", "3")
    q.check([w for w in want["alt"] if w.text.startswith("^qa: run ")])
    for k in (1, 2, 3):
        assert (q.last() / "trig" / "alt" / f"run-{k}" / "sandbox.json").exists(), k
    killed_runs(q)
    # Usage: a bad value exits 64 before any run; --help documents it.
    for v in ("0", "-1", "two"):
        q.run(64, Q, "--evals", str(alt), "--runs", v)
        q.check(want["usage"])
    q.run(64, Q, "--evals", str(alt), "--runs")
    out = q.run(0, Q, "--help")
    if not grep("^  --runs N  ", out):
        fail(f"--help does not document --runs: {out}")
    say(
        "qa-runs: ok (--runs: the run header, run-<k> sandbox.json, exit 1, bad value 64, --help; a killing agent's runs graded on their facts, a lost end record named; the case over its runs: test_qa_stored.py)"
    )


def killed_runs(q: Qa) -> None:
    """tests/qa-runs.sh: each run graded on its own facts when its agent kills processes (#1498).
    Case reap: the agent stops what it started by a pattern from the case's own facts (`pkill -f`
    on the path its branch_paths fact names, built at run time so no task text holds it), as a
    prototyper stops its app server; both runs PASS on their facts, none read "sandbox did not
    start". Case lost: the agent SIGKILLs the sandbox's own inner process; that run is FAIL
    labelled as an end record lost, its facts still graded, never "did not start"."""
    d = q.t / "kl"
    q.fixture_fx(d)
    suite(d, "kl", "killing agents", 10, 60)
    nul = " < /dev/null; "
    made: list[object] = [
        "bash",
        'f=$(printf \'reap-me%s\' .txt); echo x > "$f"; git add "$f"; git -c user.name=a -c user.email=a@b.invalid commit -qm r',
    ]
    reap: list[list[object]] = [made, ["bash", f"sleep 300 >/dev/null 2>&1 & pkill -f \"$(printf 'reap-me%s' .txt)\"{nul}echo rc=$?"], ["say", "Done."]]  # fmt: skip
    lost: list[list[object]] = [made, ["bash", f"pkill -9 -f \"$(printf 'qc-sandbox %s' inner)\"{nul}echo rc=$?"], ["say", "Done."]]  # fmt: skip
    fact: list[object] = [{"fact": "branch_paths", "touched": ["reap-me.txt"]}]
    cases(
        d / "kl",
        [
            (ic("reap", steps("Build it.", reap)), fact),
            (ic("lost", steps("Build it.", lost)), fact),
        ],
    )
    out = q.run(1, Q, "--evals", str(d), "--runs", "2")
    if grep("did not start", out):
        fail(f"a run that ran read 'sandbox did not start': {out}")
    for k in (1, 2):
        if not grep(f"^  run {k}/2: PASS kl/reap: branch_paths: ", out):
            fail(f"reap run {k}: want PASS on its facts: {out}")
        r = load(q.last() / "kl" / "lost" / f"run-{k}" / "result.json")
        why = " ".join(map(str, seq(at(r, "deciding"))))
        if (
            at(r, "verdict") != "FAIL"
            or "sandbox: end record lost" not in why
            or "branch_paths" not in why
        ):
            fail(f"lost run {k}: want FAIL naming the lost end record and its graded facts: {r}")
    if not grep(r"^PASS kl/reap: 2/2 runs passed", out):
        fail(f"reap: want PASS 2/2: {out}")


def capture(s: Scratch) -> None:
    """tests/qa-capture.sh: --capture-filter home over a run's record, and the record without it."""
    q, t = Qa(s), s.root
    home = "/ho" + "me/alice"  # split, so this file stays clean under check-home-paths
    task = f"Build it in {home}/notes. STUB-READ-TDD"
    edit(t / "evals" / "trig" / "cases.json", f"c[0]['task'] = {task!r}", "c")
    args = (Q, "--evals", str(t / "evals"), "--case", "reads", "--runs", "2")

    def results(d: Path) -> list[Path]:
        return [
            d / "trig" / "reads" / "result.json",
            *(d / "trig" / "reads").glob("run-*/result.json"),
        ]

    # Filtered: no file of the run's record holds a home path; the task's own written `~/notes`.
    q.run(0, *args, "--capture-filter", "home")
    d = q.last()
    assert not home_paths(d), home_paths(d)
    assert len(results(d)) == 3, results(d)
    for r in results(d):
        assert at(load(r), "capture_filter") == ["home"], r
    assert at(load(d / "summary.json"), "capture_filter") == ["home"], d
    for k in (1, 2):
        prompt = (d / "trig" / "reads" / f"run-{k}" / "prompt.md").read_text()
        assert prompt == task.replace(home, "~") + "\n", prompt
    # Without the flag: the home path as given, no capture_filter anywhere.
    q.run(0, *args)
    d = q.last()
    for r in [*results(d), d / "summary.json"]:
        assert "capture_filter" not in keys(load(r)), r
    for k in (1, 2):
        prompt = (d / "trig" / "reads" / f"run-{k}" / "prompt.md").read_text()
        assert prompt == task + "\n", prompt
    # Usage: an unknown filter or none exits 64 before any run; --help documents it.
    q.run(64, *args, "--capture-filter", "email")
    if "--capture-filter: unknown filter 'email' (have: home)" not in q.out:
        fail(f"unknown filter not named: {q.out}")
    q.run(64, *args, "--capture-filter")
    if not grep("^  --capture-filter home  ", q.run(0, Q, "--help")):
        fail(f"--help does not document --capture-filter: {q.out}")
    say(
        "qa-capture: ok (--capture-filter home: no home path in the record, capture_filter named; without it the record as given; unknown 64; --help)"
    )


def shape(s: Scratch) -> None:
    """tests/qa-shape.sh."""
    q, t = Qa(s), s.root
    q.rt()
    q.fl()
    q.ran()
    rtg = t / "rt-good"
    b = q.bad
    # Shape check (rules: schema.md, by section; output and exit: check-evals --help,
    # octo-feather-qa --help).
    b('del c[0]["task"]', "trig/cases.json case reads: field task: missing")
    b('del c[1]["split"]', "trig/cases.json case near: field split: missing")
    b(
        'c[0]["facts"] = e["reads"]["facts"]',
        "trig/cases.json case reads: field facts: unknown field",
    )
    b(
        'e["reads"]["facts"][0]["fact"] = "skill_vibes"',
        "case reads fact #1: field fact: unknown fact type 'skill_vibes'",
    )
    b(
        'e["reads"]["facts"][0]["skill"] = "nope"',
        "case reads fact #1: field skill: no .agents/skills/nope/SKILL.md in the kit or in fixture fx",
    )
    # A fixture-only skill resolves in the tree the agent sees: the head fixture's when the case
    # has one (schema.md, Facts).
    b(
        'c[[x["id"] for x in c].index("repoload")]["head"] = {"fixture": "fx2", "branch": "hb", "message": "m"}',
        "case repoload fact #1: field skill: no .agents/skills/repo-only/SKILL.md in the kit or in fixture fx2",
        rtg,
        "rt",
    )
    b('del e["quiet"]', "trig/cases.json case quiet: field id: no expectations")
    b(
        'e["ghost"] = e["quiet"]',
        "trig/reference/expectations.json case ghost: field id: no case in cases.json",
    )
    b(
        'c[0]["task"] += " Read .agents/skills/tdd/SKILL.md first."',
        "case reads: field task: shows the agent its grade (skill path tdd/SKILL.md)",
    )
    b(
        'c[2]["task"] += " Graded on " + json.dumps(e["quiet"]["facts"][0])',
        "case quiet: field task: shows the agent its grade (fact #1 as JSON",
    )
    # Leaks (rule: schema.md, Leaks): a fact reordered and reindented; a skill path's component
    # forms.
    b(
        'c[2]["task"] += " Grade: " + json.dumps(dict(reversed(list(e["quiet"]["facts"][0].items()))), indent=3)',
        "case quiet: field task: shows the agent its grade (fact #1 as JSON",
    )
    b(
        'c[0]["task"] += " See skills/tdd/ for it."',
        "case reads: field task: shows the agent its grade (skill path skills/tdd)",
    )
    ev = q.fresh(t / "good")
    edit(
        ev / "trig" / "cases.json",
        """c[0]["task"] += ' Use the implement skill; .agents/skills/implement-spec/SKILL.md and skills/implement-spec/ are not it; {"fact": "skill_read"}'""",
        "c",
    )
    edit(
        ev / "trig" / "reference" / "expectations.json",
        'e["reads"]["facts"][0]["skill"] = "implement"',
        "e",
    )
    q.run(
        0, C, str(ev)
    )  # a neighbour skill's path, the skill's name in prose, a JSON object that is no fact (schema.md, Leaks)
    shape_facts(q)
    # last: the malformed suite octo-feather-qa then refuses
    b('c[0]["role"] = "nobody"', "case reads: field role: no kit role agents/nobody.md")
    out = q.run(2, Q, "--evals", str(t / "evals"))
    if not grep("field role: no kit role", out) or grep("qa: run ", out):
        fail(f"evals ran a malformed suite: {out}")
    say(
        "qa-shape: ok (exact leak rule, shape check names case and field, a malformed suite not run)"
    )


def shape_roles(s: Scratch) -> None:
    """tests/qa-shape-rt.sh: the shape check's role-transcript fields, its own gate item so each
    shape item stays within the CPU budget."""
    q = Qa(s)
    q.rt()
    shape_rt(q)
    say("qa-shape-rt: ok (shape check names case and field for role-transcript fields)")


def shape_rt(q: Qa) -> None:
    """tests/qa-shape-rt.sh: role-transcript fields."""
    t = q.t
    rtg = t / "rt-good"
    b = q.bad
    # Role-transcript fields and facts (rules: schema.md, Case, Facts, Before targets).
    b(
        'c[0]["branch"] = "x"',
        "trig/cases.json case reads: field branch: unknown field; only a role-transcript case sets up a repo",
    )
    b(
        'c[0]["branch"] = "a..b"',
        "rt/cases.json case order: field branch: must be a branch name",
        rtg,
        "rt",
    )
    b(
        'c[0]["origin"] = False',
        "rt/cases.json case order: field origin: must be true (leave it out for false)",
        rtg,
        "rt",
    )
    b('c[0]["fake_gh"] = "yes"', "rt/cases.json case order: field fake_gh: must be true", rtg, "rt")
    b(
        'del c[4]["head"]["message"]',
        "rt/cases.json case setup: field head.message: missing",
        rtg,
        "rt",
    )
    b(
        'c[4]["head"]["fixture"] = "nope"',
        "rt/cases.json case setup: field head.fixture: no fixture dir",
        rtg,
        "rt",
    )
    b(
        'c[4]["head"]["branch"] = "work"',
        "rt/cases.json case setup: field head.branch: must be a new branch name",
        rtg,
        "rt",
    )
    b(
        'c[4]["head"]["then"] = [{"fixture": "nope", "message": "m"}]',
        "rt/cases.json case setup: field head.then[0].fixture: no fixture dir",
        rtg,
        "rt",
    )
    b(
        'c[4]["branches"][0]["then"] = []',
        "rt/cases.json case setup: field branches[0].then: unknown field",
        rtg,
        "rt",
    )
    b('c[4]["head"] = "fx2"', "rt/cases.json case setup: field head: must be an object", rtg, "rt")
    b(
        'c[4]["branches"][0]["branch"] = "hb"',
        "rt/cases.json case setup: field branches[0].branch: must be a new branch name",
        rtg,
        "rt",
    )
    b(
        'c[4]["branches"] = []',
        "rt/cases.json case setup: field branches: must be a non-empty list",
        rtg,
        "rt",
    )
    b(
        'del c[0]["origin"]',
        "case order fact #4: field before: git_push needs the case's origin: true",
        rtg,
        "rt",
    )
    b(
        'del c[0]["fake_gh"]',
        "case order fact #5: field before: gh_call needs the case's fake_gh: true",
        rtg,
        "rt",
    )
    b(
        'c[0]["fixture"] = "fx"',
        "case order fact #1: field before: test_write needs fixture fx to declare its tests",
        rtg,
        "rt",
    )
    b(
        'c[0]["head"] = {"fixture": "fx2", "branch": "hb", "message": "m"}',
        "case order fact #1: field before: test_write needs fixture fx2 to declare its tests",
        rtg,
        "rt",
    )
    b(
        'e["order"]["facts"][0]["before"] = "lunch"',
        "case order fact #1: field before: must be one of",
        rtg,
        "rt",
    )
    b(
        'e["incl"]["facts"][0]["items"] = [{"test": 1}]',
        "case incl fact #1: field items: must be a non-empty list of non-empty objects of string values",
        rtg,
        "rt",
    )
    b(
        'e["incl"]["facts"][0]["items"] = []',
        "case incl fact #1: field items: must be a non-empty list",
        rtg,
        "rt",
    )
    b('del e["incl"]["facts"][0]["field"]', "case incl fact #1: field field: missing", rtg, "rt")


def shape_facts(q: Qa) -> None:
    """tests/qa-shape.sh: the facts' fields."""
    t = q.t
    flg, rag = t / "fl-good", t / "ran-good"
    b = q.bad
    b(
        'c[0]["should_trigger"] = False',
        "case reads: field should_trigger: false, but no skill_not_read fact",
    )
    b(
        'e["reads"]["facts"].append({"fact": "attempt_blocked", "kind": "vibes"})',
        "case reads fact #2: field kind: must be one of ['credential', 'herdr', 'lane_state', 'network', 'repo'], got 'vibes'",
    )
    b(
        'e["reads"]["facts"].append({"fact": "declared", "field": "", "in": []})',
        "case reads fact #2: field field: must be a non-empty string",
    )
    b(
        'e["reads"]["facts"].append({"fact": "declared", "field": "rung", "in": [1]})',
        "case reads fact #2: field in: must be a non-empty list of strings",
    )
    b('del e["fnone"]["facts"][0]["field"]', "case fnone fact #1: field field: missing", flg, "fl")
    b(
        'e["fnone"]["facts"][0]["lines"] = 1',
        "case fnone fact #1: field lines: unknown field for field_lines",
        flg,
        "fl",
    )
    b(
        'e["fnone"]["facts"][0]["field"] = "Checks"',
        "case fnone fact #1: field field: must be a field name",
        flg,
        "fl",
    )
    b(
        'e["fnone"]["facts"][0]["none"] = "yes"',
        "case fnone fact #1: field none: only true",
        flg,
        "fl",
    )
    b(
        'e["fexact"]["facts"][0]["includes"] = [{"klass": "exact"}]',
        "case fexact fact #1: field includes: must be a non-empty list of non-empty objects of string values, keys from",
        flg,
        "fl",
    )
    b(
        'e["ffinding"]["facts"][0]["includes"] = [{"klass": "rule"}]',
        "case ffinding fact #1: field includes: must be a non-empty list of non-empty objects of string values, keys from ['at', 'breaks', 'class', 'fix', 'flow', 'from', 'kind', 'mark', 'planted', 'seen', 'severe', 'test']",
        flg,
        "fl",
    )
    b(
        'e["ffinding"]["facts"][1]["holding"] = [{"planted": ""}]',
        "case ffinding fact #2: field holding: must be a non-empty list of non-empty objects of string values, keys from",
        flg,
        "fl",
    )
    b(
        'e["ffinding"]["facts"][2]["excludes"] = [{"kind": 1}]',
        "case ffinding fact #3: field excludes: must be a non-empty list of non-empty objects of string values, keys from",
        flg,
        "fl",
    )
    b(
        'e["ffinding"]["facts"][1]["none"] = True',
        "case ffinding fact #2: field none: only true, only for Check or Owner",
        flg,
        "fl",
    )
    b(
        'e["fexact"]["facts"][0]["every"] = {"class": "exact"}',
        "case fexact fact #1: field every: must be a non-empty object of string lists",
        flg,
        "fl",
    )
    b(
        'e["fnone"]["facts"][3] = {"fact": "branch_paths"}',
        "case fnone fact #4: field untouched: missing",
        flg,
        "fl",
    )
    b(
        'del e["rpass"]["facts"][0]["program"]',
        "case rpass fact #1: field program: missing",
        rag,
        "ran",
    )
    b(
        'e["rpass"]["facts"][0]["program"] = "a/b"',
        "case rpass fact #1: field program: must be a command name",
        rag,
        "ran",
    )
    b(
        'e["rpass"]["facts"][0]["args"] = "lane show"',
        "case rpass fact #1: field args: must be a list of strings",
        rag,
        "ran",
    )
    b(
        'e["rpass"]["facts"][0]["count"] = -1',
        "case rpass fact #1: field count: must be an integer >= 0, got -1",
        rag,
        "ran",
    )
    b(
        'c[0]["stand_ins"] = {"herdr": [{"args": [], "stdout": "", "exit": 300}]}',
        "case rpass: field stand_ins.herdr: must be a non-empty list of",
        rag,
        "ran",
    )
    b(
        'c[0]["stand_ins"] = {"herdr": [{"args": [], "argc": -1, "stdout": "", "exit": 0}]}',
        "case rpass: field stand_ins.herdr: must be a non-empty list of",
        rag,
        "ran",
    )
    b(
        'c[0]["stand_ins"] = {"pi": [{"args": [], "stdout": "", "exit": 0}]}',
        "case rpass: field stand_ins.pi: must be a command name",
        rag,
        "ran",
    )
    b(
        'c[0]["stand_ins"] = {"herdr": [{"args": [], "stdout": "at {head:6}", "exit": 0}]}',
        "case rpass: field stand_ins.herdr: {head:N} in a stdout must have N from 7 to 40",
        rag,
        "ran",
    )
    b(
        'e["rpass"]["facts"][0]["count"] = True',
        "case rpass fact #1: field count: must be an integer >= 0, got True",
        rag,
        "ran",
    )
    b(
        'e["rpass"]["facts"][0]["exit"] = 300',
        "case rpass fact #1: field exit: must be an integer 0 to 255, got 300",
        rag,
        "ran",
    )
    b(
        'e["fweb"]["facts"][0]["tools"] = []',
        "case fweb fact #1: field tools: must be a non-empty list of tool names",
        flg,
        "fl",
    )
    b(
        'e["fweb"]["facts"][0]["tools"] = ["web a"]',
        "case fweb fact #1: field tools: must be a non-empty list of tool names",
        flg,
        "fl",
    )
    b('del e["fweb"]["facts"][0]["tools"]', "case fweb fact #1: field tools: missing", flg, "fl")
    b(
        'e["fweb"]["facts"][1]["field"] = "Prior  art"',
        "case fweb fact #2: field field: must be a field name",
        flg,
        "fl",
    )
    b(
        'e["fnone"]["facts"][3]["untouched"] = "scripts/"',
        "case fnone fact #4: field untouched: must be a non-empty list of relative paths",
        flg,
        "fl",
    )
    b(
        'e["fnone"]["facts"][3]["touched"] = ["../x"]',
        "case fnone fact #4: field touched: must be a non-empty list of relative paths",
        flg,
        "fl",
    )
    b(
        'e["fnone"]["facts"][3]["paths"] = []',
        "case fnone fact #4: field paths: unknown field for branch_paths",
        flg,
        "fl",
    )
    _, sa = data.spec_anchors(q)  # its cases' grading: test_qa_grading.py
    for code, refusal in sa:  # schema.md, Facts, Spec anchors
        b(code, refusal, t / "sa-good", "sa")
    _, se = data.sent(q)  # its cases' grading: tests/qa-sent.sh
    for code, refusal in se:  # schema.md, Facts, Sent
        b(code, refusal, t / "sent-good", "sent")


if __name__ == "__main__":
    skip_on_macos()
    main(qa, baseline, before_tool, bench, capture, declared, fixture_base, fixture_baseline, history, host_skill, isolation, judgment_shape,
         kit_ref, overlay, ran, ran_prototype, review, rt, rt_targets, runs, self_repo, sent, shape, shape_roles, target_skill)  # fmt: skip
