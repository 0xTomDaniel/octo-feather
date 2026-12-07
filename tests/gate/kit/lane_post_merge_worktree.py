"""The scenario of tests/gate/kit/test_lane_post_merge_worktree.py, this file its command
(testkit.main): `scripts/octo-feather-lane post-merge` run from a lane's worktree of the kit install
clone (#1414; lane gh842, PR #1342: step 3 named the worktree as the install and advised to switch
it to main). Step 3 refreshes the install that `start` fetches, the kit dir of the
octo-feather-lane first on PATH, never the worktree nor the clone's main checkout; what names a
lane's worktree as the install, or no install, is refused, naming each, with no switch advice.

gh answers only from a real tape (recordings/post-merge-lane-worktree.json, recorded by
testkit/capture.py from scenarios/post-merge-lane-worktree.json): merged PR #14 of the realcase
repo, its merge commit M in recordings/realcase-gh1249.bundle. The kit install clone is a clone
of that bundle on main at M's first parent, its origin the realcase repo's GitHub URL (the local
bundle clone behind it); the install a detached worktree of it, its scripts/octo-feather-lane on
PATH through a symlink; the lane's worktree on branch gh10 holds a commit with this kit's scripts
and .agents, run from there. The install's own recipes are a scratch justfile the real just runs
(it and the install's script git-excluded, so the install stays clean), each recording its call;
`uv sync` (and its environment check) and `pnpm install`, which would reach the registries, are
testkit/argv_recorder.sh (as tests/gate/kit/lane_post_merge.py)."""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

from lane_post_merge import JUSTFILE
from testkit import HERE, ROOT, Scratch, main
from testkit.realcase import RECORDINGS, recordings

REPO = "0xTomDaniel/octo-feather-realcase"
PR, HEAD = "14", "7d7155984818c5a34a76e1dc1d7b6ab8b8793331"  # the tape's merged PR, its head


