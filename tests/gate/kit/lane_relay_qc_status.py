"""The scenario of tests/gate/kit/test_lane_relay_qc_status.py (its item), this file its command
(testkit.main): `octo-feather-lane relay` carries the director's relay from its approved head
across a clean merge of main and qc's status-only commit, its proof naming each, and refuses a
status-file-only commit whose message is not qc's line, and a qc-message commit that changes
another path too, naming it, nothing recorded (spec issue-lifecycle #gates-merge-guard,
#acceptance-merge-guard-qc-status; the rule: `octo-feather-lane --help`, relay), offline: the
testkit's gh answers only real gh's recorded answers, unmodified
(testkit/recordings/relay-qc-status-1466.json, one group per head, recorded by
testkit/capture.py from testkit/scenarios/relay-qc-status-1466-*.json).

The real case (#1466), on 0xTomDaniel/octo-feather-realcase (public, throwaway content): base
branch BASE (B: app.py, notes.txt and the status file STATUS; then B2, main's change to
notes.txt), PR #63 on gh1458-1466-lane (closed, both branches deleted once recorded): the
lane's code J, qc's status commit H (the approved head), M a clean merge of B2, qc's
status-only commit Q; then S after Q, a commit changing only
the status file under another message; then, force-pushed, X after Q instead, qc's message on a
commit changing app.py too. Each group is the PR read at one head (Q, S, X). The scratch repo
(build) rebuilds those commits byte for byte (GIT_ENV), and is the lane's checkout; the state dir
holds the lane record naming PR #63 in that repo and director.toml, each relay run from the
director's pane.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import Scratch, kit, main

if TYPE_CHECKING:
    from testkit import Ran

L = kit("octo-feather-lane")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "relay-qc-status-1466.json"
REPO = "0xTomDaniel/octo-feather-realcase"
BASE = "gh1458-1466-base"
PR = 63
DIRECTOR = "zd1:p1"
STATUS = "docs/specs/demo.status.json"
DATE = "2026-12-04T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}


def spec_status(status: str) -> str:
    return (
        '{"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": {"acceptance-a": '
        f'{{"status": "{status}", "pr": null}}}}}}\n'
    )


def qc_line(judged: str) -> str:
    return f"qc: built acceptance-a (judged {judged[:12]})"


def build(s: Scratch, r: Path) -> dict[str, str]:
    """REPO's commits rebuilt byte for byte in a new repo R (the docstring): {name: sha}."""

    def git(*args: str) -> str:
        return s.run(["git", "-C", str(r), *args], env=GIT_ENV).out

    def commit(msg: str, files: dict[str, str]) -> str:
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", msg)
        return git("rev-parse", "HEAD")

    def more(rel: str, text: str) -> str:
        return (r / rel).read_text() + text

    s.run(["git", "init", "-q", "-b", BASE, str(r)])
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git("config", k, v)
    h: dict[str, str] = {}
    app = "".join(f"{i}\n" for i in range(1, 21))
    h["b"] = commit("base", {"app.py": app, "notes.txt": "notes\n", STATUS: spec_status("planned")})
    h["b2"] = commit("main: notes", {"notes.txt": more("notes.txt", "main\n")})
    git("checkout", "-q", "-b", "gh1458-1466-lane", h["b"])
    h["j"] = commit("feat: x", {"app.py": "one\n" + app.split("\n", 1)[1]})
    h["h"] = commit(qc_line(h["j"]), {STATUS: spec_status("built")})
    git("merge", "-q", "--no-ff", "-m", f"Merge {BASE} into the lane", h["b2"])
    h["m"] = git("rev-parse", "HEAD")
    h["q"] = commit(qc_line(h["m"]), {STATUS: more(STATUS, "\n")})
    h["s"] = commit("chore: tidy status", {STATUS: more(STATUS, "\n")})
    git("checkout", "-q", "--detach", h["q"])
    h["x"] = commit(qc_line(h["q"]), {STATUS: more(STATUS, "\n"), "app.py": more("app.py", "x\n")})
    git("checkout", "-q", "gh1458-1466-lane")
    return h


class World:
    """S's lane checkout (build), origin's BASE at B2, the lane record and the director's pane."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        self.st = s.root / "xdg" / "octo-feather"
        s.env |= {"XDG_STATE_HOME": str(self.st.parent), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        self.h = build(s, self.r)
        s.git(self.r, "update-ref", f"refs/remotes/origin/{BASE}", self.h["b2"])
        (self.st / "lanes").mkdir(parents=True)
        (self.st / "lanes" / "gh1466.toml").write_text(
            f'supervisor = "zs1:p1"\nrepository = "{REPO}"\nissue = "gh1466"\npr = {PR}\n'
            'goal = "g"\nstarted_at = "2026-12-04T00:00:00Z"\n'
        )
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')

    def relay(self, want: int, at: str) -> Ran:
        """`relay PR <head AT> --approved H` from the director's pane, the lane checkout and gh's
        tape at head AT."""
        head = self.h[at]
        self.s.git(self.r, "checkout", "-q", "--detach", head)
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        self.s.gh.store("tape.json", tapes[at])
        (self.s.gh.dir / "log").write_text("")  # each tape's call count starts afresh
        args = ["relay", str(PR), head, "--approved", self.h["h"]]
        r = self.s.run([L, *args], want=want, cwd=self.r, env={"HERDR_PANE_ID": DIRECTOR})
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r

    def relays(self) -> list[dict[str, object]]:
        log = self.st / "director.handoffs.jsonl"
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return [x for x in rows if x.get("kind") == "relay"]


def qc_status(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-qc-status: `relay PR Q --approved H` recorded, its
    carried proof naming the merge M and qc's commit Q; `relay PR S --approved H` and `relay PR X
    --approved H` each refused naming S or X, nothing recorded."""
    w = World(s)
    h, m, q = w.h["h"][:12], w.h["m"][:12], w.h["q"][:12]
    r = w.relay(0, "q")
    line = r.out.splitlines()[1]
    assert line.startswith(f"approved head: {h} (--approved), carried: {h} to {q}: "), r.out
    assert f"qc status commits {q} change only {STATUS}" in line, r.out
    assert f"clean merge of main {m}: lane hunks identical" in line, r.out
    (x,) = w.relays()
    assert (x["head"], x["approved"]) == (w.h["q"], w.h["h"]), x
    assert f"qc status commits {q} " in str(x["proof"]), x
    assert f"clean merge of main {m}" in str(x["proof"]), x
    for at, subject in (("s", "chore: tidy status"), ("x", qc_line(w.h["q"]))):
        bad = w.h[at][:12]
        r = w.relay(1, at)
        assert f"PR #{PR} at {bad}: the approval of {h} (--approved) does not carry" in r.err, r.err
        assert f"commit {bad} {subject!r} after the relayed head {h}" in r.err, r.err
        assert f"  {bad} commit {subject!r}: " in r.err, r.err
        assert len(w.relays()) == 1, w.relays()
    assert "changes app.py, not only the status file" in r.err, r.err


if __name__ == "__main__":
    main(qc_status)
