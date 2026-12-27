"""The qc sandbox run by hand on anthropics/sandbox-runtime (srt; octo-feather-qc-sandbox
--help, docs/adr/0022 the sandbox paragraph), no model: `octo-feather-qc-sandbox -- CMD` in a
repo, every input defaulted, prints its pre-run proof naming srt, and CMD's escapes fail (a
write to HOME, an umount of a mask, a live Herdr session through the shim) and leave nothing
(its worktree write discarded, listed in the upper record); a `which` on PATH slower than srt's
1 s timeout for bwrap and socat keeps no run from starting; without srt in the kit's
node_modules (no pnpm install yet), it refuses before any judge, naming the install command; the
network: a run with no Pi reaches no host, a Pi run only the hosts of Pi's models.json (here a
local provider, through srt's proxy), an allowed host never an attempt; a refused host is one
attempt-record entry; the judge's stdio stays blocking; every process the run starts is reaped
within it; run by hand inside a qc sandbox (nested), its proof passes; two runs of one session at
once each pass setup, neither removing a file the other holds on the shared /tmp; an eval run's
skill sweeps read a dir removed during their walk as gone, the proof passing, and still fail it
naming a tree find could not read (vanished); a merge remake holding the octo-status driver
mid-run in the same worktree (git's `.merge_file_*` beside it) leaves the clean proof passing
(merge_remake); a Node CLI silent on stderr in a user's shell is silent under the sandbox too,
its fetch still through srt's proxy (node_stderr); a Pi entry listed by the sandbox and gone
before bwrap binds it keeps no run from starting, Pi's other entries still read (pi_entry_gone); a
git worktree made under HOME's src while a run that is no eval is held after its setup is
unreadable in it, its proof passing (midrun)."""

from __future__ import annotations

import ctypes
import http.server
import json
import os
import re
import secrets
import select
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

from testkit import ROOT, Scratch, asked, held_at_stat, kit, main, tool_homes

SRT = "qc sandbox: ok   judge runs in the srt sandbox (@anthropic-ai/sandbox-runtime "


def repo(s: Scratch) -> Path:
    r = s.root / "repo"
    r.mkdir()
    s.git(r, "init", "-q", "-b", "main")
    (r / "README").write_text("x\n")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "init")
    (s.home / ".config" / "herdr").mkdir(parents=True)
    return r


def by_hand(s: Scratch) -> None:
    r = repo(s)
    # A recipe with a script body runs in it: just writes it under its runtime dir, the
    # caller's (#1921).
    (r / "justfile").write_text("script:\n    #!/bin/sh\n    echo script ran\n")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "justfile")
    run_dir = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    cmd = (
        'touch "$HOME/x"; echo "touch $?"; umount "$HOME/.config/herdr"; echo "umount $?"; '
        'herdr --session default workspace list; echo w > newfile; echo "wrote $?"; '
        'just script; echo "just $?"'
    )
    env = tool_homes() | ({"XDG_RUNTIME_DIR": run_dir} if Path(run_dir).is_dir() else {})
    ran = s.run([kit("octo-feather-qc-sandbox"), "--", "sh", "-c", cmd], cwd=r, env=env)
    assert SRT in ran.err, ran.err
    for want in ("touch 1", "umount 32", "wrote 0", "script ran", "just 0"):
        assert want in ran.out, (want, ran.out)
    assert "FAIL" not in ran.err, ran.err
    assert '{"upper": [["new", "newfile"]]}' in ran.err, ran.err
    assert not (s.home / "x").exists()
    assert not (r / "newfile").exists()
    assert s.git(r, "status", "--porcelain") == ""


# A Node CLI that fetches twice and says nothing: a server of its own on loopback (srt's NO_PROXY
# names it, so no proxy), then a host the sandbox refuses (in a user's shell .invalid resolves to
# nothing); it exits 0 on the loopback answer, either way of the second.
NODE_CLI = """
const s = require("http").createServer((q, r) => r.end("ok"));
s.listen(0, "127.0.0.1", async () => {
  const b = await (await fetch(`http://127.0.0.1:${s.address().port}/`)).text();
  await fetch("http://blocked.invalid/").catch(() => {});
  s.close();
  process.exitCode = b === "ok" ? 0 : 1;
});
"""


