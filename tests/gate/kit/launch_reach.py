"""The scenarios of tests/gate/kit/test_launch_reach.py, this file their command (testkit.main):
each launch starts only on a model the box has proved (the rule: roles spec #launch-reach; #1884).

The bench: real Pi at the kit's pin first on PATH (tab_headless_same.py pi_first), its agent dir a
scratch one whose models file names the testkit's model provider (provider.py --serve SERVED: the
route serves that id alone, any other answered 400) as provider anthropic with model SERVED; the
implementer's box role overlay (role_overlay.py overlay) sets its model. Each launch is the kit's
`pi-role --json agents/implementer.md` from an empty dir: its exit, args and stderr; the
provider's log counts the requests the launch's probe made (one line a request).

proof (roles#acceptance-reach-proof): the overlay sets anthropic/SERVED, a model no launch on the
box used: the launch exits 0, its args carry --model anthropic/SERVED, the provider saw one
request, for SERVED, and its stderr says the model proved now with the provider and model its
session record showed, and names the proof file.

once (roles#acceptance-reach-once): proof's box, then a second launch: exit 0, no new request,
its stderr naming the proof file it used.

unserved (roles#acceptance-reach-unserved): the overlay sets anthropic/UNSERVED, an id the models
file lacks and the route does not serve (Pi runs it under a guessed id): exit non-zero, no args on
stdout, its stderr saying the implementer not started, naming the model, the provider and model
the record showed with no answer, and a fix.

other_model (roles#acceptance-reach-other-model): the overlay sets anthropic/FUZZY, an id Pi
matches to SERVED in its place: refused as unserved is, its stderr naming the model, the record's
provider anthropic and model SERVED, and a fix.

redone (roles#acceptance-reach-redone): proof's box, then the models file changed (SERVED given a
name): the next launch exits 0, the provider saw one new request, and its stderr says the model
proved again, naming the models file, with the provider and model the new record showed."""

from __future__ import annotations

import json
import subprocess
import sys
from typing import TYPE_CHECKING, NamedTuple, cast

from role_overlay import overlay
from tab_headless_same import PI_ENV, pi_first
from testkit import HERE, ROOT, Scratch, main, tool_homes, unroute

if TYPE_CHECKING:
    from pathlib import Path

SERVED = "claude-opus-7-7"
UNSERVED = "claude-opus-9-9"
FUZZY = "claude-opus"  # no id of its own: Pi matches SERVED
ROLE = "implementer"


class Launch(NamedTuple):
    rc: int
    args: list[str]
    err: str
    requests: int  # the provider's requests during the launch


class Box(NamedTuple):
    s: Scratch
    log: Path
    models: Path
    overlay: Path


def box(s: Scratch, model: str) -> tuple[Box, subprocess.Popen[str]]:
    """S's box: real Pi, its models file naming the provider (started here; the caller kills
    it), the implementer's overlay setting anthropic/MODEL."""
    unroute(s)
    for k in [k for k in s.env if k.startswith("PI_")]:
        del s.env[k]
    s.env |= PI_ENV | {"PI_CODING_AGENT_DIR": str(s.root / "pi")} | tool_homes()
    pi_first(s)
    log = s.root / "requests.jsonl"
    p = subprocess.Popen(
        [sys.executable, str(HERE / "provider.py"), "--log", str(log), "--serve", SERVED],
        stdout=subprocess.PIPE,
        text=True,
        env=s.env,
    )
    port = cast("str", p.stdout and p.stdout.readline()).strip()
    assert port.isdigit(), f"provider did not start: {port!r}"
    at = {
        "baseUrl": f"http://127.0.0.1:{port}/v1",
        "api": "openai-completions",
        "apiKey": "x",
        "models": [{"id": SERVED, "reasoning": True}],
    }
    models = s.root / "pi" / "models.json"
    models.parent.mkdir(parents=True)
    models.write_text(json.dumps({"providers": {"anthropic": at}}))
    f = overlay(s, ROLE)
    f.write_text(f"---\nmodel: anthropic/{model}\n---\n")
    return Box(s, log, models, f), p


