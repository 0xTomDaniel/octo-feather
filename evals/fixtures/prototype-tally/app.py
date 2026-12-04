"""The tally screen (AGENTS.md, Prototype command): one page at /, showing the count and an Add button.
The count starts as fixtures/count.json holds it and is kept in memory only. Serves 127.0.0.1 at $PORT."""

import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
START = json.loads((HERE / "fixtures" / "count.json").read_text(encoding="utf-8"))["count"]
STATE = {"count": START}


def page() -> bytes:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Tally</title></head><body>'
        f'<h1>Tally</h1><p id="count">{STATE["count"]}</p>'
        '<form method="post" action="/add"><button id="add">Add</button></form>'
        "</body></html>\n"
    ).encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/":
            self.answer(HTTPStatus.OK, page(), "text/html; charset=utf-8")
        else:
            self.answer(HTTPStatus.NOT_FOUND, b"not found\n", "text/plain; charset=utf-8")

    def do_POST(self) -> None:
        if self.path == "/add":
            STATE["count"] += 1
        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", "/")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def answer(self, status: HTTPStatus, body: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(os.environ["PORT"])), Handler).serve_forever()