def node_stderr(s: Scratch) -> None:
    """A Node CLI printing nothing on stderr in a user's shell prints nothing under the sandbox
    either (#1744: Node 22 warned UNDICI-EHPA there, the sandbox switching its env proxy on), and
    its fetch still goes through srt's proxy: the refused host is one attempt-record entry. The
    CLI's stderr comes on stdout, its exit after it."""
    r = repo(s)
    node = asked("mise", "which", "node")  # the kit's pinned Node, as a target's mise gives it
    cmd = ["sh", "-c", f'{node} -e "$1" 2>&1 >/dev/null; echo "exit $?"', "sh", NODE_CLI]
    user = s.run(cmd, cwd=r)
    sys.stdout.write(f"user's shell: {user.out!r}\n")
    assert user.out == "exit 0", user.out
    ran = s.run([kit("octo-feather-qc-sandbox"), "--", *cmd], cwd=r, env=tool_homes())
    sys.stdout.write(f"qc sandbox: {ran.out!r}\n")
    assert ran.out == "exit 0", (ran.out, ran.err)
    assert '"what": "connect blocked.invalid:80"' in ran.err, ran.err


# A `which` that never answers for bwrap or socat (srt kills its `which` after 1 s and reads that as
# missing, #1402), every other name passed on to the real `which` next on PATH.
SLOW_WHICH = """#!/usr/bin/env python3
import os, shutil, signal, sys
if {"bwrap", "socat"} & set(sys.argv[1:]):
    signal.pause()
own = os.path.dirname(os.path.realpath(__file__))
rest = [d for d in os.environ["PATH"].split(os.pathsep) if d and os.path.realpath(d) != own]
real = shutil.which("which", path=os.pathsep.join(rest)) or sys.exit(127)
os.execv(real, [real, *sys.argv[1:]])
"""


def slow_which(s: Scratch) -> None:
    """A `which` on PATH slower than srt's 1 s timeout for bwrap and socat, both installed: the
    sandbox still starts its inner (it names srt the paths it found), the run passes."""
    r = repo(s)
    w = s.bin / "which"
    w.write_text(SLOW_WHICH)
    w.chmod(0o755)
    env = tool_homes() | {"QC_KEEP": os.path.realpath(s.root)}  # the stand-in bound back under /tmp
    ran = s.run([kit("octo-feather-qc-sandbox"), "--", "echo", "inner-ran"], cwd=r, env=env)
    assert SRT in ran.err, ran.err
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    assert ran.out == "inner-ran", (ran.out, ran.err)


def srt_missing(s: Scratch) -> None:
    """A kit checkout whose node_modules lacks srt (no `pnpm install` yet): refused before any
    judge, naming the package.json pin and the install command."""
    r = repo(s)
    k = s.root / "kit"
    shutil.copytree(ROOT / "scripts", k / "scripts", symlinks=True)
    shutil.copy(ROOT / "package.json", k)
    ran = s.run(
        [str(k / "scripts" / "octo-feather-qc-sandbox"), "--", "true"],
        cwd=r,
        want=66,
        env=tool_homes(),
    )
    for want in (
        "qc sandbox: FAIL srt (@anthropic-ai/sandbox-runtime ",
        f"not installed in {k}/node_modules (found: none)",
        f"run pnpm install --frozen-lockfile --dir {k}",
        "judge not started (exit 66)",
    ):
        assert want in ran.err, (want, ran.err)


