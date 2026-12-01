#!/usr/bin/env python3
"""Ship each vendored pin's upstream licence files in LICENSES/, byte for byte (#1387, #237).

Owner ruling on #237, 2026-12-01: the licence texts of every vendored pin ship with the copies,
from upstream at the pin, never retyped. This script is the one writer and the check.

    licenses.py           write LICENSES/ from the vendored-fetch cache: each pin's licence
                          files and LICENSES/README.md (which names each file's repo, path and
                          commit); extras removed; rerun: no change
    licenses.py --check   change nothing; print each LICENSES/ file that differs from its
                          upstream file at the pin, is missing, or is extra; exit 1 on any, else 0

Pins: every Skillfile `github` line (vendored skills; fetch-only and carried pins are out of
scope, NOTICE covers those). Each pinned repo needs a row in LICENCE_DIRS, else exit 1 naming
it. A pin's licence files are the regular files in its row's folder at the pin named LICENSE or
NOTICE (any extension, case-insensitive), or COPYING; a pin with no LICENSE or COPYING
there exits 1 naming it.

Upstream bytes come only from the cache `just vendored-fetch` fills
(${XDG_CACHE_HOME:-~/.cache}/octo-feather/skillfile/git/<owner>/<repo>/<sha>.git, as
scripts/check-vendored reads it), authenticated offline: the commit must hash to the pin, and
every tree and blob on the way must hash to its id. Missing or not authentic: exit 1 naming
`just vendored-fetch`. Stdlib only.
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "LICENSES"
README = "README.md"
TAG = "licenses"

# Pinned repo -> (folder holding its licence at the pin, "" for the root; SPDX id for the file name).
LICENCE_DIRS = {
    "mattpocock/skills": ("", "MIT"),
    "cursor/plugins": ("pstack", "MIT"),  # pstack's own licence; the repo root has none at the pin
    "schpet/linear-cli": ("", "ISC"),
    "vercel-labs/agent-browser": ("", "Apache-2.0"),
}
LICENCE_NAME = re.compile(r"(?i)^(licen[cs]e|copying)(\.[a-z]+)?$")
NOTICE_NAME = re.compile(r"(?i)^notice(\.[a-z]+)?$")


class Failure(Exception):
    pass


def cache_dir() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return Path(base) / "octo-feather" / "skillfile" / "git"


def pins() -> list[str]:
    """repo@sha of every Skillfile `github` line, in file order, once each."""
    out: list[str] = []
    for line in (ROOT / "Skillfile").read_text().splitlines():
        f = line.split()
        if len(f) >= 4 and f[0] == "github" and f[3] not in out:
            out.append(f[3])
    return out


def obj(gd: Path, oid: str, kind: str) -> bytes:
    """One git object's body, re-hashed against its id."""
    r = subprocess.run(["git", "--git-dir", str(gd), "cat-file", kind, oid], capture_output=True, check=False)  # noqa: S607
    if r.returncode != 0 or hashlib.sha1(f"{kind} {len(r.stdout)}\0".encode() + r.stdout).hexdigest() != oid:  # noqa: S324
        raise Failure(f"{kind} {oid} in {gd} is missing or does not hash to its id")
    return r.stdout


def tree(gd: Path, oid: str) -> list[tuple[str, str, str]]:
    raw, out, i = obj(gd, oid, "tree"), [], 0
    while i < len(raw):
        sp = raw.index(b" ", i)
        nul = raw.index(b"\0", sp)
        out.append((raw[i:sp].decode(), raw[sp + 1 : nul].decode(), raw[nul + 1 : nul + 21].hex()))
        i = nul + 21
    return out


def upstream(pin: str) -> dict[str, tuple[str, bytes]]:
    """LICENSES/ name -> (upstream path, bytes) of one pin's licence files."""
    repo, sha = pin.split("@", 1)
    if repo not in LICENCE_DIRS:
        raise Failure(f"pin {pin} has no row in LICENCE_DIRS (evidence/gh237/licenses.py); its licence is missing")
    folder, spdx = LICENCE_DIRS[repo]
    gd = cache_dir() / repo / f"{sha}.git"
    if not gd.is_dir():
        raise Failure(f"pin {pin} is not cached at {gd}; run `just vendored-fetch`")
    commit = obj(gd, sha, "commit").split(b"\n", 1)[0].split()
    if len(commit) != 2 or commit[0] != b"tree":
        raise Failure(f"commit {sha} has no tree")
    t = commit[1].decode()
    for comp in filter(None, folder.split("/")):
        hit = [oid for mode, n, oid in tree(gd, t) if n == comp and mode == "40000"]
        if not hit:
            raise Failure(f"pin {pin} has no folder {folder}")
        t = hit[0]
    slug = repo.replace("/", "-") + (f"-{folder.replace('/', '-')}" if folder else "")
    out: dict[str, tuple[str, bytes]] = {}
    for mode, n, oid in tree(gd, t):
        if mode not in ("100644", "100755"):
            continue
        kind = spdx if LICENCE_NAME.match(n) else "NOTICE" if NOTICE_NAME.match(n) else None
        if kind:
            out[f"{slug}.{kind}.txt"] = (f"{folder}/{n}" if folder else n, obj(gd, oid, "blob"))
    if not any(LICENCE_NAME.match(p.rsplit("/", 1)[-1]) for p, _ in out.values()):
        raise Failure(f"pin {pin} has no licence file in {folder or 'its root'}; its licence is missing")
    return out


def expected() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    rows: list[str] = []
    for pin in pins():
        repo, sha = pin.split("@", 1)
        for name, (path, data) in sorted(upstream(pin).items()):
            files[name] = data
            rows.append(f"- `{name}`: `{path}` of https://github.com/{repo} at commit {sha}")
    readme = [
        "# Licences of the vendored skills",
        "",
        "Each file here is an upstream licence or notice file, byte for byte, of a Skillfile `github` pin",
        "(the vendored skills under .agents/skills/; attribution: NOTICE). Written and checked by",
        "`evidence/gh237/licenses.py` (`--check`) from the cache `just vendored-fetch` fills.",
        "",
        *rows,
        "",
    ]
    files[README] = "\n".join(readme).encode()
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--check", action="store_true", help="change nothing; exit 1 naming each differing file")
    a = ap.parse_args()
    try:
        want = expected()
    except Failure as e:
        print(f"{TAG}: {e}", file=sys.stderr)
        return 1
    have = {p.name for p in OUT.iterdir()} if OUT.is_dir() else set()
    bad = 0
    for name in sorted(have | set(want)):
        p = OUT / name
        if name not in want:
            why = "extra (no pin holds it)"
        elif not p.is_file() or p.is_symlink():
            why = "missing"
        elif p.read_bytes() != want[name]:
            why = "differs from its upstream file at the pin"
        else:
            continue
        if a.check:
            print(f"{TAG}: LICENSES/{name} {why}", file=sys.stderr)
            bad += 1
        elif name in want:
            OUT.mkdir(exist_ok=True)
            p.write_bytes(want[name])
            print(f"{TAG}: wrote LICENSES/{name}")
        else:
            p.unlink()
            print(f"{TAG}: removed LICENSES/{name}")
    if a.check:
        print(f"{TAG}: {'ok' if not bad else f'{bad} file(s) wrong'} ({len(want)} files)", file=sys.stderr if bad else sys.stdout)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
