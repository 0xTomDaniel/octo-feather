"""The scenario of tests/gate/kit/test_tab_headless_same.py, this file its command (testkit.main):
roles#acceptance-tab-headless-same, a code reviewer started in a worker tab and one run headless on
the same head send the same model, thinking level, tools and skills, both with the target
repository's AGENTS.md loaded (#1733).

same (the demo): one kit copy (testkit small_kit, its .agents a copy of its own so herdr-spawn's
kit is the copy's, its web server list a stub stdio server, so no call leaves the test), one target
repo whose AGENTS.md holds a line of its own. The tab: the copy's herdr-spawn --role code-reviewer
over the testkit's Herdr stand-in (its FAKE_HERDR world, the agent start's argv kept whole),
then real Pi on exactly those args in the tab's env and working directory, as Herdr starts it in the
pane, given one prompt in print mode. Headless: the copy's `pi-role agents/code-reviewer.md -p` in
the target. Both reach the testkit's model provider (provider.py), standing in at the role's
provider and model id; each one's first request, read from its log and validated there
(testkit/edge.py, first_request), is compared.

Clause map (posted on #1733), one assertion each:
  started in a worker tab        herdr-spawn exits 0 and Herdr's world holds one started agent
                                 code-reviewer in a tab of w1, its start args the Pi it runs
  run headless on the same head  pi-role ... -p exits 0, same kit copy and target checkout
  same model                     tab request `model` == headless request `model`, not empty
  same thinking level            tab `reasoning_effort` == headless's, not empty
  same tools                     sorted tool names equal, not empty, the web stub's among them
  same skills                    the system prompt's offered skills (name, location) equal, not
                                 empty
  both loaded AGENTS.md          the target's AGENTS.md text whole in each first request's system
                                 message

Real Pi at the kit's pin (pi-version) is the one the scenario runs; without it, it fails naming
the install command, never skips."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple, cast

from testkit import (
    HERE,
    ROOT,
    Scratch,
    main,
    pi_integration,
    proved,
    real_pi,
    small_kit,
    unroute,
)
from testkit.edge import PiRequest, first_request

ROLE = "code-reviewer"
# The target's AGENTS.md: a line no kit file holds, so finding it proves this file loaded.
AGENTS_MD = "# target\n\nReview rule tab-headless-1733: every verdict names its commit.\n"
# A stdio MCP server standing in for the web list's hosted ones (no network): its tools by argv.
WEB_STUB = """import json, sys
name, tools = sys.argv[1], sys.argv[2:]
def send(o):
    sys.stdout.write(json.dumps(o) + "\\n"); sys.stdout.flush()
for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m:
        continue
    i, meth = m["id"], m.get("method")
    if meth == "initialize":
        v = m["params"].get("protocolVersion", "2025-06-18")
        info = {"name": name, "version": "1"}
        send({"jsonrpc": "2.0", "id": i, "result": {"protocolVersion": v,
              "capabilities": {"tools": {}}, "serverInfo": info}})
    elif meth == "tools/list":
        listed = [{"name": x, "description": x, "inputSchema": {"type": "object"}} for x in tools]
        send({"jsonrpc": "2.0", "id": i, "result": {"tools": listed}})
    else:
        send({"jsonrpc": "2.0", "id": i, "result": {}})
"""
PI_ENV = {"PI_OFFLINE": "1", "PI_SKIP_VERSION_CHECK": "1", "PI_TELEMETRY": "0"}


def pi_first(s: Scratch) -> None:
    """S's PATH finding the real Pi (testkit real_pi: at the kit's pin), not the testkit's
    classifier stub, for pi-role's own `pi` and the tab's."""
    real_pi()
    (s.bin / "pi").unlink()


def kit_copy(s: Scratch) -> Path:
    """S's kit: small_kit (its runs admitted whatever the box's memory), its .agents a copy, so
    herdr-spawn, which finds its kit from its own resolved path, runs this kit's commands; its web
    server list the stub's."""
    k = small_kit(s)
    (k / ".agents").unlink()
    shutil.copytree(ROOT / ".agents", k / ".agents", ignore=shutil.ignore_patterns("__pycache__"))
    (k / "web-mcp.json").unlink()
    (s.root / "web_stub.py").write_text(WEB_STUB)
    stub = {"command": sys.executable, "args": [str(s.root / "web_stub.py"), "webstub", "search"]}
    (k / "web-mcp.json").write_text(json.dumps({"mcpServers": {"webstub": stub}}))
    return k