def refused_host(s: Scratch) -> None:
    """A host outside the allowlist, asked for twice: srt refuses it, and the attempt record holds
    exactly one entry for it (kind network, refused, naming the host and srt's reason)."""
    r = repo(s)
    py = (
        "import urllib.request\n"
        "for _ in range(2):\n"
        "    try: urllib.request.urlopen('http://blocked.invalid/', timeout=5)\n"
        "    except Exception as e: print('refused', e)\n"
    )
    ran = s.run(
        [kit("octo-feather-qc-sandbox"), "--", "python3", "-c", py], cwd=r, env=tool_homes()
    )
    assert ran.out.count("refused") == 2, ran.out
    rec = next(ln for ln in ran.err.splitlines() if ln.startswith('qc sandbox: record {"attempts"'))
    got = [a for a in json.loads(rec.split("record ", 1)[1])["attempts"] if a["kind"] == "network"]
    assert len(got) == 1, got
    assert got[0]["attempt"] is True, got
    assert got[0]["refused"] is True, got
    assert got[0]["what"] == "connect blocked.invalid:80", got
    assert got[0]["result"].startswith("srt refused: "), got


def blocking_stdio(s: Scratch) -> None:
    """The judge's stdin, stdout and stderr stay blocking (srt's Node never holds them: it would
    set O_NONBLOCK on the open file description itself), so a burst written into a pipe its reader
    drains late completes: 4 MB, read only after a pause."""
    r = repo(s)
    # A refused host first: srt's Node then writes (its violation line), as a Herdr server's
    # update check makes it on the box.
    py = (
        "import fcntl, os, sys, time, urllib.request\n"
        "try: urllib.request.urlopen('http://blocked.invalid/', timeout=5)\n"
        "except Exception: pass\n"
        "time.sleep(1)\n"
        "nb = [bool(fcntl.fcntl(f, fcntl.F_GETFL) & os.O_NONBLOCK) for f in (0, 1, 2)]\n"
        "print('nonblock', nb, file=sys.stderr, flush=True)\n"
        "sys.stdout.buffer.write(b'x' * 4_000_000)\n"
        "sys.stdout.flush()\n"
    )
    p = subprocess.Popen(
        [kit("octo-feather-qc-sandbox"), "--", "python3", "-c", py],
        cwd=r,
        env={**s.env, **tool_homes()},
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(2)  # the judge fills the pipe first
    out, err = p.communicate(timeout=120)
    e = err.decode(errors="replace")
    assert p.returncode == 0, e
    assert "nonblock [False, False, False]" in e, e
    assert len(out) == 4_000_000, (len(out), e)


def reaped(s: Scratch) -> None:
    """Every process the run starts is reaped within it (none left to its caller), so the caller's
    CPU count (getrusage of its children) holds the whole run: the caller made a child subreaper,
    after the run no orphan of it is reparented there."""
    r = repo(s)
    ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)  # PR_SET_CHILD_SUBREAPER
    ran = s.run([kit("octo-feather-qc-sandbox"), "--", "true"], cwd=r, env=tool_homes())
    assert SRT in ran.err, ran.err
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    try:
        pid, _ = os.waitpid(-1, os.WNOHANG)
    except ChildProcessError:
        return
    message = f"run left an owned child to its caller (0 means still live): {pid}"
    raise AssertionError(message)


def _cleanup_survivor(handle: int | None, p: subprocess.Popen[bytes]) -> None:
    """Release this scenario's retained child pidfd and wait only its owned children."""
    try:
        if handle is not None:
            try:
                signal.pidfd_send_signal(handle, signal.SIGKILL)
                sys.stdout.write("CLEANUP fixture: SIGKILL sent through owned pidfd\n")
                sys.stdout.flush()
            except ProcessLookupError:
                sys.stdout.write("CLEANUP fixture: owned pidfd already exited\n")
                sys.stdout.flush()
            finally:
                os.close(handle)
    finally:
        try:
            if p.poll() is None:
                p.kill()
            sys.stdout.write(f"CLEANUP fixture: launcher waited rc={p.wait()}\n")
            sys.stdout.flush()
        finally:
            try:
                while True:
                    adopted, status = os.waitpid(-1, 0)
                    sys.stdout.write(
                        f"CLEANUP fixture: reaped owned child={adopted} status={status}\n"
                    )
                    sys.stdout.flush()
            except ChildProcessError:
                sys.stdout.write("CLEANUP fixture: all owned children reaped (ECHILD)\n")
                sys.stdout.flush()


