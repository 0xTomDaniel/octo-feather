"""The scenario of tests/gate/kit/test_qa_long_path.py, this file its command (testkit.main), run
through `case` (tests/gate/kit/conftest.py) so a claims gate captures it (quality spec
#qc-capture): a kit checkout at a path over 75 characters runs its own scripts/octo-feather-qa on
the rt suite's loads case (testkit/qa_box.py: Qa.rt, rt_cases), and each skill load's evidence
still names the file read (ticket #1529, orig #1403: the evidence kept a tool call's first 120
characters, cutting the file's name at a long kit path)."""

from __future__ import annotations

import shutil

from testkit import Scratch, main
from testkit import qa_box as data
from testkit.qa_box import Qa, build_kit

LONG = 75  # the kit path length past which #1403's evidence lost the file's name


def loads_long_kit(s: Scratch) -> None:
    """The kit copy (build_kit) moved to a path over LONG characters, its own octo-feather-qa run
    on rt/loads: PASS, its deciding facts naming each SKILL.md read (rt's loads want)."""
    q = Qa(s)
    q.rt()
    s.prepare("qa-kit", build_kit)
    k = s.home / "src" / "kit"
    long_kit = s.root / "a-kit-checkout-at-a-path-over-seventy-five-chars" / "octo-feather"
    long_kit.parent.mkdir()
    shutil.move(k, long_kit)
    assert len(str(long_kit)) > LONG, long_kit
    qa = str(long_kit / "scripts" / "octo-feather-qa")
    q.run(0, qa, "--evals", str(q.t / "rt"), "--case", "loads")
    q.check([w for w in data.rt() if w.line == "PASS rt/loads"])


if __name__ == "__main__":
    main(loads_long_kit)
