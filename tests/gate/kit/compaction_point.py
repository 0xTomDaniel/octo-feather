"""The scenarios of tests/gate/kit/test_compaction_point.py, this file their command (testkit.main):
each launch compacts at its model's compaction point (the rule: roles spec #launch-compaction;
#1836).

point (roles#acceptance-compaction-point): the box's settings file (the scratch XDG_CONFIG_HOME's
octo-feather/box.toml) sets the implementer's model's point at 1,000 tokens, its window 100,000.
The kit copy's `pi-role agents/implementer.md -p` on real Pi against the testkit's model provider,
which counts 300 tokens a message (provider.py --per-message) and answers the first request with a
codemode call: the first turn ends at 600 tokens, the second at 1,200. The session holds one
compaction, right after the second turn's message, keeping it, none after the first, its summary
the provider's answer; the provider answered three requests, the two turns and that summary;
pi-role's stderr says the point and the settings file.

defaults (roles#acceptance-compaction-defaults, and the ticket's demo): no box settings file, the
code reviewer's overlay `model: google/gemini-4-neon`, `thinking: medium`. `pi-role --json` for
the implementer, then the code reviewer: both start (exit 0, their args), the reviewer's
--model google/gemini-4-neon; each stderr says its model's vendor's point from the kit's list, the
spec's figures: 367,000 for anthropic, 512,000 for google.

none (roles#acceptance-compaction-none): point's bench and box file, the implementer's overlay
`model: xai/grok-5`, a model of a vendor neither the kit's list nor that file gives a point:
the same run reaches 1,200 tokens, and the session holds no compaction and the provider answered
two requests, the turns alone; pi-role's stderr says the model has no compaction point.

The bench (kit copy, target, real Pi at the kit's pin, model provider): tab_headless_same.py's."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import cast

from role_overlay import args_of, flag, overlay
from tab_headless_same import bench
from testkit import HERE, Scratch, main, proved, tool_homes
from testkit.edge import SessionEntry, session

ROLE = "implementer"
POINT = 1_000  # the box file's point, well under WINDOW
WINDOW = 100_000  # the stand-in model's window: Pi's own compaction near 83,616
PER_MESSAGE = 300  # the stand-in's tokens a message: turns end at 600, then 1,200
ANSWER = "fake-done"  # the stand-in's answer to each request, a summary request among them


def box_file(s: Scratch, model: str, point: int) -> Path:
    """S's box settings file, setting MODEL's compaction point."""
    s.env["XDG_CONFIG_HOME"] = str(s.root / "config")
    f = s.root / "config" / "octo-feather" / "box.toml"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f'[compaction_points]\n"{model}" = {point}\n')
    return f


def headless(
    s: Scratch, kit: Path, target: Path, model: str
) -> tuple[str, list[SessionEntry], int]:
    """The kit's `pi-role agents/implementer.md -p go` in TARGET, Pi's provider for MODEL
    (vendor/id) the testkit's stand-in at WINDOW: pi-role's stderr, the session file's entries
    (validated: testkit/edge.py) and how many requests the stand-in answered (its log's lines,
    each one request, never read as fields)."""
    log = s.root / "requests.jsonl"
    p = subprocess.Popen(
        [
            sys.executable,
            str(HERE / "provider.py"),
            "--log",
            str(log),
            "--code",
            "return 1",
            "--per-message",
            str(PER_MESSAGE),
        ],
        stdout=subprocess.PIPE,
        text=True,
        env=s.env,
    )
    try:
        port = cast("str", p.stdout and p.stdout.readline()).strip()
        assert port.isdigit(), f"provider did not start: {port!r}"
        vendor, _, mid = model.partition("/")
        at = {
            "baseUrl": f"http://127.0.0.1:{port}/v1",
            "api": "openai-completions",
            "apiKey": "x",
            "models": [{"id": mid, "reasoning": True, "contextWindow": WINDOW}],
        }
        agent = Path(s.env["PI_CODING_AGENT_DIR"])
        agent.mkdir(parents=True, exist_ok=True)
        (agent / "models.json").write_text(json.dumps({"providers": {vendor: at}}))
        proved(s, kit, ROLE, log, overlaid=True)  # its reach proof, its probe out of the log
        err = s.run(
            [str(kit / "scripts" / "pi-role"), str(kit / "agents" / f"{ROLE}.md"), "-p", "go"],
            cwd=target,
        ).err
    finally:
        p.kill()
        p.wait()
    sys.stdout.write(f"pi-role -p stderr: {err}\n")
    sessions = list((Path(s.env["PI_CODING_AGENT_DIR"]) / "sessions").glob("*/*.jsonl"))
    assert len(sessions) == 1, sessions
    requests = len(log.read_text().splitlines()) if log.exists() else 0
    return err, session(sessions[0], "pi-role -p"), requests


def shown(entries: list[SessionEntry]) -> list[str]:
    """The session's entries, one word each: a message its role, else its type."""
    return [e.role or e.kind for e in entries]


