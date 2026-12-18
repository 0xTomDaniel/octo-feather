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
its model and thinking and says it was off its role file's default, by its overlay; OFF's line is
the verdict line alone, nothing after its freshness."""

from __future__ import annotations

import json
import re
import shutil
import sys

from tab_headless_same import PI_ENV, provider
from testkit import HERE, ROOT, Scratch, kit, main, real_pi
from testkit.edge import first_request
from testkit.qa_box import Qa, cases, ic, suite

ROLE = "implementer"
THINKING = "high"  # the overlay's; the implementer's role file says medium
OVERLAY = f"---\n# a deeper think on this box\nthinking: {THINKING}\n---\n"
REC = HERE / "recordings" / "qa-role-overlay"
CASE = "skill-triggers/impl-commit-near-show-last"
# The recordings' own model and the implementer role file's thinking at their kit commit, as run.
REC_MODEL, REC_DEFAULT = "anthropic/claude-opus-5-5", "medium"
ON, OFF = "20261216T172631Z-ca8d35", "20261216T172703Z-a13622"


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
    for run in (ON, OFF):
        out = s.run([kit("octo-feather-qa"), "--verdict", f"{run}/{CASE}"], cwd=r).out
        sys.stdout.write(out + "\n")
        (lines[run],) = [x for x in out.splitlines() if x.startswith(f"PASS {CASE}: ")]
    head = s.git(r, "rev-parse", "HEAD")[:12]
    want = (
        f"; fresh at HEAD {head}; ran {REC_MODEL} thinking {THINKING}, off its role file's "
        f"default (thinking {REC_DEFAULT}) by role overlay {overlay}"
    )
    assert lines[ON].endswith(want), lines[ON]
    assert lines[OFF].endswith(f"; fresh at HEAD {head}"), lines[OFF]


if __name__ == "__main__":
    main(eval_records, level_checked, verdict_names)