def lane_worktree(s: Scratch) -> None:  # noqa: PLR0915 (one world, its runs in turn)
    """In this box's layout (the clone's main checkout the director's checkout, the install a
    detached worktree beside it, its scripts dir on PATH through a symlink, the lane's worktree on
    its branch): run from the lane's worktree, step 3 fast-forwards and refreshes the install, not
    the main checkout (step 4 moves that, its own line) nor the worktree. Stopped at step 3,
    nothing moved: OCTO_FEATHER_KIT_INSTALL naming the worktree, naming it and its clone, no
    `switch`; the octo-feather-lane first on PATH a lane's worktree's, naming both; none on PATH."""
    origin, kit = s.root / "origin.git", s.root / "kit"
    inst, wt = s.root / "kit-install", s.root / "kit-gh10"
    s.run(["git", "clone", "-q", "--bare", str(RECORDINGS / "realcase-gh1249.bundle"), str(origin)])
    s.run(["git", "clone", "-q", "-b", "main", str(origin), str(kit)])
    merge = json.loads(next(str(r["out"]) for r in recordings("post-merge-lane-worktree")))[
        "mergeCommit"
    ]["oid"]
    url = f"https://github.com/{REPO}"
    s.git(kit, "reset", "-q", "--hard", f"{merge}^1")
    s.git(kit, "remote", "set-url", "origin", url)
    s.git(kit, "config", f"url.{origin}.insteadOf", url)
    s.git(kit, "worktree", "add", "-q", "-b", "gh10", str(wt), "main")
    for d in ("scripts", ".agents"):  # the kit post-merge runs: its scripts and skills
        skip = shutil.ignore_patterns("__pycache__")
        shutil.copytree(ROOT / d, wt / d, symlinks=True, ignore=skip)
    for f in ("gate-budget.toml", ".gitignore"):
        shutil.copy(ROOT / f, wt)
    s.git(wt, "add", "-A")
    s.git(wt, "commit", "-qm", "the lane's kit")
    lane_head = s.git(wt, "rev-parse", "HEAD")
    # The install: a detached worktree, its octo-feather-lane and recipes git-excluded (clean).
    s.git(kit, "worktree", "add", "-q", "--detach", str(inst), "main")
    (inst / "justfile").write_text(JUSTFILE)
    (inst / "scripts").mkdir()
    shutil.copy(ROOT / "scripts" / "octo-feather-lane", inst / "scripts")
    with (kit / ".git" / "info" / "exclude").open("a") as f:
        f.write("/justfile\n/scripts/\n")
    on_path = s.root / "bin-install"
    on_path.mkdir()
    (on_path / "octo-feather-lane").symlink_to(inst / "scripts" / "octo-feather-lane")
    rec = s.root / "rec"
    rec.mkdir()
    for n in ("uv", "pnpm"):
        (rec / n).symlink_to(HERE / "argv_recorder.sh")
    argv = s.root / "argv.log"
    s.env.pop("OCTO_FEATHER_KIT_INSTALL", None)
    bare = os.pathsep.join(
        d for d in s.env["PATH"].split(os.pathsep) if not (Path(d) / "octo-feather-lane").exists()
    )
    s.env |= {"XDG_STATE_HOME": str(s.root / "state"), "ARGV_LOG": str(argv)}
    cmd = [str(wt / "scripts" / "octo-feather-lane"), "post-merge", PR, HEAD, "--lane", "gh10"]
    cmd += ["--repo", REPO]

    def run(want: int, first: Path | None, **env: str) -> str:
        """The command from the lane's worktree, FIRST's octo-feather-lane first on PATH (None:
        none on it), the install, the main checkout and the call log reset first."""
        for at in (kit, inst):
            s.git(at, "checkout", "-q", "--detach" if at == inst else "main")
            s.git(at, "reset", "-q", "--hard", f"{merge}^1")
        argv.unlink(missing_ok=True)
        s.gh.store("tape.json", recordings("post-merge-lane-worktree"))
        (s.gh.dir / "log").write_text("")
        shutil.rmtree(s.root / "state" / "octo-feather" / "post-merge", ignore_errors=True)
        path = os.pathsep.join([str(rec), *([str(first)] if first else []), bare])
        r = s.run(cmd, want=want, cwd=wt, env={"PATH": path, **env})
        sys.stdout.write(f"$ {' '.join(cmd)}  # exit {r.rc}\n{r.out}\n{r.err}\n")
        return r.out + r.err

    def still(out: str) -> None:
        """Nothing moved: the install and main checkout at B, the worktree at its head; no
        switch advice."""
        for at in (kit, inst):
            assert s.git(at, "rev-parse", "HEAD").startswith(b), f"{at} moved: {out}"
        assert s.git(wt, "rev-parse", "HEAD") == lane_head, f"the worktree moved: {out}"
        assert "switch" not in out, f"switch advice: {out}"

    m, b = merge[:12], s.git(kit, "rev-parse", f"{merge}^1")[:12]
    out = run(3, on_path)
    assert f"step 3 kit refresh: ok: kit install {inst} fast-forwarded {b}..{m}" in out, out
    assert f"step 4 checkout: ok: checkout {kit} fast-forwarded {b}..{m}" in out, out
    assert s.git(inst, "rev-parse", "HEAD") == merge, f"the install not at the merge: {out}"
    assert s.git(inst, "branch", "--show-current") == "", f"the install not detached: {out}"
    assert (s.git(wt, "rev-parse", "HEAD"), s.git(wt, "branch", "--show-current")) == (
        lane_head,
        "gh10",
    ), f"the lane's worktree moved: {out}"
    calls = [x.split("\0")[:2] for x in argv.read_text().splitlines()]
    want = [[n, str(inst)] for n in ("just", "uv", "pnpm", "just", "uv")]
    assert calls == want, f"the refresh not run in the install: {calls}"

    stop = "step 3 kit refresh: stopped: "
    lane = f"kit dir {wt} is a lane's worktree of the kit install clone {kit}, never the install"
    out = run(1, on_path, OCTO_FEATHER_KIT_INSTALL=str(wt))
    want = (
        f"{stop}kit install {wt} (OCTO_FEATHER_KIT_INSTALL) is a lane's worktree of the kit "
        f"install clone {kit}, never the install: nothing was changed"
    )
    assert want in out, out
    still(out)
    out = run(1, wt / "scripts")
    want = (
        f"{stop}{lane}, and the octo-feather-lane first on PATH ({wt / 'scripts'}/"
        f"octo-feather-lane) is in {wt}, a lane's worktree of the kit install clone {kit} too: "
        "nothing was changed"
    )
    assert want in out, out
    still(out)
    out = run(1, None)
    want = f"{stop}{lane}, and no octo-feather-lane is on PATH to name the install: nothing was"
    assert want in out, out
    still(out)


if __name__ == "__main__":
    main(lane_worktree)