def point(s: Scratch) -> None:
    kit, _, target = bench(s)
    s.env |= tool_homes()  # pi-role checks the box file with the kit's uv (scripts/box_config.py)
    model = "anthropic/claude-opus-5-5"  # the implementer's role file's
    f = box_file(s, model, POINT)
    err, entries, requests = headless(s, kit, target, model)
    said = f"compaction point 1,000 tokens for {model} from box settings file {f}"
    assert said in err, f"pi-role does not say {said!r}: {err!r}"
    words = shown(entries)
    sys.stdout.write(f"session: {words}\n")
    turns = [i for i, w in enumerate(words) if w == "assistant"]
    assert len(turns) == 2, words  # the codemode call (600 tokens), then the answer (1,200)
    assert words.count("compaction") == 1, words
    at = words.index("compaction")
    assert at == turns[1] + 1, f"not compacted as the turn past the point ended: {words}"
    kept = entries[at].first_kept
    assert kept == entries[turns[1]].id, f"the turn that ended not kept: {kept}"
    assert entries[at].summary == ANSWER, f"not the summary the provider gave: {entries[at]}"
    assert requests == 3, f"{requests} requests: want the two turns and one summary"
    sys.stdout.write(f"compacted after turn 2, summary {ANSWER!r}, {requests} requests\n")


def defaults(s: Scratch) -> None:
    s.env |= tool_homes()  # pi-role reads the overlay with the kit's uv (scripts/box_config.py)
    f = overlay(s, "code-reviewer")
    assert not (f.parent.parent / "box.toml").exists()
    f.write_text("---\nmodel: google/gemini-4-neon\nthinking: medium\n---\n")
    _, err = args_of(s, "implementer")
    said = "compaction point 367,000 tokens for anthropic/claude-opus-5-5 from the kit's list"
    assert f"{said}, its vendor anthropic's" in err, err
    args, err = args_of(s, "code-reviewer")
    assert flag(args, "--model") == "google/gemini-4-neon", args
    assert flag(args, "--thinking") == "medium", args
    said = "compaction point 512,000 tokens for google/gemini-4-neon from the kit's list"
    assert f"{said}, its vendor google's" in err, err


def none(s: Scratch) -> None:
    kit, _, target = bench(s)
    s.env |= tool_homes()
    f = box_file(s, "anthropic/claude-opus-5-5", POINT)
    model = "xai/grok-5"  # a vendor the kit's list lacks
    overlay(s, ROLE).write_text(f"---\nmodel: {model}\n---\n")
    err, entries, requests = headless(s, kit, target, model)
    said = f"no compaction point for {model} (its vendor xai in neither the kit's list nor {f})"
    assert said in err, f"pi-role does not say {said!r}: {err!r}"
    words = shown(entries)
    sys.stdout.write(f"session: {words}\n")
    assert words.count("assistant") == 2, words  # the same two turns, to 1,200 tokens
    assert "compaction" not in words, words
    assert requests == 2, f"{requests} requests: want the two turns, no summary"


if __name__ == "__main__":
    main(point, defaults, none)
