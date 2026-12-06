"""The qc sandbox's open record (quality#acceptance-qc-eval-verdict; octo-feather-qc-sandbox --help,
R; eval-cases schema, Open record), run by hand (`octo-feather-qc-sandbox -- CMD`, no Pi, no
model) in a scratch repo, the kit under test a scratch kit (QC_KIT, a git repo in HOME): the
recorder's line lists, kit-relative, each tracked kit file the judge read (cat), ran (a script's
exec) or imported (Python, its __pycache__ already holding the module), and each tracked dir it
listed, marked whole; an untracked kit file it read is absent, and so is a tracked file only the
host read during the run (the kit's own read-only view). A kit dir whose watch the kernel refuses
(the watch limit reached) leaves the record not whole, naming why, with no list. A judge that
starts the record itself (QC_OPENS=judge: octo-feather-qa's watcher, the kit under test this
kit) leaves its own startup opens out (scripts/octo-feather-qa) and records what the command it
starts opens, a kit module the watcher imported first included (scripts/eval_grading.py). Real Pi
(the kit's pin) loading this kit's spend-ledger extension, its model the testkit's provider
(testkit/provider.py), one model message: Pi's launch open of the extension and the judge's own
read recorded, nothing under scripts/ (all the extension's spend writer opens), and the message's
spend line in the run's ledger. With Pi started by the watcher (the testkit's stand-in Pi, its
event stream; a real kit dir listed before it), the record holds a window per tool call and an
outside one, their union every open: each call's listing and read in its own window, the listing
before Pi only outside.

Mid-run is fixed by event order, no timing: the judge holds on a FIFO handshake while the host
reads the kit; the host then lets it run on. The watch limit is the kernel's own, per user
namespace (/proc/sys/user/max_inotify_watches, as a busy box's max_user_watches runs out): the
sandbox runs in a user namespace allowing one watch, as its caller's uid."""

from __future__ import annotations

import json
import os
import py_compile
import re
import select
import shutil
import subprocess
import sys
from typing import TYPE_CHECKING, Any

from testkit import HERE, ROOT, Scratch, kit, main, tool_homes

if TYPE_CHECKING:
    from pathlib import Path


def scratch_kit(s: Scratch) -> Path:
    """S's kit under test: GLOSSARY.md, NOTICE, bin/tool (a script), lib/mod.py (its __pycache__
    compiled on the host) and docs/sub/a.md tracked; scratch.txt not."""
    k = s.home / "kit"
    for rel, text in (
        ("GLOSSARY.md", "g\n"),
        ("NOTICE", "n\n"),
        ("bin/tool", "#!/bin/sh\necho tool ran\n"),
        ("lib/mod.py", "X = 1\n"),
        ("docs/sub/a.md", "a\n"),
    ):
        (k / rel).parent.mkdir(parents=True, exist_ok=True)
        (k / rel).write_text(text)
    (k / "bin" / "tool").chmod(0o755)
    s.git(k, "init", "-q", "-b", "main")
    s.git(k, "add", "-A")
    s.git(k, "commit", "-qm", "kit")
    (k / "scratch.txt").write_text("untracked\n")
    # cfile named: under a caller's PYTHONPYCACHEPREFIX (a qc capture) the default lands there
    pyc = k / "lib" / "__pycache__" / f"mod.{sys.implementation.cache_tag}.pyc"
    py_compile.compile(str(k / "lib" / "mod.py"), cfile=str(pyc), doraise=True)
    assert list((k / "lib" / "__pycache__").glob("mod.*.pyc")), "no __pycache__ for lib/mod.py"
    return k


def repo(s: Scratch) -> Path:
    r = s.root / "repo"
    r.mkdir()
    s.git(r, "init", "-q", "-b", "main")
    (r / "README").write_text("x\n")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "init")
    return r


def opens(err: str) -> dict[str, Any]:
    """The recorder's line's open record."""
    line = next(ln for ln in err.splitlines() if ln.startswith('qc sandbox: record {"attempts"'))
    return json.loads(line.split("record ", 1)[1])["opens"]


