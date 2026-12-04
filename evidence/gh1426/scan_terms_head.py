#!/usr/bin/env python3
"""Count an audit's term classes in the tracked files of HEAD (#1427, parent #1426, #237).

Owner ruling 2026-12-02 on #237: the kit's tracked files name no private source; the ported
python and typescript skills stay, reading as the kit's own. This script is the proof, kept as
evidence.

    scan_terms_head.py AUDIT CLASS [CLASS ...]

    AUDIT   the audit's scan script (e.g. ~/scratch/public-audit-20261130/scan_terms.py, local
            only). Its module-level `C = {class: regex, ...}` dict is read by parsing the source
            (ast), never by running it; no class's regex is copied into the repo.
    CLASS   a key of that dict (e.g. private_upstream_repo).

Scope is every blob in HEAD's tree (`git ls-tree -r HEAD`), read from the object store, so a
working-tree edit not yet committed does not count. Each class's regex is compiled as the audit
compiles it (`re.compile`, no flags) and run over the blob's text (UTF-8, undecodable bytes
replaced), as the audit does. Per class it prints `CLASS: N matches / M files`, then each file
with a hit as `  N PATH`. It never prints a matched value. Exit 1 on any match, 0 on none, 2 on a
usage error (an unknown class, an AUDIT with no such dict).

Edits made for #1427 (the class `private_upstream_repo`; each mention removed, a sentence that only
stated provenance deleted, a sentence recording a decision kept with the phrase generalized):

    NOTICE                                   the python/typescript provenance entry only
    docs/adr/0003, docs/adr/0008, docs/adr/0013, docs/future.md

Label-data and call-log edits (text only, as evidence/gh237/generalize_paths.py's were):

    docs/specs/quality.calls.jsonl           lines 6 and 29: call text only; kind, anchors and
                                             criteria unchanged
    evals/judgment-call-evidence/cases.json  one case's input text only; expectations unchanged
    evals/judgment-ticket-slice/cases.json   one case's input text only; expectations unchanged

Left for the supervisor's spec call: docs/specs/skills.spec.html (the language-skills row).
"""

from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path


def audit_classes(audit: Path) -> dict[str, str]:
    """Return the audit's `C` dict, read from its source without running it."""
    tree = ast.parse(audit.read_text(), filename=str(audit))
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "C"
        ):
            value = ast.literal_eval(node.value)
            if isinstance(value, dict) and all(
                isinstance(k, str) and isinstance(v, str) for k, v in value.items()
            ):
                return value
    raise ValueError(f"{audit}: no module-level `C = {{class: regex}}` dict")


def head_blobs() -> list[tuple[str, str]]:
    """Return (sha, path) for every blob in HEAD's tree."""
    out = subprocess.run(
        ["git", "ls-tree", "-r", "-z", "HEAD"], capture_output=True, check=True
    ).stdout.decode()
    blobs: list[tuple[str, str]] = []
    for entry in filter(None, out.split("\0")):
        meta, path = entry.split("\t", 1)
        _, typ, sha = meta.split()
        if typ == "blob":
            blobs.append((sha, path))
    return blobs


def blob_texts(shas: list[str]) -> dict[str, str]:
    """Read each blob's text in one `git cat-file --batch` call."""
    data = subprocess.run(
        ["git", "cat-file", "--batch"],
        input="\n".join(shas).encode() + b"\n",
        capture_output=True,
        check=True,
    ).stdout
    texts: dict[str, str] = {}
    i = 0
    while i < len(data):
        nl = data.index(b"\n", i)
        sha, _, size = data[i:nl].decode().split()
        body = data[nl + 1 : nl + 1 + int(size)]
        texts[sha] = body.decode("utf-8", "replace")
        i = nl + 2 + int(size)
    return texts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("audit", type=Path, help="the audit's scan_terms.py (parsed, never run)")
    parser.add_argument("classes", nargs="+", metavar="CLASS", help="a term class of the audit")
    args = parser.parse_args()
    try:
        known = audit_classes(args.audit)
    except (OSError, SyntaxError, ValueError) as e:
        print(f"scan_terms_head: {e}", file=sys.stderr)
        return 2
    unknown = [c for c in args.classes if c not in known]
    if unknown:
        print(f"scan_terms_head: unknown class: {', '.join(unknown)}", file=sys.stderr)
        return 2
    blobs = head_blobs()
    texts = blob_texts(sorted({sha for sha, _ in blobs}))
    any_hit = False
    for cls in args.classes:
        rx = re.compile(known[cls])
        hits = [(n, path) for sha, path in blobs if (n := len(rx.findall(texts[sha])))]
        print(f"{cls}: {sum(n for n, _ in hits)} matches / {len(hits)} files")
        for n, path in hits:
            print(f"  {n} {path}")
        any_hit = any_hit or bool(hits)
    return 1 if any_hit else 0


if __name__ == "__main__":
    sys.exit(main())