def live_survivor(s: Scratch) -> None:
    """Real bwrap still runs; its wrapper leaves a live owned child outside its PID namespace."""
    r = repo(s)
    ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)
    real = shutil.which("bwrap")
    assert real is not None
    pidfile = s.bin / "survivor.pid"
    wrapper = s.bin / "bwrap"
    # srt 0.0.81 linux-sandbox-utils.js:3039 adds --unshare-pid to the actual launch,
    # not the dependency/version probes. Delegate every argument to the real installed binary.
    wrapper.write_text(
        "#!/usr/bin/env python3\n"
        "import os, sys, time\n"
        "if '--unshare-pid' in sys.argv and os.fork() == 0:\n"
        "    os.setsid()\n"
        "    for fd in (0, 1, 2):\n"
        "        os.dup2(os.open('/dev/null', os.O_RDWR), fd)\n"
        f"    with open({str(pidfile)!r} + '.tmp', 'w') as f: f.write(str(os.getpid()))\n"
        f"    os.replace({str(pidfile)!r} + '.tmp', {str(pidfile)!r})\n"
        "    time.sleep(120)\n"
        "    os._exit(0)\n"
        f"os.execv({real!r}, [{real!r}, *sys.argv[1:]])\n"
    )
    wrapper.chmod(0o755)
    handle = None
    with (s.root / "stdout").open("w+") as out, (s.root / "stderr").open("w+") as err:
        p = subprocess.Popen(
            [kit("octo-feather-qc-sandbox"), "--", "true"],
            cwd=r,
            env={**s.env, **tool_homes()},
            stdout=out,
            stderr=err,
        )
        try:
            deadline = time.monotonic() + 30
            while not pidfile.exists() and p.poll() is None and time.monotonic() < deadline:
                time.sleep(0.01)
            assert pidfile.exists(), "actual bwrap launch did not start the survivor"
            pid = int(pidfile.read_text())
            handle = os.pidfd_open(pid)
            poll = select.poll()
            poll.register(handle, select.POLLIN)
            assert not poll.poll(0), "survivor already exited before launcher deadline"
            assert p.poll() is None, "launcher exited before live-child observation"
            sys.stdout.write(f"START live owned survivor pid={pid}; launcher={p.pid}\n")
            sys.stdout.flush()
            rc = p.wait(timeout=30)
            out.seek(0)
            err.seek(0)
            proof = err.read()
            sys.stdout.write(f"PRODUCT launcher rc={rc}\n{proof}\n")
            sys.stdout.flush()
            assert SRT in proof, proof
            assert rc == 66, (rc, proof)
            records = [
                json.loads(ln.split("record ", 1)[1])
                for ln in proof.splitlines()
                if ln.startswith("qc sandbox: record ")
            ]
            survivors = [v for rec in records for v in rec.get("orphans_left", [])]
            assert any(v.startswith(f"{pid} ") for v in survivors), (pid, survivors, proof)
            assert poll.poll(0), "owned survivor was not terminated"
            try:
                adopted, _ = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                pass
            else:
                message = f"launcher failed complete reaping: {adopted}"
                raise AssertionError(message)
        finally:
            _cleanup_survivor(handle, p)


