#!/usr/bin/env python3
"""The lane start's brake (issue-lifecycle spec #lanes-start, #boundary-lane-start-brake): the
box's room for one more lane, then the Claude account's weekly use, read from the box's model route,
stored, and set against the pace line (#lanes-start-pace). What it reads, stores and prints:
`octo-feather-lane --help`, start. `brake` is the lane start's one call (scripts/start_lane.py);
its result is a Verdict: Refused one line, the others their lines to print before the start goes
on. `reported` is the factory report's (scripts/lane_reporting.py, comms #report-usage).

  lane_brake.py record DIR   one read from the box's route through `read` below, each answer
                             written to DIR as tests/gate/kit/fixtures/lane-brake/ holds it (each
                             file's note says what was kept and replaced); then the same read
                             with a wrong key, its answer to DIR/unauthorized. The key is never
                             printed or written.

Hand-written HTTP and header parsing on urllib and email.utils: kit scripts stay standard-library
only (AGENTS.md), and the read is two plain calls.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import email.utils
import http.client
import json
import math
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, cast

import box_config
import tomllib
from handoff_log import read_log
from post_merge import kit_install

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

# The interface: brake and its Verdict (the lane start's one call), reported (the report's);
# `record` its command. All else
# is the brake's own, free to change behind it (#1347 and #1348 add results, not calls).
__all__ = ["Read", "Refused", "Unread", "Verdict", "brake", "main", "reported"]

BUDGET = "gate-budget.toml"  # the kit's defaults, in the kit install (post_merge.kit_install)
# The box's settings file over them (#lanes-start), and its template at the kit install's root.
BOX = box_config.BOX  # a box config file (box_config.path)
TEMPLATE = "box.template.toml"
RESERVE = 0.1  # the spec's default share kept back (#lanes-start)
HEAD = 0.1  # the spec's default head start, the share allowed at the reset (#lanes-start-pace)
CELLS = 50  # the week's bar, reset to reset (#lanes-start-shown): 2% of the week a cell
LIMIT = 10  # the spec's default lane limit (#lanes-start)
WEEK = dt.timedelta(days=7)
FLOOR = dt.timedelta(hours=6)  # the week's average taken over no less than its first six hours
LAST = (dt.timedelta(hours=1), dt.timedelta(hours=6))  # the last hours' burn: a reading this old
TIMEOUT = 20  # seconds, each call
KEY_TIMEOUT = 10  # seconds, a `!command` key, as Pi runs it
VERSION = "2023-06-01"  # anthropic-version, the Messages API's
# The provider's per-account weekly windows: 7d, and 7d_opus or 7d_sonnet when it sends them.
WINDOW = re.compile(r"anthropic-ratelimit-unified-(7d[a-z0-9_]*)-utilization")
# What a recording replaces by `recorded`: the account's and the request's ids.
PRIVATE = re.compile(r"(organization|workspace|request)-id$")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
SHARE_MAX = (
    2.0  # a window's utilization: a share of the limit, past 1 only once the account ran over it
)


@dataclass(frozen=True)
class Route:
    """Pi's anthropic provider: its base URL and resolved key (never shown: repr=False)."""

    base: str
    key: str = field(repr=False)

    @property
    def host(self) -> str:
        return urllib.parse.urlparse(self.base).netloc or self.base


@dataclass(frozen=True)
class Answer:
    """One HTTP answer: status, headers (names lower-cased), body."""

    status: int
    headers: dict[str, str]
    body: bytes


@dataclass(frozen=True)
class Window:
    """One weekly window: the share used and when it resets."""

    name: str
    used: float
    reset: dt.datetime


@dataclass(frozen=True)
class Reading:
    """The provider's report: its time (the answer's Date), the route's host, each window."""

    at: dt.datetime
    host: str
    windows: tuple[Window, ...]


@dataclass(frozen=True)
class NotRead:
    """Why no reading was had."""

    why: str


@dataclass(frozen=True)
class Read:
    """A reading had and not refused: LINE says it, the week's bar against the pace line."""

    line: str


@dataclass(frozen=True)
class Unread:
    """No reading had: the start goes on (#lanes-start); LINE says why."""

    line: str


@dataclass(frozen=True)
class Refused:
    """The start refused (#lanes-start): LINE names what was read and what to wait for or change."""

    line: str


Verdict = Read | Unread | Refused
# The stored readings (stored): each time, and its windows by (name, reset) to the share used.
Past = list[tuple[dt.datetime, dict[tuple[str, dt.datetime], float]]]


