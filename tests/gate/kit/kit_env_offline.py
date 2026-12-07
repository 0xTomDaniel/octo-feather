"""The scenario of tests/gate/kit/test_kit_env_offline.py (its item), this file its command
(testkit.main): a kit command run in the kit's locked environment (scripts/kit_env.py,
kit_python) on an install whose environment is behind its lock, offline (issue 1524).

Seam (ticket #1524, recorded before any test): issue-lifecycle#acceptance-kit-env-offline,
`octo-feather-contract` run as a command from a scratch dir. The install is a copy of the kit's
scripts, schemas and uv pins (pyproject.toml, uv.lock, .python-version, mise.toml, mise.lock)
under the scratch root, its environment synced from the box's uv cache without the kit's locked
jsonschema, which octo-feather-contract needs (the caller's python3, a fresh scratch venv first on
PATH, lacks it, so the command re-runs itself through kit_python). uv is the real one, its Pythons
the box's (tool_homes), never a download, the network never reached (--offline).

  offline  with an empty uv cache (UV_CACHE_DIR), `octo-feather-contract --help` exits 1 naming
           the install, that its environment is behind its lock and `octo-feather-lane
           kit-refresh`, and nothing of uv's (no "Failed to download"), no usage printed; the
           same install with the box's uv cache, which holds jsonschema: `--help` prints the
           usage and exits 0, and a run on an empty dir exits 1 naming no qc.toml (the script's
           own stderr), as today.
"""

from __future__ import annotations

import os
import shutil
import sys

from testkit import ROOT, Scratch, main, tool_homes

PINS = ("pyproject.toml", "uv.lock", ".python-version", "mise.toml", "mise.lock")


def show(line: str) -> None:
    print(line)  # noqa: T201  (the scenario's account, as qc captures it)


def offline(s: Scratch) -> None:
    k = s.root / "kit-install"
    for d in ("scripts", "schemas"):
        shutil.copytree(ROOT / d, k / d, symlinks=True)
    for f in PINS:
        shutil.copy2(ROOT / f, k / f)
    homes = tool_homes()
    s.env.update(homes | {"UV_PYTHON_DOWNLOADS": "never"})
    s.env.pop("VIRTUAL_ENV", None)
    # The caller's python3: a fresh venv (no packages) first on PATH. The gate's own python3 and
    # a box's system one may hold jsonschema (the GitHub runner's does).
    caller = s.root / "caller-python"
    s.run(["uv", "venv", "--offline", "--quiet", "--python", sys.executable, str(caller)])
    s.env["PATH"] = f"{caller / 'bin'}{os.pathsep}{s.env['PATH']}"
    lacks = "import importlib.util as u, sys; sys.exit(u.find_spec('jsonschema') is None)"
    s.run(["python3", "-c", lacks], want=1)  # so the command re-runs itself by kit_python
    sync = ["uv", "sync", "--locked", "--offline", "--no-dev", "--quiet"]
    s.run([*sync, "--no-install-package", "jsonschema"], cwd=k)
    assert not list(k.glob(".venv/lib/python*/site-packages/jsonschema")), "jsonschema synced"
    empty = s.root / "uv-cache-empty"
    empty.mkdir()
    cwd = s.root / "work"
    cwd.mkdir()
    cmd = [str(k / "scripts" / "octo-feather-contract")]

    r = s.run([*cmd, "--help"], cwd=cwd, env={"UV_CACHE_DIR": str(empty)}, want=1)
    assert r.out == "", r.out
    assert "usage:" not in r.err, r.err
    assert f"kit install {k}'s environment is behind its lock (uv.lock)" in r.err, r.err
    assert "refresh it with `octo-feather-lane kit-refresh`, then rerun" in r.err, r.err
    assert "Failed to download" not in r.err, r.err
    show(f"--help, jsonschema in no uv cache, offline: exit 1, {r.err}")

    r = s.run([*cmd, "--help"], cwd=cwd)
    assert r.err == "usage: octo-feather-contract [REPO-OR-QC.TOML]   (default ./qc.toml)", r.err
    show(f"--help, jsonschema in the uv cache: exit 0, {r.err}")
    r = s.run(cmd, cwd=cwd, want=1)
    assert r.err.startswith("octo-feather-contract: no qc.toml at ./qc.toml: "), r.err
    show(f"on an empty dir: exit 1, {r.err}")


if __name__ == "__main__":
    main(offline)
