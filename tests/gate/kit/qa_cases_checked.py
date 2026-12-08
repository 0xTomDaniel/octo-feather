"""scripts/check-evals, run as a command on a scratch EVALS_DIR (ticket #1626, seam
`scripts/check-evals` recorded on it before any test), as a scenario (testkit.main).

quality #acceptance-qa-cases-checked: an eval case missing a required field, one whose task holds
one of its graded facts as data, and one whose task holds the path of a skill it is graded on are
each refused, naming the case and the field (rules: .agents/skills/eval-cases/references/schema.md,
Case and Leaks); the same suite without those defects passes.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from testkit import Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

READ = {"fact": "skill_read", "skill": "tdd"}


def _suite(s: Scratch, cases: list[dict[str, object]]) -> Path:
    """A scratch EVALS_DIR holding fixture fx and skill-trigger suite sk of CASES, each graded
    skill_read tdd."""
    e = s.root / "evals"
    (e / "fixtures" / "fx").mkdir(parents=True)
    (e / "fixtures" / "fx" / "README.md").write_text("fixture\n")
    d = e / "sk"
    (d / "reference").mkdir(parents=True)
    suite = {"suite": "sk", "kind": "skill-trigger", "description": "cases checked"}
    (d / "suite.json").write_text(json.dumps(suite))
    (d / "cases.json").write_text(json.dumps(cases))
    exp = {str(c["id"]): {"facts": [READ]} for c in cases}
    (d / "reference" / "expectations.json").write_text(json.dumps(exp))
    return e


def _case(cid: str, task: str) -> dict[str, object]:
    return {
        "id": cid,
        "role": "implementer",
        "fixture": "fx",
        "task": task,
        "should_trigger": True,
        "split": "train",
    }


def refused(s: Scratch) -> None:
    """A suite of a clean case, one missing its split, one whose task embeds its graded fact as
    JSON (its keys reordered), one whose task names .agents/skills/tdd/SKILL.md (both skill path
    forms): check-evals exits 1 naming each defect's case and field, and nothing of the clean
    case. Without the three defects the suite passes."""
    nosplit = _case("nosplit", "Add a test.")
    del nosplit["split"]
    asdata = _case("asdata", 'Add a test. Graded on {"skill": "tdd", "fact": "skill_read"}.')
    aspath = _case("aspath", "Add a test. Read .agents/skills/tdd/SKILL.md first.")
    e = _suite(s, [_case("clean", "Add a test."), nosplit, asdata, aspath])
    ran = s.run([kit("check-evals"), str(e)], want=1)
    at, hid = "check-evals: sk/cases.json case", "graded facts stay hidden"
    grade = "field task: shows the agent its grade"
    fact = '{"fact": "skill_read", "skill": "tdd"}'
    assert ran.err.splitlines() == [
        f"{at} nosplit: field split: missing",
        f"{at} asdata: {grade} (fact #1 as JSON {fact}); {hid}",
        f"{at} aspath: {grade} (skill path skills/tdd); {hid}",
        f"{at} aspath: {grade} (skill path tdd/SKILL.md); {hid}",
        "check-evals: 4 problem(s) above; fix the case (check-evals --help lists the shape)",
    ], ran
    fixed = [_case(c, "Add a test.") for c in ("clean", "nosplit", "asdata", "aspath")]
    (e / "sk" / "cases.json").write_text(json.dumps(fixed))
    ok = s.run([kit("check-evals"), str(e)])
    assert ok.out.startswith("evals: ok"), ok


if __name__ == "__main__":
    main(refused)
