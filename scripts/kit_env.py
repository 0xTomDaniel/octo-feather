#!/usr/bin/env python3
"""The kit's locked environment, entered from a kit script: one helper, `kit_python`; and whether
an install's environment holds what its lock requires: `env_check`.

A kit script needing a pinned library (jsonschema, PyYAML, markdown-it-py; pyproject.toml,
uv.lock) runs it with `uv run --project <kit> --locked --offline --no-dev`: the locked
dependencies from the uv cache or the kit's synced .venv, never the network. uv starts with the
kit as its working directory, so a mise shim resolves the kit's own uv pin (mise.toml) wherever
the caller runs, a target pinning no uv included (#1321, #1330), and --directory keeps the
caller's directory for the script. VIRTUAL_ENV is dropped: the kit's project environment, never
the caller's. An OSError (no uv) propagates, so each caller keeps its own fix message. Standard
library only; how a command finds this module: the docstring of scripts/correction_lanes.py.
"""

import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
REFUSED = (
    "kit install {kit}'s environment is behind its lock (uv.lock), and uv cannot fill it offline:"
    " refresh it with `octo-feather-lane kit-refresh`, then rerun"
)


def kit_python(
    *args: str,
    stdin: str | None = None,
    capture: bool = False,
    env: Mapping[str, str] | None = None,
) -> "subprocess.CompletedProcess[str]":
    """`python ARGS` in the kit's locked environment, run from the caller's directory, with STDIN,
    its output CAPTURE'd (text) or the caller's, ENV (default: this process's) without
    VIRTUAL_ENV; never raises on its exit code.

    An environment env_check finds behind its lock is first entered with no script (`python -c
    ''`), uv's output captured: where uv cannot resolve it offline (a locked package in no uv
    cache), exit 1 and REFUSED (KIT named; on stderr, the caller's or captured), never uv's
    download error; where it can (the uv cache), ARGS run as today. Cost on an environment in
    sync: env_check's (about 0.1 s)."""
    cwd = str(Path.cwd())
    uv = ["uv", "run", "--directory", cwd, "--project", str(KIT), "--locked", "--offline"]
    env = {k: v for k, v in (os.environ if env is None else env).items() if k != "VIRTUAL_ENV"}
    cmd = [*uv, "--no-dev", "--quiet", "python", *args]
    if env_check() is not None:
        entered = subprocess.run(
            [*uv, "--no-dev", "--quiet", "python", "-c", ""],
            cwd=KIT,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
        )
        if entered.returncode:
            said = REFUSED.format(kit=KIT) + "\n"
            if not capture:
                sys.stderr.write(said)
            return subprocess.CompletedProcess(cmd, 1, "" if capture else None, said)
    return subprocess.run(
        cmd, cwd=KIT, env=env, input=stdin, capture_output=capture, text=True, check=False
    )


ENV_CHECK = ("uv", "sync", "--locked", "--offline", "--check")


def env_check(kit: Path = KIT) -> str | None:
    """None when KIT's environment holds what its lock requires, by uv's own check (ENV_CHECK,
    with --project KIT, from KIT, VIRTUAL_ENV dropped, no Python download): the groups `uv sync
    --locked` syncs, dev included (--no-dev reports dev packages as outdated). Else what uv said,
    its lines joined by `; `: the packages it would change and its error. Writes nothing (about
    0.1 s). An OSError (no uv) propagates, as kit_python's."""
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    p = subprocess.run(
        [*ENV_CHECK[:2], "--project", str(kit), *ENV_CHECK[2:]],
        cwd=kit,
        env=env | {"UV_PYTHON_DOWNLOADS": "never"},
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    if p.returncode == 0:
        return None
    said = [x.strip() for x in (p.stderr + p.stdout).splitlines() if x.strip()]
    return "; ".join(said) or f"exit {p.returncode}, no output"
