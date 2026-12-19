"""scripts/check-anchors at its command (#1827; issue-lifecycle #acceptance-spec-pr-anchor-refused):
a scratch git repo whose spec, index, role, local skill and script cite anchors in each of the
kit's forms. Each citation of an anchor no spec holds is named with its file, line and why, exit 1;
the same repo with every cited anchor held passes, exit 0. A vendored skill's text is not read.
"""

import subprocess
from pathlib import Path

import pytest
from testkit import kit

INDEX = '<html><body><a href="./b.spec.html#gates-x">b</a></body></html>\n'
SPEC = (
    '<html><body><p data-anchor="gates-x">x</p><p data-anchor="acceptance-y">y</p>'
    '<a href="#gates-x">here</a> <a href="./c.spec.html#c-one">c</a></body></html>\n'
)
OTHER = '<html><body><p data-anchor="c-one">one</p></body></html>\n'
FILES = {
    "Skillfile": "local  skill  mine  .agents/skills/mine\ngithub  skill  up  o/r@1  up\n",
    "docs/specs/index.spec.html": INDEX,
    "docs/specs/b.spec.html": SPEC,
    "docs/specs/c.spec.html": OTHER,
    "agents/r.md": "As spec `#gates-x` says; c spec `#c-one`; b#acceptance-y.\n",
    ".agents/skills/mine/SKILL.md": "See docs/specs/b.spec.html#acceptance-y.\n",
    ".agents/skills/up/SKILL.md": "Upstream: spec `#never-held`.\n",
    "scripts/tool": '"""tool: issue-lifecycle-ish help, spec #<anchor> and b spec #gates-x."""\n',
}


def repo(at: Path, changed: dict[str, str]) -> Path:
    """FILES with CHANGED written over them, committed in a fresh git repo at AT."""
    for path, text in {**FILES, **changed}.items():
        (at / path).parent.mkdir(parents=True, exist_ok=True)
        (at / path).write_text(text)
    for args in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", "-C", str(at), *args], check=True)  # noqa: S607
    return at


def run(at: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [kit("check-anchors"), "--repo", str(at)], capture_output=True, text=True, check=False
    )


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-spec-pr-anchor-refused",
    source="tests/gate/kit/test_check_anchors.py",
)
def test_check_anchors_names_each_dropped_anchor(tmp_path: Path) -> None:
    gone = SPEC.replace('<p data-anchor="gates-x">x</p>', "").replace("acceptance-y", "y-kept")
    r = run(repo(tmp_path, {"docs/specs/b.spec.html": gone.replace('href="#gates-x"', "")}))
    assert r.returncode == 1, r
    held = "no anchor gates-x in b.spec.html"
    assert r.stdout.splitlines() == [
        f'docs/specs/index.spec.html:1: href="./b.spec.html#gates-x": {held}',
        (
            ".agents/skills/mine/SKILL.md:1: b.spec.html#acceptance-y: no anchor acceptance-y in "
            "b.spec.html"
        ),
        "agents/r.md:1: spec `#gates-x: no anchor gates-x in b.spec.html",
        "agents/r.md:1: b#acceptance-y: no anchor acceptance-y in b.spec.html",
        "scripts/tool:1: b spec #gates-x: no anchor gates-x in b.spec.html",
    ], r.stdout
    assert r.stderr.startswith("check-anchors: each citation above names an anchor"), r.stderr


def test_check_anchors_ok_when_every_anchor_is_held(tmp_path: Path) -> None:
    r = run(repo(tmp_path, {}))
    assert (r.returncode, r.stderr) == (0, ""), r
    assert r.stdout == "anchors: ok (8 citations in 6 files)\n", r.stdout
