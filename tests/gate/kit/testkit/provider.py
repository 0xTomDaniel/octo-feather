#!/usr/bin/env python3
"""Stand-in for a model provider at Pi's provider boundary (the kit tests' one, #973): an
OpenAI-compatible chat completions server on 127.0.0.1, for a models.json provider
{"baseUrl": "http://127.0.0.1:PORT/v1", "api": "openai-completions", "apiKey": "x",
"models": [{"id": "fake"}]} (a "cost" there prices its calls in Pi).

  provider.py [--log FILE] [--answer TEXT] [--code CODE] [--per-message N]
  provider.py --replay DIR [--truncated] [--header NAME=VALUE]... [--log FILE]

With --replay, a recorded Anthropic route instead (scripts/lane_brake.py record DIR): each GET or
POST answered with the DIR/*.json whose request is its method and path, its status, headers (its
recorded Date, no other) and body as recorded; one recorded for no request: 404, empty. With
--truncated, an induced failure: each answer's content-length claims 100 bytes more than it sends,
then the connection closes (the body cut short). With --header NAME=VALUE, an induced failure
too: each answer that carries header NAME carries VALUE in its place. Each request is appended to
FILE as one JSON line, {"request": "<METHOD> <path>"}.
A POST that is no chat completions request (request()): 400, logged as {"refused": why}.

Prints its port and a newline on stdout once it listens (the caller's readiness: wait for that
line), then serves until killed. Each request body is appended to FILE as one JSON line. Every
answer streams (text/event-stream) one delta, then the finish with its usage, then [DONE]:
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
from pathlib import Path
from typing import Any, cast


def reply(
    msgs: list[dict[str, Any]], answer: str, code: str | None
) -> tuple[dict[str, Any], str, dict[str, int]]:
    """The delta, finish reason and usage answering a request's messages (the header's rules)."""
    text = json.dumps(msgs)
    usage = {"prompt_tokens": 150, "completion_tokens": 10, "total_tokens": 160}
    fresh = not any(m.get("role") == "tool" for m in msgs)
    if "use the tool" in text and fresh:
        call = {"name": "nested_work", "arguments": "{}"}
        tool = {"index": 0, "id": "call_1", "type": "function", "function": call}
        usage = {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}
        return {"role": "assistant", "tool_calls": [tool]}, "tool_calls", usage
    if code and fresh:
        call = {"name": "codemode", "arguments": json.dumps({"code": code})}
        tool = {"index": 0, "id": "call_1", "type": "function", "function": call}
        return {"role": "assistant", "tool_calls": [tool]}, "tool_calls", usage
    if qc := re.search(r"Repo: .*, head ([0-9a-f]{40})\.", text):
        ids = re.findall(r"\\n- (acceptance-[a-z0-9-]+): ", text)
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


def request(body: bytes) -> tuple[list[dict[str, Any]], bool] | str:
    """A chat completions request BODY's messages and whether it offers tools, the two fields the
    answer reads; or why it is no such request (no JSON object, no non-empty list of message
    objects, tools no list). Checked by hand, not by the kit's jsonschema (testkit/edge.py): this
    stand-in runs under whatever python3 a test starts it with (tests/*.sh: the box's, no kit
    environment); a scenario reading what Pi sent validates it there."""
    try:
        req: object = json.loads(body)
    except ValueError as e:
        return f"no JSON ({e})"
    if not isinstance(req, dict):
        return "no JSON object"
    r = cast("dict[str, object]", req)
    msgs, tools = r.get("messages"), r.get("tools", [])
    if not isinstance(msgs, list) or not msgs:
        return "no messages list, or an empty one"
    if not all(isinstance(m, dict) for m in cast("list[object]", msgs)):
        return "a message that is no object"
    if not isinstance(tools, list):
        return "tools is no list"
    return cast("list[dict[str, Any]]", msgs), bool(cast("list[object]", tools))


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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log")
    ap.add_argument("--answer", default="fake-done")
    ap.add_argument("--code")
    ap.add_argument("--per-message", type=int)
    ap.add_argument("--replay")
    ap.add_argument("--truncated", action="store_true")
    ap.add_argument("--header", action="append", default=[], metavar="NAME=VALUE")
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
            got = request(body)
            if isinstance(got, str):  # refused, as a provider answers a malformed request
                append(log, {"refused": got})
                out = json.dumps({"error": {"message": f"stand-in: {got}"}}).encode()
                self.send_response(400)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)
                return
            msgs, tools = got
            append(log, json.loads(body))
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.end_headers()
            base = {"id": "x", "object": "chat.completion.chunk", "created": 0, "model": "fake"}
            delta, stop, usage = reply(msgs, a.answer, a.code if tools else None)
            usage = counted(usage, len(msgs), a.per_message)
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
