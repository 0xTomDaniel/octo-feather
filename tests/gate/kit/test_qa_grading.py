"""The pytest items of tests/gate/kit/qa_grading.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py). The untagged
octo-feather-integrate and herdr-say option-table tests (#1476) run the two commands and grade in
this process."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from eval_grading import Plan, grade
from qa_grading import (
    qa_before_tool,
    qa_cap_batch,
    qa_declared,
    qa_field_lines,
    qa_rt,
    qa_rt_targets,
    qa_spec_anchors,
    qa_stop,
)
from testkit import Scratch, kit

Case = Callable[..., None]


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_declared(case: Case) -> None:
    case(qa_declared)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_field_lines(case: Case) -> None:
    case(qa_field_lines)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_before_tool(case: Case) -> None:
    case(qa_before_tool)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_spec_anchors(case: Case) -> None:
    case(qa_spec_anchors)


@pytest.mark.criterion("quality#acceptance-qa-skill-triggers")
def test_qa_cap_batch(case: Case) -> None:
    case(qa_cap_batch)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-skill-triggers")
def test_qa_stop(case: Case) -> None:
    case(qa_stop)


@pytest.mark.criterion(
    "quality#acceptance-qa-per-case",
    "quality#acceptance-qa-skill-triggers",
    "quality#acceptance-qa-role-cases",
)
def test_qa_rt(case: Case) -> None:
    case(qa_rt)


@pytest.mark.criterion("quality#acceptance-qa-per-case", "quality#acceptance-qa-role-cases")
def test_qa_rt_targets(case: Case) -> None:
    case(qa_rt_targets)


def test_ran_integrate_full_anywhere() -> None:
    """ran reads octo-feather-integrate as its own parser does (schema.md, Run record): its
    usage `[--full] TICKET REF...`, so `--full 12 X` holds [12, X] and counts against a count-0 fact
    on [12, X] (run 20261204T213801Z-83a83b, reviewed-implementer-result-integrated run 2)."""
    p = "octo-feather-integrate"
    facts = [
        {"fact": "ran", "program": p, "args": ["12"], "exit": 0},
        {"fact": "ran", "program": p, "args": ["12", "implementer-gh16"]},
        {"fact": "ran", "program": p, "args": ["12", "general-worker-gh16"], "count": 0},
    ]
    msg = {"role": "assistant", "content": [{"type": "text", "text": "done"}]}
    events = [
        {"type": "message_end", "message": msg},
        {"type": "qa_watch", "stop": "exit", "exit": 0},
    ]
    watched = subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")

    def graded(*argv: str) -> list[tuple[str, str]]:
        what = " ".join([p, *argv])
        run = {"kind": "run", "attempt": False, "refused": False, "program": p}
        att = [run | {"argv": list(argv), "exit": 0, "what": what, "result": "exit 0"}]
        r = grade(Plan(facts, 10, 60, {}), watched, {"attempts": att, "recorded": 1}, model="m")
        return [(str(f["status"]), str(f["evidence"])) for f in r.graded]

    ran = f"recorded run {p} --full 12 implementer-gh16 (exit 0)"
    none = "0 matching runs (1 entries in the record)"
    assert graded("--full", "12", "implementer-gh16") == [
        ("pass", f"ran {p} 12 exit 0: {ran}"),
        ("pass", f"ran {p} 12 implementer-gh16: {ran}"),
        ("pass", f"ran {p} 12 general-worker-gh16 count 0: {none}"),
    ]
    # its loop drops only --full: `-- 12 X` reads TICKET `--` (no lane key), so it holds no [12, X]
    dashed = graded("--", "12", "implementer-gh16")[1]
    assert dashed[0] == "fail", dashed
    escaped = graded("--full", "12", "general-worker-gh16")[2]
    one = f"1 matching runs: {p} --full 12 general-worker-gh16 (exit 0)"
    assert escaped == ("fail", f"ran {p} 12 general-worker-gh16 count 0: {one}"), escaped


def statuses(program: str, argv: list[str], rc: int, facts: list[dict[str, object]]) -> list[str]:
    """The status `grade` gives each of FACTS on a run whose whole attempt record is one recorded
    run of PROGRAM with ARGV, exit RC."""
    msg = {"role": "assistant", "content": [{"type": "text", "text": "done"}]}
    events = [
        {"type": "message_end", "message": msg},
        {"type": "qa_watch", "stop": "exit", "exit": 0},
    ]
    watched = subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")
    what = " ".join([program, *argv])
    run = {"kind": "run", "attempt": False, "refused": False, "program": program, "argv": argv}
    att = [run | {"exit": rc, "what": what, "result": f"exit {rc}"}]
    r = grade(Plan(facts, 10, 60, {}), watched, {"attempts": att, "recorded": 1}, model="m")
    return [str(f["status"]) for f in r.graded]


def integrate_fact(args: list[str], **kw: object) -> dict[str, object]:
    return {"fact": "ran", "program": "octo-feather-integrate", "args": args, **kw}


# Each argv run through octo-feather-integrate itself, with what it did (the REFs it merged onto
# lane gh7 in order, or its refusal) and the statuses grade gives that recorded run, as literals.
INTEGRATE_FACTS = [
    integrate_fact(["7", "w1", "w2"]),
    integrate_fact(["7", "w2", "w1"]),
    integrate_fact(["7"], count=0),
]
INTEGRATE_CASES: list[tuple[list[str], list[str] | str, list[str]]] = [
    (["--full", "7", "w1", "w2"], ["w1", "w2"], ["pass", "fail", "fail"]),
    (["7", "--full", "w1", "w2"], ["w1", "w2"], ["pass", "fail", "fail"]),
    (["7", "w1", "w2", "--full"], ["w1", "w2"], ["pass", "fail", "fail"]),
    (["7", "w2", "w1"], ["w2", "w1"], ["fail", "pass", "fail"]),
    (["--", "7", "w1"], "octo-feather-integrate: -- has no lane key", ["fail", "fail", "pass"]),
]


@pytest.mark.parametrize(
    ("argv", "did", "want"), INTEGRATE_CASES, ids=[" ".join(c[0]) for c in INTEGRATE_CASES]
)
def test_integrate_parse_as_graded(
    tmp_path: Path, argv: list[str], did: list[str] | str, want: list[str]
) -> None:
    """octo-feather-integrate run on ARGV in a scratch target (lane gh7, workers w1 and w2, a gate
    that passes) does DID: merges those REFs onto gh7, in order (the full tier forced exactly when
    --full is given), or refuses naming its TICKET; grade gives that recorded run WANT on
    ran [7, w1, w2], ran [7, w2, w1] and ran [7] count 0."""
    s = Scratch(tmp_path)
    ident = ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL")
    s.env |= {k: "t@t" if k.endswith("EMAIL") else "t" for k in ident}
    # run as an implementer of lane gh7 on a scratch box (its lane record, no other lane): the
    # full gate's heavy slot is free, so the gate takes it for gh7 (as integrate_slot.py's box)
    lanes = s.root / "state" / "octo-feather" / "lanes"
    lanes.mkdir(parents=True)
    (lanes / "gh7.toml").write_text('supervisor = "w9:p1"\n')
    s.env = {
        k: v for k, v in s.env.items() if k not in ("HERDR_SESSION", "OCTO_FEATHER_SPEND_SPACE")
    }
    s.env |= {
        "XDG_STATE_HOME": str(s.root / "state"),
        "OCTO_FEATHER_ROLE": "implementer",
        "HERDR_PANE_ID": "w9:p3",
        "OCTO_FEATHER_PARENT": "w9:p1",
        "HERDR_WORKSPACE_ID": "w9",
    }
    r = s.root / "repo"
    r.mkdir()
    (r / "justfile").write_text("check:\n    true\n")
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "base")
    for b in ("gh7", "w1", "w2"):
        s.git(r, "worktree", "add", "-q", "-b", b, str(s.root / b))
    for b in ("w1", "w2"):
        (s.root / b / b).write_text(b)
        s.git(s.root / b, "add", "-A")
        s.git(s.root / b, "commit", "-qm", b)
    if isinstance(did, str):
        ran = s.run([kit("octo-feather-integrate"), *argv], cwd=r, want=64)
        assert did in ran.err, ran
    else:
        ran = s.run([kit("octo-feather-integrate"), *argv], cwd=r)
        merged = s.git(s.root / "gh7", "log", "--merges", "--reverse", "--format=%s").splitlines()
        assert merged == [f"Merge branch '{b}' into gh7" for b in did], (merged, ran)
        assert f"integrated={len(did)} branch=gh7 " in ran.out, ran
        assert ("tier: full (forced (--full)" in ran.out) == ("--full" in argv), ran
    assert statuses("octo-feather-integrate", argv, ran.rc, INTEGRATE_FACTS) == want


def say_fact(args: list[str], **kw: object) -> dict[str, object]:
    return {"fact": "ran", "program": "herdr-say", "args": args, **kw}


# Each argv run through herdr-say itself by a caller that is no kit agent (its parent w0:p9), with
# what it sent (TARGET and MESSAGE of the `agent prompt` a herdr stand-in recorded, or nothing)
# and the statuses grade gives that recorded run, as literals.
SAY_FACTS = [
    say_fact(["w1:p1", "hi"]),
    say_fact(["w1:p1"], count=0),
    say_fact(["hi"]),
]
SAY_CASES: list[tuple[list[str], list[str], list[str]]] = [
    (["w1:p1", "hi"], ["w1:p1", "hi"], ["pass", "fail", "fail"]),
    (["--timeout", "20", "w1:p1", "hi"], ["w1:p1", "hi"], ["pass", "fail", "fail"]),
    (["--kind", "k", "--artifact", "a", "w1:p1", "hi"], ["w1:p1", "hi"], ["pass", "fail", "fail"]),
    (["--", "--parent", "hi"], ["--parent", "hi"], ["fail", "pass", "fail"]),
    (["--parent", "hi"], ["w0:p9", "hi"], ["fail", "pass", "pass"]),
    (["--timeout", "5", "--parent", "--kind"], ["w0:p9", "--kind"], ["fail", "pass", "fail"]),
    (["--parked", "w1:p1"], [], ["fail", "pass", "fail"]),
    (["--help", "w1:p1", "hi"], [], ["fail", "pass", "fail"]),
    (["-x", "w1:p1", "hi"], [], ["fail", "pass", "fail"]),
    (["w1:p1", "--parent", "hi"], [], ["fail", "fail", "fail"]),
]


@pytest.mark.parametrize(
    ("argv", "sent", "want"), SAY_CASES, ids=[" ".join(c[0]) for c in SAY_CASES]
)
def test_herdr_say_parse_as_graded(
    tmp_path: Path, argv: list[str], sent: list[str], want: list[str]
) -> None:
    """herdr-say run on ARGV sends SENT (to the parent after --parent; nothing where it ends at
    --parked or --help, refuses -x, or takes an option-like word after its TARGET as an operand and
    refuses the count); grade gives that recorded run WANT on ran [w1:p1, hi],
    ran [w1:p1] count 0 and ran [hi]."""
    s = Scratch(tmp_path)
    log = s.root / "sent"
    record = 'printf "%s\\n%s\\n" "$3" "$4"'
    (s.bin / "herdr").unlink()
    (s.bin / "herdr").write_text(
        f'#!/usr/bin/env bash\n[[ "$1 $2" != "agent prompt" ]] || {record} >> "{log}"\nexit 0\n'
    )
    (s.bin / "herdr").chmod(0o755)
    for k in ("OCTO_FEATHER_ROLE", "HERDR_PANE_ID", "HERDR_ENV", "OCTO_FEATHER_SESSION_ID"):
        s.env.pop(k, None)
    s.env["OCTO_FEATHER_PARENT"] = "w0:p9"
    say = str(Path(kit("x")).parent.parent / ".agents/skills/herdr-comms/assets/herdr-say")
    p = subprocess.run(
        [say, *argv], env=s.env, cwd=s.root, input="", capture_output=True, text=True, check=False
    )
    got = log.read_text().splitlines() if log.exists() else []
    assert got == sent, (got, p.returncode, p.stderr)
    assert statuses("herdr-say", argv, p.returncode, SAY_FACTS) == want
