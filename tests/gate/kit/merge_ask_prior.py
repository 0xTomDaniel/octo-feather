"""The scenario of tests/gate/kit/test_merge_ask_prior.py, this file its command (testkit.main):
`octo-feather-lane merge-ask` never fails for a prior criterion the lane's `just qc` failed and
lists it as a gap naming whether its tagged test or its demo failed (quality spec #qc-prior,
#acceptance-prior-gap; #1489).

The real case: kit PR #1372 replayed at its merged head as tests/gate/kit/merge_ask_reprove.py
replays it (its git and its recorded GitHub answers, unmodified), a lane that builds no criterion
and whose `just qc` passed the 7 built criteria its own commits made stale. Its qc reports at
the judged head (written here, as qc writes them: octo-feather-qc --help, Report) also hold three
prior criteria of the quality spec it names (--status) judged beside them, each marked prior:
one passed (its tagged test), one failed (its tagged test), one failed (its demo), and one with
insufficient evidence.

- prior_gap: the demo, `merge-ask 1372 --status docs/specs/quality.status.json`, passes; it
  lists the pass under `Prior proved`, both fails under `Prior gaps`, each naming its tagged test
  or its demo and its qc report, and the insufficient one under `Prior unproved`.
"""

from __future__ import annotations

import json

from merge_ask_reprove import HEAD, STALE, ask, replay
from testkit import Scratch, main

PROVED = "quality#acceptance-qc-advisory"
GAPS = {"quality#acceptance-qc-capture": "tagged test", "quality#acceptance-qc-fallback": "demo"}
SHORT = "quality#acceptance-qc-capture-browser"


def result(cid: str, verdict: str, proof: str) -> dict[str, object]:
    """A prior criterion's result as qc reports it, at the replayed head."""
    decision = {"tagged test": "tagged test assertions", "demo": "demo checks"}[proof]
    out: dict[str, object] = {
        "id": cid.split("#", 1)[1],
        "verdict": verdict,
        "evidence": "complete",
        "decision": decision,
        "record": f"rec-{cid.split('#', 1)[1]}",
        "head": HEAD,
        "prior": True,
        "proof": proof,
    }
    if verdict == "insufficient evidence":
        out |= {"evidence": "incomplete", "missing": ["no claims gate record"]}
    return out


def prior_gap(s: Scratch) -> None:
    """PR #1372, its stale set proved again and prior criteria judged beside it: the ask passes,
    listing the proved, the gaps (test or demo) and the unproved."""
    r = replay(s)
    prior = [
        result(PROVED, "pass", "tagged test"),
        *(result(c, "fail", k) for c, k in GAPS.items()),
        result(SHORT, "insufficient evidence", "tagged test"),
    ]
    for n, (spec, ids) in enumerate(sorted(STALE.items())):
        results: list[dict[str, object]] = [
            {
                "id": f"acceptance-{a}",
                "verdict": "pass",
                "evidence": "complete",
                "decision": "the demo's checks",
                "record": f"rec-{a}",
                "head": HEAD,
            }
            for a in ids
        ]
        results += prior if spec == "quality" else []
        report = {"head": HEAD, "ids": [x["id"] for x in results], "spec": spec, "results": results}
        (s.root / "qc" / f"{HEAD}-20261203T00000{n}Z-r{n}.json").write_text(json.dumps(report))
    name = f"{HEAD}-20261203T000001Z-r1.json"
    out = ask(s, r, want=0).out.splitlines()

    def block(title: str) -> list[str]:
        i = next((k for k, x in enumerate(out) if x.startswith(title)), None)
        assert i is not None, f"no {title} block: {out}"
        n = next((k for k, x in enumerate(out[i + 1 :]) if not x.startswith("- ")), len(out))
        return out[i + 1 : i + 1 + n]

    gaps = block("Prior gaps")
    for cid, kind in GAPS.items():
        assert f"- {cid}: its {kind} failed (qc report {name})" in gaps, gaps
    assert any(x.startswith(f"- {PROVED}: pass (tagged test") for x in block("Prior proved")), out
    assert any(
        x.startswith(f"- {SHORT}: insufficient evidence") for x in block("Prior unproved")
    ), out


if __name__ == "__main__":
    main(prior_gap)
