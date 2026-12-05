#!/usr/bin/env python3
"""QC's picture comparison of a built screen with its accepted evolutionary prototype (prototyping
spec #to-main-harden, #to-main-compare, #to-main-pictures, #after-accept-mapping; ADR 0032, 0035),
read by scripts/octo-feather-qc (pictures); its `shoot` mode is the command qc runs in its sandbox.

Which criteria: a status file whose accepted_commit A carries a `Prototype-Candidate` trailer (an
accepted evolutionary prototype: octo-feather-prototype --help, The candidate on disk). Its steps:
each `<li data-step>` of the `<ol data-mockup-steps>` of each prototype mockup of the spec's set at
A (`<spec dir>/mockups/<spec stem>/*.mockup.html` with `<meta name="mockup-prototype">`, Spec Chat
authoring, Walkthrough), named `<mockup file>#<step>`, its criteria in `data-illustrates`, reached
on the route the meta names by its own `data-press` (a click) and `data-type` with `data-text`
(typed) actions from the step before. Both sides read the steps at A, so the same step is found by
the same actions. Widths: 1440 and 390 (Spec Chat's desktop and phone frames).

Pictures (shoot, one qc sandbox run, one browser build): each side served by the target's own
`Prototype command:` (the AGENTS.md line at that side's root, run by `sh -c` with PORT a free
loopback port, as octo-feather-prototype serves it): the accepted side from a checkout of A, the
built side from the judged head. agent-browser (the kit's pin, agent-browser-version) walks each
mockup at each width in its own session and takes a full-page PNG at each step; each built one is
compared with its accepted one by `agent-browser diff screenshot --baseline` (its
mismatchPercentage and dimensionMismatch at the contract's threshold), which writes the diff
picture. Why its diff and no hand-written one: it is the browser tool the prototyper already
drives, pinned, and the tolerance was measured in its figures (#1478, design update).

Tolerance: qc.toml at the head, `[prototype] max_mismatch_percent` and `threshold`
(schemas/qc.v2.schema.json), 0 and 0 by default: run-to-run noise under one browser build measured
0 at threshold 0. A step over it, or whose picture size differs, fails each criterion it
illustrates, naming the step and width; every step within leaves the criterion its own proof's
result (the comparison never proves one alone). A picture that cannot be taken on either side (no
browser, the prototype command does not answer, an action's selector finds nothing) gives the
criterion insufficient evidence naming the step, the side and why.

Evidence (octo-feather-evidence, the target's store, never git): the accepted pictures, one record
at A per step (accepted/<mockup>/<step>/<width>.png beside prototype.accepted.json, naming the step
and the environment: agent-browser's version and the browser build), taken once per step, width
and environment and reused while a record names that same environment; and per judged criterion
one record at the head, prototype/<mockup>/<step>/<width>/{built,accepted,diff}.png beside
prototype.compare.json (each step and width's figures, the tolerance, the environment and the
accepted record), so the record shows the built screen beside the accepted one.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import tomllib

if TYPE_CHECKING:
    from collections.abc import Callable

    # qc's runner: (CMD, read-only BINDS) -> (CMD's stdout, None when it never ran; the files it
    # wrote to $QC_SCREENSHOTS as (name, bytes); why it never ran).
    Runner = Callable[[list[str], list[str]], tuple[str | None, list[tuple[str, bytes]], str]]

KIT = Path(__file__).resolve().parent.parent
EVIDENCE_TOOL = KIT / "scripts" / "octo-feather-evidence"
AB = shutil.which("agent-browser") or "agent-browser"
WIDTHS = {1440: 900, 390: 844}  # each width the screen is laid out for: its viewport height
ACCEPTED = "prototype.accepted.json"
COMPARED = "prototype.compare.json"
SERVE_S = 30  # how long a prototype command has to answer
STEP_S = 60  # how long one agent-browser command may take
SHOT_TRIES = 3  # captures of one step before its picture counts as not taken
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "wbr"}
STEP_DEPTH = 2  # a step's <li>: a child of <ol data-mockup-steps>


@dataclass(frozen=True)
class Step:
    """One walkthrough step of a prototype mockup: its MOCKUP file, NAME, the criteria it
    ILLUSTRATES, the ROUTE its walkthrough starts on and the ACTIONS (press or type, selector,
    text) reaching it from the step before."""

    mockup: str
    name: str
    illustrates: tuple[str, ...]
    route: str
    actions: tuple[tuple[str, str, str], ...]

    @property
    def id(self) -> str:
        return f"{self.mockup}#{self.name}"

    def picture(self, width: int) -> str:
        """The step's picture name at WIDTH: <mockup>/<step>/<width>."""
        return f"{self.mockup.removesuffix('.mockup.html')}/{self.name}/{width}"


