"""The scenarios of tests/gate/kit/test_prototype_call.py (its items), this file their command
(testkit.main): a supervisor's interface call on a walkthrough step of an accepted evolutionary
prototype (prototyping spec #after-accept; issue #1482), through `octo-feather-prototype call`,
`octo-feather-spec-status calls` and `octo-feather-qc`. The target: the scratch fixture lane of
tests/gate/kit/qc_prototype_compare.py (its docstring: the candidate by plain git, promoted by
revert), on branch gh12 (a lane key's branch). The call's page served by the real Spec Chat at its
pin on loopback (`check-vendored --extract spec-chat`, never the box's clone), its state in the
scratch's XDG_STATE_HOME. Pictures by the box's real agent-browser and its Chrome.

logged: the supervisor turns step `shown`'s heading red and logs the call: the call log holds one
interface call naming the step, at the hardened commit, `before` the accepted record at the
candidate, `after` a record at that commit; `spec-status calls` lists it in its own group naming
the step with its page link; the page, fetched from the review host, shows the accepted picture
(before) and the built one (after) at each width, byte for byte the records'. qc on the head with
the call committed passes the step against the call's picture; with the call denied, qc fails it
again, naming the step.
Logged from a named Herdr session, a review hand-off on the call's page wakes the caller in that
session (comms #session-wake-owner): the review service is restarted outside any session (as the
box's service runs), the owner's note and hand-off posted to its /api/events as the page posts
them, its wake provider the kit's herdr-wake over the testkit Herdr (testkit/herdr.py, FAKE_HERDR),
and the prompt reaches pane w1:p2 in session lanes, never the default session.
refused: a step not in the accepted mockup, a spec with no accepted prototype, and a qc.toml whose
[prototype] tolerance octo-feather-contract refuses (naming each field): exit 2, and nothing
written (no call log, no evidence record, no call page, a clean worktree).
"""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urljoin, urlsplit

from qc_prototype_compare import STEP, harden, lane, qc, records
from testkit import ROOT, Scratch, kit, main

P = kit("octo-feather-prototype")
PAGES = (
    "interface-calls"  # the call pages' repo in the store folder (octo-feather-prototype --help)
)
LOG = "docs/specs/screen.calls.jsonl"
WHY = "The heading reads as a warning: the owner's saved value must stand out"
EVIDENCE = "screen#acceptance-save: the saved value is missed on the phone width"
RED = '<h1 style="color:#c00">{TITLE}</h1>'
SESSION = "lanes"
BAD_TOLERANCE = "[prototype]\nthreshold = true\nmax_mismatch_percent = 101\n"


def served(s: Scratch) -> None:
    """S's Spec Chat: the pinned clone, its state in the scratch, the caller a supervisor's pane."""
    caller_cache = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    sc = s.root / "sc"
    for entry in ("spec-chat", "spec-chat-installer"):  # review-serve loads design-set-sync
        s.run(
            [kit("check-vendored"), "--extract", entry, str(sc)],
            env={"XDG_CACHE_HOME": caller_cache},
        )
    for k in [k for k in s.env if k.startswith(("HERDR_", "OCTO_FEATHER_"))]:
        del s.env[k]  # no caller's pane, session or role reaches the scenario
    s.env |= {
        "SPEC_CHAT_CLONE": str(sc),
        "SPEC_CHAT_APPROVED_INGRESS_PORTS": "",  # loopback, any free port
        "HERDR_PANE_ID": "w1:p2",
        "HERDR_SESSION": SESSION,  # a named Herdr session: the row's owner names it
    }


class _Images(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.src: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "img":
            self.src += [v or "" for k, v in attrs if k == "src"]


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=30) as r:  # noqa: S310 (the scratch's loopback host)
        return r.read()


def both_shown(page: str, accepted: Path, after: Path) -> None:
    """The PAGE, fetched from the review host, shows at each width the ACCEPTED record's picture
    (before) and the AFTER record's built one, byte for byte."""
    images = _Images()
    images.feed(fetch(page).decode())
    shown = [fetch(urljoin(page, src)) for src in images.src]
    for w in (1440, 390):
        before = (accepted / f"accepted/01-screen/shown/{w}.png").read_bytes()
        built = (after / f"prototype/01-screen/shown/{w}/built.png").read_bytes()
        assert before != built, w
        assert before in shown, f"the page shows no accepted picture at {w}: {images.src}"
        assert built in shown, f"the page shows no built picture at {w}: {images.src}"