def whole(s: Scratch) -> None:
    """Read, ran, imported and listed kit paths recorded; the untracked file and the host's
    mid-run read absent; whole."""
    k, r = scratch_kit(s), repo(s)
    at, go = s.bin / "qc-at", s.bin / "qc-go"
    os.mkfifo(at)
    os.mkfifo(go)
    cmd = (
        f"cat {k}/GLOSSARY.md >/dev/null; {k}/bin/tool; ls {k}/docs/sub >/dev/null; "
        f"python3 -c 'import sys; sys.path.insert(0, \"{k}/lib\"); import mod'; "
        f'cat {k}/scratch.txt >/dev/null; : > "{at}"; cat "{go}" >/dev/null'
    )
    afd = os.open(at, os.O_RDONLY | os.O_NONBLOCK)
    p = subprocess.Popen(
        [kit("octo-feather-qc-sandbox"), "--", "sh", "-c", cmd],
        cwd=r,
        env={**s.env, **tool_homes(), "QC_KIT": str(k)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        held = False
        while p.poll() is None:  # the judge's open and close of the FIFO: a hang-up here
            if select.select([afd], [], [], 0.1)[0]:
                held = True
                break
        assert held, f"the judge never reached the handshake: {p.communicate()}"
        assert (k / "NOTICE").read_text() == "n\n"  # the host reads the live kit mid-run
        gfd = os.open(go, os.O_WRONLY)  # held until the judge opens it to read
        os.close(gfd)
        out, err = p.communicate(timeout=120)
    finally:
        os.close(afd)
        if p.poll() is None:
            p.kill()
            p.wait()
    assert p.returncode == 0, (out, err)
    assert "tool ran" in out, out
    assert "FAIL" not in err, err
    got = opens(err)
    assert got["whole"] is True, got
    assert got["files"] == ["GLOSSARY.md", "bin/tool", "lib/mod.py"], got
    assert "docs/sub/" in got["dirs"], got
    assert "qc sandbox: open record: whole, 3 kit files" in err, err


def not_whole(s: Scratch) -> None:
    """Kit dir watches the kernel refuses: not whole, naming them, and no list."""
    k, r = scratch_kit(s), repo(s)
    box = kit("octo-feather-qc-sandbox")
    ids = f"--map-user={os.getuid()} --map-group={os.getgid()}"
    limited = (
        "echo 1 > /proc/sys/user/max_inotify_watches && "
        f"exec unshare --user {ids} -- {box} -- cat {k}/GLOSSARY.md"
    )
    ran = s.run(
        ["unshare", "-r", "sh", "-c", limited],
        cwd=r,
        env={**tool_homes(), "QC_KIT": str(k)},
    )
    got = opens(ran.err)
    assert set(got) == {"whole", "why"}, got
    assert got["whole"] is False, got
    why = r"[1-5] of 5 kit dir watches not added: (\S+/ \(No space left on device\)(, )?)+"
    assert re.fullmatch(why, str(got["why"])), got
    assert "qc sandbox: open record: NOT whole (" in ran.err, ran.err


def watcher(s: Scratch) -> None:
    """QC_OPENS=judge, the judge octo-feather-qa's watcher on this kit: its own opens absent, the
    opens of the command it starts recorded."""
    r = repo(s)
    setup: dict[str, object] = {"fake_gh": False, "origin": False, "fake_qa": False}
    setup["stand_ins"] = {}
    cmd = (
        f"cat {ROOT}/GLOSSARY.md >/dev/null; "
        f"python3 -c 'import sys; sys.path.insert(0, \"{ROOT}/scripts\"); import eval_grading'"
    )
    ran = s.run(
        [
            kit("octo-feather-qc-sandbox"),
            "--",
            kit("octo-feather-qa"),
            "--watch",
            "--",
            "sh",
            "-c",
            cmd,
        ],
        cwd=r,
        env={
            **tool_homes(),
            "QC_KIT": str(ROOT),
            "QC_OPENS": "judge",
            "QA_WATCH": json.dumps([[], 5, 60, setup]),
        },
    )
    assert ran.rc == 0, (ran.out, ran.err)
    got = opens(ran.err)
    assert got["whole"] is True, got
    # the scratch env's herdr is the kit's stand-in (testkit/herdr.py), the sandbox's own run
    files = [f for f in got["files"] if f != "tests/gate/kit/testkit/herdr.py"]
    # the command's import of eval_grading opens the spec anchor reader it imports, too
    assert files == ["GLOSSARY.md", "scripts/eval_grading.py", "scripts/spec_anchors.py"], got


def spend_writer(s: Scratch) -> None:
    """Pi with the spend-ledger extension, one model message, in the sandbox on this kit: the
    open record holds the judge's read and the extension Pi loaded, nothing under scripts/ (the
    writer's own opens); the run's spend record holds the message's line."""
    r = repo(s)
    agent = s.home / ".pi" / "agent"
    agent.mkdir(parents=True)
    (agent / "settings.json").write_text('{"retry": {"enabled": false}}')
    prov = subprocess.Popen(
        [sys.executable, str(HERE / "provider.py"), "--answer", "fake-answer-ok"],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert prov.stdout is not None
        port = prov.stdout.readline().strip()
        fake = {"id": "fake"}
        url = f"http://127.0.0.1:{port}/v1"
        prv = {"baseUrl": url, "api": "openai-completions", "apiKey": "x", "models": [fake]}
        (agent / "models.json").write_text(json.dumps({"providers": {"fake": prv}}))
        pi = shutil.which("pi")  # the box's Pi, not the scratch PATH's stand-in
        assert pi, "pi not on PATH"
        cmd = (
            f"cat {ROOT}/GLOSSARY.md >/dev/null; {pi} -e {ROOT}/extensions/spend-ledger.ts "
            "--model fake/fake --no-session -p answer"
        )
        pienv = {"PI_OFFLINE": "1", "PI_SKIP_VERSION_CHECK": "1", "PI_TELEMETRY": "0"}
        ran = s.run(
            [kit("octo-feather-qc-sandbox"), "--", "sh", "-c", cmd],
            cwd=r,
            env={**tool_homes(), **pienv, "QC_KIT": str(ROOT), "QC_PI": ""},
        )
    finally:
        prov.kill()
        prov.wait()
    assert "fake-answer-ok" in ran.out, (ran.out, ran.err)
    assert "FAIL" not in ran.err, ran.err
    got = opens(ran.err)
    assert got["whole"] is True, got
    assert {"GLOSSARY.md", "extensions/spend-ledger.ts"} <= set(got["files"]), got
    writer = [p for p in got["files"] + got["dirs"] if p.startswith("scripts/")]
    assert writer == [], got
    rec = next(ln for ln in ran.err.splitlines() if ln.startswith('qc sandbox: record {"spend"'))
    lines = [json.loads(x) for x in json.loads(rec.split("record ", 1)[1])["spend"]]
    assert [(x["model"], x["purpose"]) for x in lines] == [("fake/fake", "agent")], lines
    assert (lines[0]["input_tokens"], lines[0]["output_tokens"]) == (150, 10), lines


def windows(s: Scratch) -> None:
    """QC_OPENS=judge, the watcher starting the stand-in Pi (a bash call listing agents/, then a
    read of GLOSSARY.md) after docs/ is listed: each open in the window running when it happened,
    the union every recorded open."""
    r = repo(s)
    setup: dict[str, object] = {"fake_gh": False, "origin": False, "fake_qa": False}
    setup["stand_ins"] = {}
    steps = json.dumps([["bash", f"ls {ROOT}/agents"], ["read", f"{ROOT}/GLOSSARY.md"]])
    pi = ROOT / "tests" / "gate" / "kit" / "testkit" / "pi_agent.py"
    cmd = f"ls {ROOT}/docs >/dev/null; exec python3 {pi} --mode json -p 'STUB-STEPS:{steps}'"
    ran = s.run(
        [
            kit("octo-feather-qc-sandbox"),
            "--",
            kit("octo-feather-qa"),
            "--watch",
            "--",
            "sh",
            "-c",
            cmd,
        ],
        cwd=r,
        env={
            **tool_homes(),
            "QC_KIT": str(ROOT),
            "QC_OPENS": "judge",
            "QA_WATCH": json.dumps([[], 5, 60, setup]),
        },
    )
    assert ran.rc == 0, (ran.out, ran.err)
    got = opens(ran.err)
    assert got["whole"] is True, got
    w = got["windows"]
    assert sorted(w["calls"]) == ["c1", "s0", "s1"], w  # the stand-in's own first call: c1
    assert w["calls"]["s0"] == {"files": [], "dirs": ["agents/"]}, w
    assert w["calls"]["s1"] == {"files": ["GLOSSARY.md"], "dirs": []}, w
    assert "docs/" in w["outside"]["dirs"], w
    assert "tests/gate/kit/testkit/pi_agent.py" in w["outside"]["files"], w
    for k in ("files", "dirs"):
        union = set(w["outside"][k]).union(*(c[k] for c in w["calls"].values()))
        assert sorted(union) == got[k], (k, got)


if __name__ == "__main__":
    main(whole, not_whole, watcher, spend_writer, windows)
