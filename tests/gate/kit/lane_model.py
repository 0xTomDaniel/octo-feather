"""The scenario of tests/gate/kit/test_lane_model.py (its item), this file its command
(testkit.main): `octo-feather-lane digest` shows each role's count of criteria stale by model on
the default branch (issue 1866; issue-lifecycle #gates-digest, #spec-status-model,
#acceptance-digest-stale-model-count; what it prints: `octo-feather-lane --help`, digest).

Offline, the testkit's gh answering only real gh's recorded answers: the realcase's default branch
after its PR #125 (merge e46a5e249a16, 2026-12-23), which added the throwaway spec
gh1866-stale-model, two built rows stale by model, one for implementer and reviewer, one for
implementer, beside six specs with none (testkit/recordings/realcase-model-1866.json); the day
2026-11-28's merges (lane-digest-1339.json, as tests/gate/kit/lane_digest.py).

  digest_model_count  `digest 2026-11-28 --repo <realcase>`: after the prior block, the stale by
           model block names implementer 2 and reviewer 1, by name; the sha256 line last; gh asked
           only the recorded reads. Over the default branch before PR #125
           (realcase-prior-1491.json), no role holds one: the block shows none.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from lane_prior import DAY, PRIOR, block
from testkit import kit, main
from testkit.realcase import REALCASE, recordings

if TYPE_CHECKING:
    from testkit import Scratch

MODEL = "realcase-model-1866"
HEAD = f"Criteria stale by model on the default branch ({REALCASE}, docs/specs/*.status.json):"


def digest(s: Scratch, tape: str) -> str:
    """The digest of 2026-11-28 over TAPE's default branch; gh asked only the recorded reads."""
    s.env["XDG_STATE_HOME"] = str(s.root / "xdg")
    calls = recordings(DAY) + recordings(tape)
    s.gh.store("tape.json", calls)
    (s.gh.dir / "log").write_text("")  # a fresh call count: the tape replays from its first call
    out = s.run([kit("octo-feather-lane"), "digest", "2026-11-28", "--repo", REALCASE]).out
    assert s.gh.log() == [str(x["request"]) for x in calls], s.gh.log()
    return out


def digest_model_count(s: Scratch) -> None:
    """issue-lifecycle#acceptance-digest-stale-model-count (the module docstring)."""
    out = digest(s, MODEL)
    want = [HEAD, "  implementer: 2 stale by model", "  reviewer: 1 stale by model"]
    assert block(out, HEAD) == want, out
    paras = out.split("\n\n")
    assert paras[-2] == "\n".join(want), f"the text's last block: {out}"
    assert paras[-3].startswith("Prior criteria on the default branch"), out
    assert paras[-1].startswith("sha256 "), out

    out = digest(s, PRIOR)
    assert block(out, HEAD) == [HEAD, "  none"], out


if __name__ == "__main__":
    main(digest_model_count)
