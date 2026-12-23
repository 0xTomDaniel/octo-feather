"""The scenarios of tests/gate/kit/test_role_overlay_eval.py, this file their command
(testkit.main): eval runs and qc verdicts under a box's role overlay (roles spec #role-overlay,
#1772; the rules: scripts/octo-feather-qa --help, Launch record and Verdict).

eval_records (roles#acceptance-overlay-eval): the box's overlay for the implementer (a scratch
XDG_CONFIG_HOME under the scratch /tmp root, octo-feather/agents/implementer.md) sets thinking
high, its role file medium. This kit's octo-feather-qa runs one implementer case of a stub suite
(the Qa world, testkit/qa_box.py) in the qc sandbox, real Pi at the kit's pin its role's runtime,
the testkit's model provider (provider.py) standing in at the role file's provider and model id.
The sandbox's private /tmp masks the scratch, so the launch inside sees the overlay only because
the command binds it read-only at its own path: the provider's first request carries thinking
high. The run's result.json names the model and thinking the implementer ran with (Pi's own
record, its assistant message) and the overlay file; input.json the role file's defaults.

level_checked (roles#acceptance-overlay-eval): the thinking level a run records is Pi's own record,
external data, checked against the one list of levels (schemas/role-overlay.schema.json): this
kit's octo-feather-qa on two implementer cases, Pi the testkit's stand-in (pi_agent.py,
STUB-THINKING) reporting thinkingLevel "high" in one and an object in the other. The first PASSes
recording thinking high; the second FAILs naming the value, its result.json thinking null.

verdict_names (roles#acceptance-overlay-qc): two real stored runs of skill-triggers/
impl-commit-near-show-last (testkit/recordings/qa-role-overlay, recorded with --capture-filter
home), ON made with the implementer's overlay setting thinking high, OFF with none, judged by
`octo-feather-qa --verdict` in a scratch clone of this kit at their kit commit. ON's line names
its model and thinking and says it was off its role file's default, by its overlay (INSUFFICIENT:
not_default_proof); OFF's line is the verdict line alone, nothing after its freshness.

not_default_proof (roles#acceptance-overlay-not-default-proof): the same two stored runs, judged
the same way, ON alone, then ON and OFF together, each with and without --json. ON, whose overlay
set its role's thinking, is INSUFFICIENT, exit 77: its line keeps verdict_names's off-default
words and adds that the run did not prove its role file's default, naming the overlay file and
what it set; stderr's insufficient-evidence line and --json's `insufficient` say the same. OFF
beside it is judged as before, PASS with nothing after its freshness. Then a model-only run: OFF's
record as a box whose implementer overlay set only the model records it (model_only), under its
own run id: INSUFFICIENT, exit 77, the line saying the model off its default and the overlay
setting it, the same reason on stderr and in --json.

eval_default (roles#acceptance-overlay-eval-default, roles#acceptance-overlay-eval-default-box):
the box's overlay for the shaper (XDG_CONFIG_HOME the scratch HOME's .config, which the sandbox
shows as it shows a box's ~/.config, so only the run's withholding hides it) sets its model to
another the allowed list holds, its role file's thinking left alone. This kit's octo-feather-qa
--role-default runs one shaper case, real Pi and the testkit's provider standing in at the shaper
role file's model id only, as eval_records's: the provider's first request carries the role file's
model and thinking, never the overlay's. The run's first line says the default mode; its
result.json and input.json name the role file's model and thinking, no role overlay, role_mode
default. While the run is live (the provider holds its answer to the role's first request until
the probe is done, the run checked still running after it) and after it, the overlay file is in
place, byte for byte, and `scripts/pi-role --show shaper` under that XDG_CONFIG_HOME says the
overlay's model and file, as any other launch on the box reads them.

eval_default_refused (roles#acceptance-overlay-eval-default, "whatever overlay the box holds"): the
same box, its shaper overlay a model the allowed list lacks, so pi-role refuses it. A run on the
box FAILs naming the overlay file, the case not run; a --role-default run of the same case (its
plan asks the launcher which skills the launch offers, under the run's overlay-free config too)
PASSes on the role file's model and thinking, no overlay recorded, the overlay file unchanged."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from typing import TYPE_CHECKING, cast

from tab_headless_same import PI_ENV, provider
from testkit import HERE, ROOT, Scratch, kit, main, real_pi
from testkit.edge import first_request
from testkit.qa_box import Qa, cases, ic, suite

if TYPE_CHECKING:
    from pathlib import Path

ROLE = "implementer"
THINKING = "high"  # the overlay's; the implementer's role file says medium
OVERLAY = f"---\n# a deeper think on this box\nthinking: {THINKING}\n---\n"
REC = HERE / "recordings" / "qa-role-overlay"
CASE = "skill-triggers/impl-commit-near-show-last"
# The recordings' own model and the implementer role file's thinking at their kit commit, as run.
REC_MODEL, REC_DEFAULT = "anthropic/claude-opus-5-5", "medium"
ON, OFF = "20261216T172631Z-ca8d35", "20261216T172703Z-a13622"
SHAPER = "shaper"
SHAPER_MODEL = "anthropic/claude-sonnet-5-5"  # the overlay's; the shaper's role file names another
SHAPER_OVERLAY = f"---\n# a lighter shaper on this box\nmodel: {SHAPER_MODEL}\n---\n"
REFUSED = "openai/gpt-0-unlisted"  # a model the allowed list lacks: pi-role refuses the overlay
REFUSED_OVERLAY = f"---\nmodel: {REFUSED}\n---\n"
OTHER_MODEL = "anthropic/claude-sonnet-5-5"  # a model-only overlay's, for a stored run's record
assert OTHER_MODEL != REC_MODEL, "the model-only run needs a model other than the recordings'"


def role_file(role: str) -> tuple[str, str]:
    """ROLE's model (provider/id) and thinking level, from this kit's role file."""
    text = (ROOT / "agents" / f"{role}.md").read_text()
    model = re.findall(r"^model: *(\S+)$", text, re.MULTILINE)[0]
    return model, re.findall(r"^thinking: *(\S+)$", text, re.MULTILINE)[0]


def eval_records(s: Scratch) -> None:
    q = Qa(s)
    model, own = role_file(ROLE)
    assert own != THINKING, f"the fixture needs the role file's thinking ({own}) to differ"
    (s.bin / "pi").unlink()  # the Qa world's Pi stand-in: real Pi runs the role
    real_pi()
    s.env |= PI_ENV | {"PI_CODING_AGENT_DIR": str(s.home / ".pi" / "agent")}
    f = s.root / "config" / "octo-feather" / "agents" / f"{ROLE}.md"
    f.parent.mkdir(parents=True)
    f.write_text(OVERLAY)
    s.env["XDG_CONFIG_HOME"] = str(s.root / "config")
    e = s.root / "ov"
    q.fixture_fx(e)
    suite(e, "ov", "an implementer case under a role overlay", 5, 300)
    cases(e / "ov", [(ic("overlaid", "Say done."), [{"fact": "skill_not_read", "skill": "tdd"}])])
    log = s.root / "requests.jsonl"
    srv = provider(s, ROOT, log, ROLE)
    try:
        out = q.run(0, kit("octo-feather-qa"), "--evals", str(e), "--suite", "ov")
    finally:
        srv.kill()
        srv.wait()
    sys.stdout.write(out + "\n")
    req = first_request(log, "eval")
    sys.stdout.write(f"first request: model {req.model}, thinking {req.thinking}\n")
    assert req.thinking == THINKING, f"the sandboxed launch did not apply {f}: {req.thinking!r}"
    d = q.last() / "ov" / "overlaid"
    res = json.loads((d / "result.json").read_text())
    inp = json.loads((d / "input.json").read_text())
    shown = {k: res.get(k) for k in ("verdict", "model", "thinking", "role_overlay")}
    sys.stdout.write(f"result.json: {json.dumps(shown)}\n")
    assert res["verdict"] == "PASS", res
    assert (res["model"], res["thinking"]) == (model, THINKING), res
    assert res["role_overlay"] == {"file": str(f), "sets": {"thinking": THINKING}}, res
    assert inp["role_default"] == {"model": model, "thinking": own}, inp


def shaper_box(s: Scratch, q: Qa, overlay: str = SHAPER_OVERLAY) -> tuple[Path, Path]:
    """S as eval_default's box: real Pi, the shaper overlay OVERLAY under the scratch HOME's
    .config, as a box's ~/.config (the sandbox shows HOME's dot dirs, so the sandboxed launch would
    read it unless the run withholds it), and suite df's one shaper case, graded on a skill fact
    (its plan asks the launcher which skills the launch offers); the overlay file and the evals
    dir."""
    (s.bin / "pi").unlink()  # the Qa world's Pi stand-in: real Pi runs the role
    real_pi()
    s.env |= PI_ENV | {"PI_CODING_AGENT_DIR": str(s.home / ".pi" / "agent")}
    f = s.home / ".config" / "octo-feather" / "agents" / f"{SHAPER}.md"
    f.parent.mkdir(parents=True)
    f.write_text(overlay)
    s.env["XDG_CONFIG_HOME"] = str(s.home / ".config")
    e = s.root / "df"
    q.fixture_fx(e)
    suite(e, "df", "a shaper case run to prove its role file's default", 5, 300)
    sc: dict[str, object] = {"id": "default", "role": SHAPER, "fixture": "fx", "task": "Say done."}
    cases(e / "df", [(sc, [{"fact": "skill_not_read", "skill": "tdd"}])])
    return f, e


def box_overlay(s: Scratch, f: Path, when: str) -> None:
    """The box's shaper overlay F in place, byte for byte, and a launch outside the run, `pi-role
    --show shaper`, saying its model and file."""
    assert f.read_bytes() == SHAPER_OVERLAY.encode(), f"{when}: {f} moved or changed"
    shown = s.run([kit("pi-role"), "--show", SHAPER])
    sys.stdout.write(f"{when}: pi-role --show {SHAPER}: {shown.err}\n")
    assert re.search(rf"^model: {re.escape(SHAPER_MODEL)}$", shown.out, re.MULTILINE), shown
    assert f"model {SHAPER_MODEL} from role overlay {f} " in shown.err, shown.err


def eval_default(s: Scratch) -> None:
    q = Qa(s)
    model, thinking = role_file(SHAPER)
    assert model != SHAPER_MODEL, f"the fixture needs the overlay's model to differ from {model}"
    f, e = shaper_box(s, q)
    log, hold = s.root / "requests.jsonl", s.root / "answer"
    # the provider holds its answer until HOLD exists: the run's role is mid-request, so live,
    # through the probe
    srv = provider(s, ROOT, log, SHAPER, ("--hold", str(hold)))
    cmd = [kit("octo-feather-qa"), "--evals", str(e), "--suite", "df", "--role-default"]
    try:
        p = subprocess.Popen(
            cmd, cwd=s.root, env=s.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        t0 = time.monotonic()
        while not (log.exists() and log.read_text()):
            assert p.poll() is None, "the run ended before its role's first request"
            assert time.monotonic() - t0 < 240, "the run never reached the provider"
            time.sleep(0.2)
        box_overlay(s, f, "during the run")
        assert p.poll() is None, "the run ended before the probe was done"
        hold.touch()
        out, _ = p.communicate(timeout=240)
    finally:
        hold.touch()
        srv.kill()
        srv.wait()
    sys.stdout.write(out + "\n")
    assert p.returncode == 0, out
    (head,) = [x for x in out.splitlines() if x.startswith("qa: run ")]
    assert "; role default: each role launched with no box role overlay" in head, out
    req = first_request(log, "eval")
    sys.stdout.write(f"first request: model {req.model}, thinking {req.thinking}\n")
    assert (req.model, req.thinking) == (model.partition("/")[2], thinking), req
    box_overlay(s, f, "after the run")
    d = q.last() / "df" / "default"
    res = json.loads((d / "result.json").read_text())
    inp = json.loads((d / "input.json").read_text())
    shown = {k: res.get(k) for k in ("verdict", "model", "thinking", "role_overlay", "role_mode")}
    sys.stdout.write(f"result.json: {json.dumps(shown)}\n")
    assert shown == {
        "verdict": "PASS",
        "model": model,
        "thinking": thinking,
        "role_overlay": None,
        "role_mode": "default",
    }, res
    assert (inp["role_overlay"], inp["role_mode"]) == (None, "default"), inp
    assert inp["role_default"] == {"model": model, "thinking": thinking}, inp


def eval_default_refused(s: Scratch) -> None:
    q = Qa(s)
    model, thinking = role_file(SHAPER)
    f, e = shaper_box(s, q, REFUSED_OVERLAY)
    qa = [kit("octo-feather-qa"), "--evals", str(e), "--suite", "df"]
    out = q.run(1, *qa)  # on the box: its overlay refused, the case not run
    sys.stdout.write(out + "\n")
    assert str(f) in q.line("FAIL", "default", "df"), out
    log = s.root / "requests.jsonl"
    srv = provider(s, ROOT, log, SHAPER)
    try:
        out = q.run(0, *qa, "--role-default")
    finally:
        srv.kill()
        srv.wait()
    sys.stdout.write(out + "\n")
    req = first_request(log, "eval")
    assert (req.model, req.thinking) == (model.partition("/")[2], thinking), req
    res = json.loads((q.last() / "df" / "default" / "result.json").read_text())
    got = {k: res.get(k) for k in ("verdict", "model", "role_overlay", "role_mode")}
    assert got == {"verdict": "PASS", "model": model, "role_overlay": None, "role_mode": "default"}
    assert f.read_text() == REFUSED_OVERLAY, f"{f} moved or changed"


def level_checked(s: Scratch) -> None:
    q = Qa(s)
    e = s.root / "lv"
    q.fixture_fx(e)
    suite(e, "lv", "Pi's recorded thinking level checked", 5, 60)
    no_tdd: list[object] = [{"fact": "skill_not_read", "skill": "tdd"}]
    cs = [(ic("known", 'Say done. STUB-THINKING:"high"'), no_tdd)]
    cs += [(ic("unknown", 'Say done. STUB-THINKING:{"level":"high"}'), no_tdd)]
    cases(e / "lv", cs)
    out = q.run(1, kit("octo-feather-qa"), "--evals", str(e), "--suite", "lv")
    sys.stdout.write(out + "\n")
    got = {
        c: json.loads((q.last() / "lv" / c / "result.json").read_text())
        for c in ("known", "unknown")
    }
    assert (got["known"]["verdict"], got["known"]["thinking"]) == ("PASS", "high"), got["known"]
    assert (got["unknown"]["verdict"], got["unknown"]["thinking"]) == ("FAIL", None), got
    said = 'thinkingLevel {"level": "high"} is no level Pi knows'
    assert said in "; ".join(got["unknown"]["deciding"]), got["unknown"]
    assert said in q.line("FAIL", "unknown", "lv"), out


def verdict_names(s: Scratch) -> None:
    qa = s.root / "qa"
    shutil.copytree(REC, qa)
    s.env["OCTO_FEATHER_QA_DIR"] = str(qa)
    stored = json.loads((qa / ON / CASE / "result.json").read_text())
    sha, overlay = stored["kit_sha"], stored["role_overlay"]["file"]
    r = s.root / "kit"
    s.run(["git", "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(r)])
    s.git(r, "checkout", "-q", "--detach", sha)
    lines: dict[str, str] = {}
    for run, word, code in ((ON, "INSUFFICIENT", 77), (OFF, "PASS", 0)):
        out = s.run([kit("octo-feather-qa"), "--verdict", f"{run}/{CASE}"], cwd=r, want=code).out
        sys.stdout.write(out + "\n")
        (lines[run],) = [x for x in out.splitlines() if x.startswith(f"{word} {CASE}: ")]
    head = s.git(r, "rev-parse", "HEAD")[:12]
    want = (
        f"; fresh at HEAD {head}; ran {REC_MODEL} thinking {THINKING}, off its role file's "
        f"default (thinking {REC_DEFAULT}) by role overlay {overlay}"
    )
    assert want in lines[ON], lines[ON]
    assert lines[OFF].endswith(f"; fresh at HEAD {head}"), lines[OFF]


def not_default_proof(s: Scratch) -> None:
    qa = s.root / "qa"
    shutil.copytree(REC, qa)
    s.env["OCTO_FEATHER_QA_DIR"] = str(qa)
    stored = json.loads((qa / ON / CASE / "result.json").read_text())
    sha, overlay = stored["kit_sha"], stored["role_overlay"]["file"]
    r = s.root / "kit"
    s.run(["git", "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(r)])
    s.git(r, "checkout", "-q", "--detach", sha)
    head = s.git(r, "rev-parse", "HEAD")[:12]
    off = (
        f"ran {REC_MODEL} thinking {THINKING}, off its role file's default (thinking "
        f"{REC_DEFAULT}) by role overlay {overlay}"
    )
    unproven = (
        f"did not prove its role file's default: made under role overlay {overlay}, which set "
        f"thinking {THINKING}"
    )
    q = kit("octo-feather-qa")
    for pins in ([f"{ON}/{CASE}"], [f"{ON}/{CASE}", f"{OFF}/{CASE}"]):
        got = s.run([q, "--verdict", *pins], cwd=r, want=77)
        sys.stdout.write(f"{got.out}\n{got.err}\n")
        on, *rest = got.out.splitlines()
        assert on.startswith(f"INSUFFICIENT {CASE}: stored PASS, run {ON}, "), on
        assert on.endswith(f"; fresh at HEAD {head}; {off}; {unproven}"), on
        assert got.err.splitlines()[-1].startswith("octo-feather-qa: insufficient evidence: ")
        assert f"{ON}/{CASE}: run {ON} {CASE}/.: {unproven}" in got.err, got.err
        assert f"{OFF}/{CASE}" not in got.err.splitlines()[-1], got.err
        if rest:
            assert len(rest) == 1, rest
            assert rest[0].startswith(f"PASS {CASE}: "), rest
            assert rest[0].endswith(f"; fresh at HEAD {head}"), rest
        js = s.run([q, "--verdict", "--json", *pins], cwd=r, want=77)
        recs = json.loads(js.out)
        sys.stdout.write(js.out + "\n")
        assert recs[0]["verdict"] == "INSUFFICIENT", recs[0]
        assert recs[0]["insufficient"] == [f"run {ON} {CASE}/.: {unproven}"], recs[0]
        assert recs[0]["ran"][0]["off_default"] == {"thinking": REC_DEFAULT}, recs[0]
        if rest:
            assert (recs[1]["verdict"], recs[1]["insufficient"]) == ("PASS", []), recs[1]
    model_only(s, qa, r, head)


def model_only(s: Scratch, qa: Path, r: Path, head: str) -> None:
    """not_default_proof's model-only run: OFF's stored record as a box whose implementer overlay
    set only the model records it (role_overlay {file, sets: {model}}, the run's model that one,
    its thinking the role file's), under its own run id, judged in R, the kit clone at HEAD."""
    rid = f"{OFF[:-6]}m0de11"
    shutil.copytree(qa / OFF, qa / rid)
    file = str(s.root / "box" / "octo-feather" / "agents" / f"{ROLE}.md")
    ov: dict[str, object] = {"file": file, "sets": {"model": OTHER_MODEL}}
    ran: dict[str, object] = {"role_overlay": ov, "model": OTHER_MODEL}
    for n, add in (("input.json", {"role_overlay": ov}), ("result.json", ran)):
        f = qa / rid / CASE / n
        rec = cast("dict[str, object]", json.loads(f.read_text())) | add
        if isinstance(runs := rec.get("runs"), list):
            rec["runs"] = [cast("dict[str, object]", x) | ran for x in cast("list[object]", runs)]
        f.write_text(json.dumps(rec))
    unproven = (
        f"did not prove its role file's default: made under role overlay {file}, which set "
        f"model {OTHER_MODEL}"
    )
    q, pin = kit("octo-feather-qa"), f"{rid}/{CASE}"
    got = s.run([q, "--verdict", pin], cwd=r, want=77)
    sys.stdout.write(f"{got.out}\n{got.err}\n")
    assert got.out.startswith(f"INSUFFICIENT {CASE}: stored PASS, run {rid}, "), got.out
    off = f"off its role file's default (model {REC_MODEL}) by role overlay {file}"
    assert got.out.endswith(
        f"; fresh at HEAD {head}; ran {OTHER_MODEL} thinking {REC_DEFAULT}, {off}; {unproven}"
    ), got.out
    assert f"{pin}: run {rid} {CASE}/.: {unproven}" in got.err.splitlines()[-1], got.err
    js = json.loads(s.run([q, "--verdict", "--json", pin], cwd=r, want=77).out)
    assert js[0]["insufficient"] == [f"run {rid} {CASE}/.: {unproven}"], js


if __name__ == "__main__":
    main(
        eval_records,
        eval_default,
        eval_default_refused,
        level_checked,
        verdict_names,
        not_default_proof,
    )
