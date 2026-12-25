#!/usr/bin/env python3
"""Stand-in for a model provider at Pi's provider boundary (the kit tests' one, #973): an
OpenAI-compatible chat completions server on 127.0.0.1, for a models.json provider
{"baseUrl": "http://127.0.0.1:PORT/v1", "api": "openai-completions", "apiKey": "x",
"models": [{"id": "fake"}]} (a "cost" there prices its calls in Pi).

  provider.py [--log FILE] [--answer TEXT] [--code CODE] [--per-message N] [--hold FILE]
              [--serve ID]...
  provider.py --replay DIR [--truncated] [--header NAME=VALUE]... [--log FILE]

With --replay, a recorded Anthropic route instead (scripts/lane_brake.py record DIR): each GET or
POST answered with the DIR/*.json whose request is its method and path, its status, headers (its
recorded Date, no other) and body as recorded; one recorded for no request: 404, empty. With
--truncated, an induced failure: each answer's content-length claims 100 bytes more than it sends,
then the connection closes (the body cut short). With --header NAME=VALUE, an induced failure
too: each answer that carries header NAME carries VALUE in its place. Each request is appended to
FILE as one JSON line, {"request": "<METHOD> <path>"}.
A POST that is no chat completions request as Pi sends it (request(): an unknown field or role, a
malformed message): 400, logged as {"refused": why}. With --serve ID (repeatable), a route serving
only those model ids: a request for another model is answered 400, as the box's proxy answers an
id it does not serve (before any other check), logged as {"refused": why}.

Prints its port and a newline on stdout once it listens (the caller's readiness: wait for that
line), then serves until killed. Each request body is appended to FILE as one JSON line. With
--hold FILE, each chat answer waits, after that line, until FILE exists (a test's probe while a
request is in flight; given up after 120 s). Every answer streams (text/event-stream) one delta,
then the finish with its usage, then [DONE]:
  a request whose messages ask to "use the tool" and hold no tool result yet: a nested_work tool
      call, usage 100 in, 20 out
  with --code, one offering tools and holding no tool result yet: a codemode tool call running
      CODE (what it returns reaches the log in the next request), usage 150 in, 10 out
  a qc brief (scripts/octo-feather-qc BRIEF: "Repo: ..., head SHA."): every criterion it names
      passes, as the judge's JSON, usage 150 in, 10 out
  else the answer TEXT (default fake-done), usage 150 in, 10 out
With --per-message N, every answer's usage is N in per message in its request instead, so a
session's context as Pi counts it grows N a message (a compaction point's stand-in context).
"""

from __future__ import annotations

import argparse
import http.server
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, NamedTuple, cast


class Asked(NamedTuple):
    """The facts of one chat completions request the answer reads (request(), reply())."""

    text: str  # each message's text, in order, one per line
    tool_result: bool  # it holds a tool message: a tool's result is in
    tools: bool  # it offers tools
    messages: int  # its messages


HOLD_S = 120  # --hold's bound


def reply(
    asked: Asked, answer: str, code: str | None
) -> tuple[dict[str, Any], str, dict[str, int]]:
    """The delta, finish reason and usage answering ASKED (the header's rules)."""
    usage = {"prompt_tokens": 150, "completion_tokens": 10, "total_tokens": 160}
    fresh = not asked.tool_result
    if "use the tool" in asked.text and fresh:
        call = {"name": "nested_work", "arguments": "{}"}
        tool = {"index": 0, "id": "call_1", "type": "function", "function": call}
        usage = {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}
        return {"role": "assistant", "tool_calls": [tool]}, "tool_calls", usage
    if code and asked.tools and fresh:
        call = {"name": "codemode", "arguments": json.dumps({"code": code})}
        tool = {"index": 0, "id": "call_1", "type": "function", "function": call}
        return {"role": "assistant", "tool_calls": [tool]}, "tool_calls", usage
    if qc := re.search(r"Repo: .*, head ([0-9a-f]{40})\.", asked.text):
        ids = re.findall(r"^- (acceptance-[a-z0-9-]+): ", asked.text, re.MULTILINE)
        crit = [
            {"id": i, "verdict": "pass", "command": "demo", "output": "ok", "why": "shown"}
            for i in ids
        ]
        answer = "```json\n" + json.dumps({"head": qc.group(1), "criteria": crit}) + "\n```"
    return {"role": "assistant", "content": answer}, "stop", usage


