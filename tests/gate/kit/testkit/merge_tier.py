"""The realcase tier PRs rebuilt as a scratch repo (RealCase), shared by the merge ask's tier, its
calls, its owner's inbox and its siblings' scenarios (lane_merge_tier.py and the files importing
this module; #1257): on 0xTomDaniel/octo-feather-realcase (the standing private test repo), base
branch gh1255-1257-base (B: app.py and a status file, criteria a, b, c planned); PR #1 a lane on
gh1255-1257-tier (J changes app.py's line 1, qc's status commit H builds a and b with PR #1); PR #2
a spec PR on gh1255-1257-spec (S adds the accepted spec and its status file); PR #3 on
gh1255-1257-other (X sets app.py's line 1 otherwise). The scratch repo rebuilds those commits byte
for byte (GIT_ENV), the full gate pass recorded at J and S as the recording did; each scenario's
tape is one real merge-ask run (recordings/merge-tier-1257.json, TAPES)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import Scratch, kit

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
TAPES = Path(__file__).parent / "recordings" / "merge-tier-1257.json"
DATE = "2026-11-24T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}
BASE = "gh1255-1257-base"
STATUS = "docs/specs/demo.status.json"
# the realcase commits as pushed (each PR's headRefOid on its tape)
B = "3f40ebe2b39954920c03fdf9047532177fcbf808"
J = "0eba0fe0257ddb91c247f48729ae089b4429be31"
H = "e8bfbde9214fb295e00da7aa4994c2807513fb71"
S = "cb18ec8681b3161c6506d0c50182a9f3fbe0f13f"
X = "0cbc5ea84c17be0f88f3c18cf311b412ca9e8985"
APP = "".join(f"{i}\n" for i in range(1, 21))
INCOMPLETE = "Incomplete merge ask (it fails below; never send this tier):"
FAILED = "- failed criterion demo#acceptance-c: repair ticket #99"


def block(out: str) -> list[str]:
    """OUT's one tier block, its first line to its last (its form: octo-feather-lane --help,
    merge-ask)."""
    lines = out.splitlines()
    starts = [i for i, ln in enumerate(lines) if ln.startswith("Tier: ")]
    assert len(starts) == 1, f"not one tier block: {out}"
    i = starts[0]
    j = next(k for k in range(i, len(lines)) if lines[k].startswith("Waits for: "))
    return lines[i : j + 1]


def on_tape(s: Scratch, scenario: str) -> None:
    """S's gh answering only SCENARIO's recordings."""
    tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
    (s.gh.dir / "tape.json").write_text(json.dumps(tapes[scenario]))


def status(pr: int | None) -> str:
    """The demo status file: a and b built with PR (planned with none), c planned."""
    ab = {"status": "built", "pr": pr} if pr else {"status": "planned", "pr": None}
    crit = {
        "acceptance-a": ab,
        "acceptance-b": ab,
        "acceptance-c": {"status": "planned", "pr": None},
    }
    spec = {"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": crit}
    return json.dumps(spec) + "\n"


class RealCase:
    """The scratch repo R, the realcase commits rebuilt, checked out at H on the lane branch."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        s.prepare("merge-tier-realcase", RealCase.build)

    @staticmethod
    def build(s: Scratch) -> None:
        r = s.root / "repo"
        s.git(s.root, "init", "-q", "-b", BASE, "repo")
        for k, v in (
            ("user.email", "t@example.com"),
            ("user.name", "t"),
            ("commit.gpgsign", "false"),
        ):
            s.git(r, "config", k, v)

        def commit(msg: str, files: dict[str, str]) -> str:
            for name, text in files.items():
                (r / name).parent.mkdir(parents=True, exist_ok=True)
                (r / name).write_text(text)
            s.git(r, "add", "-A")
            s.run(["git", "-C", str(r), "commit", "-q", "-m", msg], env=GIT_ENV)
            return s.git(r, "rev-parse", "HEAD")

        def record(sha: str) -> None:
            s.git(r, "checkout", "-q", "--detach", sha)
            s.run([G, "record", "--reason", "recording", "--seconds", "1"], cwd=r)

        line1 = APP.split("\n", 1)[1]
        assert commit("base", {"app.py": APP, STATUS: status(None)}) == B, "B rebuilt"
        s.git(r, "checkout", "-q", "-b", "gh1255-1257-tier")
        assert commit("feat: x", {"app.py": "one\n" + line1}) == J, "J rebuilt"
        assert (
            commit(f"qc: built acceptance-a acceptance-b (judged {J[:12]})", {STATUS: status(1)})
            == H
        )
        s.git(r, "checkout", "-q", "--detach", B)
        spec = {"acceptance-z": {"status": "planned", "pr": None}}
        files = {
            "docs/specs/demo2.spec.html": "<p>the accepted spec</p>\n",
            "docs/specs/demo2.status.json": json.dumps(
                {"spec": "demo2.spec.html", "accepted_commit": "0123abc", "criteria": spec}
            )
            + "\n",
        }
        assert commit("spec: demo2, accepted", files) == S, "S rebuilt"
        s.git(r, "checkout", "-q", "--detach", B)
        assert commit("feat: other", {"app.py": "uno\n" + line1}) == X, "X rebuilt"
        record(J)
        record(S)
        s.git(r, "checkout", "-q", "gh1255-1257-tier")
        s.git(r, "update-ref", f"refs/remotes/origin/{BASE}", B)

    def ask(self, scenario: str, pr: int, want: int = 0) -> Ran:
        on_tape(self.s, scenario)
        st = ["--status", STATUS] if pr == 1 else []
        return self.s.run([L, "merge-ask", str(pr), *st], want=want, cwd=self.r)