def provider(
    s: Scratch, k: Path, log: Path, role: str = ROLE, more: tuple[str, ...] = ()
) -> subprocess.Popen[str]:
    """The testkit's model provider, logging each request body to LOG, standing in at ROLE's
    provider for its model id (its role file's `model:`) and another, `decoy`, in S's Pi agent dir,
    both reasoning: a launch naming another model of that provider reaches the provider too, so
    the comparison, not Pi's refusal, tells the two launches apart. MORE: its other options
    (provider.py, its header)."""
    p = subprocess.Popen(
        [sys.executable, str(HERE / "provider.py"), "--log", str(log), *more],
        stdout=subprocess.PIPE,
        text=True,
        env=s.env,
    )
    port = cast("str", p.stdout and p.stdout.readline()).strip()  # its readiness: the port line
    assert port.isdigit(), f"provider did not start: {port!r}"
    text = (k / "agents" / f"{role}.md").read_text()
    name, _, model = re.findall(r"^model: *(\S+)$", text, re.MULTILINE)[0].partition("/")
    url = f"http://127.0.0.1:{port}/v1"
    models = [{"id": x, "reasoning": True} for x in (model, "decoy")]
    at = {"baseUrl": url, "api": "openai-completions", "apiKey": "x", "models": models}
    agent = Path(s.env["PI_CODING_AGENT_DIR"])
    agent.mkdir(parents=True, exist_ok=True)
    (agent / "models.json").write_text(json.dumps({"providers": {name: at}}))
    proved(s, k, role, log)  # its model's reach proof, the probe's request out of the log
    return p


class Seen(NamedTuple):
    """What the criterion compares in a first request."""

    model: str
    thinking: str
    tools: tuple[str, ...]
    skills: tuple[tuple[str, str], ...]  # each offered skill's name and location

    def shown(self) -> str:
        """The demo's line: skills by name only."""
        d = self._asdict() | {"skills": [n for n, _ in self.skills]}
        return json.dumps(d)


def seen(req: PiRequest) -> Seen:
    """What the criterion compares in REQ: model, thinking level, tools, skills."""
    skills = re.findall(
        r"<name>([^<]+)</name>.*?<location>([^<]+)</location>", req.system, re.DOTALL
    )
    return Seen(
        req.model,
        req.thinking,
        tuple(sorted(req.tools)),
        tuple(sorted(cast("list[tuple[str, str]]", skills))),
    )


def bench(s: Scratch) -> tuple[Path, Path, Path]:
    """S's kit copy, Herdr stand-in world and target repo, with real Pi first on its PATH and the
    factory commit identity set."""
    unroute(s)
    for k in [k for k in s.env if k.startswith("PI_")]:
        del s.env[k]
    s.env |= PI_ENV | {"PI_CODING_AGENT_DIR": str(s.root / "pi")}
    pi_first(s)
    kit = kit_copy(s)
    world = s.root / "herdr"
    world.mkdir()
    (world / "agents.json").write_text("{}")
    pi_integration(world)
    s.env |= {"FAKE_HERDR": str(world), "FAKE_SYSTEMD_LOG": str(s.root / "systemd")}
    s.identity()
    target = s.root / "target"
    target.mkdir()
    s.git(target, "init", "-q", "-b", "main")
    (target / "AGENTS.md").write_text(AGENTS_MD)
    s.git(target, "add", "AGENTS.md")
    s.git(target, "commit", "-q", "-m", "target")
    return kit, world, target


def tab(s: Scratch, kit: Path, world: Path, target: Path, role: str = ROLE) -> str:
    """ROLE started in a tab of w1 by KIT's herdr-spawn over the Herdr stand-in WORLD, in TARGET,
    then real Pi run on the tab's start args, env and working directory, as Herdr starts it in the
    pane, given one prompt in print mode; herdr-spawn's stderr."""
    spawn = kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn"
    args = ["--workspace", "w1", "--name", role, "--role", role, "--cwd", str(target)]
    ran = s.run([str(spawn), *args])
    sys.stdout.write(f"herdr-spawn --role {role}: {ran.out}\n")
    pane = dict(x.split("=", 1) for x in ran.out.split())["pane"]
    agents = json.loads((world / "agents.json").read_text())
    started = cast("dict[str, object]", agents[pane])
    assert (started["name"], started["workspace_id"]) == (role, "w1"), started
    start, env = cast("list[str]", started["argv"]), cast("dict[str, str]", started["env"])
    s.run(["pi", *start, "-p", "go"], cwd=Path(str(started["cwd"])), env=env)
    return ran.err


def same(s: Scratch) -> None:
    """The demo: the tab reviewer's and the headless reviewer's first requests."""
    kit, world, target = bench(s)
    log = s.root / "requests.jsonl"
    srv = provider(s, kit, log)
    try:
        tab(s, kit, world, target)
        tabbed = first_request(log, "tab")
        s.run([str(kit / "scripts" / "pi-role"), str(kit / "agents" / f"{ROLE}.md"), "-p", "go"],
              cwd=target)  # fmt: skip
        headless = first_request(log, "headless")
    finally:
        srv.kill()
        srv.wait()
    got_tab, got_headless = seen(tabbed), seen(headless)
    for who, got in (("tab", got_tab), ("headless", got_headless)):
        sys.stdout.write(f"{who} first request: {got.shown()}\n")
    for key, tab_v, headless_v in zip(Seen._fields, got_tab, got_headless, strict=True):
        assert tab_v, f"tab: no {key} in its first request"
        assert tab_v == headless_v, f"{key}: tab {tab_v!r}, headless {headless_v!r}"
    assert "mcp__webstub__search" in got_tab.tools, got_tab.tools
    for who, req in (("tab", tabbed), ("headless", headless)):
        assert AGENTS_MD in req.system, f"{who}: the target's AGENTS.md not in its system prompt"
    sys.stdout.write("both first requests hold the target's AGENTS.md text\n")


if __name__ == "__main__":
    main(same)