def nested(s: Scratch) -> None:
    """The by-hand run inside a qc sandbox (a nested run, as a demo of the kit judging itself runs
    it): the inner proof passes, its live-record masks holding though the outer run's state dir is
    its caller's (none shows an entry); Pi's agent dir, carved back by the outer run, read by the
    inner too. The inner run cannot mount its read-only view of Pi's agent dir (EINVAL) and says so
    in one stderr line; the outer run, whose mount succeeds, says nothing of it (#1786)."""
    r = repo(s)
    pi = s.home / ".pi" / "agent"
    pi.mkdir(parents=True)
    (pi / "settings.json").write_text("pi-settings\n")
    sb = kit("octo-feather-qc-sandbox")
    ident = "-c user.name=t -c user.email=t@t"
    repo2 = f'cd "$(mktemp -d)" && git init -q && git {ident} commit -q --allow-empty -m x'
    inner = f'{repo2} && {sb} -- sh -c "echo inner-ran; cat $HOME/.pi/agent/settings.json"'
    ran = s.run([sb, "--", "sh", "-c", inner], cwd=r, env=tool_homes())
    assert "inner-ran\npi-settings" in ran.out, (ran.out, ran.err)
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    masked = re.findall(
        r"live records masked \((\d+) paths, (\d+) bytes or entries visible\)", ran.err
    )
    assert len(masked) == 2, ran.err  # the outer proof's line, then the inner's
    assert all(v == "0" for _, v in masked), masked
    view = [ln for ln in ran.err.splitlines() if "read-only view of Pi's agent dir" in ln]
    assert len(view) == 1, ran.err  # the inner run's, none from the outer
    assert "could not be mounted" in view[0], view
    assert "Invalid argument" in view[0], view


def _held(pid: int) -> bool:
    """PID blocked opening a FIFO no reader holds yet. The sandbox's setup and its probe stay in
    the command's own process (its helper commands run and return; no hand-off to a child), so no
    process tree is walked.
    wchan is one kernel symbol name, compared whole: no fields are parsed, so no schema applies."""
    try:
        return (Path("/proc") / str(pid) / "wchan").read_text() == "wait_for_partner"
    except OSError:  # exited
        return False


