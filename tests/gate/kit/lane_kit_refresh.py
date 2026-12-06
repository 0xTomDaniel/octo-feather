"""The scenarios of tests/gate/kit/test_lane_kit_refresh.py (its items), this file their command
(testkit.main): `octo-feather-lane kit-refresh`, the kit install refreshed as post-merge step 3
refreshes it (issue 1522), and the lane start before and after it, offline.

Seam (ticket #1522, recorded before any test): issue-lifecycle#acceptance-lane-start-kit-refreshed,
`octo-feather-lane kit-refresh` and `octo-feather-lane start` run as commands, in lane_start.py's
Herdr world (lane_start.herdr_world: its Herdr stand-in, a scratch kit install clone of a local
origin, OCTO_FEATHER_KIT_INSTALL, the director's target clone). GitHub is the testkit gh on a tape
only (testkit/recordings/lane-kit-refresh.json: real gh 2.102.0's answers to start's two reads,
`repo view` and `issue view 1457`, on 0xTomDaniel/octo-feather, 2026-12-06; the store is frozen,
scripts/check-fake-gh). The brake's route is a closed port (usage not read). The install's
own justfile recipes (vendored-fetch, install-check) record their call; `pnpm install` is
testkit/argv_recorder.sh, as in tests/gate/kit/lane_post_merge.py; uv is the real one, never a
stand-in, and the locked package a tiny wheel built here (zipfile), resolved from its path offline.

  refreshed  the install synced at B (pyproject.toml and uv.lock, no dependency), main on its
           origin at M, whose lock adds the wheel's package tinyp: start refuses naming the install,
           that it is behind main and kit-refresh, nothing made; kit-refresh fast-forwards the
           install to M, runs each refresh step ok, then uv's check of its environment against its
           lock ok, and the environment holds tinyp; start again starts the lane: exit 0,
           `key=gh1457 pane=<pane> issue=1457`, the worktree <checkout>-gh1457 on branch gh1457,
           the supervisor gh1457 at that pane in Herdr, lanes/gh1457.toml.
  env_behind  the install at main, its lock requiring tinyp, synced by uv, passes start's kit step
           (stopping at step read, no pane given); tinyp then uninstalled from its environment (uv
           pip uninstall): the director's start --new exits 1 at step kit naming the install, that
           its environment is behind its lock (what uv's check said) and kit-refresh; no ticket
           filed (no gh call), no worktree, branch, workspace or lane record (issue 1523,
           issue-lifecycle#acceptance-lane-start-kit-env; seam: `octo-feather-lane start`).
  kept     an install dirty, on another branch, or diverged from main: kit-refresh exits 1 naming
           why as step 3 does, the install's HEAD, branch and files as they were, no refresh step.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import zipfile
from typing import TYPE_CHECKING

import tomllib
from lane_start import BRIEF, DIRECTOR, OUTCOME, closed, herdr_world, nothing_made, show, supervised
from testkit import HERE, Scratch, kit, main, tool_homes

if TYPE_CHECKING:
    from pathlib import Path

TAPE = HERE / "recordings" / "lane-kit-refresh.json"
TITLE = "Lane start checks the kit install's commit but not its environment"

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


def seeded(s: Scratch) -> Path:
    """A clone of the kit's scratch origin, to push main from."""
    seed = s.root / "kit-seed"
    s.run(["git", "clone", "-q", str(s.root / "kit-origin.git"), str(seed)])
    return seed


def behind(s: Scratch, env: dict[str, str]) -> tuple[Path, str, str]:
    """S's kit install synced at B (no dependency), main on its origin at M, whose uv.lock adds
    tinyp; the install, B and M."""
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
    return k, b, m


def refreshed(s: Scratch) -> None:
    d, checkout, _ = herdr_world(s)
    s.gh.store("tape.json", json.loads(TAPE.read_text()))
    env = tools(s)
    k, b, m = behind(s, env)

    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    start = [kit("octo-feather-lane"), "start", "1457", "--goal", TITLE, "--outcome", OUTCOME]
    start += ["--brief-file", str(brief)]
    err = s.run(start, cwd=checkout, env=DIRECTOR | env, want=1).err
    assert f"kit install {k} at {b} is behind main on its origin ({m}" in err, err
    assert "refresh it with octo-feather-lane kit-refresh, then rerun" in err, err
    nothing_made(s, d, checkout, "gh1457")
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

    closed(s)
    # The director reflected just now, so the start's background director reflection is not due
    # (`octo-feather-lane reflect --help`, --due): its report's own gh reads (the prior counts,
    # #1491) stay out of the start's.
    state = s.home / ".local" / "state" / "octo-feather"
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reflected = {"at": now, "kind": "reflection", "findings": 0, "questions": ["owner-asked"]}
    (state / "director.handoffs.jsonl").write_text(json.dumps(reflected) + "\n")
    r = s.run(start, cwd=checkout, env=DIRECTOR | env)
    last = r.out.split("\n")[-1]
    assert re.fullmatch(r"key=gh1457 pane=\S+ issue=1457", last), r.out
    pane = supervised(d, "gh1457")
    assert last == f"key=gh1457 pane={pane} issue=1457", r.out
    wt = checkout.with_name("target-gh1457")
    assert s.git(wt, "rev-parse", "--abbrev-ref", "HEAD") == "gh1457"
    rec = tomllib.loads((state / "lanes" / "gh1457.toml").read_text())
    want = {"supervisor": pane, "repository": "0xTomDaniel/octo-feather", "issue": "gh1457"}
    assert {k: rec[k] for k in want} == want, rec
    assert s.gh.log() == [
        "repo view --json nameWithOwner",
        "issue view 1457 --json number,title,body,state,url,parent,subIssues,blockedBy",
    ], s.gh.log()
    show(f"start again: exit 0, {last}; worktree {wt.name} on gh1457, lanes/gh1457.toml {rec}")


def env_behind(s: Scratch) -> None:
    d, checkout, _ = herdr_world(s)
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
    paneless = {"OCTO_FEATHER_ROLE": "director"}  # stops at step read, after step kit
    err = s.run(start, cwd=checkout, env=paneless | env, want=1).err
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
    assert s.gh.log() == [], s.gh.log()  # no ticket filed, none read
    assert sorted(p.name for p in checkout.parent.iterdir()) == ["target"]  # no worktree
    assert s.git(checkout, "branch", "--format=%(refname:short)") == "main"
    calls = (d / "log").read_text().splitlines() if (d / "log").exists() else []
    assert calls == [], calls  # no workspace, tab or agent
    assert not (d / "prompts").exists()
    lanes = s.home / ".local" / "state" / "octo-feather" / "lanes"
    assert not lanes.exists() or not list(lanes.iterdir()), list(lanes.iterdir())
    show(f"tinyp removed from its environment: start exit 1, {err}")


def kept(s: Scratch) -> None:
    _, checkout, _ = herdr_world(s)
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
