#!/usr/bin/env python3
"""Pi's session record of a reach probe (scripts/reach.py, its probe), as the kit tests' Pi stubs
write it: classify-stub/pi and pi_agent.py, whose callers have no real Pi or route. A print-mode
run (-p) with --session-dir, --model V/ID and --no-context-files (no role launch passes it), no
--mode and no extension (-e): one session file there, Pi's
entries at its pin (pi-version): header, model_change, the user's prompt and an assistant answer
`ok` recorded as provider V, model ID; `ok` on stdout. The proof's window ask (`--list-models`
with --no-context-files) answered as Pi with no model to list: no window. Any other run: not one
(answered False)."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from pathlib import Path


def answered(argv: list[str]) -> bool:
    """Whether ARGV is a reach probe, answered (the header) when it is."""
    if "--list-models" in argv and "--no-context-files" in argv:
        return True
    probe = ("-p", "--session-dir", "--model", "--no-context-files")
    if any(f not in argv for f in probe) or "-e" in argv or "--mode" in argv:
        return False
    d = Path(argv[argv.index("--session-dir") + 1])
    vendor, _, mid = argv[argv.index("--model") + 1].partition("/")
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    sid = str(uuid.uuid4())
    prompt = argv[argv.index("-p") + 1]
    entries = [
        {"type": "session", "version": 3, "id": sid, "timestamp": now, "cwd": str(Path.cwd())},
        {"type": "model_change", "id": "m1", "parentId": None, "timestamp": now,
         "provider": vendor, "modelId": mid},
        {"type": "message", "id": "u1", "parentId": "m1", "timestamp": now,
         "message": {"role": "user", "content": [{"type": "text", "text": prompt}],
                     "timestamp": 0}},
        {"type": "message", "id": "a1", "parentId": "u1", "timestamp": now,
         "message": {"role": "assistant", "content": [{"type": "text", "text": "ok"}],
                     "api": "openai-completions", "provider": vendor, "model": mid,
                     "stopReason": "stop", "timestamp": 0}},
    ]  # fmt: skip
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{now.replace(':', '-')}_{sid}.jsonl").write_text(
        "".join(json.dumps(e) + "\n" for e in entries)
    )
    print("ok")  # noqa: T201
    return True


# As a command (`pi_probe.py ARGS`; tests/fixtures/pi-probe/pi, a link to it, a stub `pi` a
# tests/*.sh puts first on PATH for the one launch that makes its box's proof): exit 0 when ARGS
# was a probe it answered, 3 when not. A shell stand-in's opening line runs it (PROBE_LINE).
PROBE_LINE = 'case " $* " in *" --no-context-files "*) exec {py} {me} "$@" ;; esac\n'


def probe_line(py: str) -> str:
    """The line a shell stand-in for Pi opens with to answer a launch's reach probe under PY."""
    return PROBE_LINE.format(py=py, me=Path(__file__).resolve())


if __name__ == "__main__":
    import sys

    sys.exit(0 if answered(sys.argv[1:]) else 3)
