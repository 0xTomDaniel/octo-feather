"""The scenario of tests/gate/kit/test_role_overlay_show.py, this file its command (testkit.main):
roles#acceptance-overlay-show, `pi-role --show <role>` printing the role file with the box's role
overlay merged (roles spec #role-overlay; #1770).

show: the box's overlay for the implementer (the scratch XDG_CONFIG_HOME's
octo-feather/agents/implementer.md) sets thinking high, its role file medium. The kit's
`pi-role --show implementer` exits 0; its stdout, written as a role file implementer.md in a
scratch kit (its agents/ of its own, the rest links to the kit) and launched by the kit's
`pi-role --json` with no overlay on the box, parses (pi-role's own parse) into a launch at
thinking high and the role file's model, its body the role file's; the printed text after the
frontmatter is the role file's byte for byte; stderr names thinking high and the overlay file,
and stdout names no overlay."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from role_overlay import OVERLAY, THINKING, overlay, role_file
from testkit import ROOT, Scratch, kit, main, tool_homes

ROLE = "implementer"
# The role file's frontmatter and what follows it (pi-role's parse reads the same split).
DOC = re.compile(r"---\n.*?\n---\n", re.DOTALL)


def show(s: Scratch) -> None:
    model, own = role_file(ROOT, ROLE)
    assert own != THINKING, f"the fixture needs the role file's thinking ({own}) to differ"
    f = overlay(s, ROLE)
    f.write_text(OVERLAY)
    s.env |= tool_homes()  # pi-role checks the overlay with the kit's uv (scripts/box_config.py)
    ran = s.run([kit("pi-role"), "--show", ROLE])
    printed = ran.out + "\n"  # Scratch.run cuts trailing newlines; the role file ends in one
    front = DOC.match(printed)
    sys.stdout.write(
        f"pi-role --show {ROLE} stdout, frontmatter:\n{front and front.group()}stderr: {ran.err}\n"
    )
    assert re.search(rf"thinking:? {THINKING}\b.*{re.escape(str(f))}", ran.err), (
        f"stderr names no source: {ran.err!r}"
    )
    assert "overlay" not in ran.out, f"stdout names an overlay: {ran.out!r}"
    committed = (ROOT / "agents" / f"{ROLE}.md").read_text()
    head, want = front, DOC.match(committed)
    assert head, f"no frontmatter printed: {printed!r}"
    assert want, f"the role file has no frontmatter: {committed!r}"
    assert printed[head.end() :] == committed[want.end() :], "the body differs from the role file's"

    shown = s.root / "shown"
    (shown / "agents").mkdir(parents=True)
    for name in (".agents", "extensions", "web-mcp.json"):
        (shown / name).symlink_to(ROOT / name)
    (shown / "agents" / f"{ROLE}.md").write_text(printed)
    f.unlink()  # the launch reads the printed role file alone, no overlay merged over it again
    s.env["XDG_CACHE_HOME"] = str(s.root / "cache")
    args = json.loads(s.run([kit("pi-role"), "--json", str(shown / "agents" / f"{ROLE}.md")]).out)[
        "args"
    ]
    got = {k: args[args.index(k) + 1] for k in ("--model", "--thinking", "--append-system-prompt")}
    sys.stdout.write(f"pi-role --json of the printed role file: {got}\n")
    assert got["--thinking"] == THINKING, got
    assert got["--model"].endswith(f"/{model}"), got
    prompt = Path(got["--append-system-prompt"]).read_text(encoding="utf-8")
    assert prompt == committed[want.end() :].strip() + "\n", (
        "the launch's body is not the role file's"
    )


if __name__ == "__main__":
    main(show)
