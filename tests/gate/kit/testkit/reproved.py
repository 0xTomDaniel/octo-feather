"""Proved again: for a kit item replaying a real lane head whose own commits made built criteria
stale (quality spec #qc-reprove) but whose subject is another rule of the merge ask, the qc
report a lane's `just qc` leaves at that head passing each of them, so the ask is judged on its
subject alone (#1422). Which criteria: the kit's own `octo-feather-qc --stale` at the head."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from testkit import kit

if TYPE_CHECKING:
    from pathlib import Path

    from testkit import Scratch


def proved_again(s: Scratch, repo: Path, qc_dir: Path, judged: str = "HEAD") -> list[str]:
    """One qc report per spec in QC_DIR at the JUDGED head of REPO (default its HEAD), a pass for
    each criterion `octo-feather-qc --stale` names at REPO's HEAD (the report's form:
    octo-feather-qc --help, Report); the criteria, sorted."""
    head = s.git(repo, "rev-parse", judged)
    cids = sorted(s.run([kit("octo-feather-qc"), "--stale"], cwd=repo).out.split())
    by: dict[str, list[str]] = {}
    for cid in cids:
        spec, anchor = cid.split("#", 1)
        by.setdefault(spec, []).append(anchor)
    qc_dir.mkdir(parents=True, exist_ok=True)
    for n, (spec, ids) in enumerate(sorted(by.items())):
        results = [
            {
                "id": i,
                "verdict": "pass",
                "evidence": "complete",
                "decision": "proved again",
                "record": f"proved-again-{i}",
                "head": head,
            }
            for i in ids
        ]
        report = {"head": head, "ids": ids, "spec": spec, "results": results}
        (qc_dir / f"{head}-20261203T00000{n}Z-again{n}.json").write_text(json.dumps(report))
    return cids
