"""The scenarios of tests/gate/kit/test_inbox_notice.py (its items), this file their command
(testkit.main): a spec call logged with `octo-feather-spec-status call` raises its notices in the
owner's inbox, and `octo-feather-inbox dismiss` takes one out (what each does: their --help; spec
inbox #kinds, #ask-life; issue-lifecycle #gates-call-loudness; issue 1678). Offline and with no
forge: neither command reads GitHub or a pane here, and the testkit's gh records any call it gets.

The world: a scratch target repo whose docs/specs/x.spec.html holds criteria acceptance-a and
acceptance-b, its status file accepted at the commit that added it; a scratch factory state whose
lane gh98 names supervisor zs1:p1, issue gh98 and the realcase as its repository, the director at
zd1:p1; the testkit's clock at AT. What the tests observe: the commands' output only.
"""

from __future__ import annotations

import json
import sys

from testkit import Ran, Scratch, clock, kit, main

INBOX = kit("octo-feather-inbox")
SPEC_STATUS = kit("octo-feather-spec-status")
REPO = "0xTomDaniel/octo-feather-realcase"
DIRECTOR = "zd1:p1"
AT = "2026-12-11T00:10:30Z"
EMPTY = "inbox: nothing needs the owner"
SPEC = "docs/specs/x.spec.html"
# The variables an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
AGENT = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")
WEAKENS = "lane gh98 logged a spec call that weakens criterion acceptance-b of x.spec.html: drop b"


class World:
    """S's factory (lane gh98's record, director.toml) and its target repo with spec x."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        for k in (*AGENT, "HERDR_SESSION"):
            s.env.pop(k, None)
        st = s.root / "xdg" / "octo-feather"
        s.env["XDG_STATE_HOME"] = str(st.parent)
        lanes = st / "lanes"
        lanes.mkdir(parents=True)
        (lanes / "gh98.toml").write_text(
            f'supervisor = "zs1:p1"\nrepository = "{REPO}"\nissue = "gh98"\n'
            'goal = "g"\nstarted_at = "2026-12-10T00:00:00Z"\n'
        )
        (st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        self.repo = s.root / "target"
        specs = self.repo / "docs" / "specs"
        specs.mkdir(parents=True)
        (specs / "x.spec.html").write_text(
            "<!doctype html><html><body><article>\n"
            '<p data-acceptance-criterion data-anchor="acceptance-a">A holds.</p>\n'
            '<p data-acceptance-criterion data-anchor="acceptance-b">B holds.</p>\n'
            "</article></body></html>\n"
        )
        s.git(self.repo, "init", "-q", "-b", "main")
        s.git(self.repo, "add", "-A")
        s.git(self.repo, "commit", "-qm", "spec x")
        self.base = s.git(self.repo, "rev-parse", "HEAD")
        rows = {i: {"status": "planned", "pr": None} for i in ("acceptance-a", "acceptance-b")}
        status = {"spec": "x.spec.html", "accepted_commit": self.base, "criteria": rows}
        (specs / "x.status.json").write_text(json.dumps(status, indent=2) + "\n")
        self.cwd = s.root / "cwd"  # the owner's terminal, outside any git repo
        self.cwd.mkdir()
        clock(s, AT)

    def show(self, name: str, r: Ran) -> Ran:
        sys.stdout.write(f"$ {name}  # exit {r.rc}\n{r.out}\n{r.err}\n")
        return r

    def inbox(self, *args: str, want: int = 0, env: dict[str, str] | None = None) -> Ran:
        r = self.s.run([INBOX, *args], want=want, cwd=self.cwd, env=env)
        return self.show(f"octo-feather-inbox {' '.join(args)}", r)

    def call(self, lane: str, kind: str, criterion: str, what: str, want: int = 0) -> Ran:
        """The supervisor of LANE logs a call of KIND on CRITERION in the target repo."""
        args = [SPEC, "--lane", lane, "--kind", kind, "--anchor", criterion]
        args += ["--criterion", criterion, "--what", what, "--why", f"why {what}"]
        args += ["--evidence", f"a failing command for {what}"]
        r = self.s.run([SPEC_STATUS, "call", *args], want=want, cwd=self.repo)
        return self.show(f"octo-feather-spec-status call {' '.join(args)}", r)

    def calls(self) -> str:
        """The calls logged since the spec's commit, as the merge ask lists them."""
        r = self.s.run([SPEC_STATUS, "calls", "--since", self.base], cwd=self.repo)
        return self.show("octo-feather-spec-status calls", r).out