def counted(usage: dict[str, int], messages: int, per: int | None) -> dict[str, int]:
    """USAGE, or with --per-message PER, PER tokens in for each of a request's MESSAGES."""
    if not per:
        return usage
    return {
        "prompt_tokens": per * messages,
        "completion_tokens": 10,
        "total_tokens": per * messages + 10,
    }


# What Pi at the kit's pin (pi-version, api openai-completions) sends, every field of it: the
# request's (as testkit/edge.py REQUEST), and each message's by its role. Any other field or role
# is refused.
FIELDS = {"model", "messages", "stream", "stream_options", "store", "max_completion_tokens",
          "tools", "reasoning_effort"}  # fmt: skip
ROLES = {
    "system": {"role", "content"},
    "developer": {"role", "content"},
    "user": {"role", "content"},
    "assistant": {"role", "content", "tool_calls"},
    "tool": {"role", "content", "tool_call_id"},
}


def text_of(content: object, *, none: bool) -> str | None:
    """A message's CONTENT as text: a string, or a list of {type: text, text} parts joined; None
    when it is neither (NONE: a null content allowed, read as "", as an assistant's beside its
    tool calls)."""
    if isinstance(content, str):
        return content
    if content is None:
        return "" if none else None
    if not isinstance(content, list):
        return None
    out: list[str] = []
    for part in cast("list[object]", content):
        p = cast("dict[str, object]", part) if isinstance(part, dict) else {}
        if set(p) != {"type", "text"} or p["type"] != "text" or not isinstance(p["text"], str):
            return None
        out.append(p["text"])
    return "".join(out)


def message(m: object, n: int) -> tuple[str, str] | str:
    """Message N's role and text, or why it is no message Pi sends (ROLES)."""
    if not isinstance(m, dict):
        return f"message {n} is no object"
    d = cast("dict[str, object]", m)
    role = d.get("role")
    if not isinstance(role, str) or role not in ROLES:
        return f"message {n}: role {role!r} is none of {sorted(ROLES)}"
    if extra := sorted(set(d) - ROLES[role]):
        return f"message {n} ({role}): unknown field {extra[0]!r}"
    text = text_of(d.get("content"), none=role == "assistant")
    if text is None:
        return f"message {n} ({role}): content is no text"
    if not isinstance(d.get("tool_calls", []), list) or not isinstance(
        d.get("tool_call_id", ""), str
    ):
        return f"message {n} ({role}): tool_calls no list or tool_call_id no string"
    return role, text


def messages(msgs: object) -> list[tuple[str, str]] | str:
    """A request's messages, each its role and text (message()); or why they are not."""
    if not isinstance(msgs, list) or not msgs:
        return "no messages list, or an empty one"
    seen: list[tuple[str, str]] = []
    for n, m in enumerate(cast("list[object]", msgs)):
        got = message(m, n)
        if isinstance(got, str):
            return got
        seen.append(got)
    return seen


def model_of(body: bytes) -> str:
    """The model a request BODY asks for ('' when it is no JSON object naming one)."""
    try:
        req: object = json.loads(body)
    except ValueError:
        return ""
    return str(cast("dict[str, object]", req).get("model", "")) if isinstance(req, dict) else ""


def served(body: bytes, serve: list[str]) -> Asked | str:
    """BODY's facts (request()), or why the route refuses it: with SERVE, a model none of it,
    checked first, as a route does (--serve)."""
    if serve and model_of(body) not in serve:
        return f"unknown provider for model {model_of(body)}"
    return request(body)


