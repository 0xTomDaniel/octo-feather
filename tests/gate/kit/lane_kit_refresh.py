"""The scenarios of tests/gate/kit/test_lane_kit_refresh.py (its items), this file their command
(testkit.main): `octo-feather-lane kit-refresh`, the kit install refreshed as post-merge step 3
refreshes it (issue 1522), and the lane start before and after it, offline.

Seam (ticket #1522, recorded before any test): issue-lifecycle#acceptance-lane-start-kit-refreshed,
`octo-feather-lane kit-refresh` run as a command, from the director's checkout of a scratch
target, the kit install (OCTO_FEATHER_KIT_INSTALL) a scratch clone of a local origin; no gh or
Herdr is reached (the fake gh's store is frozen, scripts/check-fake-gh). The install's
own justfile recipes (vendored-fetch, install-check) record their call; `pnpm install` is
testkit/argv_recorder.sh, as in tests/gate/kit/lane_post_merge.py; uv is the real one, never a
stand-in, and the locked package a tiny wheel built here (zipfile), resolved from its path offline.

  refreshed  the install synced at B (pyproject.toml and uv.lock, no dependency), main on its
           origin at M, whose lock adds the wheel's package tinyp: start refuses naming the install,
           that it is behind main and kit-refresh, nothing made; kit-refresh fast-forwards the
           install to M, runs each refresh step ok, then uv's check of its environment against its
           lock ok, and the environment holds tinyp; start again passes its kit step, stopping
           at the next, read, on the pane it is run from (none here: the full start after a
           refresh is the verify skill's lane-start drive, features/lane-start.md).
  env_behind  the install at main, its lock requiring tinyp, synced by uv, passes start's kit step;
           tinyp then uninstalled from its environment (uv pip uninstall): start --new exits 1 at
           step kit naming the install, that its environment is behind its lock (what uv's check
           said) and kit-refresh, no ticket filed (no gh call), nothing made (issue 1523,
           issue-lifecycle#acceptance-lane-start-kit-env; seam: `octo-feather-lane start`).
  kept     an install dirty, on another branch, or diverged from main: kit-refresh exits 1 naming
           why as step 3 does, the install's HEAD, branch and files as they were, no refresh step.
"""

from __future__ import annotations

import os
import zipfile
from typing import TYPE_CHECKING

from lane_start import BRIEF, OUTCOME, TITLE, nothing_made, show
from testkit import HERE, Scratch, kit, main, tool_homes

if TYPE_CHECKING:
    from pathlib import Path

DIRECTOR = {"OCTO_FEATHER_ROLE": "director"}  # no HERDR_PANE_ID: a start stops at step read

PIN = "{}.{}.{}".format(*__import__("sys").version_info[:3])  # an installed Python
JUSTFILE = (
    "vendored-fetch:\n"
    "    @printf '%s\\0' just '{{invocation_directory()}}' vendored-fetch >>\"$ARGV_LOG\"; "
    'echo >>"$ARGV_LOG"\n\n'
    "install-check target:\n"
    "    @printf '%s\\0' just '{{invocation_directory()}}' install-check '{{target}}' "
    '>>"$ARGV_LOG"; echo >>"$ARGV_LOG"\n'
)
PYPROJECT = (
    '[project]\nname = "k"\nversion = "0"\nrequires-python = ">=3.10"\ndependencies = [{}]\n'
)
WHEEL = "tinyp-0.1-py3-none-any.whl"
CHECK = "environment check ok (uv sync --locked --offline --check)"


def tinyp(at: Path) -> None:
    """The wheel of package tinyp 0.1 in AT, written by hand: a real wheel uv installs offline."""
    info = "tinyp-0.1.dist-info"
    with zipfile.ZipFile(at / WHEEL, "w") as z:
        z.writestr("tinyp/__init__.py", "")
        z.writestr(f"{info}/METADATA", "Metadata-Version: 2.1\nName: tinyp\nVersion: 0.1\n")
        tags = "Wheel-Version: 1.0\nGenerator: hand\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
        z.writestr(f"{info}/WHEEL", tags)
        z.writestr(f"{info}/RECORD", "")


def tools(s: Scratch) -> dict[str, str]:
    """The refresh's tools: pnpm the recorder first on PATH (ARGV_LOG), the real uv and just; uv's
    own Pythons and cache (tool_homes), never a download."""
    rec = s.root / "rec"
    rec.mkdir()
    (rec / "pnpm").symlink_to(HERE / "argv_recorder.sh")
    homes = tool_homes()
    return {
        "PATH": f"{rec}{os.pathsep}{s.env['PATH']}",
        "ARGV_LOG": str(s.root / "argv.log"),
        "UV_PYTHON_DOWNLOADS": "never",
        "UV_CACHE_DIR": homes["UV_CACHE_DIR"],
        "UV_PYTHON_INSTALL_DIR": homes["UV_PYTHON_INSTALL_DIR"],
    }


