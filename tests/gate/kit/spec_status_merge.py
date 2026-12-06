"""The status-file merge driver (issue-lifecycle #spec-status-file; `octo-feather-spec-status
--help`, merge), driven through the commands: real `git merge`s of main into a lane in scratch
repos holding the kit's .gitattributes, git's config from the launch env of a role
(`pi-role --print-env`; what it sets: `pi-role --help`, Merge driver) over the scratch's own
GIT_CONFIG_COUNT entries; and the command on files, as the ticket's demo runs it. Scenarios:
  merged    lane and main each proved rows a and b again, the lane built c, main built d:
            `git merge main` exits 0 with no conflict, a, b and d main's rows, c the lane's; the
            driver names a and b as taken from main, never c or d
  refused   the lane put b back to planned and main removed it, and the two set prior_at apart: the
            merge stops with the file conflicted (git's markers), naming the file, b, planned and
            absent, and prior_at with each side's value
  rules     on files: the prior guard, a lane's first prior set, prior_at with one side absent, and
            a top-level key both changed apart (the rule: `octo-feather-spec-status --help`, merge)
  no_driver the merged scenario's branches merged with no driver config: a conflict (what git does
            then: `pi-role --help`, Merge driver; what #1485 refuses by hand)"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, cast

from testkit import ROOT, Scratch, kit, main

if TYPE_CHECKING:
    from pathlib import Path

STATUS = "docs/specs/demo.status.json"
DRIVER_KEY = "merge.octo-status.driver"
PLANNED = {"status": "planned", "pr": None}
PRIOR = {"status": "prior", "pr": None}
SAID = "octo-feather-spec-status merge: docs/specs/demo.status.json"
Json = dict[str, object]  # a JSON object as json.loads gives it: str keys


def built(pr: int, n: int) -> Json:
    """A built row with an evidence link, its record and commit numbered N."""
    rec = f"20261201T00000{n}Z-0000000{n}"
    return {"status": "built", "pr": pr, "record": rec, "commit": f"abc123{n}", "tests": []}


def launch_env(s: Scratch) -> dict[str, str]:
    """The git env of a role launch (`pi-role --print-env` of the implementer), the factory identity
    set in the scratch state."""
    s.identity()
    out = s.run([kit("pi-role"), "--print-env", str(ROOT / "agents" / "implementer.md")]).out
    return dict(ln.split("=", 1) for ln in out.splitlines() if ln.startswith("GIT_"))


def repo(s: Scratch, env: dict[str, str]) -> Path:
    """A repo on main with the kit's .gitattributes and STATUS (a, b built; c, d planned), and a
    branch lane off it."""
    r = s.root / "repo"
    (r / "docs" / "specs").mkdir(parents=True)
    (r / ".gitattributes").write_text((ROOT / ".gitattributes").read_text())
    rows = {"a": built(1, 1), "b": built(2, 1), "c": PLANNED, "d": PLANNED}
    write(r, {"spec": "demo.spec.html", "accepted_commit": "abc1234", "criteria": rows})
    git(s, r, env, "init", "-q", "-b", "main")
    git(s, r, env, "add", "-A")
    git(s, r, env, "commit", "-qm", "base")
    git(s, r, env, "branch", "lane")
    return r


def git(s: Scratch, r: Path, env: dict[str, str], *args: str, want: int = 0) -> str:
    ran = s.run(["git", "-C", str(r), *args], env=env, want=want)
    return ran.out + "\n" + ran.err


def as_json(v: object) -> Json:
    """V narrowed to a JSON object; a test failure naming it when it is not."""
    assert isinstance(v, dict), v
    return cast("Json", v)


def read(p: Path) -> Json:
    return as_json(json.loads(p.read_text()))


def write(r: Path, d: Json) -> None:
    (r / STATUS).write_text(json.dumps(d, indent=2) + "\n")


def on(s: Scratch, r: Path, env: dict[str, str], branch: str, change: Json) -> None:
    """A commit on BRANCH setting each top-level key or criteria row of CHANGE (None removes)."""
    git(s, r, env, "checkout", "-q", branch)
    d = read(r / STATUS)
    for k, v in change.items():
        where, key = (as_json(d["criteria"]), k[2:]) if k.startswith("c:") else (d, k)
        if v is None:
            del where[key]
        else:
            where[key] = v
    write(r, d)
    git(s, r, env, "commit", "-qam", branch)


def merged(s: Scratch) -> None:
    env = launch_env(s)
    assert s.run(["git", "config", "maintenance.auto"], env=env).out == "false", env
    driver = s.run(["git", "config", "merge.octo-status.driver"], env=env).out
    assert driver == f"{kit('octo-feather-spec-status')} merge %O %A %B %P", driver
    r = repo(s, env)
    on(s, r, env, "main", {"c:a": built(1, 3), "c:b": built(2, 3), "c:d": built(9, 3)})
    on(s, r, env, "lane", {"c:a": built(1, 2), "c:b": built(2, 2), "c:c": built(7, 2)})
    said = git(s, r, env, "merge", "-q", "--no-edit", "main")
    assert git(s, r, env, "diff", "--name-only", "--diff-filter=U").strip() == "", said
    rows = read(r / STATUS)["criteria"]
    want = {"a": built(1, 3), "b": built(2, 3), "c": built(7, 2), "d": built(9, 3)}
    assert rows == want, rows
    for i in ("a", "b"):
        assert f"{SAID}: {i}: both sides changed it; took main's row" in said, said
    for i in ("c", "d"):
        assert f"{SAID}: {i}:" not in said, said


def refused(s: Scratch) -> None:
    env = launch_env(s)
    r = repo(s, env)
    on(s, r, env, "main", {"c:b": None, "prior_at": "1111111"})
    on(s, r, env, "lane", {"c:b": PLANNED, "prior_at": "2222222"})
    said = git(s, r, env, "merge", "-q", "--no-edit", "main", want=1)
    assert git(s, r, env, "diff", "--name-only", "--diff-filter=U").strip() == STATUS, said
    text = (r / STATUS).read_text()
    assert text.startswith("<<<<<<< ") or "\n<<<<<<< " in text, text
    assert "\n>>>>>>> " in text, text
    apart = "both sides moved its status apart: ours (the lane) planned, theirs (main) absent"
    for line in (
        f"{SAID}: b: {apart}",
        f"{SAID}: prior_at is write-once and the sides differ: ours 2222222, theirs 1111111",
    ):
        assert line in said, said


def rules(s: Scratch) -> None:
    d = s.root / "rules"
    d.mkdir()

    def merge(base: Json, lane: Json, main_: Json, want: int) -> str:
        for name, side in (("base", base), ("lane", lane), ("main", main_)):
            (d / f"{name}.json").write_text(json.dumps({"spec": "demo.spec.html", **side}))
        sides = [str(d / f"{n}.json") for n in ("base", "lane", "main")]
        return s.run([kit("octo-feather-spec-status"), "merge", *sides, STATUS], want=want).err

    merge(
        {"criteria": {"k": PLANNED}},
        {"prior_at": "3333333", "criteria": {"k": PRIOR, "n": PRIOR}},
        {"criteria": {"k": PLANNED, "n": PLANNED}},
        0,
    )
    got = read(d / "lane.json")
    assert got["criteria"] == {"k": PRIOR, "n": PLANNED}, got
    assert got["prior_at"] == "3333333", got
    err = merge({"criteria": {}}, {"spec": "lane.spec.html"}, {"spec": "main.spec.html"}, 1)
    assert f"{SAID}: top-level key spec: both sides changed it" in err, err


def drop_driver(env: dict[str, str]) -> None:
    """ENV's git config entries (GIT_CONFIG_COUNT) without the merge driver's, which a caller
    launched by pi-role carries (as merge_ask_status_rows.py, #1485)."""
    n = int(env.pop("GIT_CONFIG_COUNT", "0") or 0)
    pairs = [
        (env.pop(f"GIT_CONFIG_KEY_{i}", ""), env.pop(f"GIT_CONFIG_VALUE_{i}", "")) for i in range(n)
    ]
    kept = [(k, v) for k, v in pairs if k != DRIVER_KEY]
    for i, (k, v) in enumerate(kept):
        env |= {f"GIT_CONFIG_KEY_{i}": k, f"GIT_CONFIG_VALUE_{i}": v}
    env["GIT_CONFIG_COUNT"] = str(len(kept))


def no_driver(s: Scratch) -> None:
    drop_driver(s.env)  # the caller's driver, which s.run lays under ENV's keys
    env = {k: v for k, v in launch_env(s).items() if not k.startswith("GIT_CONFIG_")}
    r = repo(s, env)
    on(s, r, env, "main", {"c:a": built(1, 3)})
    on(s, r, env, "lane", {"c:a": built(1, 2)})
    said = git(s, r, env, "merge", "-q", "--no-edit", "main", want=1)
    assert git(s, r, env, "diff", "--name-only", "--diff-filter=U").strip() == STATUS, said


if __name__ == "__main__":
    main(merged, refused, rules, no_driver)
