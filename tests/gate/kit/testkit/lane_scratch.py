"""Lanes whose agents hold scratch roots, as `octo-feather-scratch list` and `memory` read them
(octo-feather-scratch --help, list): a root made by the kit's own command, its agent named by Pi
session on its lane's hand-off log, as octo-feather-handoff spawn and herdr-close's park write it.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from testkit import ROOT

if TYPE_CHECKING:
    from testkit import Scratch

SCRATCH = str(ROOT / "scripts" / "octo-feather-scratch")
MIB = 1 << 20


def agent_root(  # noqa: PLR0913  (each a fact of the agent)
    s: Scratch, log: Path, session: str, pane: str, mib: int, *, parked: bool = True
) -> Path:
    """An agent's scratch root (`octo-feather-scratch agent`, then `park` when PARKED) holding
    MIB MiB, in S's factory dir; its spawn line (and parked line when PARKED) appended to hand-off
    LOG, its cwd S's dir wt-SESSION."""
    root = Path(s.run([SCRATCH, "agent", session, "--pane", pane]).out)
    (root / "copy").write_bytes(b"\1" * mib * MIB)
    if parked:
        s.run([SCRATCH, "park", session])
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a") as f:
        for kind in ("spawn", "parked") if parked else ("spawn",):
            line = {"at": "2026-12-25T00:00:00Z", "kind": kind, "name": f"implementer-{session}"}
            line |= {"role": "implementer", "pane": pane, "session": session}
            line |= {"cwd": str(s.root / f"wt-{session}")}
            f.write(json.dumps(line) + "\n")
    return root