def calls(s: Scratch) -> list[list[str]]:
    log = s.root / "argv.log"
    return [x.split("\0")[:-1] for x in log.read_text().splitlines()] if log.exists() else []


def world(s: Scratch) -> Path:
    """S's scratch state dir, a kit origin with one commit, the install cloned from it
    (OCTO_FEATHER_KIT_INSTALL) and the director's checkout of a target; the checkout."""
    for k in [k for k in s.env if k.startswith(("HERDR_", "OCTO_FEATHER_"))]:
        del s.env[k]
    s.env["XDG_STATE_HOME"] = str(s.home / ".local" / "state")
    s.env["PI_CODING_AGENT_DIR"] = str(s.root / "pi-agent")
    (s.home / ".local" / "state" / "octo-feather").mkdir(parents=True)
    s.identity()
    kit_origin, kit_install = s.root / "kit-origin.git", s.root / "kit-install"
    s.run(["git", "init", "-q", "--bare", "-b", "main", str(kit_origin)])
    s.run(["git", "clone", "-q", str(kit_origin), str(kit_install)])
    s.git(kit_install, "commit", "-q", "--allow-empty", "-m", "kit")
    s.git(kit_install, "push", "-q", "origin", "main")
    s.env["OCTO_FEATHER_KIT_INSTALL"] = str(kit_install)
    checkout = s.root / "src" / "target"
    s.run(["git", "init", "-q", "-b", "main", str(checkout)])
    s.git(checkout, "commit", "-q", "--allow-empty", "-m", "first")
    return checkout


def seeded(s: Scratch) -> Path:
    """A clone of the kit's scratch origin, to push main from."""
    seed = s.root / "kit-seed"
    s.run(["git", "clone", "-q", str(s.root / "kit-origin.git"), str(seed)])
    return seed


def refreshed(s: Scratch) -> None:
    checkout, d = world(s), s.root / "herdr"
    env = tools(s)
    k, seed = s.root / "kit-install", seeded(s)
    files = {".gitignore": ".venv/\n", ".python-version": f"{PIN}\n", "justfile": JUSTFILE}
    for f, text in (files | {"pyproject.toml": PYPROJECT.format("")}).items():
        (seed / f).write_text(text)
    s.run(["uv", "lock", "--offline"], cwd=seed, env=env)
    s.git(seed, "add", "-A")
    s.git(seed, "commit", "-qm", "b")
    s.git(seed, "push", "-q", "origin", "main")
    s.git(k, "pull", "-q", "--ff-only")
    s.run(["uv", "sync", "--locked", "--offline", "--quiet"], cwd=k, env=env)
    b = s.git(k, "rev-parse", "HEAD")
    tinyp(seed)
    (seed / "pyproject.toml").write_text(
        PYPROJECT.format('"tinyp"') + f'\n[tool.uv.sources]\ntinyp = {{ path = "{WHEEL}" }}\n'
    )
    s.run(["uv", "lock", "--offline"], cwd=seed, env=env)
    s.git(seed, "add", "-A")
    s.git(seed, "commit", "-qm", "m: tinyp")
    s.git(seed, "push", "-q", "origin", "main")
    m = s.git(seed, "rev-parse", "HEAD")
    show(f"install {k} synced at {b[:12]}; main at {m[:12]}, its uv.lock adding tinyp")

    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    start = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    start += ["--brief-file", str(brief)]
    err = s.run(start, cwd=checkout, env=DIRECTOR | env, want=1).err
    assert f"kit install {k} at {b} is behind main on its origin ({m}" in err, err
    assert "refresh it with octo-feather-lane kit-refresh, then rerun" in err, err
    nothing_made(s, d, checkout)
    show(f"start, install behind: exit 1, {err}")

    r = s.run([kit("octo-feather-lane"), "kit-refresh"], cwd=checkout, env=DIRECTOR | env)
    want = (
        f"kit refresh: ok: kit install {k} fast-forwarded {b[:12]}..{m[:12]}; just vendored-fetch"
        f" ok; uv sync --locked ok; pnpm install --frozen-lockfile ok; just install-check"
        f" {checkout} ok (no mise.toml: mise install skipped); {CHECK}"
    )
    assert r.out == want, r.out
    assert s.git(k, "rev-parse", "HEAD") == m
    assert calls(s) == [
        ["just", str(k), "vendored-fetch"],
        ["pnpm", str(k), "install", "--frozen-lockfile"],
        ["just", str(k), "install-check", str(checkout)],
    ], calls(s)
    assert list(k.glob(".venv/lib/python*/site-packages/tinyp/__init__.py")), "no tinyp synced"
    show(f"kit-refresh: exit 0, {r.out}")

    err = s.run(start, cwd=checkout, env=DIRECTOR | env, want=1).err
    assert "step kit" not in err, err
    assert "step read: no HERDR_PANE_ID: run the lane start from the director's pane" in err, err
    nothing_made(s, d, checkout)
    show(f"start again: past step kit, {err}")