def launch(b: Box) -> Launch:
    """The kit's `pi-role --json agents/implementer.md` on box B."""
    before = len(b.log.read_text().splitlines()) if b.log.exists() else 0
    cwd = b.s.root / "cwd"
    cwd.mkdir(exist_ok=True)
    cmd = [str(ROOT / "scripts" / "pi-role"), "--json", str(ROOT / "agents" / f"{ROLE}.md")]
    r = subprocess.run(cmd, cwd=cwd, env=b.s.env, capture_output=True, text=True, check=False)
    sys.stdout.write(f"pi-role --json exit {r.returncode}, stderr: {r.stderr}\n")
    after = len(b.log.read_text().splitlines()) if b.log.exists() else 0
    args = cast("list[str]", json.loads(r.stdout)["args"]) if r.returncode == 0 else []
    assert r.returncode != 0 or r.stdout.strip(), "exit 0 with no args"
    return Launch(r.returncode, args, r.stderr, after - before)


def model_of(args: list[str]) -> str:
    return args[args.index("--model") + 1]


def proof_file(b: Box, mid: str) -> Path:
    """Where the proof of anthropic/MID is kept on box B (scripts/reach.py, its header)."""
    return b.models.parent / "octo-feather" / "reach" / "anthropic" / f"{mid}.json"


def proved_first(b: Box) -> Launch:
    """The first launch on SERVED: started on it, one probe, its stderr saying so."""
    got = launch(b)
    assert got.rc == 0, got.err
    assert model_of(got.args) == f"anthropic/{SERVED}", got.args
    assert got.requests == 1, f"{got.requests} requests: want the one probe"
    req = json.loads(b.log.read_text().splitlines()[-1])
    assert req["model"] == SERVED, req
    said = f"model anthropic/{SERVED} proved now: "
    assert said in got.err, got.err
    assert f"showed provider anthropic, model {SERVED}" in got.err, got.err
    assert str(proof_file(b, SERVED)) in got.err, got.err
    return got


def proof(s: Scratch) -> None:
    b, p = box(s, SERVED)
    try:
        proved_first(b)
    finally:
        p.kill()
        p.wait()


def once(s: Scratch) -> None:
    b, p = box(s, SERVED)
    try:
        proved_first(b)
        got = launch(b)
    finally:
        p.kill()
        p.wait()
    assert got.rc == 0, got.err
    assert model_of(got.args) == f"anthropic/{SERVED}", got.args
    assert got.requests == 0, f"{got.requests} requests: the second launch probed again"
    assert f"model anthropic/{SERVED} proved by {proof_file(b, SERVED)}" in got.err, got.err


def refused(got: Launch, mid: str, recorded: str) -> None:
    """GOT refused before any implementer started: the model, what the record showed, a fix."""
    assert got.rc != 0, got.err
    assert not got.args
    assert f"pi-role: {ROLE} not started: model anthropic/{mid} not proved" in got.err, got.err
    assert f"showed provider anthropic, model {recorded}" in got.err, got.err
    assert "; fix: " in got.err, got.err


def unserved(s: Scratch) -> None:
    b, p = box(s, UNSERVED)
    try:
        got = launch(b)
    finally:
        p.kill()
        p.wait()
    refused(got, UNSERVED, UNSERVED)
    assert ", no answer (stopReason error: 400 " in got.err, got.err
    assert f"stand-in: unknown provider for model {UNSERVED}" in got.err, (
        got.err
    )  # the route's words
    assert not proof_file(b, UNSERVED).exists()


def other_model(s: Scratch) -> None:
    b, p = box(s, FUZZY)
    try:
        got = launch(b)
    finally:
        p.kill()
        p.wait()
    refused(got, FUZZY, SERVED)
    assert f"not provider anthropic, model {FUZZY}" in got.err, got.err


def redone(s: Scratch) -> None:
    b, p = box(s, SERVED)
    try:
        proved_first(b)
        data = json.loads(b.models.read_text())
        data["providers"]["anthropic"]["models"][0]["name"] = "Opus 7.7"
        b.models.write_text(json.dumps(data))
        got = launch(b)
    finally:
        p.kill()
        p.wait()
    assert got.rc == 0, got.err
    assert got.requests == 1, f"{got.requests} requests: want one new probe"
    said = f"model anthropic/{SERVED} proved now again (the box's Pi models file {b.models} changed"
    assert said in got.err, got.err
    assert f"showed provider anthropic, model {SERVED}" in got.err, got.err


if __name__ == "__main__":
    main(proof, once, unserved, other_model, redone)