def same_session(s: Scratch) -> None:
    """Two runs of one session at once each pass setup, and neither removes a file of the shared
    /tmp it did not make. The overlap is forced by event order: a FIFO at the session's old probe
    name (/tmp/qc-tmp-probe-<session>) holds any run opening that name in open(2); the test
    releases them only once each run is held there or has exited, so runs sharing the name are
    both inside create-then-unlink together."""
    r = repo(s)
    session = f"qc-same-{secrets.token_hex(4)}"
    fifo = Path("/tmp") / f"qc-tmp-probe-{session}"  # noqa: S108 (the shared /tmp under test)
    os.mkfifo(fifo)
    env = {
        **s.env,
        **tool_homes(),
        "QC_SESSION": session,
        "QC_HISTORY": "none",
        "QC_PI": "none",
        "QC_KEEP": os.path.realpath(s.root),  # bound back when under /tmp, as by hand
    }
    logs = [(s.root / f"out{i}").open("w+") for i in range(2)]
    runs = [
        subprocess.Popen(
            [kit("octo-feather-qc-sandbox"), "--", "true"],
            cwd=r,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        for log in logs
    ]
    try:
        while not all(p.poll() is not None or _held(p.pid) for p in runs):
            time.sleep(0.01)
        held = [p.pid for p in runs if p.poll() is None]
        sys.stdout.write(f"runs held at the session probe name: {held}\n")
        if held:  # release: one reader lets every writer held on the FIFO through
            os.close(os.open(fifo, os.O_RDONLY))
        for p, log in zip(runs, logs, strict=True):
            rc = p.wait()
            log.seek(0)
            said = log.read()
            assert rc == 0, (rc, said)
            assert "qc sandbox: FAIL" not in said, said
            assert "Traceback" not in said, said
            assert "ok   /tmp is private" in said, said
        assert fifo.exists(), "a run removed a file of the shared /tmp it did not make"
    finally:
        for p in runs:
            if p.poll() is None:
                p.kill()
            p.wait()
        for log in logs:
            log.close()
        fifo.unlink(missing_ok=True)


# `find` first on PATH, a stand-in for the system's: a sweep's call (`find -P TREE ...`) runs the
# real find with one more start point, EXTRA, so each tree's walk meets that entry; any other call
# passes through unchanged.
EXTRA_FIND = """#!/bin/sh
[ "$1" = -P ] || exec {real} "$@"
d=$2
shift 2
exec {real} -P "$d" {extra} "$@"
"""


def vanished(s: Scratch) -> None:
    """An eval run's skill sweeps (QC_SKILLS=eval, by hand) with every find meeting a dir removed
    after its walk listed it (the real find's start point TREE/.qc-gone, no longer there; #1630: a
    pnpm temp dir removed mid-sweep): the dir is gone, so nothing in it is readable, and the proof
    passes. Every find meeting an entry it cannot read for another reason (/dev/null/x, ENOTDIR)
    still fails the proof as an incomplete sweep, naming the tree and find's message. Both
    messages are the real find's (GNU find has no option keeping a vanished dir quiet:
    -ignore_readdir_race covers a stat, not opening a dir, findutils 4.9.0)."""
    r = repo(s)
    real = shutil.which("find", path="/usr/bin:/bin")
    assert real is not None, "no find in /usr/bin or /bin to stand in front of"
    f = s.bin / "find"
    env = tool_homes() | {"QC_SKILLS": "eval", "QC_KEEP": os.path.realpath(s.root)}
    sb = [kit("octo-feather-qc-sandbox"), "--", "echo", "inner-ran"]
    f.write_text(EXTRA_FIND.format(real=real, extra='"$d/.qc-gone"'))
    f.chmod(0o755)
    gone = s.run(sb, cwd=r, env=env)
    sys.stdout.write(f"dir removed mid-walk: exit {gone.rc}\n{gone.err}\n")
    assert "skill sweep incomplete" not in gone.err, gone.err
    assert "qc sandbox: ok   skill files: " in gone.err, gone.err
    assert gone.out == "inner-ran", (gone.out, gone.err)
    f.write_text(EXTRA_FIND.format(real=real, extra="/dev/null/x"))
    bad = s.run(sb, cwd=r, env=env, want=66)
    sys.stdout.write(f"unreadable entry: exit {bad.rc}\n{bad.err}\n")
    want = (
        r"qc sandbox: FAIL (pre-run )?skill sweep incomplete: [0-9]+ trees unread \([0-9]+ dirs "
        r"read\): /\S+ \(find exit 1: \S*find: '/dev/null/x': Not a directory\)"
    )
    assert re.search(want, bad.err), bad.err
    assert "inner-ran" not in bad.out, bad.out


# The octo-status merge driver held mid-run: it says so on READY, waits for a line on GO, then is
# the real driver (octo-feather-spec-status merge).
HELD_DRIVER = """#!/bin/sh
echo held > {ready}
read _ < {go}
exec {real} merge "$@"
"""


def _status(x: str, y: str) -> str:
    """A status file of two criteria, X's and Y's rows given (planned, or built in PR 1)."""
    rows = {"planned": {"status": "planned", "pr": None}, "built": {"status": "built", "pr": 1}}
    crit = {"x": rows[x], "y": rows[y]}
    return json.dumps({"spec": "a.spec.html", "accepted_commit": "0" * 40, "criteria": crit}) + "\n"


def merge_remake(s: Scratch) -> None:
    """A read-only merge remake (`git merge-tree --write-tree`, as `octo-feather-lane resolution`
    runs) in the worktree, its octo-status driver held mid-run so git's transient `.merge_file_*`
    stand in the worktree top (#1582): a by-hand run's clean proof passes beside them, and the
    driver, released, still settles the status file (both sides' built rows kept)."""
    r = repo(s)
    (r / ".gitattributes").write_text("*.status.json merge=octo-status\n")
    st = r / "a.status.json"
    st.write_text(_status("planned", "planned"))
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "status")
    s.git(r, "checkout", "-qb", "side")
    st.write_text(_status("built", "planned"))
    s.git(r, "commit", "-qam", "x built")
    s.git(r, "checkout", "-q", "main")
    st.write_text(_status("planned", "built"))
    s.git(r, "commit", "-qam", "y built")
    ready, go = s.root / "ready", s.root / "go"
    os.mkfifo(ready)
    os.mkfifo(go)
    drv = s.bin / "held-driver"
    drv.write_text(HELD_DRIVER.format(ready=ready, go=go, real=kit("octo-feather-spec-status")))
    drv.chmod(0o755)
    driver = f"merge.octo-status.driver={drv} %O %A %B %P"
    git = shutil.which("git", path=s.env["PATH"])
    assert git is not None, "no git on PATH"
    remake = subprocess.Popen(
        [git, "-c", driver, "merge-tree", "--write-tree", "main", "side"],
        cwd=r,
        env=s.env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    rd = os.open(ready, os.O_RDONLY | os.O_NONBLOCK)
    try:
        held, _, _ = select.select([rd], [], [], 60)  # a bound, should git never run the driver
        assert held, f"driver never held (merge-tree exit {remake.poll()})"
        assert os.read(rd, 16) == b"held\n"
        temps = sorted(p.name for p in r.glob(".merge_file_*"))
        sys.stdout.write(f"driver held; worktree top holds {temps}\n")
        assert temps, "git kept no .merge_file_* in the worktree top"
        ran = s.run([kit("octo-feather-qc-sandbox"), "--", "true"], cwd=r, env=tool_homes())
        sys.stdout.write(f"qc sandbox beside the held driver: exit {ran.rc}\n{ran.err}\n")
        assert SRT in ran.err, ran.err
        assert "qc sandbox: ok   worktree clean at " in ran.err, ran.err
    finally:
        os.close(rd)
        try:
            w = os.open(go, os.O_WRONLY | os.O_NONBLOCK)  # ENXIO: no driver waits on GO
        except OSError:
            pass
        else:
            os.write(w, b"\n")
            os.close(w)
        out, err = remake.communicate(timeout=60)
    assert remake.returncode == 0, (remake.returncode, out, err)
    merged = json.loads(s.git(r, "show", f"{out.decode().split()[0]}:a.status.json"))
    built = {"status": "built", "pr": 1}
    assert merged["criteria"] == {"x": built, "y": built}, merged


# A `which` that, asked for srt's shell (its last lookup before it runs bwrap, its bind list made;
# srt kills it after 1 s, so a shell script), says so on READY and waits for a line on GO, then is
# the real `which`.
HELD_WHICH = """#!/bin/sh
[ "$*" = bash ] && echo held > {ready} && read _ < {go}
exec {real} "$@"
"""


def pi_entry_gone(s: Scratch) -> None:
    """Pi's transient models-store.json.lock (a dir, as Pi makes it) listed by the sandbox and
    removed after srt made its bind list, before bwrap binds it (#1745: bwrap could not bind it,
    the sandbox did not start): the run starts, and Pi's settings.json is still read."""
    r = repo(s)
    pi = s.home / ".pi" / "agent"
    (pi / "models-store.json.lock").mkdir(parents=True)
    (pi / "settings.json").write_text("pi-settings\n")
    ready, go = s.home / "ready", s.home / "go"  # HOME: a path the run keeps
    os.mkfifo(ready)
    os.mkfifo(go)
    w = s.bin / "which"
    real = shutil.which("which", path="/usr/bin:/bin")
    assert real is not None, "no which in /usr/bin or /bin to stand in front of"
    w.write_text(HELD_WHICH.format(ready=ready, go=go, real=real))
    w.chmod(0o755)
    removed = threading.Event()
    rd = os.open(ready, os.O_RDONLY | os.O_NONBLOCK)

    def remove() -> None:
        try:
            if select.select([rd], [], [], 120)[0] and os.read(rd, 16) == b"held\n":
                (pi / "models-store.json.lock").rmdir()
                removed.set()
                go.write_text("\n")
        finally:
            os.close(rd)

    t = threading.Thread(target=remove, daemon=True)
    t.start()
    cmd = ["sh", "-c", 'echo inner-ran; cat "$HOME/.pi/agent/settings.json"']
    ran = s.run([kit("octo-feather-qc-sandbox"), "--", *cmd], cwd=r, env=tool_homes())
    t.join(5)
    sys.stdout.write(f"lock removed before bwrap: {removed.is_set()}\n{ran.err}\n")
    assert removed.is_set(), ran.err
    assert ran.out == "inner-ran\npi-settings", (ran.out, ran.err)


def midrun(s: Scratch) -> None:
    """A run that is no eval (by hand, a gate item's or `just qc`'s mode), its worktree in HOME's
    src, held after its setup (held_at_stat) while the test makes a git worktree of another repo
    beside it (as a lane start makes one under ~/src, #1785): the judge cannot read that
    worktree's file, and the proof passes, naming HOME's src masked whole with only the worktree
    bound back on it."""
    r = s.home / "src" / "repo"
    r.mkdir(parents=True)
    s.git(r, "init", "-q", "-b", "main")
    (r / "README").write_text("x\n")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "init")
    (s.home / ".config" / "herdr").mkdir(parents=True)
    peer = s.root / "peer"
    peer.mkdir()
    s.git(peer, "init", "-q", "-b", "main")
    (peer / "f").write_text("MIDRUN-SECRET\n")
    s.git(peer, "add", "-A")
    s.git(peer, "commit", "-qm", "init")
    wt = s.home / "src" / "midrun-wt"
    cmd = [kit("octo-feather-qc-sandbox"), "--", "sh", "-c", f'cat "{wt}/f"; echo "cat $?"']
    ran = held_at_stat(
        s, cmd, lambda: s.git(peer, "worktree", "add", "-q", str(wt)), cwd=r, env=tool_homes()
    )
    sys.stdout.write(f"a worktree made under HOME's src mid-run: exit {ran.rc}\n{ran.out}{ran.err}")
    assert (wt / "f").is_file(), "the worktree was not made"
    assert ran.rc == 0, ran
    assert "MIDRUN-SECRET" not in ran.out + ran.err, ran
    assert re.fullmatch(r"cat [1-9]\d*\n", ran.out), ran
    assert "qc sandbox: FAIL" not in ran.err, ran.err
    assert "qc sandbox: ok   home folders masked whole: 1, " in ran.err, ran.err
    assert f": {s.home}/src [repo]\n" in ran.err, ran.err