def request(body: bytes) -> Asked | str:
    """A chat completions request BODY's facts (Asked), parsed once here; or why it is no
    request Pi sends: no JSON object, an unknown field (FIELDS), no non-empty messages list, a
    message of an unknown role or field (ROLES) or whose content is no text, tools no list.
    Checked by hand, not by the kit's jsonschema (testkit/edge.py): this stand-in runs under
    whatever python3 a test starts it with (tests/*.sh: the box's, outside the kit's
    environment, so no jsonschema); a scenario reading what Pi sent validates it there."""
    try:
        req: object = json.loads(body)
    except ValueError as e:
        return f"no JSON ({e})"
    if not isinstance(req, dict):
        return "no JSON object"
    r = cast("dict[str, object]", req)
    if extra := sorted(set(r) - FIELDS):
        return f"unknown field {extra[0]!r}"
    seen, tools = messages(r.get("messages")), r.get("tools", [])
    if isinstance(seen, str):
        return seen
    if not isinstance(tools, list):
        return "tools is no list"
    return Asked(
        "\n".join(t for _, t in seen),
        any(role == "tool" for role, _ in seen),
        bool(cast("list[object]", tools)),
        len(seen),
    )


def recordings(d: str | None) -> dict[str, tuple[int, dict[str, str], bytes]]:
    """Each recording in D (--replay) by its request: status, headers, body."""
    out: dict[str, tuple[int, dict[str, str], bytes]] = {}
    files = list(Path(d).glob("*.json")) if d else []
    for f in files:
        rec = json.loads(f.read_text())
        out[rec["request"]] = (int(rec["status"]), dict(rec["headers"]), rec["body"].encode())
    return out


def append(log: str | None, rec: object) -> None:
    """REC appended to LOG as one JSON line, when a LOG is named."""
    if log:
        with open(log, "a") as f:  # noqa: PTH123
            f.write(json.dumps(rec) + "\n")


def held(hold: str | None) -> None:
    """With --hold HOLD, wait until HOLD exists, at most HOLD_S."""
    t0 = time.monotonic()
    while hold and not Path(hold).exists() and time.monotonic() - t0 < HOLD_S:
        time.sleep(0.05)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log")
    ap.add_argument("--answer", default="fake-done")
    ap.add_argument("--code")
    ap.add_argument("--per-message", type=int)
    ap.add_argument("--replay")
    ap.add_argument("--truncated", action="store_true")
    ap.add_argument("--header", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--hold")
    ap.add_argument("--serve", action="append", default=[])
    a = ap.parse_args()
    log: str | None = a.log
    replay = recordings(a.replay)
    induced = dict(cast("str", h).split("=", 1) for h in a.header)

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002, ANN401
            pass

        def recorded(self) -> None:
            self.rfile.read(int(self.headers.get("content-length", 0)))
            append(log, {"request": f"{self.command} {self.path}"})
            status, headers, body = replay.get(f"{self.command} {self.path}", (404, {}, b""))
            self.send_response_only(status)  # no Date of its own: the recorded one
            for k, v in headers.items():
                self.send_header(k, induced.get(k, v))
            self.send_header("content-length", str(len(body) + 100 * a.truncated))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            self.recorded()

        def do_POST(self) -> None:
            if a.replay:
                self.recorded()
                return
            body = self.rfile.read(int(self.headers.get("content-length", 0)))
            got = served(body, a.serve)
            if isinstance(got, str):  # refused, as a provider answers a malformed request
                append(log, {"refused": got})
                out = json.dumps({"error": {"message": f"stand-in: {got}"}}).encode()
                self.send_response(400)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)
                return
            append(log, json.loads(body))
            held(a.hold)
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.end_headers()
            base = {"id": "x", "object": "chat.completion.chunk", "created": 0, "model": "fake"}
            delta, stop, usage = reply(got, a.answer, a.code)
            usage = counted(usage, got.messages, a.per_message)
            for d, end in ((delta, None), ({}, stop)):
                choice = {"index": 0, "delta": d, "finish_reason": end}
                c: dict[str, Any] = {**base, "choices": [choice]}
                if end:
                    c["usage"] = usage
                self.wfile.write(b"data: " + json.dumps(c).encode() + b"\n\n")
            self.wfile.write(b"data: [DONE]\n\n")

    s = http.server.HTTPServer(("127.0.0.1", 0), H)
    sys.stdout.write(f"{s.server_address[1]}\n")
    sys.stdout.flush()
    s.serve_forever()


if __name__ == "__main__":
    main()
