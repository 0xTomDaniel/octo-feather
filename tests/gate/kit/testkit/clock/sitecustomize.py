"""The testkit's stand-in for the clock (time is a system the kit does not own: the tdd skill's
mocking.md), loaded by every Python a scenario starts once testkit.clock put this dir first on its
PYTHONPATH: `datetime.datetime.now` and `utcnow` read TESTKIT_NOW (UTC ISO 8601) plus the real time
gone since this process started, so a kit command run under it sees that day; with
TESTKIT_NOW_FROZEN set too, they read TESTKIT_NOW exactly, every call (a test whose ids carry the
microsecond: same_second, #1763). `time.monotonic`
reads the seconds the file TESTKIT_MONOTONIC names holds (testkit.Monotonic, which the systemd
stand-in's units run on: systemd.py), so a command's stopwatch stands still until the test moves
it; the standard library's own timeouts (subprocess's and threading's waits, imported here first)
keep the real clock, so a wait still ends. Nothing else moves: time.time, file times and sleeps stay
real. No kit code reads TESTKIT_NOW, TESTKIT_NOW_FROZEN or TESTKIT_MONOTONIC; with TESTKIT_NOW
and TESTKIT_MONOTONIC unset this file does nothing.

Hand-written (AGENTS.md, infrastructure): time-machine and freezegun patch only the interpreter
that imports them, and the kit's commands run stdlib-only under the box's python3, which cannot
import them; libfaketime is a system library (LD_PRELOAD) the box does not install. A
sitecustomize is the one hook every such python3 loads by itself."""

from __future__ import annotations

import datetime as dt
import os
import subprocess  # noqa: F401  # pyright: ignore[reportUnusedImport] (its waits: the real clock)
import threading  # noqa: F401  # pyright: ignore[reportUnusedImport] (as subprocess)
import time
from pathlib import Path

_AT = os.environ.get("TESTKIT_NOW")
if _AT:
    _real = dt.datetime
    _at = _real.fromisoformat(_AT).astimezone(dt.timezone.utc)
    _shift = _at - _real.now(dt.timezone.utc)
    _frozen = bool(os.environ.get("TESTKIT_NOW_FROZEN"))

    class _Clock(_real):
        @classmethod
        def now(cls, tz: dt.tzinfo | None = None) -> _Clock:
            t = _at if _frozen else _real.now(dt.timezone.utc) + _shift
            got = t.astimezone(tz) if tz else t.astimezone().replace(tzinfo=None)
            return cls.combine(got.date(), got.timetz())

        @classmethod
        def utcnow(cls) -> _Clock:
            return cls.now(dt.timezone.utc).replace(tzinfo=None)

    dt.datetime = _Clock  # pyright: ignore[reportAttributeAccessIssue] (the stand-in's one act)

_MONOTONIC = os.environ.get("TESTKIT_MONOTONIC")
if _MONOTONIC:
    _ticks = Path(_MONOTONIC)

    def _monotonic() -> float:
        return float(_ticks.read_text())

    time.monotonic = _monotonic
