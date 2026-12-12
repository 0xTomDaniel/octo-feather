"""The scenarios of tests/gate/kit/test_spawn_skills.py (its items), this file their command
(testkit.main): what an implementer a supervisor starts with the real herdr-spawn has loaded, read
from the first request its real Pi (at the kit's pin) sends the testkit's model provider
(testkit/provider.py, which logs each request).

The supervisor (pane w1:p0) runs herdr-spawn --role implementer over the testkit's Herdr
(testkit/herdr.py, its FAKE_HERDR world; systemd stood in by testkit/systemd.py, FAKES): it hands
Herdr the pane's argv (its `agent start` line in the world's log) and the tab's env and cwd (the
world's agents.json). Herdr's own part, starting Pi on that argv in that pane, is this test's: it
runs Pi on exactly that argv, cwd and env, the model swapped for the provider's and `-p go` added
for no TUI (as tests/web-tools.sh's tab case does). herdr-spawn runs from a kit of the scratch's
own (spawn_kit: testkit small_kit, its herdr-spawn a file of that kit), so the spawn's memory
admission reckons 2 MiB, never the host's memory (octo-feather-scratch --help, Memory admission).

  no_skill_leak  roles#acceptance-no-skill-leak: skills planted in both of Pi's global skill
                 folders (its agent dir's skills/, ~/.agents/skills), each offered by a bare Pi
                 there (the premise); the implementer's first request offers exactly the skills
                 agents/implementer.md lists ({tracker} the default github-issues), none planted
  target_agents_md LANG  templates#acceptance-target-agents-md: a new repo from templates/LANG
                 (octo-feather-new-repo LANG DEST --no-spec-chat); the implementer's first request
                 holds that repo's AGENTS.md, whole, as its project instructions, the text naming
                 `just fast`, `just check` and, on its `Repo skills:` line, each of the repo's own
                 skills (its .agents/skills folders); and offers exactly the role's skills (the
                 ticket's demo line, #1732)
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from testkit import HERE, ROOT, Scratch, kit, main, small_kit, unroute

SUP = "w1:p0"  # the supervisor's pane, its lane record's `supervisor`
NAME = "implementer-gh1"
ASSETS = Path(".agents") / "skills" / "herdr-comms" / "assets"
PLANTED = {".pi/agent/skills": "planted-agent-dir", ".agents/skills": "planted-home-agents"}


def show(msg: str) -> None:
    sys.stdout.write(msg + "\n")


def spawn_kit(s: Scratch) -> Path:
    """S's small kit (testkit small_kit) with its own herdr-spawn: herdr-spawn takes its kit four
    dirs above its resolved path (readlink -f), so .agents/skills/herdr-comms/assets is a real dir
    of that kit holding the assets' files (hard links, else copies), all else linked."""
    k = small_kit(s)
    (k / ".agents").unlink()
    for rel in (Path(".agents"), Path(".agents/skills"), Path(".agents/skills/herdr-comms")):
        (k / rel).mkdir()
        nxt = {Path(".agents"): "skills", Path(".agents/skills"): "herdr-comms"}
        for e in (ROOT / rel).iterdir():
            if e.name != nxt.get(rel, "assets"):
                (k / rel / e.name).symlink_to(e)
    (k / ASSETS).mkdir()
    for f in (ROOT / ASSETS).iterdir():
        if f.is_file():
            try:
                os.link(f, k / ASSETS / f.name)
            except OSError:  # another filesystem
                shutil.copy2(f, k / ASSETS / f.name)
    return k