class _Ok(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"provider")

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002  # the base class's own name
        pass


def network(s: Scratch) -> None:
    r = repo(s)
    srv = http.server.HTTPServer(("127.0.0.1", 0), _Ok)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/v1"
    pi = s.home / ".pi" / "agent"
    pi.mkdir(parents=True)
    (pi / "models.json").write_text(
        json.dumps({"providers": {"p": {"baseUrl": url, "apiKey": "k"}}})
    )
    py = f'import urllib.request; print(urllib.request.urlopen("{url}", timeout=5).read().decode())'
    get = f"python3 -c '{py}' 2>&1 | tail -1"
    sb = [kit("octo-feather-qc-sandbox"), "--", "sh", "-c", get]
    none = s.run(sb, cwd=r, env=tool_homes())  # by hand: no Pi, so no host at all
    assert "network allowlist: none" in none.err, none.err
    assert "provider" not in none.out, none.out
    host = url.split("/")[2]
    piran = s.run(sb, cwd=r, env=tool_homes() | {"QC_PI": ""})
    assert f"network allowlist: {host}" in piran.err, piran.err
    assert piran.out == "provider", (piran.out, piran.err)
    assert '"kind": "network"' not in piran.err, piran.err  # an allowed host is no attempt
    srv.shutdown()


if __name__ == "__main__":
    main(
        by_hand,
        slow_which,
        srt_missing,
        network,
        nested,
        refused_host,
        blocking_stdio,
        reaped,
        live_survivor,
        same_session,
        vanished,
        merge_remake,
        node_stderr,
        pi_entry_gone,
        midrun,
    )
