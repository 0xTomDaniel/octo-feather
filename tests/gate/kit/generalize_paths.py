"""The path codemod on a tape (#1386, #237; director ruling 2026-12-02 on #1390), as scenarios
(testkit.main): evidence/gh237/generalize_paths.py run as a command in a scratch git repo holding a
copy of it and planted tracked files. A tape's `source` is the recorder's note, rewritten by the
same table as any file; its calls and answers are recorded bytes, never rewritten: a home path in
one refuses the run, naming the tape, and nothing is written. alice is a made-up user.
"""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main

if TYPE_CHECKING:
    from pathlib import Path

# The home root, split so this file stays clean under check-home-paths.
HOME = "/ho" + "me"
TAPE = "tests/gate/kit/testkit/recordings/x.json"
CALL = '  "request": "pr list --json number",\n  "out": "[]",\n  "err": "",\n  "exit": 0,\n'


def repo(s: Scratch, files: dict[str, str]) -> Path:
    """A scratch git repo holding the codemod at its kit path, an empty Skillfile and FILES,
    all tracked."""
    r = s.root / "repo"
    s.git(s.root, "init", "-q", str(r))
    (r / "evidence" / "gh237").mkdir(parents=True)
    shutil.copy(ROOT / "evidence" / "gh237" / "generalize_paths.py", r / "evidence" / "gh237")
    (r / "Skillfile").write_text("")
    for path, text in files.items():
        (r / path).parent.mkdir(parents=True, exist_ok=True)
        (r / path).write_text(text)
    s.git(r, "add", "-A")
    return r


def source_rewritten(s: Scratch) -> None:
    """A tape whose home path is only in its source object: the source rewritten, the call and
    its answer byte-equal; --check then clean."""
    tape = (
        f'[\n {{\n{CALL}  "source": {{\n   "gh": "2.0",\n'
        f'   "caller": "run in {HOME}/alice/src/demo, 2026-12-01"\n  }}\n }}\n]\n'
    )
    r = repo(s, {TAPE: tape})
    s.run(["python3", "evidence/gh237/generalize_paths.py"], cwd=r)
    want = (
        f'[\n {{\n{CALL}  "source": {{\n   "gh": "2.0",\n'
        '   "caller": "run in ~/src/demo, 2026-12-01"\n  }\n }\n]\n'
    )
    assert (r / TAPE).read_text() == want
    s.run(["python3", "evidence/gh237/generalize_paths.py", "--check"], cwd=r)


def answer_refused(s: Scratch) -> None:
    """A tape with a home path in a recorded answer (and one in its source): the run refuses,
    naming the tape, exit 1, and writes nothing, not even another file's rewrite."""
    tape = (
        '{\n "g": [\n  {\n   "request": "pr view 1",\n'
        f'   "out": "cwd {HOME}/alice/x",\n   "err": "",\n   "exit": 0,\n'
        f'   "source": "taken in {HOME}/alice"\n  }}\n ]\n}}\n'
    )
    doc = f"see {HOME}/alice/notes.md\n"
    r = repo(s, {TAPE: tape, "docs/x.md": doc})
    ran = s.run(["python3", "evidence/gh237/generalize_paths.py"], cwd=r, want=1)
    assert ran.err == (
        f"generalize_paths.py: {TAPE}: a recorded call or answer holds a home path; only a"
        " tape's source is rewritten (director ruling 2026-12-02 #1390): re-record it\n"
        "generalize_paths.py: refused, nothing written"
    )
    assert (r / TAPE).read_text() == tape
    assert (r / "docs/x.md").read_text() == doc


if __name__ == "__main__":
    main(source_rewritten, answer_refused)