class Box:
    """S as a box: no Pi, Herdr or kit vars from the caller; the testkit's Herdr, an empty world
    (its dir, d) whose Pi integration real Pi loads, the caller the supervisor's pane of lane gh1;
    the commit identity set; Pi offline, its agent dir (~/.pi/agent) naming the testkit's model
    provider (provider fake, model fake), started here, each request a line in its log; S's kit
    to spawn from (spawn_kit)."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.d, self.log = s, s.root / "herdr", s.root / "requests.jsonl"
        self.d.mkdir()
        (self.d / "agents.json").write_text("{}")
        # the Pi integration this Herdr installs (herdr.py, the file `integration`): one real Pi
        # loads, where the stand-in's default is a stub
        (self.d / "integration").write_text(
            "// HERDR_INTEGRATION_ID=pi\nexport default function () {}\n"
        )
        unroute(s)
        for k in [k for k in s.env if k.startswith("PI_")]:
            del s.env[k]
        s.env |= {"FAKE_HERDR": str(self.d), "HERDR_PANE_ID": SUP, "HERDR_WORKSPACE_ID": "w1"}
        s.env |= {"PI_OFFLINE": "1", "PI_SKIP_VERSION_CHECK": "1", "PI_TELEMETRY": "0"}
        s.identity()
        lanes = Path(s.run([kit("octo-feather-state")]).out) / "lanes"
        lanes.mkdir(parents=True)
        (lanes / "gh1.toml").write_text(f'supervisor = "{SUP}"\nissue = "gh1"\n')
        self.kit = spawn_kit(s)
        cmd = [sys.executable, str(HERE / "provider.py"), "--log", str(self.log)]
        self.p = subprocess.Popen(cmd, env=s.env, stdout=subprocess.PIPE, text=True)
        port = self.p.stdout.readline().strip() if self.p.stdout else ""  # its readiness line
        assert port.isdigit(), f"provider did not start: {port!r}"
        agent = s.home / ".pi" / "agent"
        agent.mkdir(parents=True, exist_ok=True)
        fake = {"baseUrl": f"http://127.0.0.1:{port}/v1", "api": "openai-completions"}
        fake |= {"apiKey": "x", "models": [{"id": "fake"}]}
        (agent / "models.json").write_text(json.dumps({"providers": {"fake": fake}}))

    def first(self) -> str:
        """The system prompt of the first request since the last call, the log then emptied."""
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        assert lines, "the provider saw no request"
        self.log.write_text("")
        m = json.loads(lines[0])["messages"][0]
        assert m["role"] in ("system", "developer"), m["role"]
        c = m["content"]
        return c if isinstance(c, str) else "".join(p.get("text", "") for p in c)

    def bare(self, repo: Path) -> str:
        """Pi started bare in REPO, no role; its first request's system prompt."""
        self.s.run([real_pi(), "--model", "fake/fake", "-p", "go"], cwd=repo)
        return self.first()

    def spawn(self, repo: Path, name: str = NAME) -> str:
        """NAME started by the supervisor through the kit's herdr-spawn in REPO, then Pi started
        by this test as Herdr would in its pane (the module docstring); the first request's
        system prompt."""
        s = self.s
        cmd = [str(self.kit / ASSETS / "herdr-spawn"), "--workspace", "w1", "--name", name]
        out = s.run([*cmd, "--role", "implementer", "--cwd", str(repo)]).out
        show(f"herdr-spawn: {out}")
        pane = dict(x.split("=", 1) for x in out.split())["pane"]
        g = json.loads((self.d / "agents.json").read_text())[pane]
        pi = [real_pi(), *g["argv"], "--model", "fake/fake", "-p", "go"]
        ran = s.run(pi, cwd=Path(g["cwd"]), env={**s.env, **g["env"]})
        assert "fake-done" in ran.out, ran
        return self.first()

    def stop(self) -> None:
        self.p.kill()
        self.p.wait()


def real_pi() -> str:
    """Pi, as the box installs it (the scratch PATH's first pi is the classifier stand-in)."""
    pi = shutil.which("pi", path=os.environ["PATH"])
    assert pi, "pi not on PATH: install Pi at pi-version"
    want = (ROOT / "pi-version").read_text().strip()
    got = subprocess.run([pi, "--version"], capture_output=True, text=True, check=False)
    assert want in got.stdout + got.stderr, f"pi reports {got.stdout!r}, the kit pins {want}"
    return pi


def offered(system: str) -> dict[str, str]:
    """The skills a system prompt offers: each name to its location."""
    block = re.findall(r"<available_skills>(.*?)</available_skills>", system, re.DOTALL)
    assert len(block) <= 1, f"{len(block)} skill lists"
    pairs = re.findall(
        r"<name>([^<]+)</name>.*?<location>([^<]+)</location>", "".join(block), re.DOTALL
    )
    return dict(pairs)