def herdr_world(s: Scratch) -> Path:
    """S's testkit Herdr world (testkit/herdr.py): the supervisor's idle Pi at pane w1:p2; only the
    restarted review service (handed_off) runs in it, as qc's sandbox proof refuses any Herdr."""
    d = s.root / "herdr"
    d.mkdir()
    pi = {"name": "supervisor-gh12", "pane_id": "w1:p2", "workspace_id": "w1", "tab_id": "w1:t2"}
    (d / "agents.json").write_text(json.dumps({"w1:p2": pi | {"agent_status": "idle"}}))
    return d


def handed_off(s: Scratch, page: str, herdr: Path) -> list[str]:
    """The review service of the caller's session, restarted outside any Herdr session with the
    kit's herdr-wake as its wake provider, then the owner's note and hand-off posted on PAGE: the
    Herdr sessions of the prompts that reached w1:p2 (testkit/herdr.py, `sessions`)."""
    state = s.root / "state" / "spec-chat" / "hosting" / SESSION
    wake = ROOT / ".agents/skills/herdr-comms/assets/herdr-wake"
    (state / "providers").mkdir(parents=True, exist_ok=True)
    (state / "providers" / "wake.toml").write_text(
        f'check = ["{wake}", "check", "{{owner}}"]\n'
        f'send = ["{wake}", "send", "{{owner}}", "{{artifact}}", "{{message}}"]\n'
    )
    s.run([kit("review-host"), "stop"])
    outside = {k: v for k, v in s.env.items() if k != "HERDR_SESSION"} | {"FAKE_HERDR": str(herdr)}
    serve = subprocess.Popen(
        [kit("review-host"), "serve", "--state-dir", str(state)],
        env=outside, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
    )  # fmt: skip
    try:
        end = time.monotonic() + 30
        while time.monotonic() < end:
            try:
                fetch(page)
                break
            except OSError:
                time.sleep(0.2)
        path = urlsplit(page).path
        for name, event in (
            ("u1", {"event": "comment", "anchorId": "", "target": None, "quote": None,
                    "text": "Keep the heading plain"}),
            ("h1", {"event": "handoff", "events": ["u1"], "anchorId": "", "target": None,
                    "text": ""}),
        ):  # fmt: skip
            body = {"id": name, **event, "createdAt": "2026-12-06T00:00:00Z", "schemaVersion": 1}
            q = urlencode(
                {"dir": path + ".review", "name": f"{time.time_ns()}-{event['event']}-{name}.json"}
            )
            req = urllib.request.Request(  # noqa: S310 (the scratch's loopback host)
                urljoin(page, f"/api/events?{q}"), json.dumps(body).encode(), method="POST",
                headers={"Content-Type": "application/json"},
            )  # fmt: skip
            try:
                urllib.request.urlopen(req, timeout=30).close()  # noqa: S310
            except urllib.error.HTTPError as e:
                said = f"POST {name}: {e.code} {e.read().decode()[:300]}"
                raise AssertionError(said) from e
        log, end = herdr / "sessions", time.monotonic() + 60
        while time.monotonic() < end:
            lines = log.read_text().splitlines() if log.exists() else []
            reached = [x.split("\t", 1)[0] for x in lines if "agent prompt w1:p2 " in x]
            if reached:
                return reached
            time.sleep(0.5)
        return []
    finally:
        os.killpg(serve.pid, signal.SIGTERM)
        serve.wait()


def call_lines(r: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in (r / LOG).read_text().splitlines() if x.strip()]


