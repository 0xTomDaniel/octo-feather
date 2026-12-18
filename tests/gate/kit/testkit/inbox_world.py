"""A target repo's spec and a factory's lane, as the inbox's call and notice scenarios set them
up (inbox_notice.py, inbox_call.py; #1678, #1788): a scratch target repo whose
docs/specs/x.spec.html holds criteria acceptance-a and acceptance-b, its status file accepted at
the commit that added it; a scratch factory state whose lane gh98 names supervisor zs1:p1, issue
gh98 and the realcase as its repository, the director at zd1:p1; the testkit's clock at AT. The
owner's terminal is a directory outside any git repo. Its commands: `octo-feather-inbox` there,
`octo-feather-spec-status call` and `calls` in the target repo."""

from __future__ import annotations

import json
import sys

from testkit import Ran, Scratch, clock, kit

INBOX = kit("octo-feather-inbox")
SPEC_STATUS = kit("octo-feather-spec-status")
REPO = "0xTomDaniel/octo-feather-realcase"
DIRECTOR = "zd1:p1"
AT = "2026-12-11T00:10:30Z"
EMPTY = "inbox: nothing needs the owner"
SPEC = "docs/specs/x.spec.html"
# The variables an agent's pane declares (herdr-spawn, Pi): unset for the owner's terminal.
AGENT = ("OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT", "PI_CODING_AGENT", "HERDR_PANE_ID")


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

    def call(  # noqa: PLR0913  the call's fields
        self,
        lane: str,
        kind: str,
        criterion: str,
        what: str,
        *more: str,
        want: int = 0,
        spec: str = SPEC,
    ) -> Ran:
        """The supervisor of LANE logs a call of KIND on CRITERION of SPEC (x's by default) in the
        target repo, with MORE arguments (--ruling URL)."""
        args = [spec, "--lane", lane, "--kind", kind, "--anchor", criterion]
        args += ["--criterion", criterion, "--what", what, "--why", f"why {what}"]
        args += ["--evidence", f"a failing command for {what}", *more]
        r = self.s.run([SPEC_STATUS, "call", *args], want=want, cwd=self.repo)
        return self.show(f"octo-feather-spec-status call {' '.join(args)}", r)

    def fourth(self) -> Ran:
        """Lane gh98's supervisor logs clarifying calls 1 to 4 on acceptance-a; the fourth's run."""
        for n in (1, 2, 3):
            self.call("gh98", "clarifies", "acceptance-a", f"word a {n}")
        return self.call("gh98", "clarifies", "acceptance-a", "word a 4")

    def calls(self) -> str:
        """The calls logged since the spec's commit, as the merge ask lists them."""
        r = self.s.run([SPEC_STATUS, "calls", "--since", self.base], cwd=self.repo)
        return self.show("octo-feather-spec-status calls", r).out
