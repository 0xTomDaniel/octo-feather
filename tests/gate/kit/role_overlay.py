"""The scenarios of tests/gate/kit/test_role_overlay.py, this file their command (testkit.main):
a box's role overlay (the rule: roles spec #role-overlay) at pi-role's launches (#1767).

applies (roles#acceptance-overlay-applies): the box's overlay for the implementer (the scratch
XDG_CONFIG_HOME's octo-feather/agents/implementer.md) sets thinking high, its role file medium.
An implementer started in a tab (the kit copy's herdr-spawn --role implementer over the testkit's
Herdr stand-in, real Pi run on the tab's start args) and one run headless (the copy's `pi-role
agents/implementer.md -p`) both send their first request to the testkit's model provider with the
overlay's thinking level and the role file's model; herdr-spawn's and pi-role's stderr each say
that value and the overlay file.

read_as_text (roles#acceptance-overlay-applies, review round 2): `pi-role --json
agents/implementer.md` with the implementer's overlay setting `thinking: off`, a level YAML would
read as false: its args carry --thinking off and its stderr names it. Then an overlay whose first
key is YAML's null and whose second is tools: nothing from it in the args (the role file's
thinking and tools), and its stderr says it is not applied.

template (roles#acceptance-overlay-template): the kit copy's role-overlay.template.md copied
unchanged as the code reviewer's overlay; a code reviewer started in a tab sends the role file's
model and thinking level, and herdr-spawn's stderr names no overlay value.

The bench (kit copy, Herdr stand-in, target, real Pi at the kit's pin, model provider):
tab_headless_same.py's."""

from __future__ import annotations

import json
import re
import shutil
import sys
from typing import TYPE_CHECKING, cast

from tab_headless_same import bench, provider, tab
from testkit import ROOT, Scratch, main, tool_homes
from testkit.edge import PiRequest, first_request

if TYPE_CHECKING:
    from pathlib import Path

THINKING = "high"  # the overlay's, not the implementer's role file's (medium)
OVERLAY = f"---\n# trying a deeper think on this box\nthinking: {THINKING}\n---\n"


def role_file(kit: Path, role: str) -> tuple[str, str]:
    """ROLE's model id (its provider's name cut) and thinking level, from KIT's role file."""
    text = (kit / "agents" / f"{role}.md").read_text()
    model = re.findall(r"^model: *\S+?/(\S+)$", text, re.MULTILINE)[0]
    return model, re.findall(r"^thinking: *(\S+)$", text, re.MULTILINE)[0]


def overlay(s: Scratch, role: str) -> Path:
    """Where ROLE's overlay goes on S's box: its XDG_CONFIG_HOME a scratch folder."""
    s.env["XDG_CONFIG_HOME"] = str(s.root / "config")
    f = s.root / "config" / "octo-feather" / "agents" / f"{role}.md"
    f.parent.mkdir(parents=True)
    return f


def ran_on(req: PiRequest, who: str, model: str, thinking: str) -> None:
    sys.stdout.write(f"{who} first request: model {req.model}, thinking {req.thinking}\n")
    assert (req.model, req.thinking) == (model, thinking), (who, req.model, req.thinking)


def applies(s: Scratch) -> None:
    role = "implementer"
    kit, world, target = bench(s)
    model, own = role_file(kit, role)
    assert own != THINKING, f"the fixture needs the role file's thinking ({own}) to differ"
    f = overlay(s, role)
    f.write_text(OVERLAY)
    s.env |= tool_homes()  # pi-role reads the overlay with the kit's uv (scripts/box_config.py)
    said = re.compile(rf"thinking:? {THINKING}\b.*{re.escape(str(f))}")
    log = s.root / "requests.jsonl"
    srv = provider(s, kit, log, role)
    try:
        err = tab(s, kit, world, target, role)
        sys.stdout.write(f"herdr-spawn stderr: {err}\n")
        assert said.search(err), f"herdr-spawn does not say thinking {THINKING} from {f}: {err!r}"
        ran_on(first_request(log, "tab"), "tab", model, THINKING)
        pi_role = [str(kit / "scripts" / "pi-role"), str(kit / "agents" / f"{role}.md")]
        err = s.run([*pi_role, "-p", "go"], cwd=target).err
        sys.stdout.write(f"pi-role -p stderr: {err}\n")
        assert said.search(err), f"pi-role -p does not say thinking {THINKING} from {f}: {err!r}"
        ran_on(first_request(log, "headless"), "headless", model, THINKING)
    finally:
        srv.kill()
        srv.wait()


def args_of(s: Scratch, role: str) -> tuple[list[str], str]:
    """`pi-role --json agents/ROLE.md` from an empty dir: its args and its stderr."""
    cwd = s.root / "cwd"
    cwd.mkdir(exist_ok=True)
    ran = s.run([str(ROOT / "scripts" / "pi-role"), "--json", str(ROOT / "agents" / f"{role}.md")],
                cwd=cwd)  # fmt: skip
    sys.stdout.write(f"pi-role --json stderr: {ran.err}\n")
    return cast("list[str]", json.loads(ran.out)["args"]), ran.err


def flag(args: list[str], name: str) -> str:
    return args[args.index(name) + 1]


def read_as_text(s: Scratch) -> None:
    role = "implementer"
    s.env |= tool_homes()  # pi-role reads the overlay with the kit's uv (scripts/box_config.py)
    f = overlay(s, role)
    own, said = args_of(s, role)  # no overlay yet: the role file's launch
    assert not said, said
    f.write_text("---\nthinking: off\n---\n")
    args, err = args_of(s, role)
    assert flag(args, "--thinking") == "off", args
    assert re.search(rf"thinking off\b.*{re.escape(str(f))}", err), err
    f.write_text("---\nnull: rejected\ntools: bad\n---\n")
    args, err = args_of(s, role)
    assert args == own, f"an overlay with a null key changed the launch: {args}"
    assert f"role overlay {f} not applied" in err, err


def template(s: Scratch) -> None:
    role = "code-reviewer"
    kit, world, target = bench(s)
    model, thinking = role_file(kit, role)
    f = overlay(s, role)
    shutil.copyfile(kit / "role-overlay.template.md", f)
    s.env |= tool_homes()  # pi-role reads the overlay with the kit's uv (scripts/box_config.py)
    log = s.root / "requests.jsonl"
    srv = provider(s, kit, log, role)
    try:
        err = tab(s, kit, world, target, role)
    finally:
        srv.kill()
        srv.wait()
    sys.stdout.write(f"herdr-spawn stderr: {err!r}\n")
    assert str(f) not in err, f"herdr-spawn names the unchanged template {f}: {err!r}"
    assert "overlay" not in err, f"an overlay named: {err!r}"
    ran_on(first_request(log, "tab"), "tab", model, thinking)


if __name__ == "__main__":
    main(applies, read_as_text, template)