def notice_listed(s: Scratch) -> None:
    """inbox#acceptance-notice-listed: a clarifying call raises nothing; a weakens call for a lane
    with no open record is refused, nothing logged; lane gh98's weakens call is logged and the list
    shows one notice naming the lane, the call and the criterion, with nothing to answer; the
    lane's fourth call, of any kind, raises its own notice (issue-lifecycle loudness)."""
    w = World(s)
    r = w.call("gh98", "clarifies", "acceptance-a", "word a")
    assert r.out == f"logged: {SPEC.replace('.spec.html', '.calls.jsonl')} (commit it)", r.out
    assert w.inbox("list").out == EMPTY
    r = w.call("gh97", "weakens", "acceptance-b", "drop b", want=1)
    assert "no open lane gh97" in r.err, r.err
    assert "nothing written" in r.err, r.err
    assert "1 call (0 weakens" in w.calls()
    r = w.call("gh98", "weakens", "acceptance-b", "drop b")
    assert r.out.splitlines()[1] == f"inbox: notice gh98-1 is in the owner's inbox: {WEAKENS}", (
        r.out
    )
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith(f"gh98-1  notice  {REPO}  nothing to answer  "), line
    assert line.endswith(f"  {WEAKENS}"), line
    shown = w.inbox("show", "gh98-1").out
    assert shown.endswith("nothing to answer; dismiss it: octo-feather-inbox dismiss gh98-1"), shown
    assert "2 calls (1 weakens" in w.calls()
    assert len(w.call("gh98", "clarifies", "acceptance-a", "word a again").out.splitlines()) == 1
    r = w.call("gh98", "adds", "acceptance-a", "a fourth")
    fourth = "lane gh98 logged its fourth spec call, of kind adds, on criterion acceptance-a"
    assert r.out.splitlines()[1].startswith(
        f"inbox: notice gh98-2 is in the owner's inbox: {fourth}"
    )
    assert [x.split("  ")[0] for x in w.inbox("list").out.splitlines()] == ["gh98-1", "gh98-2"]
    assert s.gh.log() == [], s.gh.log()


def notice_dismissed(s: Scratch) -> None:
    """inbox#acceptance-notice-dismissed: with the director's question gh98-1 open and the weakens
    notice gh98-2, a dismiss from an agent's pane and a dismiss of the question are refused, both
    still listed; the owner's dismiss of the notice leaves the question alone in the list, and a
    second dismiss is refused."""
    w = World(s)
    w.inbox("raise", "question", "gh98", "Ship it?", env={"HERDR_PANE_ID": DIRECTOR})
    w.call("gh98", "weakens", "acceptance-b", "drop b")
    r = w.inbox("dismiss", "gh98-2", want=1, env={"OCTO_FEATHER_ROLE": "supervisor"})
    assert "only the owner dismisses a notice" in r.err, r.err
    assert "gh98-2 is still open" in r.err, r.err
    r = w.inbox("dismiss", "gh98-1", want=1)
    assert "not a notice" in r.err, r.err
    assert [x.split("  ")[0] for x in w.inbox("list").out.splitlines()] == ["gh98-1", "gh98-2"]
    assert w.inbox("dismiss", "gh98-2").out == "inbox: notice gh98-2 dismissed"
    (line,) = w.inbox("list").out.splitlines()
    assert line.startswith("gh98-1  question  "), line
    assert line.endswith("  Ship it?"), line
    r = w.inbox("dismiss", "gh98-2", want=1)
    assert "notice gh98-2 is dismissed already" in r.err, r.err
    assert s.gh.log() == [], s.gh.log()


if __name__ == "__main__":
    main(notice_listed, notice_dismissed)
