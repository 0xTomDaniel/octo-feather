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
key is YAML's null and whose second is tools, then one setting `thinking: yes` (YAML's true, read
as text): each refuses the launch (#1768), naming the overlay file and the key or level.

template (roles#acceptance-overlay-template): the kit copy's role-overlay.template.md copied
unchanged as the code reviewer's overlay; a code reviewer started in a tab sends the role file's
model and thinking level, and herdr-spawn's stderr names no overlay value.

logged (roles#acceptance-overlay-logged): the same overlay, a thinking level no earlier launch saw
(the scratch HOME's director log empty). Two implementers started in tabs by the kit
copy's herdr-spawn --role implementer: the first's stderr says the change logged, the second's
says nothing of it, and the director log holds one overlay line naming the implementer, thinking,
the role file's level as the old value, the overlay's as the new, and the overlay file.

Refusals (#1768), each the box's overlay the launch cannot honour: the copy's herdr-spawn --role
exits non-zero, its stderr naming the overlay file, what is wrong and the fix, and the Herdr
stand-in's log holds no `tab create` and no agent; an implementer's also refused headless (the
copy's `pi-role agents/implementer.md -p`), naming the same.
refuses_body (roles#acceptance-overlay-refuses-body): the implementer's overlay holds text after
its frontmatter; the refusal names that text.
refuses_key (roles#acceptance-overlay-refuses-key): it sets tools, a key an overlay may not set;
the refusal names the key.
refuses_model (roles#acceptance-overlay-refuses-model): it sets a model not named as a vendor and
an id; the refusal names the model.
family (roles#acceptance-overlay-family): the code reviewer's overlay sets a model of the
implementer's family (anthropic, its role file's); then, that overlay gone, the implementer's own
overlay sets one of the reviewer's family (openai): each time the reviewer is refused, naming the
overlay file that set it and saying the reviewer must use a different family.

The bench (kit copy, Herdr stand-in, target, real Pi at the kit's pin, model provider):
tab_headless_same.py's."""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path
from typing import cast

from tab_headless_same import bench, provider, tab
from testkit import ROOT, Scratch, main, proved, tool_homes
from testkit.edge import PiRequest, first_request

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


def logged(s: Scratch) -> None:
    role = "implementer"
    kit, _, target = bench(s)
    own = role_file(kit, role)[1]
    assert own != THINKING, f"the fixture needs the role file's thinking ({own}) to differ"
    f = overlay(s, role)
    f.write_text(OVERLAY)
    s.env |= tool_homes()
    proved(s, kit, role)  # its model's reach proof, by the probe's stub
    log = s.home / ".local" / "state" / "octo-feather" / "director.handoffs.jsonl"
    spawn = kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn"
    errs: list[str] = []
    for name in ("impl-1", "impl-2"):
        args = ["--workspace", "w1", "--name", name, "--role", role, "--cwd", str(target)]
        errs.append(s.run([str(spawn), *args]).err)
        sys.stdout.write(f"herdr-spawn --role {role} as {name} stderr: {errs[-1]}\n")
    said = f"thinking {own} -> {THINKING} (role overlay {f}), logged in {log}"
    assert said in errs[0], f"the first start does not say the change logged: {errs[0]!r}"
    assert f"logged in {log}" not in errs[1], f"the second start says a change logged: {errs[1]!r}"
    lines = [json.loads(x) for x in log.read_text().splitlines()]
    got = [{k: v for k, v in x.items() if k != "at"} for x in lines]
    want = {"kind": "overlay", "role": role, "key": "thinking", "value": THINKING}
    want |= {"previous": own, "file": str(f)}
    assert got == [want], got
    sys.stdout.write(f"after two starts the director log holds one overlay line: {lines}\n")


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
    _, said = args_of(s, role)  # no overlay yet: the role file's launch
    assert "overlay" not in said, said
    f.write_text("---\nthinking: off\n---\n")
    args, err = args_of(s, role)
    assert flag(args, "--thinking") == "off", args
    assert re.search(rf"thinking off\b.*{re.escape(str(f))}", err), err
    pi_role = [str(ROOT / "scripts" / "pi-role"), "--json", str(ROOT / "agents" / f"{role}.md")]
    bad = (("null: rejected\ntools: bad", "key 'null'"), ("thinking: yes", "thinking 'yes'"))
    for text, named in bad:
        f.write_text(f"---\n{text}\n---\n")
        ran = s.run(pi_role, want=1, cwd=s.root / "cwd")  # refused (#1768), nothing launched
        sys.stdout.write(f"pi-role --json stderr: {ran.err}\n")
        assert not ran.out, f"an overlay with {text!r} launched: {ran.out}"
        assert f"role overlay {f}: {named}" in ran.err, ran.err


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


Bench = tuple[Path, Path, Path]  # bench()'s kit copy, Herdr stand-in world and target


def refused(s: Scratch, at: Bench, role: str, overlay_file: Path, *named: str) -> None:
    """ROLE's start on bench AT refused in a tab and, for any role but the reviewer, headless, each
    time naming OVERLAY_FILE, each of NAMED and the fix, with no tab opened and no agent started."""
    kit, world, target = at
    spawn = kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn"
    args = ["--workspace", "w1", "--name", role, "--role", role, "--cwd", str(target)]
    runs = [("herdr-spawn", s.run([str(spawn), *args], want=65).err)]
    if role != "code-reviewer":
        headless = [str(kit / "scripts" / "pi-role"), str(kit / "agents" / f"{role}.md")]
        runs.append(("pi-role -p", s.run([*headless, "-p", "go"], want=1, cwd=target).err))
    for who, err in runs:
        sys.stdout.write(f"{who} stderr: {err}\n")
        for x in (str(overlay_file), *named, "fix:"):
            assert x in err, f"{who} does not name {x!r}: {err!r}"
    log = world / "log"
    calls = log.read_text() if log.exists() else ""
    assert "tab create" not in calls, f"a tab opened: {calls!r}"
    assert json.loads((world / "agents.json").read_text()) == {}, "an agent started"


def refusing(s: Scratch, role: str, text: str) -> tuple[Bench, Path]:
    """S's bench, with ROLE's overlay holding TEXT, and that overlay's file."""
    at = bench(s)
    s.env |= tool_homes()  # pi-role checks the overlay with the kit's uv (scripts/box_config.py)
    f = overlay(s, role)
    f.write_text(text)
    return at, f


def refuses_body(s: Scratch) -> None:
    note = "Try the deeper think this week."
    at, f = refusing(s, "implementer", f"---\nthinking: high\n---\n{note}\n")
    refused(s, at, "implementer", f, "text after its frontmatter", note)


def refuses_key(s: Scratch) -> None:
    at, f = refusing(s, "implementer", "---\ntools: read, bash\n---\n")
    refused(s, at, "implementer", f, "'tools'")


def refuses_model(s: Scratch) -> None:
    at, f = refusing(s, "implementer", "---\nmodel: gpt-1-unnamed\n---\n")
    refused(s, at, "implementer", f, "gpt-1-unnamed", "not named as a vendor and an id")


def family(s: Scratch) -> None:
    at, f = refusing(s, "code-reviewer", "---\nmodel: anthropic/claude-sonnet-5-5\n---\n")
    say = "the reviewer must use a different family"
    refused(s, at, "code-reviewer", f, say)
    f.unlink()
    own = f.parent / "implementer.md"  # the implementer's own overlay, counted
    own.write_text("---\nmodel: openai/gpt-6-luna\n---\n")
    refused(s, at, "code-reviewer", own, say)


if __name__ == "__main__":
    main(applies, logged, read_as_text, template, refuses_body, refuses_key, refuses_model, family)