@dataclass(frozen=True)
class Tolerance:
    max_mismatch_percent: float = 0.0
    threshold: float = 0.0


@dataclass
class Outcome:
    """One criterion's comparison: OVER (each step over tolerance, named with its width), MISSING
    (each picture not taken, named with its side and why), the ROWS of figures and their RECORD."""

    over: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    rows: list[dict[str, Any]] = field(default_factory=list)
    record: str | None = None


class _Mockup(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.route: str | None = None
        self.depth = 0  # inside <ol data-mockup-steps>: its open elements
        self.steps: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "meta" and a.get("name") == "mockup-prototype":
            self.route = a.get("content") or "/"
        if not self.depth:
            self.depth = int(tag == "ol" and "data-mockup-steps" in a)
            return
        self.depth += tag not in VOID
        if tag == "li" and "data-step" in a and self.depth == STEP_DEPTH:
            self.steps.append(
                {
                    "name": a["data-step"],
                    "illustrates": a.get("data-illustrates", "").split(),
                    "do": [],
                }
            )
        elif tag == "li" and self.steps and "data-press" in a:
            self.steps[-1]["do"].append(("press", a["data-press"], ""))
        elif tag == "li" and self.steps and "data-type" in a:
            self.steps[-1]["do"].append(("type", a["data-type"], a.get("data-text", "")))

    def handle_endtag(self, tag: str) -> None:
        if self.depth and tag not in VOID:
            self.depth -= 1


def _git(root: str, *a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", root, *a],  # noqa: S607 (git from PATH)
        capture_output=True, text=True, check=False,
    )  # fmt: skip


def candidate(root: str, status: dict[str, Any]) -> str | None:
    """STATUS's full accepted commit when it is an accepted evolutionary prototype's candidate (it
    carries Prototype-Candidate), else None."""
    a = str(status.get("accepted_commit") or "")
    fmt = "--format=%H %(trailers:key=Prototype-Candidate,valueonly)"
    p = _git(root, "log", "-1", fmt, f"{a}^{{commit}}")
    parts = p.stdout.split() if a and p.returncode == 0 else []
    return parts[0] if len(parts) > 1 else None


def steps(root: str, commit: str, spec: str) -> list[Step]:
    """Every walkthrough step of the prototype mockups of SPEC's set (SPEC relative to ROOT) at
    COMMIT, each mockup's in its order."""
    stem = Path(spec).name.removesuffix(".spec.html")
    folder = (Path(spec).parent / "mockups" / stem).as_posix()
    names = _git(root, "ls-tree", "--name-only", f"{commit}:{folder}").stdout.split()
    out: list[Step] = []
    for name in sorted(n for n in names if n.endswith(".mockup.html")):
        p = _Mockup()
        p.feed(_git(root, "show", f"{commit}:{folder}/{name}").stdout)
        if p.route is not None:  # a drawn mockup has no prototype to picture
            out += [
                Step(name, s["name"], tuple(s["illustrates"]), p.route, tuple(s["do"]))
                for s in p.steps
            ]
    return out


def tolerance(root: str) -> Tolerance:
    """The contract's [prototype] tolerance at ROOT (qc.toml), its defaults without one."""
    path = Path(root) / "qc.toml"
    doc = tomllib.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    t: dict[str, Any] = doc.get("prototype", {})
    return Tolerance(float(t.get("max_mismatch_percent", 0)), float(t.get("threshold", 0)))


def environment() -> tuple[dict[str, str], str] | str:
    """The browser environment pictures are taken in, ({agent_browser, browser}, the Chrome), or
    why there is none. The Chrome: $AGENT_BROWSER_EXECUTABLE_PATH, else the one `agent-browser
    doctor --offline` names (agent-browser's own search, its install dir first), handed to the
    sandbox by path: HOME there is read-only and holds no agent-browser state."""
    if not shutil.which(AB):
        return "agent-browser not on PATH (just install-check names its pin and install)"
    run = subprocess.run
    v = run([AB, "--version"], capture_output=True, text=True, check=False).stdout.strip()
    chrome = os.environ.get("AGENT_BROWSER_EXECUTABLE_PATH", "")
    if not chrome:
        doc = run(
            [AB, "doctor", "--offline", "--quick", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            checks: list[dict[str, str]] = json.loads(doc.stdout)["checks"]
            c = next(c for c in checks if c.get("id") == "chrome.installed")
        except (ValueError, KeyError, StopIteration):
            return (
                f"agent-browser doctor names no Chrome ({doc.stderr.strip()[:200] or 'no answer'})"
            )
        m = re.search(r" at (/.*)$", c.get("message", ""))
        if c.get("status") != "pass" or not m:
            return (
                f"agent-browser doctor names no Chrome: {c.get('message')} (agent-browser install)"
            )
        chrome = m[1]
    b = run([chrome, "--version"], capture_output=True, text=True, check=False)
    if b.returncode:
        return f"browser {chrome} does not run: {(b.stderr or b.stdout).strip()[:200]}"
    return {"agent_browser": v, "browser": b.stdout.strip()}, chrome


def _evidence(*a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(EVIDENCE_TOOL), *a], capture_output=True, text=True, check=False)


def baselines(root: str, commit: str, env: dict[str, str]) -> dict[str, tuple[Path, str]]:
    """The accepted pictures the store holds at COMMIT taken in ENV, by picture name: (file, its
    record id), the newest record's."""
    p = _evidence("read", "--repo", root, "--commit", commit, "--json")
    out: dict[str, tuple[Path, str]] = {}
    found: list[dict[str, Any]] = json.loads(p.stdout) if p.returncode == 0 else []
    for x in found:
        rec: dict[str, Any] = x["record"]
        d = Path(x["dir"]) / "outputs"
        names: list[str] = list(rec["outputs"])
        if ACCEPTED not in rec["outputs"]:
            continue
        if json.loads((d / ACCEPTED).read_text()).get("environment") != env:
            continue
        for name in names:
            if name.startswith("accepted/") and name.endswith(".png"):
                out[name.removeprefix("accepted/").removesuffix(".png")] = (d / name, rec["id"])
    return out


@dataclass
class _Run:
    """One comparison's facts: the head's ROOT and HEAD, the spec's STEM, the ACCEPTED commit,
    the TOLerance, the ENVironment, the accepted pictures the store HAS, and what the picture run
    gave: the FILES it took, its answer GOT, the accepted records it appended (TAKEN, by step)."""

    root: str
    head: str
    stem: str
    accepted: str
    tol: Tolerance
    env: dict[str, str]
    has: dict[str, tuple[Path, str]]
    files: dict[str, bytes] = field(default_factory=dict)
    got: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    taken: dict[str, str] = field(default_factory=dict)

    def accepted_bytes(self, pic: str) -> bytes | None:
        if f"accepted/{pic}.png" in self.files:
            return self.files[f"accepted/{pic}.png"]
        return self.has[pic][0].read_bytes() if pic in self.has else None


def compare(  # noqa: PLR0913 (the head, the spec and its status, what is judged, the runner)
    root: str, head: str, spec: str, *, status: dict[str, Any], judged: dict[str, str],
    run: Runner, record: bool,
) -> dict[str, Outcome]:  # fmt: skip
    """Each criterion of JUDGED ({anchor: its text at the head}) a step of SPEC's accepted
    prototype illustrates, compared step by step and width by width (module docstring), by
    anchor; none when STATUS names no accepted prototype. RUN takes the pictures in the qc
    sandbox; RECORD False (qc --no-sandbox): nothing appended to the store."""
    accepted = candidate(root, status)
    walk = steps(root, accepted, spec) if accepted else []
    wanted = [s for s in walk if set(s.illustrates) & set(judged)]
    if accepted is None or not wanted:
        return {}
    out = {i: Outcome() for i in judged if any(i in s.illustrates for s in wanted)}
    found = environment()
    if isinstance(found, str):
        return _unshot(out, wanted, found)
    env, chrome = found
    stem = Path(spec).name.removesuffix(".spec.html")
    r = _Run(root, head, stem, accepted, tolerance(root), env, baselines(root, accepted, env))
    with tempfile.TemporaryDirectory(prefix="qc-prototype-") as tmp:
        base, tree = Path(tmp, "baselines"), Path(tmp, "accepted")
        for name, (f, _) in r.has.items():
            (base / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, base / f"{name}.png")
        need = any(s.picture(w) not in r.has for s in wanted for w in WIDTHS)
        if need:
            _git(root, "clone", "-q", "--shared", "--no-checkout", root, str(tree))
            _git(str(tree), "checkout", "-q", "--detach", accepted)
        plan = {
            "chrome": chrome, "threshold": r.tol.threshold, "wanted": [s.id for s in wanted],
            "walk": [{"id": s.id, "mockup": s.mockup, "route": s.route, "actions": s.actions,
                      "picture": [s.picture(w) for w in WIDTHS]} for s in walk],
            "accepted": str(tree) if need else None, "built": root,
            "baselines": {n: str(base / f"{n}.png") for n in r.has},
        }  # fmt: skip
        binds = [str(base)] * bool(r.has) + [str(tree)] * need + [str(Path(chrome).parent)]
        cmd = ["python3", str(Path(__file__).resolve()), "shoot", json.dumps(plan)]
        stdout, shots, why = run(cmd, binds)
        got = _answer(stdout)
        if got is None:
            return _unshot(out, wanted, why or "the picture run gave no answer")
        r.files, r.got = dict(shots), got
        if record and need:
            r.taken = _accepted_records(r, tree, wanted)
        for s in wanted:
            _judge_step(r, s, out)
        for i, o in out.items():
            if o.rows and record:
                o.record = _compare_record(r, i, judged[i], o)
    return out


def _unshot(out: dict[str, Outcome], wanted: list[Step], why: str) -> dict[str, Outcome]:
    for s in wanted:
        for i in (i for i in s.illustrates if i in out):
            out[i].missing += [f"picture of step {s.id}, both sides: {why}"]
    return out


def _answer(stdout: str | None) -> dict[str, list[dict[str, Any]]] | None:
    lines = [ln for ln in (stdout or "").splitlines() if ln.startswith("{")]
    with contextlib.suppress(ValueError, IndexError):
        return cast("dict[str, list[dict[str, Any]]]", json.loads(lines[-1]))
    return None


def _judge_step(r: _Run, s: Step, out: dict[str, Outcome]) -> None:
    """Step S's figures at each width into each criterion it illustrates: a row, over or missing."""
    for w in WIDTHS:
        pic = s.picture(w)
        fail = next((f for f in r.got["failed"] if f["picture"] == pic), None)
        diff = next((d for d in r.got["diffs"] if d["picture"] == pic), None)
        size, pct = (
            (diff or {}).get("dimensionMismatch"),
            float((diff or {}).get("mismatchPercentage") or 0),
        )
        for i in (i for i in s.illustrates if i in out):
            if fail or diff is None:
                side, why = (fail["side"], fail["why"]) if fail else ("built", "not compared")
                out[i].missing += [f"picture of step {s.id}, {side} side, at {w}: {why}"]
                continue
            assert diff is not None
            within = not size and pct <= r.tol.max_mismatch_percent
            n, of = diff.get("differentPixels"), diff.get("totalPixels")
            rec = r.has[pic][1] if pic in r.has else r.taken.get(s.id)
            out[i].rows.append({
                "step": s.id, "width": w, "mismatch_percent": pct, "within": within,
                "different_pixels": n, "total_pixels": of, "size_differs": size,
                "accepted_record": rec,
            })  # fmt: skip
            tol = r.tol
            if size:
                out[i].over += [
                    f"step {s.id} at {w}: its picture's size differs from the accepted ({size})"
                ]
            elif not within:
                out[i].over += [
                    (f"step {s.id} at {w}: {pct:g}% of pixels differ ({n} of {of}, threshold "
                     f"{tol.threshold:g}), over the tolerance {tol.max_mismatch_percent:g}%")
                ]  # fmt: skip


def _accepted_records(r: _Run, tree: Path, wanted: list[Step]) -> dict[str, str]:
    """The accepted pictures this run took appended, one record per step at the accepted commit
    (the checkout TREE); each record id by step id."""
    rid: dict[str, str] = {}
    for s in wanted:
        mine = {
            w: r.files[f"accepted/{s.picture(w)}.png"]
            for w in WIDTHS
            if f"accepted/{s.picture(w)}.png" in r.files
        }
        if not mine:
            continue
        with tempfile.TemporaryDirectory(prefix="qc-accepted-") as d:
            for w, b in mine.items():
                f = Path(d, "accepted", f"{s.picture(w)}.png")
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(b)
            meta = {"step": s.id, "widths": sorted(mine), "environment": r.env}
            Path(d, ACCEPTED).write_text(json.dumps(meta, indent=2) + "\n")
            cid = f"{r.stem}#{s.illustrates[0]}"
            p = _evidence("append", "--repo", str(tree), "--criterion", cid, "--outputs", d)
        if p.returncode:
            msg = f"accepted pictures of {s.id} not appended: {p.stderr.strip()}"
            raise OSError(msg)
        rid[s.id] = p.stdout.strip()
    return rid


def _compare_record(r: _Run, i: str, text: str, o: Outcome) -> str:
    """Criterion I's comparison record at the head: each compared step's built, accepted and diff
    pictures, and the figures (module docstring)."""
    with tempfile.TemporaryDirectory(prefix="qc-compare-") as d:
        for row in o.rows:
            mockup, name = row["step"].split("#", 1)
            pic = f"{mockup.removesuffix('.mockup.html')}/{name}/{row['width']}"
            for side, b in (
                ("built", r.files.get(f"built/{pic}.png")),
                ("accepted", r.accepted_bytes(pic)),
                ("diff", r.files.get(f"diff/{pic}.png")),
            ):
                if b is not None:
                    f = Path(d, "prototype", pic, f"{side}.png")
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_bytes(b)
        meta = {"head": r.head, "accepted_commit": r.accepted, "tolerance": vars(r.tol),
                "environment": r.env, "steps": o.rows}  # fmt: skip
        Path(d, COMPARED).write_text(json.dumps(meta, indent=2) + "\n")
        cid = f"{r.stem}#{i}"
        p = _evidence(
            "append", "--repo", r.root, "--criterion", cid, "--criterion-text", text, "--outputs", d
        )
    if p.returncode:
        msg = f"comparison record for {cid} not appended: {p.stderr.strip()}"
        raise OSError(msg)
    return p.stdout.strip()


# --- shoot: inside the qc sandbox ---------------------------------------------------------------


def _prototype_command(root: Path) -> str | None:
    f = root / "AGENTS.md"
    text = f.read_text(encoding="utf-8") if f.is_file() else ""
    m = re.search(r"^Prototype command:\s*(.+?)\s*$", text, re.MULTILINE)
    return m[1] if m else None


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _serve(root: Path, log: Path) -> tuple[subprocess.Popen[bytes] | None, str]:
    """ROOT's prototype command on a free port: (its process, its address), or (None, why)."""
    cmd = _prototype_command(root)
    if cmd is None:
        return None, "no `Prototype command:` line in its AGENTS.md"
    port = _free_port()
    with log.open("wb") as out:
        p = subprocess.Popen(
            ["/bin/sh", "-c", cmd], cwd=root, env=os.environ | {"PORT": str(port)},
            stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
        )  # fmt: skip
    addr = f"http://127.0.0.1:{port}"
    end = time.monotonic() + SERVE_S
    while time.monotonic() < end:
        if p.poll() is not None:
            return None, f"the prototype command `{cmd}` exited {p.returncode}: {_last(log)}"
        try:
            urllib.request.urlopen(addr + "/", timeout=2).close()  # noqa: S310 (our loopback address)
        except urllib.error.HTTPError:
            return p, addr  # it answers
        except OSError:
            time.sleep(0.1)
            continue
        return p, addr
    _stop(p)
    return (
        None,
        f"the prototype command `{cmd}` did not answer at {addr} in {SERVE_S} s: {_last(log)}",
    )


def _last(log: Path) -> str:
    lines = [ln for ln in log.read_text(errors="replace").splitlines() if ln.strip()]
    return lines[-1][:300] if lines else "no output"


def _stop(p: subprocess.Popen[bytes]) -> None:
    with contextlib.suppress(OSError):
        os.killpg(p.pid, signal.SIGKILL)
    p.wait()


class _Browser:
    """One agent-browser session, its daemon's socket and state on the run's private /tmp."""

    def __init__(self, env: dict[str, str], session: str) -> None:
        self.env = env | {"AGENT_BROWSER_SESSION": session}

    def __call__(self, *a: str) -> tuple[bool, str]:
        """agent-browser A in this session: (whether it exited 0, what it said, on one line)."""
        ok, out, err = self.raw(*a)
        return ok, " ".join((err + " " + out).split())[:300]

    def raw(self, *a: str) -> tuple[bool, str, str]:
        try:
            p = subprocess.run(
                [AB, *a], env=self.env, capture_output=True, text=True, timeout=STEP_S, check=False
            )
        except subprocess.TimeoutExpired:
            return False, "", f"agent-browser {a[0]} took over {STEP_S} s"
        return p.returncode == 0, p.stdout, p.stderr


@dataclass
class _Shoot:
    """One side's walk: the PLAN, the SIDE, its ADDRess, the OUTput folder, the agent-browser ENV,
    and the RESULT both sides fill ({failed, diffs})."""

    plan: dict[str, Any]
    side: str
    addr: str
    out: Path
    env: dict[str, str]
    result: dict[str, list[dict[str, Any]]]

    def walk(self) -> None:
        """Each mockup's walkthrough at each width, every wanted step pictured; on the built side,
        each compared with its accepted picture."""
        for k, mockup in enumerate(dict.fromkeys(s["mockup"] for s in self.plan["walk"])):
            walk = [s for s in self.plan["walk"] if s["mockup"] == mockup]
            for n, w in enumerate(WIDTHS):
                ab = _Browser(self.env, f"qc-{self.side}-{k}-{n}")
                why = ""
                for ok, said in (
                    ab("set", "viewport", str(w), str(WIDTHS[w])),
                    ab("open", self.addr + walk[0]["route"]),
                ):
                    why = why or ("" if ok else f"opening {walk[0]['route']}: {said}")
                for s in walk:
                    why = why or self.reach(ab, s)
                    if s["id"] in self.plan["wanted"]:
                        self.picture(ab, s["picture"][n], why)
                ab("close")

    def reach(self, ab: _Browser, s: dict[str, Any]) -> str:
        """Step S's actions done in AB, each then waited on to its page's load event
        (agent-browser's core skill, Waiting: networkidle never settles on a page that polls or
        streams): why one failed, or ""."""
        for kind, sel, text in s["actions"]:
            ok, said = ab("click", sel) if kind == "press" else ab("type", sel, text)
            ok, said = ab("wait", "--load", "load") if ok else (ok, said)
            if not ok:
                return f"action {kind} {sel!r} of step {s['id']}: {said}"
        return ""

    def picture(self, ab: _Browser, pic: str, why: str) -> None:
        shot = self.out / self.side / f"{pic}.png"
        shot.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(SHOT_TRIES if not why else 0):
            # A press that submits a form navigates after the click returns, and a capture caught
            # in that navigation times out: wait on the new page's load, then take it again.
            ok, said = ab("screenshot", "--full", str(shot))
            why = "" if ok else f"screenshot: {said}"
            if ok:
                break
            ab("wait", "--load", "load")
        if why:
            self.result["failed"].append({"picture": pic, "side": self.side, "why": why})
        elif self.side == "built":
            self.diff(ab, pic)

    def diff(self, ab: _Browser, pic: str) -> None:
        base = self.plan["baselines"].get(pic) or str(self.out / "accepted" / f"{pic}.png")
        if not Path(base).is_file():
            return  # the accepted side's failure names it
        d = self.out / "diff" / f"{pic}.png"
        d.parent.mkdir(parents=True, exist_ok=True)
        t = str(self.plan["threshold"])
        _, out, err = ab.raw(
            "diff",
            "screenshot",
            "--baseline",
            base,
            "--full",
            "--threshold",
            t,
            "--output",
            str(d),
            "--json",
        )
        try:  # a mismatch exits non-zero too: its JSON answer decides
            data: dict[str, Any] = json.loads(out)["data"] or {}
        except (ValueError, KeyError, TypeError):
            data = {}
        if "mismatchPercentage" not in data and not data.get("dimensionMismatch"):
            said = " ".join((err + " " + out).split())[:300]
            self.result["failed"].append(
                {"picture": pic, "side": "built", "why": f"agent-browser diff screenshot: {said}"}
            )
            return
        keys = ("mismatchPercentage", "differentPixels", "totalPixels", "dimensionMismatch")
        self.result["diffs"].append({"picture": pic} | {k: data.get(k) for k in keys})


def shoot(plan: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """PLAN's pictures (compare) under $QC_SCREENSHOTS, accepted/, built/ and diff/<picture>.png:
    {failed: [{picture, side, why}], diffs: [{picture, mismatchPercentage, ...}]}."""
    out = Path(os.environ.get("QC_SCREENSHOTS") or tempfile.mkdtemp(prefix="qc-shots-"))
    scratch = Path(tempfile.mkdtemp(prefix="qc-shoot-"))
    env = dict(os.environ, HOME=str(scratch / "home"), XDG_RUNTIME_DIR=str(scratch / "run"))
    env["AGENT_BROWSER_EXECUTABLE_PATH"] = plan["chrome"]
    for d in ("home", "run"):
        (scratch / d).mkdir(mode=0o700)
    result: dict[str, list[dict[str, Any]]] = {"failed": [], "diffs": []}
    for side in ("accepted", "built"):
        if not plan[side]:
            continue  # every accepted picture reused
        root = Path(plan[side])
        if side == "accepted":  # a writable copy: its scratch state dies with the run
            root = Path(
                shutil.copytree(root, scratch / side, ignore=shutil.ignore_patterns(".git"))
            )
        p, addr = _serve(root, scratch / f"{side}.log")
        if p is None:
            wanted = [s for s in plan["walk"] if s["id"] in plan["wanted"]]
            result["failed"] += [
                {"picture": pic, "side": side, "why": addr} for s in wanted for pic in s["picture"]
            ]
            continue
        try:
            _Shoot(plan, side, addr, out, env, result).walk()
        finally:
            _stop(p)
    return result


if __name__ == "__main__":
    if sys.argv[1:2] == ["shoot"] and len(sys.argv) == len(["prog", "shoot", "PLAN"]):
        sys.stdout.write(json.dumps(shoot(json.loads(sys.argv[2]))) + "\n")
        sys.exit(0)
    sys.exit(
        "usage: prototype_compare.py shoot PLAN_JSON   (run by octo-feather-qc in its sandbox)"
    )
