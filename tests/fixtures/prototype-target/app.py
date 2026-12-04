"""The fixture target's screen (AGENTS.md, Prototype command): one page at /, showing a value
and a form that saves a new one. Its value starts as fixtures/value.json holds it; a saved
value is kept in memory only, so it ends when the process stops. Serves 127.0.0.1 at $PORT."""

import html
import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

HERE = Path(__file__).resolve().parent
TITLE = "Saved value"
SAVED = {
    "value": json.loads((HERE / "fixtures" / "value.json").read_text(encoding="utf-8"))["value"]
}


def page() -> bytes:
    value = html.escape(SAVED["value"])
    return (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title>'
        f'</head><body><h1>{TITLE}</h1><p id="value">{value}</p><form method="post" '
        'action="/save"><input name="value" id="input"><button id="save">Save</button></form>'
        "</body></html>\n"
    ).encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/":
            self.answer(HTTPStatus.OK, page(), "text/html; charset=utf-8")
        else:
            self.answer(HTTPStatus.NOT_FOUND, b"not found\n", "text/plain; charset=utf-8")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        SAVED["value"] = form.get("value", [SAVED["value"]])[0]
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
