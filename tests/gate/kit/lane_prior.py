"""The scenarios of tests/gate/kit/test_lane_prior.py (its items), this file their command
(testkit.main): `octo-feather-lane digest` and `octo-feather-lane report` show each spec's count
of prior criteria on the default branch (issue 1491; issue-lifecycle #gates-digest,
#spec-status-prior, #acceptance-digest-prior-count; comms #report-prior, #report-facts,
#acceptance-report-prior-count; what each prints: `octo-feather-lane --help`, digest, report).

Offline, the testkit's gh answering only real gh's recorded answers: the realcase's default branch
after its PR #78 (merge f3a4a1acbedc, 2026-12-06), which added two throwaway specs with prior
rows, gh1491-prior-a (2 prior, 1 planned) and gh1491-prior-b (1 prior, 1 planned), beside four
specs with none (testkit/recordings/realcase-prior-1491.json: the docs/specs listing and each
status file); the day 2026-11-28's merges (lane-digest-1339.json, as tests/gate/kit/lane_digest.py).

  digest_prior_count  `digest 2026-11-28 --repo <realcase>`: after the day's block, the prior
           block names gh1491-prior-a 2 and gh1491-prior-b 1, by name, the four specs with none
           left out, then `total: 3 prior in 2 of 6 specs`; nothing calls them owed or proven but
           the head's own `neither owed nor proven`; the sha256 line last; gh asked only the
           recorded reads, the day's then the prior's.
  report_prior_count  one open lane on the realcase, no PR: the report's prior block for it names
           the two specs and their counts, the total, `unread: none`. The listing unrecorded
           (GitHub unread): its prior line names GitHub unread with why, the lane still printed,
           the last line names it (comms #report-facts).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from lane_report import brake_env
from testkit import kit, main
from testkit.realcase import REALCASE, recordings

if TYPE_CHECKING:
    from testkit import Scratch

DAY, PRIOR = "lane-digest-1339", "realcase-prior-1491"
LISTING = f"api repos/{REALCASE}/contents/docs/specs --jq "  # its request, gh's jq after it
HEAD = f"Prior criteria on the default branch ({REALCASE}, docs/specs/*.status.json; neither owed nor proven):"  # noqa: E501
REPORT_HEAD = (
    f"prior {REALCASE}: each spec's prior criteria on its default branch "
    "(docs/specs/*.status.json; neither owed nor proven)"
)
COUNTS = ["  gh1491-prior-a: 2 prior", "  gh1491-prior-b: 1 prior"]
TOTAL = "  total: 3 prior in 2 of 6 specs"


def block(out: str, head: str) -> list[str]:
    """HEAD's line and the indented lines after it in OUT."""
    ls = out.split("\n")
    i = ls.index(head)
    j = next((k for k in range(i + 1, len(ls)) if not ls[k].startswith("  ")), len(ls))
    return ls[i:j]


def owed(out: str) -> bool:
    """Whether OUT calls anything owed or proven, beyond the head's `neither owed nor proven`."""
    rest = out.replace("neither owed nor proven", "")
    return "owed" in rest or "proven" in rest


def digest_prior_count(s: Scratch) -> None:
    """issue-lifecycle#acceptance-digest-prior-count (the module docstring)."""
    s.env["XDG_STATE_HOME"] = str(s.root / "xdg")
    tape = recordings(DAY) + recordings(PRIOR)
    s.gh.store("tape.json", tape)
    out = s.run([kit("octo-feather-lane"), "digest", "2026-11-28", "--repo", REALCASE]).out
    assert block(out, HEAD) == [HEAD, *COUNTS, TOTAL], out
    assert out.startswith(f"Merge digest 2026-11-28 ({REALCASE}, "), out
    paras = out.split("\n\n")
    assert paras[-3] == "\n".join([HEAD, *COUNTS, TOTAL]), f"the prior block: {out}"
    assert paras[-1].startswith("sha256 "), out
    assert not owed(out), out
    assert s.gh.log() == [str(x["request"]) for x in tape], s.gh.log()


def report_prior_count(s: Scratch) -> None:
    """comms#acceptance-report-prior-count (the module docstring)."""
    s.env |= brake_env(s)
    state = s.root / "xdg" / "octo-feather"
    (state / "lanes").mkdir(parents=True)
    (state / "lanes" / "lane-p.toml").write_text(
        f'supervisor = "w1:p1"\nrepository = "{REALCASE}"\nissue = "gh1"\ngoal = "g"\n'
        'started_at = "2026-11-20T08:00:00Z"\nwaiting_on = ""\n'
    )
    herdr = s.root / "herdr"
    herdr.mkdir()
    (herdr / "agents.json").write_text("{}")
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "FAKE_HERDR": str(herdr)}
    s.env.pop("HERDR_SESSION", None)
    s.gh.store("tape.json", recordings(PRIOR))
    out = s.run([kit("octo-feather-lane"), "report"]).out
    assert block(out, REPORT_HEAD) == [REPORT_HEAD, *COUNTS, TOTAL], out
    assert out.split("\n")[-1] == "unread: usage", out  # no route: brake_env
    assert not owed(out), out

    s.gh.store(
        "tape.json", [r for r in recordings(PRIOR) if not str(r["request"]).startswith(LISTING)]
    )
    (s.gh.dir / "log").write_text("")  # a fresh call count: the tape replays from its first call
    out = s.run([kit("octo-feather-lane"), "report"]).out
    line = f"prior {REALCASE}: unread: GitHub: gh {LISTING}failed (fake gh: no recording"
    assert any(x.startswith(line) for x in out.split("\n")), out
    assert f"lane lane-p: issue gh1 {REALCASE}" in out, out
    assert out.split("\n")[-1] == f"unread: usage, GitHub ({REALCASE} prior)", out


if __name__ == "__main__":
    main(digest_prior_count, report_prior_count)
