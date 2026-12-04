# tally

A small web screen: a count and buttons that change it. Specs: `docs/specs/`.

Prototype command: python3 app.py

It serves the screen at the root of http://127.0.0.1:$PORT/ on fixture data (`fixtures/count.json`); a changed count
lives in the process's memory alone, and a restart shows the fixture's own count again.
