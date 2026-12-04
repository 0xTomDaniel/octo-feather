"""The scenarios of tests/gate/kit/test_qa_analyst.py, this file their command (testkit.main), each
run through `case` (tests/gate/kit/conftest.py) so a claims gate captures it (quality spec
#qc-capture): the deterministic analysis (spec quality#acceptance-qa-analyst; rules:
octo-feather-qa --help, Analysis) at the grading module's `analysis` (scripts/eval_grading.py, its
docstring; ticket #1090): each scenario produces the an suite's runs on the kit copy's two kits as
the command does (testkit/qa_box.py: Qa.evaluation, Qa.kits; c1 the implementer not listing tdd,
c2 the head), stored by the module's writers alone, and asserts the flags with the literals the
command items it replaced asserted (parity case retired: fd4a3ffe, evidence/gh1343/faults.md,
qa-analyst); and scripts/octo-feather-qa --analyze's usage exits."""

from __future__ import annotations

from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main
from testkit.qa_box import NO_PULL, Evaluation, Qa

# isort: split
# after testkit, whose import puts scripts/ on sys.path for this file run as its command
from eval_grading import analysis

if TYPE_CHECKING:
    from eval_grading import Result

HEAD = "qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):"
# The analysis of same and costly, one --baseline run each at STATED: same non-discriminating,
# costly a cost tradeoff in time and tokens (its stub's 3 more messages on c2).
COMPARED = [
    HEAD,
    "  non-discriminating case an/same: every run on both kits passed",
    (
        "  cost tradeoff an/costly: pass rate 1.00 on both kits; time mean 10.0 to 20.0;"
        " tokens mean 220.0 to 550.0"
    ),
]
# Each case's time mean on each kit, as the runs record it (record's seconds): baseline, current.
STATED = {"same": (10.0, 10.0), "costly": (10.0, 20.0)}


def compared(q: Qa, *ids: str, runs: int, stated: bool = False) -> Evaluation:
    """The an suite's cases IDS run RUNS times each, c1 the baseline beside c2; each run's
    seconds STATED's when STATED."""
    k = q.kits()
    configs = [k.c1._replace(name="baseline"), k.c2._replace(name="current", ref=None)]

    def secs(c: str, cfg: str, _k: int) -> float:
        return STATED[c][cfg == "current"]

    return q.evaluation(q.an(), ids, runs=runs, configs=configs, secs=secs if stated else None)


def flags(ev: Evaluation) -> tuple[Result, list[str]]:
    """The analysis of EV's cases (each combine's result)."""
    return analysis(ev.cases)


def comparison(s: Scratch) -> None:
    """--baseline, one run each of same and costly, each run's time stated: same
    non-discriminating, costly a cost tradeoff in time and tokens (its stub's 3 more messages on
    c2: 220 to 550 tokens)."""
    q = Qa(s)
    ev = compared(q, "same", "costly", runs=1, stated=True)
    a, got = flags(ev)
    assert got == COMPARED, got
    assert a["threshold"] == 0.5, a
    assert a["non_discriminating_facts"] == a["high_variance"] == [], a
    tokens = {x["case"]: x.get("tokens") for x in a["cost_tradeoffs"]}
    assert tokens.get("an/costly") == {"baseline": 220.0, "current": 550.0}, a
    assert tokens.get("an/same") is None, a


def variance(s: Scratch) -> None:
    """--baseline, two runs: a case passing every other run on the current kit, and never on c1,
    is high variance on that kit, and its pull fact, passing in every run, is non-discriminating."""
    q = Qa(s)
    a, got = flags(compared(q, "alt", runs=2))
    want = [
        HEAD,
        "  non-discriminating fact an/alt: skill_not_read pull: pass in every run on both kits",
        "  high variance an/alt: current kit pass rate 0.50 +/- 0.71",
    ]
    assert got == want, got
    hv = [{"case": "an/alt", "kit": "current", "pass_rate": 0.5, "stddev": 0.7071}]
    assert a["high_variance"] == hv, a
    nd = [{"case": "an/alt", "fact": NO_PULL, "status": "pass"}]
    assert a["non_discriminating_facts"] == nd, a
    assert a["non_discriminating_cases"] == a["cost_tradeoffs"] == [], a


def no_baseline(s: Scratch) -> None:
    """No baseline, two runs: high variance alone, never a comparison flag (alt's pull fact is
    non-discriminating only beside a baseline: test_variance)."""
    q = Qa(s)
    k = q.kits()
    ev = q.evaluation(q.an(), ["alt"], runs=2, configs=[k.c2._replace(ref=None)])
    _, got = flags(ev)
    assert got == [HEAD, "  high variance an/alt: pass rate 0.50 +/- 0.71"], got


def analyze_usage(s: Scratch) -> None:
    """--analyze with no readable summary.json, or with another option: exit 64."""
    q = [str(ROOT / "scripts" / "octo-feather-qa"), "--analyze"]
    err = s.run([*q, str(s.root / "nowhere")], want=64).err
    assert "no readable summary.json" in err, err
    err = s.run([*q, str(s.root), "--runs", "2"], want=64).err
    assert "--analyze takes one RUN_DIR and no other option" in err, err


if __name__ == "__main__":
    main(analyze_usage, comparison, variance, no_baseline)