def stamp(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime(STAMP)


def resolve(value: str, env: Mapping[str, str]) -> str | None:
    """VALUE resolved as Pi resolves a models.json apiKey (its resolveConfigValue): a leading `!`
    runs the rest in the shell, its stdout trimmed; else a literal with `$NAME` and `${NAME}`
    from ENV, `$$` and `$!` escapes. None when the command fails or prints nothing, or a named
    variable is unset."""
    if value.startswith("!"):
        try:
            p = subprocess.run(
                ["/bin/sh", "-c", value[1:]],
                capture_output=True,
                text=True,
                errors="replace",  # as Pi's execSync decodes: a byte not UTF-8 becomes U+FFFD
                timeout=KEY_TIMEOUT,
                stdin=subprocess.DEVNULL,
                env=dict(env),
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        return p.stdout.strip() or None if p.returncode == 0 else None
    out: list[str] = []
    i = 0
    while i < len(value):
        j = value.find("$", i)
        if j < 0:
            out.append(value[i:])
            break
        out.append(value[i:j])
        nxt = value[j + 1 : j + 2]
        if nxt in ("$", "!"):
            out.append(nxt)
            i = j + 2
            continue
        braced = re.match(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", value[j + 1 :])
        bare = re.match(r"[A-Za-z_][A-Za-z0-9_]*", value[j + 1 :])
        m = braced or bare
        if not m:
            out.append("$")
            i = j + 1
            continue
        name = m.group(1) if braced else m.group(0)
        if not env.get(name):
            return None
        out.append(env[name])
        i = j + 1 + m.end()
    return "".join(out)


def route(env: Mapping[str, str]) -> Route | NotRead:
    """The box's model route: Pi's config dir ($PI_CODING_AGENT_DIR, else ~/.pi/agent),
    models.json providers.anthropic baseUrl and apiKey, the key resolved (resolve)."""
    d = Path(env.get("PI_CODING_AGENT_DIR") or Path(env.get("HOME", "~")) / ".pi" / "agent")
    path = d.expanduser() / "models.json"
    try:
        got: object = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return NotRead(f"no {path}, so no providers.anthropic route")
    except (OSError, ValueError) as e:
        return NotRead(f"{path} unreadable: {type(e).__name__}")
    providers = cast("dict[str, object]", got).get("providers") if isinstance(got, dict) else None
    a = (
        cast("dict[str, object]", providers).get("anthropic")
        if isinstance(providers, dict)
        else None
    )
    base = cast("dict[str, object]", a).get("baseUrl") if isinstance(a, dict) else None
    raw = cast("dict[str, object]", a).get("apiKey") if isinstance(a, dict) else None
    if not isinstance(base, str) or not base or not isinstance(raw, str) or not raw:
        return NotRead(f"no providers.anthropic baseUrl and apiKey in {path}")
    key = resolve(raw, env)
    if not key:
        return NotRead(f"providers.anthropic apiKey in {path} resolved to nothing")
    if not (key.isascii() and key.isprintable()):  # an HTTP header carries it; never shown
        return NotRead(f"providers.anthropic apiKey in {path} resolved to no printable ASCII key")
    return Route(base.rstrip("/"), key)


def call(r: Route, method: str, path: str, body: bytes | None = None) -> Answer | NotRead:
    """METHOD PATH on route R, the key as x-api-key; its answer, a non-2xx one too; NotRead naming
    what failed when none came."""
    headers = {"x-api-key": r.key, "anthropic-version": VERSION}
    if body is not None:
        headers["content-type"] = "application/json"
    try:  # the request built, sent and every body read inside: none raises past here
        req = urllib.request.Request(r.base + path, data=body, headers=headers, method=method)  # noqa: S310 (Pi's own route)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:  # noqa: S310
                return _answer(resp.status, resp.headers.items(), resp.read())
        except urllib.error.HTTPError as e:
            with e:
                return _answer(e.code, e.headers.items(), e.read())
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as e:
        why = getattr(e, "reason", None) or e
        return NotRead(f"{method} {r.host}{path}: {why}")


def _answer(status: int, headers: list[tuple[str, str]], body: bytes) -> Answer:
    return Answer(status, {k.lower(): v for k, v in headers}, body)


def model(a: Answer) -> str | None:
    """The newest model /v1/models lists whose id holds haiku, else the newest listed (newest: its
    created_at or created, else the list's order); None when it lists none."""
    try:
        got: object = json.loads(a.body)
    except ValueError:
        return None
    data = cast("dict[str, object]", got).get("data") if isinstance(got, dict) else None
    items = cast("list[object]", data) if isinstance(data, list) else []
    listed = [cast("dict[str, object]", m) for m in items if isinstance(m, dict)]
    ids = [(m, m.get("id")) for m in listed]
    models = [(m, i) for m, i in ids if isinstance(i, str) and i]

    def when(m: dict[str, object]) -> float:
        c = m.get("created")
        if isinstance(c, (int, float)) and not isinstance(c, bool):
            return float(c)
        s = m.get("created_at")
        try:
            return dt.datetime.fromisoformat(str(s)).timestamp() if isinstance(s, str) else 0.0
        except ValueError:
            return 0.0

    pool = [x for x in models if "haiku" in x[1]] or models
    if not pool:
        return None
    return max(enumerate(pool), key=lambda e: (when(e[1][0]), -e[0]))[1][1]


def reading(a: Answer, host: str) -> Reading | NotRead:
    """Messages answer A from HOST validated once into a Reading (quality #edge-validation-kit,
    hand-written: kit scripts stay stdlib-only), else NotRead naming the header it rejects; what
    it accepts: `octo-feather-lane --help`, start."""
    date = a.headers.get("date")
    try:
        at = email.utils.parsedate_to_datetime(date) if date else None
    except (TypeError, ValueError):
        at = None
    if at is None or at.tzinfo is None:
        return NotRead(f"no Date header from {host}")
    windows: list[Window] = []
    for k, v in sorted(a.headers.items()):
        m = WINDOW.fullmatch(k)
        if not m:
            continue
        rk = f"anthropic-ratelimit-unified-{m.group(1)}-reset"
        reset = a.headers.get(rk)
        if reset is None:
            return NotRead(f"{host} sent {k} with no {rk}")
        try:
            used = float(v)
        except ValueError:
            used = math.nan
        if not (math.isfinite(used) and 0 <= used <= SHARE_MAX):
            return NotRead(f"{host} sent {k} {v[:20]!r}: no share of the limit (0 to {SHARE_MAX})")
        when = (
            dt.datetime.fromtimestamp(int(reset), dt.timezone.utc)
            if re.fullmatch(r"[0-9]{1,11}", reset.strip())
            else None
        )
        if when is None or not at < when <= at + WEEK + dt.timedelta(hours=1):
            return NotRead(
                f"{host} sent {rk} {reset[:20]!r}: no reset within a week and an hour"
                " after its Date"
            )
        windows.append(Window(m.group(1), used, when))
    if not windows:
        return NotRead(f"no unified weekly limit headers from {host}")
    return Reading(at, host, tuple(windows))


def read(r: Route) -> tuple[Reading | NotRead, list[tuple[str, Answer]]]:
    """One reading from route R: GET /v1/models, then POST /v1/messages max_tokens 1 on its model
    (model); the reading or why not, and each answer had, by request."""
    seen: list[tuple[str, Answer]] = []
    listed = call(r, "GET", "/v1/models")
    if isinstance(listed, NotRead):
        return listed, seen
    seen.append(("GET /v1/models", listed))
    if not 200 <= listed.status < 300:  # noqa: PLR2004 (HTTP's success range)
        return NotRead(f"GET {r.host}/v1/models answered {listed.status}"), seen
    name = model(listed)
    if name is None:
        return NotRead(f"GET {r.host}/v1/models listed no model"), seen
    ask = {"model": name, "max_tokens": 1, "messages": [{"role": "user", "content": "."}]}
    said = call(r, "POST", "/v1/messages", json.dumps(ask).encode())
    if isinstance(said, NotRead):
        return said, seen
    seen.append(("POST /v1/messages", said))
    if not 200 <= said.status < 300:  # noqa: PLR2004
        return NotRead(f"POST {r.host}/v1/messages answered {said.status}"), seen
    return reading(said, r.host), seen


def store_path(env: Mapping[str, str]) -> Path:
    """The box's readings: ${XDG_STATE_HOME:-~/.local/state}/octo-feather/usage-readings.jsonl
    (the box's account, never a session's)."""
    base = env.get("XDG_STATE_HOME") or str(Path(env.get("HOME", "~")) / ".local" / "state")
    return Path(base).expanduser() / "octo-feather" / "usage-readings.jsonl"


def stored(path: Path) -> Past:
    """The readings in PATH: each time and its windows, (name, reset) to share; a line not of
    that form is skipped (the file is the brake's own)."""
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    out: Past = []
    for ln in lines:
        try:
            d = cast("dict[str, object]", json.loads(ln))
            ws = cast("dict[str, dict[str, object]]", d["windows"])
            at = dt.datetime.strptime(str(d["at"]), STAMP).replace(tzinfo=dt.timezone.utc)
            got = {
                (
                    k,
                    dt.datetime.strptime(str(w["reset"]), STAMP).replace(tzinfo=dt.timezone.utc),
                ): float(cast("float", w["used"]))
                for k, w in ws.items()
            }
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if not all(math.isfinite(u) and 0 <= u <= SHARE_MAX for u in got.values()):
            continue
        out.append((at, got))
    return out


def store(path: Path, r: Reading, clock: str) -> str | None:
    """R appended to PATH: its time and each window's share and reset, nothing else but CLOCK, the
    override said (clock), when set; the error when it is not written."""
    ws = {w.name: {"used": w.used, "reset": stamp(w.reset)} for w in r.windows}
    line: dict[str, object] = {"at": stamp(r.at), "windows": ws}
    if clock:
        line["clock"] = clock
    try:
        text = json.dumps(line, allow_nan=False) + "\n"  # never a NaN or an infinity
    except ValueError as e:
        return f"{type(e).__name__}: {e}"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(text)
    except OSError as e:
        return f"{type(e).__name__}: {e.strerror or e}"
    return None


OFF = "usage_brake_off_until"  # the owner's dated switch-off of the usage refusal (#lanes-start)
LIMIT_KEY, RESERVE_KEY, HEAD_KEY = "lane_limit", "usage_reserve", "usage_head_start"
POINTS = "compaction_points"  # read by scripts/pi-role (box_config.box_setting), not the start
KEYS = (RESERVE_KEY, HEAD_KEY, LIMIT_KEY, OFF, POINTS)  # the box's settings, the template's order
# The box file's schema (quality spec #acceptance-edge-validated), checked by the box config
# files' one loader (box_config.fault).
BOX_SCHEMA = box_config.BOX_SCHEMA
# What each setting must be, and the fix's example, as a refusal says them.
FIX = {
    RESERVE_KEY: ("is no share (a number from 0 to below 1)", f"{RESERVE_KEY} = {RESERVE}"),
    HEAD_KEY: ("is no share (a number from 0 to below 1)", f"{HEAD_KEY} = {HEAD}"),
    LIMIT_KEY: ("is no count (a whole number, 0 or more)", f"{LIMIT_KEY} = {LIMIT}"),
    OFF: (
        "is no time (an ISO 8601 string or a TOML date-time, in UTC's range)",
        f'{OFF} = "2026-12-13T12:00:00Z"',
    ),
    POINTS: (
        "is no table of compaction points (vendor or vendor/id = whole tokens, 1 or more)",
        f"[{POINTS}] anthropic = 367000",
    ),
}


def shown(v: object) -> str:
    """A setting's value as a line shows it: one line, 60 characters at most."""
    return " ".join(str(v).split())[:60]


def share(v: object) -> bool:
    """Whether V is a usage_reserve or a usage_head_start: a share of the limit, 0 to below 1."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 1


def count(v: object) -> bool:
    """Whether V is a lane_limit: a whole number, 0 or more."""
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def instant(v: object) -> tuple[dt.datetime | None, str]:
    """V as OFF's time (ISO 8601, a TOML date-time too, UTC unless it says so), in UTC, and ''; or
    None and what V is not."""
    t = v if isinstance(v, dt.datetime) else None
    if isinstance(v, str):
        with contextlib.suppress(ValueError):
            t = dt.datetime.fromisoformat(v.strip())
    if t is None:
        return None, "is no ISO 8601 time (as 2026-12-10T03:00:00Z)"
    try:  # one UTC time from here on: an offset that takes it past datetime's range is no time
        return (
            t.astimezone(dt.timezone.utc) if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
        ), ""
    except (OverflowError, ValueError):
        return None, "is no time in UTC's range"


@dataclass(frozen=True)
class Box:
    """The box file at PATH, validated (box): each setting it sets, None where it sets none."""

    path: Path
    usage_reserve: float | None = None
    usage_head_start: float | None = None
    lane_limit: int | None = None
    off: dt.datetime | None = None
    compaction_points: dict[str, int] | None = None  # read by pi-role, here only logged

    @property
    def source(self) -> str:
        return f"box file {self.path}"

    def given(self) -> dict[str, object]:
        """Each setting the file sets, as the director log holds it (a time as its UTC stamp)."""
        off = stamp(self.off) if self.off else None
        v: dict[str, object] = {
            RESERVE_KEY: self.usage_reserve,
            HEAD_KEY: self.usage_head_start,
            LIMIT_KEY: self.lane_limit,
            OFF: off,
        }
        v[POINTS] = self.compaction_points
        return {k: x for k, x in v.items() if x is not None}


@dataclass(frozen=True)
class Kit:
    """The kit's defaults: the kit install's gate-budget.toml (PATH), its VALUES as tomllib read
    them, UNREAD why it could not be read. Read leniently, as before the box file: a value that
    is no such value is taken as none, its source saying why, and never refuses a start (for
    usage_brake_off_until the spec's rule, #acceptance-lane-start-usage-off-ended). The reason
    for these hand-written checks (share, count, instant): the kit's own committed file, which
    the gate holds, read by a stdlib-only module."""

    path: Path
    values: dict[str, object]
    unread: str = ""

    def default(self, key: str, usable: Callable[[object], bool]) -> tuple[object | None, str]:
        """KEY's value here when USABLE, and its source; else None and the spec default's
        source, saying why."""
        v = self.values.get(key)
        if v is not None and usable(v):
            return v, f"kit default {self.path}"
        if self.unread:
            why = f"{self.path} unreadable"
        elif v is None:
            why = f"none in {self.path}"
        else:
            why = f"{key} {shown(v)!r} in {self.path} {FIX[key][0]}"
        return None, f"kit default (#lanes-start; {why})"


@dataclass(frozen=True)
class Settings:
    """The box's settings (#lanes-start): the box file's (BOX) over the kit's defaults (KIT),
    then the spec's."""

    box: Box
    kit: Kit


def box_path(env: Mapping[str, str]) -> Path:
    """The box's settings file: ${XDG_CONFIG_HOME:-~/.config}/octo-feather/box.toml."""
    return box_config.path(env, BOX)


def validated(given: dict[str, object]) -> tuple[str, bool] | None:
    """GIVEN, the box file as tomllib parsed it, against BOX_SCHEMA: None when it holds; else the
    setting at fault (one the schema does not list, or one of the wrong kind or range), False; or
    why it could not be validated, True."""
    # As JSON for the schema: a TOML date-time its ISO string, another TOML time (a local date
    # or time) a string no time parses, a NaN or an infinity a string, so no number.
    doc = {
        k: repr(v) if isinstance(v, float) and not math.isfinite(v) else v for k, v in given.items()
    }
    text = json.dumps(
        doc, default=lambda o: o.isoformat() if isinstance(o, dt.datetime) else f"TOML {o!r}"
    )
    return box_config.fault(text, BOX_SCHEMA)


def box(path: Path, keys: str) -> Box | Refused:
    """The box file at PATH parsed (tomllib), validated once (BOX_SCHEMA) and typed (Box); no
    file, Box with none set. Refused naming the file, the setting and the fix (KEYS: where the
    settings are listed) on a file that is no TOML or cannot be read, a setting it does not know,
    or one of the wrong kind or range."""
    head = f"refused (settings): {path}"
    try:
        given: dict[str, object] = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return Box(path)
    except (OSError, ValueError) as e:
        why = f"{type(e).__name__}: {' '.join(str(e).split())[:200]}"
        return Refused(
            f"{head} is no TOML settings file ({why}); nothing made: fix it or remove it, then"
            f" rerun ({keys})"
        )

    def bad(k: str) -> Refused:
        if k not in FIX:
            return Refused(
                f"{head}: unknown setting {k!r}; nothing made: remove it or correct its name"
                f" ({', '.join(KEYS)}), then rerun ({keys})"
            )
        what, example = FIX[k]
        return Refused(
            f"{head}: {k} {shown(given[k])!r} {what}; nothing made: set it as {example}, or remove"
            f" it for the kit default, then rerun ({keys})"
        )

    fault = validated(given)
    if fault is not None and fault[1]:
        return Refused(
            f"{head} not validated against {BOX_SCHEMA} ({fault[0]}); nothing made: fix the cause"
            f" or remove the file, then rerun ({keys})"
        )
    if fault is not None:
        return bad(fault[0])
    off = instant(given[OFF])[0] if OFF in given else None
    if OFF in given and off is None:
        return bad(OFF)
    reserve_ = cast("float | None", given.get(RESERVE_KEY))  # valid above
    head = cast("float | None", given.get(HEAD_KEY))
    limit = cast("float | None", given.get(LIMIT_KEY))  # an integer above, 12.0 as 12
    return Box(
        path,
        None if reserve_ is None else float(reserve_),
        None if head is None else float(head),
        None if limit is None else int(limit),
        off,
        cast("dict[str, int] | None", given.get(POINTS)),  # valid above
    )


def settings(env: Mapping[str, str]) -> Settings | Refused:
    """The box's settings on ENV (Settings), or the box file's refusal (box)."""
    install = kit_install()
    kit = install / BUDGET
    values: dict[str, object] = {}
    unread = ""
    try:
        values = tomllib.loads(kit.read_text(encoding="utf-8"))
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as e:
        unread = f"{type(e).__name__}: {' '.join(str(e).split())[:200]}"
    keys = f"the settings, their defaults and meanings: {install / TEMPLATE}"
    b = box(box_path(env), keys)
    if isinstance(b, Refused):
        return b
    s = Settings(b, Kit(kit, values, unread))
    (keep, source), (head, from_) = reserve(s), head_start(s)
    if keep + head >= 1:  # no pace line (#lanes-start-pace): a setting out of range
        return Refused(
            f"refused (settings): {HEAD_KEY} {shown(head)} from {from_} and {RESERVE_KEY}"
            f" {shown(keep)} from {source} leave no pace line, the two together under 1; nothing"
            f" made: set {HEAD_KEY} under {shown(round(1 - keep, 6))} or {RESERVE_KEY} under"
            f" {shown(round(1 - head, 6))} in {b.path}, then rerun ({keys})"
        )
    return s


def reserve(s: Settings) -> tuple[float, str]:
    """usage_reserve from the box's settings S, and where it came from."""
    if s.box.usage_reserve is not None:
        return s.box.usage_reserve, s.box.source
    v, source = s.kit.default(RESERVE_KEY, share)
    return (RESERVE if v is None else float(cast("float", v))), source


def head_start(s: Settings) -> tuple[float, str]:
    """usage_head_start from the box's settings S, and where it came from."""
    if s.box.usage_head_start is not None:
        return s.box.usage_head_start, s.box.source
    v, source = s.kit.default(HEAD_KEY, share)
    return (HEAD if v is None else float(cast("float", v))), source


def pace_settings(s: Settings) -> tuple[float, float, str]:
    """The head start and the reserve from the box's settings S, and where each came from."""
    (head, from_), (keep, source) = head_start(s), reserve(s)
    return head, keep, f"{HEAD_KEY} from {from_}, {RESERVE_KEY} from {source}"


def lane_limit(s: Settings) -> tuple[int, str]:
    """lane_limit from the box's settings S, and where it came from."""
    if s.box.lane_limit is not None:
        return s.box.lane_limit, s.box.source
    v, source = s.kit.default(LIMIT_KEY, count)
    return (LIMIT if v is None else cast("int", v)), source


def off_until(s: Settings) -> tuple[dt.datetime | None, str, str]:
    """OFF from the box's settings S: its time and where it came from, and ''; or None, '' and why
    it does not apply ('' when unset), naming OFF."""
    if s.box.off is not None:
        return s.box.off, s.box.source, ""
    if s.kit.unread:
        return (
            None,
            "",
            f"{s.kit.path} unreadable ({s.kit.unread}): {OFF} not read, the brake applies",
        )
    v = s.kit.values.get(OFF)
    if v is None:
        return None, "", ""
    t, what = instant(v)
    if t is None:
        return None, "", f"{OFF} {shown(v)!r} in {s.kit.path} {what}: the brake applies"
    return t, f"kit default {s.kit.path}", ""


def switch(s: Settings, now: dt.datetime) -> tuple[bool, str]:
    """Whether the usage refusal is off at NOW by OFF in the box's settings S, and what the start
    says of OFF ('' when unset): off until its time, or why it does not apply."""
    until, source, why = off_until(s)
    if until is None:
        return False, why
    if now < until:
        return True, f"usage brake off until {stamp(until)} ({OFF} from {source})"
    return (
        False,
        f"usage brake off until {stamp(until)} passed ({OFF} from {source}): the brake applies",
    )


def logged(s: Settings, env: Mapping[str, str]) -> list[str]:
    """Each setting of the box file S whose value differs from the last one the director log holds
    for it (none there: the kit's default) logged by the box config files' one logger
    (box_config.logged, kind setting). What the start says of each, or why none was logged."""
    values = {k: (v, default(s, k)) for k, v in s.box.given().items()}
    return box_config.logged(env, {"kind": "setting"}, values, s.box.path, s.box.source)


def default(s: Settings, key: str) -> object:
    """KEY's value without the box file (the kit's default), as the director log holds it;
    compaction_points None: its kit list is pi-role's (COMPACTION_POINTS), not the start's."""
    kit = replace(s, box=Box(s.box.path))
    if key == POINTS:
        return None
    if key == OFF:
        t = off_until(kit)[0]
        return stamp(t) if t else None
    if key == HEAD_KEY:
        return head_start(kit)[0]
    return reserve(kit)[0] if key == RESERVE_KEY else lane_limit(kit)[0]


def pct(x: float, places: int = 0) -> str:
    return f"{x * 100:.{places}f}%"


def points(x: float) -> str:
    """Share X as the start says it, in percent to one place, a whole one bare (34.4, 19)."""
    return f"{round(x * 100, 1):g}"


@dataclass(frozen=True)
class Pace:
    """WINDOW's standing at AT (#lanes-start-pace): USED, read or carried, against its pace line,
    head start + (1 - reserve - head start) x the share of the week elapsed
    (#lanes-start-pace-formula), HEAD and KEEP the head start and the reserve."""

    window: Window
    at: dt.datetime
    used: float
    head: float
    keep: float

    @property
    def elapsed(self) -> float:
        """The share of the week from its last reset to AT, within 0 to 1 (a reset up to a week
        and an hour away is read)."""
        return min(max((self.at - (self.window.reset - WEEK)) / WEEK, 0.0), 1.0)

    @property
    def line(self) -> float:
        return self.head + (1 - self.keep - self.head) * self.elapsed

    @property
    def room(self) -> float:
        """The room under the line; 0 or less: at or over it, refused."""
        return self.line - self.used

    def reach(self) -> dt.datetime | None:
        """When the line reaches USED; None when no line before the reset does (USED over 1 less
        the reserve)."""
        top = 1 - self.keep
        if self.used > top:
            return None
        share = max(self.used - self.head, 0.0) / (top - self.head)
        seconds = round(share * WEEK.total_seconds())
        return self.window.reset - WEEK + dt.timedelta(seconds=seconds)

    def bar(self) -> str:
        """The week, reset to reset, CELLS cells: filled (=) to USED, a mark at the time through
        the week (|) and one at the line (^); two marks in one cell are set side by side, in
        their order."""
        n = min(int(self.used * CELLS), CELLS)
        cells = ["="] * n + ["."] * (CELLS - n)
        t, ln = (min(int(x * CELLS), CELLS - 1) for x in (self.elapsed, self.line))
        if t == ln:
            lo, hi = (t, t + 1) if t + 1 < CELLS else (t - 1, t)
            t, ln = (lo, hi) if self.elapsed <= self.line else (hi, lo)
        cells[t], cells[ln] = "|", "^"
        return "".join(cells)

    def said(self, source: str) -> str:
        """The bar and its figures (#lanes-start-shown), SOURCE where the head start and the
        reserve came from (pace_settings)."""
        if self.room > 0:
            room = f"{points(self.room)} points of room under it"
        else:
            room = "the use at it" if self.room == 0 else f"{points(-self.room)} points over it"
        return (
            f"{self.window.name} [{self.bar()}] (= used, | time, ^ pace line) {points(self.used)}%"
            f" used, {points(self.elapsed)}% of the week elapsed, pace line {points(self.line)}%"
            f" (head start {points(self.head)}%, reserve {points(self.keep)}%, {source}), {room},"
            f" reset {stamp(self.window.reset)}"
        )


def burn(w: Window, at: dt.datetime, past: Past) -> tuple[float, str]:
    """W's burn, read at AT (#lanes-start-carried): the higher of the week's average (over no
    less than FLOOR) and the last hours' (the oldest PAST reading of the same window and reset
    LAST old, if any). The burn a share an hour, and its figures said."""
    hour = dt.timedelta(hours=1)
    since = at - (w.reset - WEEK)
    avg = w.used / (max(since, FLOOR) / hour)
    then = sorted(
        (t, ws[(w.name, w.reset)])
        for t, ws in past
        if (w.name, w.reset) in ws and LAST[0] <= at - t <= LAST[1]
    )
    last = (w.used - then[0][1]) / ((at - then[0][0]) / hour) if then else None
    rate = max(avg, last if last is not None else avg)
    floor = ", 6h floor" if since < FLOOR else ""
    recent = f"last 6h {pct(last, 2)}/h" if last is not None else "last 6h none"
    return rate, f"burn {pct(rate, 2)}/h (week average {pct(avg, 2)}/h{floor}, {recent})"


def wait(paces: list[Pace], s: Settings) -> str | None:
    """The refusal's end when a window of PACES is at or over its line: the earliest a start is
    allowed if nothing more is used (the latest time a line reaches its use; a use over 1 less
    the reserve, its reset), or what to change (usage_reserve in S's box file); else None."""
    over = [p for p in paces if p.room <= 0]
    if not over:
        return None
    last = max(over, key=lambda p: p.reach() or p.window.reset)
    when = stamp(last.reach() or last.window.reset)
    change = f"or change usage_reserve in {s.box.path}"
    if any(p.reach() is None for p in over):
        top = points(1 - over[0].keep)
        until = f"until {when}" if last.reach() else f"for the reset at {when}"  # the latest
        return (
            f"the use is over {top}% (1 less the reserve), which no pace line reaches before the"
            f" reset; no lane started, nothing made: wait {until}, {change}"
        )
    return (
        f"the pace line reaches the use at {when}; no lane started, nothing made: wait until"
        f" then, {change}"
    )


def standing(r: Reading, s: Settings, *, off: bool) -> Read | Refused:
    """R against each window's pace line; the window with the least room said (Pace.said),
    Refused when one is at or over its line (wait), unless the refusal is OFF. The rate of use
    takes no part (#lanes-start-pace)."""
    head, keep, source = pace_settings(s)
    paces = [Pace(w, r.at, w.used, head, keep) for w in r.windows]
    figures = f"{min(paces, key=lambda p: p.room).said(source)}, read at {stamp(r.at)} ({r.host})"
    end = wait(paces, s)
    if end and not off:
        return Refused(f"refused (usage): {figures}; {end}")
    return Read(f"usage: {figures}")


def unread(why: str, past: Past, now: dt.datetime, s: Settings, *, off: bool) -> Unread | Refused:
    """WHY no reading, and PAST's windows of this week (reset after NOW) carried to NOW, each from
    its last reading at the burn measured then (burn over PAST before it), against the line at
    NOW (#lanes-start-carried): Refused, unless the refusal is OFF, or Unread
    (`octo-feather-lane --help`, start)."""
    last = latest(past, now)
    if not last:
        return Unread(
            f"usage: not read ({why}); no reading this week: the brake did not stop this start"
        )
    head, keep, source = pace_settings(s)
    said: list[tuple[Pace, str]] = []
    for (name, reset), (at, used) in last.items():
        w = Window(name, used, reset)
        rate, figures = burn(w, at, [p for p in past if p[0] < at])
        now_used = used + rate * (max(now - at, dt.timedelta()) / dt.timedelta(hours=1))
        then = (
            f"last reading {name} {points(used)}% at {stamp(at)}, carried to now at its {figures}"
        )
        said.append((Pace(w, now, now_used, head, keep), then))
    p, then = min(said, key=lambda x: x[0].room)
    figures = f"{then}: {p.said(source)}"
    end = wait([x[0] for x in said], s)
    if end and not off:
        why_now = f"usage not read now ({why})"
        return Refused(f"refused (usage, carried): {why_now}; {figures}; {end}")
    go = "the brake did not stop this start"
    return Unread(f"usage: not read ({why}); {figures}: {go}")


# Each window of a week, (name, reset), to its last reading: its time and the share used (latest).
Last = dict[tuple[str, dt.datetime], tuple[dt.datetime, float]]


def latest(past: Past, now: dt.datetime) -> Last:
    """PAST's windows of this week (reset after NOW), each (name, reset) to its last reading: its
    time and the share used."""
    last: Last = {}
    for at, ws in past:
        for k, used in ws.items():
            if k[1] > now and (k not in last or at >= last[k][0]):
                last[k] = (at, used)
    return last


def last_read(why: str, past: Past, now: dt.datetime, s: Settings) -> Unread:
    """WHY no reading now, and the week's bar at NOW (comms #report-usage): each window filled to
    its last reading in PAST this week, not carried, against the line at NOW (the time's mark, the
    share elapsed, the room) on S's head start and reserve (pace_settings), the one with the least
    room said (Pace.said) with its reading's time; no reading this week, no bar."""
    last = latest(past, now)
    if not last:
        return Unread(f"usage: not read now ({why}); no reading this week")
    head, keep, source = pace_settings(s)
    paces = [(Pace(Window(n, u, r), now, u, head, keep), at) for (n, r), (at, u) in last.items()]
    p, at = min(paces, key=lambda x: x[0].room)
    then = f"last reading at {stamp(at)}, its use not carried, against the line now"
    return Unread(f"usage: not read now ({why}); {then}: {p.said(source)}")


NOW = "OCTO_FEATHER_NOW"  # its rule: `octo-feather-lane --help`, start


def clock(env: Mapping[str, str]) -> tuple[dt.datetime, str]:
    """Now when no answer's Date is had, from ENV, and the override said, empty when unset."""
    v = env.get(NOW)
    box = dt.datetime.now(dt.timezone.utc)
    if v is None:
        return box, ""
    shown = " ".join(v.split())[:60]
    try:
        t = dt.datetime.fromisoformat(v.strip())
    except ValueError:
        return box, f"{NOW}={shown} unreadable, the box's clock used"
    return (t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)), f"{NOW}={shown}"


def parked(record: Path) -> bool:
    """Whether the lane of RECORD (lanes/<key>.toml) is parked (`octo-feather-lane --help`, start):
    the latest parked line for its supervisor in its hand-off log beside it (role supervisor, or no
    name or the key as its name, as `octo-feather-handoff parked` reads it) names the pane the
    record holds as `supervisor`; a resume repoints the record, so a resumed lane is not. A record
    or log that cannot be read is not parked: the lane counts working."""
    key, log = record.stem, record.with_name(f"{record.stem}.handoffs.jsonl")
    try:
        pane = tomllib.loads(record.read_text(encoding="utf-8")).get("supervisor")
        lines = read_log(log)[0] if log.is_file() else []
    except (OSError, ValueError):  # unreadable, no TOML, a malformed log line
        return False
    marks = [
        x
        for x in lines
        if x.get("kind") == "parked"
        and (x.get("role") == "supervisor" or x.get("name") in (None, key))
    ]
    marks.sort(key=lambda x: str(x.get("at") or ""))  # stable: the last of a tie, as `parked`
    return bool(marks) and isinstance(pane, str) and marks[-1].get("pane") == pane


def open_lanes(env: Mapping[str, str]) -> tuple[list[str], list[str]]:
    """The box's open lanes (which: `octo-feather-lane --help`, start), working and parked (parked),
    each its record's key, a session's named; the top state dir is store_path's."""
    top = store_path(env).parent
    working: list[str] = []
    resting: list[str] = []
    dirs = [(top / "lanes", "")]
    dirs += [(d, f" (session {d.parent.name})") for d in sorted(top.glob("sessions/*/lanes"))]
    for d, named in dirs:
        for p in sorted(d.glob("*.toml")):
            (resting if parked(p) else working).append(f"{p.stem}{named}")
    return working, resting


def brake(env: Mapping[str, str]) -> Verdict:
    """The lane start's brake on ENV: Refused when the box's settings file cannot be used
    (settings), or when the box's working lanes reach its lane limit, before any read; else the
    usage (usage). Each changed setting of the box file logged first (logged), said before the
    room line of a start that goes on, or at the end of its refusal."""
    s = settings(env)
    if isinstance(s, Refused):
        return s
    changed = logged(s, env)
    limit, source = lane_limit(s)
    keys, resting = open_lanes(env)
    if len(keys) >= limit:
        verdict: Verdict = Refused(
            f"refused (room): {len(keys)} of {limit} lanes working (lane_limit {limit} from"
            f" {source}): {', '.join(keys) or 'none'}; {len(resting)} parked, not counted; nothing"
            " made: archive a lane (octo-feather-lane archive NAME) or raise lane_limit in"
            f" {s.box.path}, then rerun"
        )
    else:
        verdict = usage(env, s)
    if isinstance(verdict, Refused):
        return replace(verdict, line="; ".join([verdict.line, *changed]))
    room = f"room: {len(keys)} of {limit} lanes working, {len(resting)} parked"
    room += f" (lane_limit from {source})"
    return replace(verdict, line="\n".join([*changed, room, verdict.line]))


def fetched(env: Mapping[str, str]) -> tuple[Reading | NotRead, str]:
    """The whole usage read on ENV, route and key resolution included, failing open by
    construction: a Reading, or NotRead, whatever is raised inside (#lanes-start: a failed reading
    never stops a start); and the key, once resolved, for the caller to keep out of any why. A
    failure no step names says only where and its type, never its text, so no key reaches it."""
    key, step = "", "route"
    try:
        r = route(env)
        if isinstance(r, NotRead):
            return r, key
        key, step = r.key, "read"
        return read(r)[0], key
    except Exception as e:  # noqa: BLE001 (fail open by construction, the docstring)
        return NotRead(f"the {step} failed: {type(e).__name__}"), key


def usage(env: Mapping[str, str], s: Settings) -> Verdict:
    """The usage verdict on ENV (judged), S the box's settings; what each says:
    `octo-feather-lane --help`, start. Fails open by construction: anything raised past fetched's
    own handling (the stored readings, the use carried to now) is Unread naming only its type, so
    no key reaches it."""
    try:
        return judged(env, s)
    except Exception as e:  # noqa: BLE001 (a failed reading never stops a start: #lanes-start)
        return Unread(
            f"usage: not read (the brake failed: {type(e).__name__}); the brake did not stop this"
            " start"
        )


def reported(env: Mapping[str, str]) -> Read | Unread:
    """The factory report's usage on ENV (comms #report-usage): a fresh reading taken and stored as
    a start's, said as a start says it, never refused, no setting logged: Read; not read now, the
    bar of the week's last stored reading (last_read): Unread. Fails open by construction: a box
    file that cannot be used, or anything raised, is Unread saying so (a raised one only its
    type, so no key reaches it)."""
    try:
        s = settings(env)
        if isinstance(s, Refused):
            return Unread(f"usage: not read now ({s.line})")
        return cast("Read | Unread", judged(env, s, report=True))
    except Exception as e:  # noqa: BLE001 (a failed reading never stops the report: #factory-report)
        return Unread(f"usage: not read now (the brake failed: {type(e).__name__})")


def judged(env: Mapping[str, str], s: Settings, *, report: bool = False) -> Verdict:
    """usage's verdict, its failures left to usage; with REPORT, reported's: never refused, and
    not read now, the week's last reading not carried (last_read)."""
    path = store_path(env)
    past = stored(path)
    now, override = clock(env)
    got, key = fetched(env)
    if isinstance(got, NotRead):
        why = got.why.replace(key, "[key]") if len(key) >= 8 else got.why  # noqa: PLR2004 (no real key is shorter)
        why = " ".join(why.split())[:300]  # one line, whatever the route said
        off, said = switch(s, now)
        v = last_read(why, past, now, s) if report else unread(why, past, now, s, off=off)
        v = replace(v, line=f"{v.line}; {said}") if said else v
        return replace(v, line=f"clock overridden: {override}; {v.line}") if override else v
    ignored = f"{override} ignored, the answer's Date is now" if override else ""
    off, said = switch(s, got.at)
    verdict = standing(got, s, off=off or report)
    if said:
        verdict = replace(verdict, line=f"{verdict.line}; {said}")
    if ignored:
        verdict = replace(verdict, line=f"clock overridden: {ignored}; {verdict.line}")
    if err := store(path, got, ignored):
        return replace(verdict, line=f"{verdict.line}; not stored in {path} ({err})")
    return verdict


def record(d: Path, env: Mapping[str, str]) -> int:
    """`record DIR`: the module's docstring."""
    r = route(env)
    if isinstance(r, NotRead):
        sys.stderr.write(f"lane_brake record: {r.why}\n")
        return 1
    sys.stdout.write(f"route {r.host}, key of {len(r.key)} characters\n")
    note = (
        f"Recorded by `python3 scripts/lane_brake.py record` (its own read) from the box's route at"
        f" {stamp(dt.datetime.now(dt.timezone.utc))}: status, body and the date, content-type and"
        " anthropic-ratelimit-* headers verbatim; organization, workspace and request ids, and the"
        " messages body's id, replaced by `recorded`. Never hand-written."
    )
    wrong = Route(r.base, "recorded-wrong-key")
    for sub, rr in (("", r), ("unauthorized", wrong)):
        got, seen = read(rr)
        out = d / sub
        out.mkdir(parents=True, exist_ok=True)
        for req, a in seen:
            keep = {k: v for k, v in a.headers.items() if k in ("date", "content-type")}
            keep |= {k: v for k, v in a.headers.items() if k.startswith("anthropic-ratelimit-")}
            keep |= {k: "recorded" for k in a.headers if PRIVATE.search(k)}
            body = a.body.decode("utf-8", "replace")
            if req.startswith("POST"):
                body = re.sub(r'"id"\s*:\s*"[^"]*"', '"id":"recorded"', body)
            rec = {"note": note, "request": req, "status": a.status, "headers": keep, "body": body}
            name = req.split()[1].strip("/").replace("/", "-") + ".json"
            (out / name).write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
            sys.stdout.write(f"{sub or '.'}/{name}: {req} {a.status}\n")
        sys.stdout.write(f"{sub or 'reading'}: {got}\n")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "record":  # noqa: PLR2004 (record DIR)
        return record(Path(argv[1]), os.environ)
    sys.stderr.write(f"usage: lane_brake.py record DIR\n{__doc__}")
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