def logged(s: Scratch) -> None:
    r, cand = lane(s)
    served(s)
    herdr = herdr_world(s)
    s.git(r, "branch", "-m", "gh12")
    head = harden(s, r, "<h1>{TITLE}</h1>", RED)
    try:
        out = s.run([P, "call", "screen", STEP, "--why", WHY, "--evidence", EVIDENCE], cwd=r).out
        (c,) = call_lines(r)
        assert c["kind"] == "interface", c
        assert c["steps"] == [STEP], c
        assert c["commit"] == head, c
        said = (c["lane"], c["role"], c["why"], c["evidence"])
        assert said == ("gh12", "supervisor", WHY, EVIDENCE), c
        assert c["criteria"] == ["acceptance-save"], c
        (accepted,) = records(s, r, "--commit", cand)
        assert c["before"] == accepted["record"]["id"], (c, accepted)
        (after,) = [x for x in records(s, r, "--commit", head) if x["record"]["id"] == c["after"]]
        calls = s.run(
            [kit("octo-feather-spec-status"), "calls", "--since", "main", "docs/specs"], cwd=r
        ).out
        group = calls.split("Changes a screen of an accepted evolutionary prototype", 1)[1]
        first = r": 1\n1\. interface: docs/specs/screen\.spec\.html, lane gh12"
        assert re.search(first, group), calls
        assert f"steps: {STEP}" in group, calls
        assert f"before: {c['before']}" in group, calls
        assert f"after: {c['after']}" in group, calls
        page = re.search(
            r"^   page: (http://127\.0\.0\.1:\d+/\S+\.spec\.html)$", group, re.MULTILINE
        )
        assert page, calls
        assert f"page: {page[1]}" in out, out
        both_shown(page[1], Path(accepted["dir"]) / "outputs", Path(after["dir"]) / "outputs")
        woke = handed_off(s, page[1], herdr)
        assert woke == [SESSION], f"the hand-off's wake reached w1:p2 in sessions {woke}"
        # The call committed: qc on that head passes the step against the call's picture.
        s.git(r, "add", LOG)
        s.git(r, "commit", "-qm", "log the interface call")
        out, res = qc(s, r, want=0)
        assert re.search(r"^PASS acceptance-save: ", out, re.MULTILINE), out
        rows = res["compare"]["steps"]
        assert {x["accepted_record"] for x in rows} == {c["after"]}, rows
        assert all(x["within"] and x["different_pixels"] == 0 for x in rows), rows
        # Denied, the call drops out: the step is compared with the accepted picture again.
        denied = c | {"denied": {"at": "2026-12-05T20:00:00Z", "note": "keep the plain heading"}}
        (r / LOG).write_text(json.dumps(denied) + "\n")
        s.git(r, "commit", "-qam", "the owner denies the call")
        out, res = qc(s, r, want=1)
        assert re.search(r"^FAIL acceptance-save: ", out, re.MULTILINE), out
        for w in (1440, 390):
            assert f"step {STEP} at {w}: " in res["why"], res
    finally:
        subprocess.run([kit("review-host"), "stop"], env=s.env, capture_output=True, check=False)


def refused(s: Scratch) -> None:
    r, _ = lane(s)
    served(s)
    s.git(r, "branch", "-m", "gh12")
    other = r / "docs/specs/other.spec.html"
    other.write_text((r / "docs/specs/screen.spec.html").read_text())
    base = s.git(r, "rev-parse", "main~1")  # main before the spec PR: no candidate
    s.run([kit("octo-feather-spec-status"), "init", "docs/specs/other.spec.html", base], cwd=r)
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "another spec, accepted with no prototype")
    harden(s, r, "<h1>{TITLE}</h1>", RED)
    stored = len(records(s, r))
    pages = Path(s.run([kit("octo-feather-evidence"), "where", "--repo", str(r)]).out) / PAGES
    for slug, step, why in (
        ("screen", "01-screen.mockup.html#nowhere", ["not a step of the accepted mockup"]),
        ("other", STEP, ["no accepted evolutionary prototype"]),
        (
            "screen",
            STEP,
            [  # the target's tolerance malformed: refused before any picture
                "prototype.threshold must be a number",
                "prototype.max_mismatch_percent: 101 is greater than the maximum of 100",
            ],
        ),
    ):
        if why[0].startswith("prototype."):
            with (r / "qc.toml").open("a") as f:
                f.write(BAD_TOLERANCE)
            s.git(r, "commit", "-qam", "qc.toml: a malformed tolerance")
        ran = s.run([P, "call", slug, step, "--why", WHY, "--evidence", EVIDENCE], cwd=r, want=2)
        assert all(w in ran.err for w in why), ran.err
        assert not list((r / "docs/specs").glob("*.calls.jsonl")), "a call log was written"
        assert not s.git(r, "status", "--porcelain"), "the worktree changed"
        assert len(records(s, r)) == stored, "an evidence record was appended"
        assert not pages.exists(), "a call page was written"


if __name__ == "__main__":
    main(logged, refused)