def env_behind(s: Scratch) -> None:
    checkout, d = world(s), s.root / "herdr"
    env = tools(s)
    k, seed = s.root / "kit-install", seeded(s)
    tinyp(seed)
    files = {".gitignore": ".venv/\n", ".python-version": f"{PIN}\n"}
    source = f'\n[tool.uv.sources]\ntinyp = {{ path = "{WHEEL}" }}\n'
    pyproject = PYPROJECT.format('"tinyp"') + source
    for f, text in (files | {"pyproject.toml": pyproject}).items():
        (seed / f).write_text(text)
    s.run(["uv", "lock", "--offline"], cwd=seed, env=env)
    s.git(seed, "add", "-A")
    s.git(seed, "commit", "-qm", "m: tinyp")
    s.git(seed, "push", "-q", "origin", "main")
    s.git(k, "pull", "-q", "--ff-only")
    s.run(["uv", "sync", "--locked", "--offline", "--quiet"], cwd=k, env=env)
    m = s.git(seed, "rev-parse", "HEAD")
    assert s.git(k, "rev-parse", "HEAD") == m

    body, brief = s.root / "body.md", s.root / "brief.md"
    body.write_text("b\n")
    brief.write_text(BRIEF)
    start = [kit("octo-feather-lane"), "start", "--new", TITLE, "--body-file", str(body)]
    start += ["--goal", TITLE, "--outcome", OUTCOME, "--brief-file", str(brief)]
    err = s.run(start, cwd=checkout, env=DIRECTOR | env, want=1).err
    assert "step kit" not in err, err
    assert "step read: no HERDR_PANE_ID" in err, err
    show(f"install {k} at main {m[:12]}, tinyp synced: start passes step kit, {err}")

    s.run(["uv", "pip", "uninstall", "--offline", "--python", str(k / ".venv"), "tinyp"], env=env)
    assert not list(k.glob(".venv/lib/python*/site-packages/tinyp/__init__.py"))
    err = s.run(start, cwd=checkout, env=DIRECTOR | env, want=1).err
    assert err.startswith(
        f"octo-feather-lane start: step kit: kit install {k} at {m}: its environment is behind its"
        " lock (uv sync --locked --offline --check: "
    ), err
    assert "tinyp" in err, err
    assert err.rstrip().endswith(
        "); nothing made: refresh it with octo-feather-lane kit-refresh, then rerun"
    ), err
    assert s.gh.log() == [], s.gh.log()
    nothing_made(s, d, checkout)
    show(f"tinyp removed from its environment: start exit 1, {err}")


def kept(s: Scratch) -> None:
    checkout = world(s)
    env = tools(s)
    k, seed = s.root / "kit-install", seeded(s)
    s.git(seed, "commit", "-q", "--allow-empty", "-m", "kit moved")
    s.git(seed, "push", "-q", "origin", "main")
    b = s.git(k, "rev-parse", "HEAD")
    m12 = s.git(seed, "rev-parse", "HEAD")[:12]
    cmd = [kit("octo-feather-lane"), "kit-refresh"]

    def refused(why: str, head: str, branch: str) -> None:
        err = s.run(cmd, cwd=checkout, env=DIRECTOR | env, want=1).err
        assert err.startswith(f"octo-feather-lane kit-refresh: kit install {k} {why}"), err
        assert (s.git(k, "rev-parse", "HEAD"), s.git(k, "branch", "--show-current")) == (
            head,
            branch,
        )
        assert calls(s) == [], calls(s)
        show(f"kit-refresh: exit 1, {err}")

    (k / "stray").write_text("x\n")
    refused("is dirty (?? stray): commit, move or drop those changes there", b, "main")
    assert (k / "stray").read_text() == "x\n"
    (k / "stray").unlink()
    s.git(k, "switch", "-q", "-c", "side")
    refused("is on side, not main: nothing was changed", b, "side")
    s.git(k, "switch", "-q", "main")
    s.git(k, "commit", "-q", "--allow-empty", "-m", "mine")
    d = s.git(k, "rev-parse", "HEAD")
    refused(f"at {d[:12]} has diverged from merge commit {m12}: nothing was changed", d, "main")


if __name__ == "__main__":
    main(refreshed, env_behind, kept)
