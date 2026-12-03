"""The home path rule (#237, owner ruling 2026-10-27), in-process at its interface,
`check_home_paths` of scripts/check_rules.py (its module docstring; ticket #1389, seam agreed on it
before any test): an absolute home path in a tracked file fails, naming file and line and the
placeholders to write; a placeholder or a path segment passes; each exemption passes only in its
own scope. Each case writes its files in a fresh scratch root holding the kit's Skillfile and
checks them as the tracked files. Its command test keeps the wiring: git's listing, the printing,
the recipe, the gate (tests/check-home-paths.sh).
"""

from pathlib import Path

from check_rules import Report, check_home_paths
from testkit import ROOT

# The home roots, split so this file stays clean under the check it tests; alice a made-up user.
HOME, USERS = "/ho" + "me", "/Us" + "ers"
FIX = (
    b"check-home-paths: absolute home paths above; write $(octo-feather-state)/... for octo-feather"
    b" state, <worktree>/... for a kit clone or worktree, ~/... for any other home path"
    b" (evidence/gh237/generalize_paths.py rewrites them)"
)
SKILLFILE = (ROOT / "Skillfile").read_text(encoding="utf-8")


def check(root: Path, files: dict[str, bytes]) -> Report:
    root.mkdir()
    (root / "Skillfile").write_text(SKILLFILE, encoding="utf-8")
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(text)
    return check_home_paths(root, list(files))


def ok(n: int) -> Report:
    return Report((("out", f"home-paths: ok ({n} files)".encode()),), 0)


def test_home_path_fails_naming_file_line_and_fix(tmp_path: Path) -> None:
    """A /home/<name>/ and a /Users/<name>/ line, each a hit line `path:n:line`, then the fix."""
    text = (
        f"intro\nsee {HOME}/alice/src/x.py\nok\n"
        f'{{"cwd": "{USERS}/alice/work"}}\n'
        f"ssh box:{HOME}/alice\n"
        f'"a\\n{HOME}/alice/x"\n'
    )
    found = check(tmp_path / "r", {"docs/x.md": text.encode(), "scripts/y": b"clean\n"})
    assert found == Report(
        (
            ("out", f"docs/x.md:2:see {HOME}/alice/src/x.py".encode()),
            ("out", f'docs/x.md:4:{{"cwd": "{USERS}/alice/work"}}'.encode()),
            ("out", f"docs/x.md:5:ssh box:{HOME}/alice".encode()),
            ("out", f'docs/x.md:6:"a\\n{HOME}/alice/x"'.encode()),
            ("err", FIX),
        ),
        1,
    )


def test_placeholders_and_segments_pass(tmp_path: Path) -> None:
    """A placeholder user, $HOME, ~, a home segment inside a longer path, the bare home root."""
    text = (
        f"{HOME}/<user>/x {USERS}/<user>/x $HOME/x ~/x ${{HOME}}/x\n"
        f"/var/x{HOME}/src/ $t{HOME}/alice/ ./{HOME[1:]}/alice ~{HOME}/alice\n"
        f"{HOME}/ {HOME}/*/x {HOME}/$USER/x\n"
    )
    assert check(tmp_path / "r", {"docs/x.md": text.encode()}) == ok(1)


def test_exemptions_pass_only_in_their_scope(tmp_path: Path) -> None:
    """Vendored skills, .skillfile/, Spec Chat's runtime and style, the licence texts pass; the
    same line in a kit skill, a spec, NOTICE, the licences' README, the judgment suites' label
    data and the tapes fails."""
    vendored = next(
        e[2] for e in (ln.split() for ln in SKILLFILE.splitlines()) if e[:1] == ["github"]
    )
    line = f"{HOME}/alice/x"
    exempt = [
        f".agents/skills/{vendored}/SKILL.md",
        ".skillfile/patches/x.patch",
        "docs/specs/.viz/x.js",
        "docs/specs/.style/x.css",
        "LICENSE",
        "LICENSES/x.MIT.txt",
    ]
    for i, path in enumerate(exempt):
        assert check(tmp_path / f"e{i}", {path: f"{line}\n".encode()}) == ok(0), path
    scoped = [
        ".agents/skills/verify-octo-feather/SKILL.md",
        f".agents/skills/{vendored}-x/SKILL.md",
        "docs/specs/quality.spec.html",
        "NOTICE",
        "LICENSES/README.md",
        "evals/judgment-x/cases.json",
        "evals/judgment-x/reference/expectations.json",
        "tests/gate/kit/testkit/recordings/x.json",
    ]
    for i, path in enumerate(scoped):
        want = Report((("out", f"{path}:1:{line}".encode()), ("err", FIX)), 1)
        assert check(tmp_path / f"s{i}", {path: f"{line}\n".encode()}) == want, path


def test_binary_file_with_home_path_fails(tmp_path: Path) -> None:
    """A home path in a file grep calls binary (a NUL byte, or the line not UTF-8) fails, the file
    refused by name (as check_refs, #1117)."""
    for i, text in enumerate(
        [f"{HOME}/alice/x\0\n".encode(), b"\xff " + HOME.encode() + b"/a/x\n"]
    ):
        found = check(tmp_path / str(i), {"docs/x.bin": text})
        named = b"check-home-paths: docs/x.bin: binary file matches"
        assert found == Report((("err", named), ("err", FIX)), 1), text


def test_unreadable_file_fails_closed(tmp_path: Path) -> None:
    root = tmp_path / "r"
    root.mkdir()
    (root / "Skillfile").write_text(SKILLFILE, encoding="utf-8")
    (root / "x.md").symlink_to("missing")
    why = b"check-home-paths: cannot read x.md (No such file or directory); the check cannot pass"
    assert check_home_paths(root, ["x.md"]) == Report((("err", why),), 1)