def role_skills() -> set[str]:
    """agents/implementer.md's skills line, read here, never through pi-role (the code under
    test); {tracker} the default tracker's skill, github-issues (a target with no
    .octo-feather.toml)."""
    fm = (ROOT / "agents" / "implementer.md").read_text().split("---")[1]
    line = next(x for x in fm.splitlines() if x.startswith("skills:"))
    names = {x.strip() for x in line.removeprefix("skills:").split(",") if x.strip()}
    return {"github-issues" if n == "{tracker}" else n for n in names}


def no_skill_leak(s: Scratch) -> None:
    box = Box(s)
    repo = s.root / "t"
    s.git(s.root, "init", "-q", "-b", "main", "t")
    for rel, name in PLANTED.items():
        f = s.home / rel / name / "SKILL.md"
        f.parent.mkdir(parents=True)
        f.write_text(f'---\nname: {name}\ndescription: "A skill no role lists."\n---\nBody.\n')
    try:
        bare = offered(box.bare(repo))  # the premise: Pi on this box offers each planted skill
        assert set(PLANTED.values()) <= set(bare), f"a bare Pi offers {sorted(bare)}"
        got = offered(box.spawn(repo))
    finally:
        box.stop()
    want = role_skills()
    assert set(got) == want, f"offered {sorted(got)}, implementer.md lists {sorted(want)}"
    leaked = [n for n, at in got.items() if n in PLANTED.values() or at.startswith(str(s.home))]
    assert not leaked, f"offered from the global folders: {leaked}"
    show(f"a bare Pi offers the planted {' '.join(sorted(PLANTED.values()))}")
    show(f"the implementer offers exactly implementer.md's {len(got)}: {' '.join(sorted(got))}")


def target_agents_md(s: Scratch) -> None:
    box = Box(s)
    s.env |= {"MISE_STATE_DIR": str(s.root / "mise-state")}  # its trust in the scratch's mise state
    ident = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t"}
    ident |= {"GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    try:
        for n, lang in enumerate(sorted(p.name for p in (ROOT / "templates").iterdir()), 1):
            repo = s.root / f"app-{lang}"
            new = [kit("octo-feather-new-repo"), lang, str(repo), "--no-spec-chat"]
            show(s.run(new, env=ident).out.splitlines()[0])
            holds_agents_md(repo, box.spawn(repo, f"implementer-gh{n}"))
    finally:
        box.stop()


def holds_agents_md(repo: Path, system: str) -> None:
    """SYSTEM, the first request of an implementer in REPO, holds REPO's AGENTS.md whole as its
    project instructions, naming the gate and REPO's own skills, and offers exactly the role's
    skills."""
    path = repo.resolve() / "AGENTS.md"
    pat = r'<project_instructions path="([^"]+)">\n(.*?)\n</project_instructions>'
    held = dict(re.findall(pat, system, re.DOTALL))
    assert str(path) in held, f"no project instructions from {path}: {sorted(held)}"
    text = held[str(path)]
    assert text.strip() == path.read_text().strip(), "the held AGENTS.md is not the repo's, whole"
    for gate in ("`just fast`", "`just check`"):
        assert gate in text, f"the held AGENTS.md does not name {gate}"
    line = re.findall(r"^Repo skills:(.*)$", text, re.MULTILINE)
    assert len(line) == 1, f"{len(line)} Repo skills lines"
    named = {x.strip() for x in line[0].split(",")}
    own = {e.name for e in (repo / ".agents" / "skills").iterdir()}
    assert own, "the new repo has no skill of its own"
    assert own <= named, f"its Repo skills line {sorted(named)} lacks its own {sorted(own - named)}"
    got, want = offered(system), role_skills()
    assert set(got) == want, f"offered {sorted(got)}, the role lists {sorted(want)}"
    show(f"first request holds {path} whole: names `just fast`, `just check`")
    show(f"its line: Repo skills:{line[0]} (its own: {' '.join(sorted(own))})")
    show(f"offered exactly implementer.md's {len(got)} skills: {' '.join(sorted(got))}")


if __name__ == "__main__":
    main(no_skill_leak, target_agents_md)
