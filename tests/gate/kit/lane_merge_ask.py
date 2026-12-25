"""The scenarios of tests/gate/kit/test_lane_merge_ask.py (its items), this file their command
(testkit.main): scripts/octo-feather-lane verdict, fields and merge-ask (spec issue-lifecycle
#acceptance-merge-ask-evidence, issue #48), no network. Each scenario builds its own lane: a real
git repo whose origin/main is B, the lane's code commit J (the judged head, its full gate pass
recorded by octo-feather-gate) and qc's status commit H (PR #7's head), and PR #7 of o/r in the
fake gh (testkit/gh.py), the only stand-in. `verdict` creates the one marker comment, updates it
in place, and refuses a wrong head, a report with no verdict or no check classes (docs/adr/0008),
a proxy check with a clear verdict and a failed write, leaving no comment behind. `merge-ask`
passes a complete section and prints it with each row's decision source (quality
#acceptance-qc-fallback), then on a qc status commit holding rows stale by model (quality
#acceptance-qc-eval-stale-model: stale_by_model), also through the qc sandbox's offline gh; fails
PR #16's real body (fixture) naming each missing item; the Checks rules' reads and output (no_ci).
The parent line, Head, the Checks rules (--help, merge-ask Checks line; the projection aside),
criterion rows, Built, Failed, the review verdict link, qc's evidence, one judged head (spec
#acceptance-one-head), main merges and the gate time (#acceptance-merge-ask-gate-budget):
test_merge_ask.py and test_merge_ask_checks.py, in-process; their git, gate ledger and trend
reads through merge-ask: full_pass, merge_ask_passes. Full pass
(#acceptance-merge-ask-full-proof), skipped checks (#acceptance-ci-status-only, the rule:
#lanes-one-head), a lane that builds no criterion, and a PR of 101 commits (its commits read
from git). `merge-ask --help` prints its own chunks of octo-feather-lane --help (help_alone).
Through the command, the whole text of #acceptance-merge-ask-evidence (merge_ask_passes, no_ci,
evidence_gaps in single_gaps), #acceptance-one-head (merge_ask_passes, one_head_gaps in
lane_merge_ask_hunks.py) and #acceptance-merge-ask-no-criterion (no_criterion_lane).
"""

from __future__ import annotations

import copy
import json
import re
import shutil
from typing import TYPE_CHECKING, Any, cast

from testkit import ROOT, Ran, Scratch, fixture, kit, main

if TYPE_CHECKING:
    from collections.abc import Callable

    Edit = Callable[[dict[str, Any]], object]

L = kit("octo-feather-lane")
G = kit("octo-feather-gate")
OTHER = "ffee" * 10
# What the fake gh serves keeps GitHub's documented shapes, trimmed to the fields merge-ask reads:
# `gh pr view --json` statusCheckRollup (CheckRun and StatusContext nodes, GraphQL), comments,
# commits; REST: git/trees (docs.github.com/en/rest/git/trees#get-a-tree), branches/BRANCH
# (/rest/branches/branches#get-a-branch: protection.required_status_checks), rules/branches/BRANCH
# (/rest/repos/rules#get-rules-for-a-branch), commits/REF/check-runs
# (/rest/checks/runs#list-check-runs-for-a-git-reference). gh's errors: `gh: <message> (HTTP
# <status>)` on stderr, exit 1; the plan's 403 message as octo-feather-lane NO_RULESETS records it.
API = "api/repos/o/r"
CHECK_OK = [
    {"__typename": "CheckRun", "name": "check", "status": "COMPLETED", "conclusion": "SUCCESS"},
    {"__typename": "StatusContext", "context": "ci/x", "state": "SUCCESS"},
]
UNPROTECTED: dict[str, object] = {
    "name": "main",
    "protected": False,
    "protection": {
        "enabled": False,
        "required_status_checks": {"enforcement_level": "off", "contexts": [], "checks": []},
    },
}
REPORT = "Findings: none blocking.\nChecks: none\nVerdict: clear\n"
# A blocking report names each block on its Finding line (code-review skill, Verdict step; #1588).
BLOCK = "Finding: block | class: nit | kind: rule | at: app.py:1 | breaks: AGENTS.md Rules\n"
SHADOW = "Shadow: 0 of 1 blocks would be notes\n"
REPORT2 = f"Note: a nit.\n{BLOCK}Checks: none\nVerdict: blocking\n"
HDR = "| criterion | qc verdict | judged | evidence |\n|---|---|---|---|"
STATUS = "docs/specs/demo.status.json"
ONLY = f"change only {STATUS}"
ERR502 = "gh: Server Error (HTTP 502)"


def ranged(text: str, start: str, end: str) -> str:
    """TEXT, a review report, with its Range line: its review of START..END (#1220)."""
    return f"{text}Range: {start}..{end}\n"


# --- edits of a PR as the fake gh holds it ---


def check(i: int, **kv: str) -> Edit:
    """The rollup's check I updated with KV."""
    return lambda d: d["statusCheckRollup"][i].update(kv)


SKIPPED = check(0, conclusion="SKIPPED")
FAILURE = check(0, conclusion="FAILURE")


def no_checks(d: dict[str, Any]) -> None:
    d["statusCheckRollup"] = []


def pr_head(sha: str, subject: str) -> Edit:
    """SHA the PR head, a commit of the PR."""

    def edit(d: dict[str, Any]) -> None:
        d["headRefOid"] = sha
        d["commits"].append({"oid": sha, "messageHeadline": subject, "messageBody": ""})

    return edit


def verdict_says(old: str, new: str) -> Edit:
    """The verdict comment's body with OLD replaced by NEW."""

    def edit(d: dict[str, Any]) -> None:
        c = d["comments"][0]
        c["body"] = c["body"].replace(old, new)

    return edit


class Lane:
    """The lane worktree R (B, J, H; `on` adds a commit off any of them) and PR #7 in the fake
    gh, `keep` its state with the clear verdict comment at `url`, each case a copy of it. Built
    once per gate run (testkit Scratch.prepare) and copied into each item: `pr8` the variant
    whose PR #7 holds no comment and PR #8 its own (Pr8)."""

    def __init__(self, s: Scratch, *, pr8: bool = False) -> None:
        self.attach(s)
        name = "lane-merge-ask-pr8" if pr8 else "lane-merge-ask"
        s.prepare(name, lambda p: Lane.__new__(Lane).build(p, pr8=pr8))
        heads = json.loads((self.t / "lane.json").read_text())
        self.b, self.j, self.h, self.url = heads["b"], heads["j"], heads["h"], heads["url"]
        self.heads = heads
        self.keep: dict[str, Any] = self.pr(7)
        self.js = self.j[:7]
        self.proof = f"{self.j[:12]} to {self.h[:12]}: qc status commits {self.h[:12]} {ONLY}"
        self.report = str(self.t / "report")

    def attach(self, s: Scratch) -> None:
        self.s, self.t, self.r = s, s.root, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        s.env["XDG_STATE_HOME"] = str(self.t / "xdg")  # the state dir's check-runs.jsonl
        s.env["OCTO_FEATHER_QC_DIR"] = str(self.t / "qc")  # qc reports (octo-feather-qc --help)

    def build(self, s: Scratch, *, pr8: bool) -> None:
        """The lane in S, its heads in lane.json: B, J (its full pass recorded), H, PR #7 with
        the clear verdict on J; with PR8, PR #7 with no comment and PR #8 at N with its own."""
        self.attach(s)
        (self.r / "docs" / "specs").mkdir(parents=True)
        self.git("init", "-q", "-b", "main", ".")
        # the repo's own identity: every git process here reads it, octo-feather-gate's note too
        for k, v in (
            ("user.email", "t@example.com"),
            ("user.name", "t"),
            ("commit.gpgsign", "false"),
        ):
            self.git("config", k, v)
        self.status("planned", "null")
        self.write("app.py", "".join(f"{i}\n" for i in range(1, 21)))
        self.write("notes.txt", "notes\n")
        self.write(
            "gate-budget.toml", "budget_seconds = 150\ngrowth_share = 0.25\ntrend_runs = 3\n"
        )
        self.write("qc.toml", '[demo."demo#acceptance-a"]\ncommand = "true"\n')  # a demo for a only
        other = {"acceptance-x": {"status": "built", "pr": 7}}
        spec = {"spec": "other.spec.html", "accepted_commit": "0123abc", "criteria": other}
        self.write("docs/specs/other.status.json", json.dumps(spec) + "\n")
        b = self.commit("base")
        self.main(b)
        self.git("checkout", "-q", "-b", "lane")
        self.line(1, "one")
        j = self.commit("feat: x")
        self.record()
        self.status("built", "7")
        qc = f"qc: built acceptance-a acceptance-b (judged {j[:12]})"
        h = self.commit(qc)
        pr7 = {
            "number": 7,
            "baseRefName": "main",
            "headRefName": "gh6",
            "headRefOid": h,
            "body": "",
            "statusCheckRollup": CHECK_OK,
            "comments": [],
            "commits": [
                {"oid": j, "messageHeadline": "feat: x", "messageBody": ""},
                {"oid": h, "messageHeadline": qc, "messageBody": ""},
            ],
        }
        s.gh.put(7, pr7)
        self.ci(h, workflows=True)
        s.gh.store(f"{API}/branches/main.json", UNPROTECTED)
        s.gh.store(f"{API}/rules/branches/main.json", [])
        report = self.file("report", ranged(REPORT, b, j))
        heads = {"b": b, "j": j, "h": h, "url": ""}
        if pr8:
            heads |= Pr8.build(self, b)
        else:
            heads["url"] = self.lane("verdict", "7", j, report).out
        (self.t / "lane.json").write_text(json.dumps(heads))

    # --- the repo ---
    def git(self, *args: str, want: int = 0) -> str:
        return self.s.run(["git", *args], cwd=self.r, want=want).out

    def write(self, rel: str, text: str) -> None:
        (self.r / rel).write_text(text)

    def line(self, n: int, text: str) -> None:
        """app.py's line N set to TEXT."""
        p = self.r / "app.py"
        lines = p.read_text().splitlines()
        lines[n - 1] = text
        p.write_text("\n".join(lines) + "\n")

    def status(self, st: str, pr: str) -> None:
        self.write(
            STATUS,
            '{"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": {\n'
            f'  "acceptance-a": {{"status": "{st}", "pr": {pr}}}, '
            f'"acceptance-b": {{"status": "{st}", "pr": {pr}}},\n'
            '  "acceptance-c": {"status": "planned", "pr": null}, '
            '"acceptance-d": {"status": "built", "pr": 3}}}\n',
        )

    def commit(self, msg: str, *, empty: bool = False) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", *(["--allow-empty"] if empty else []), "-m", msg)
        return self.git("rev-parse", "HEAD")

    def main(self, sha: str) -> None:
        self.git("update-ref", "refs/remotes/origin/main", sha)

    def record(self) -> None:
        """The checkout's full gate pass, recorded."""
        self.s.run([G, "record", "--reason", "lane final head", "--seconds", "1"], cwd=self.r)

    def on(self, parent: str, make: Callable[[], object]) -> str:
        """MAKE run on a detached checkout of PARENT; the new HEAD, back on the lane."""
        self.git("checkout", "-q", "--detach", parent)
        make()
        sha = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "-f", "lane")
        return sha

    def change(self, parent: str, msg: str, rel: str = "app.py", text: str = "two") -> str:
        """A commit MSG off PARENT appending the line TEXT to REL."""

        def make() -> None:
            with (self.r / rel).open("a") as f:
                f.write(text + "\n")
            self.commit(msg)

        return self.on(parent, make)

    def empty(self, parent: str, msg: str) -> str:
        return self.on(parent, lambda: self.commit(msg, empty=True))

    def merge(self, parent: str, other: str) -> str:
        return self.on(parent, lambda: self.git("merge", "-q", "--no-edit", other))

    # --- the fake gh and the commands ---
    def file(self, name: str, text: str) -> str:
        p = self.t / name
        p.write_text(text)
        return str(p)

    def ci(self, sha: str, *, workflows: bool) -> None:
        """The head SHA's tree in the fake gh: .github/workflows/check.yml, or no .github."""
        trees = {
            sha: [("app.py", "blob", "x")] + ([(".github", "tree", "g")] if workflows else []),
            "g": [("workflows", "tree", "w")],
            "w": [("check.yml", "blob", "b")],
        }
        for k, v in trees.items():
            entries = [{"path": p, "type": t, "sha": x} for p, t, x in v]
            self.s.gh.store(f"{API}/git/trees/{k}.json", {"sha": k, "tree": entries})

    def fail(self, path: str, err: str = ERR502) -> None:
        """gh failing on PATH (testkit/gh.py: api/PATH.err)."""
        self.s.gh.store(f"{API}/{path}.err", err)

    def heal(self, path: str) -> None:
        (self.s.gh.dir / f"{API}/{path}.err").unlink()

    def runs(self, sha: str, runs: list[dict[str, object]]) -> None:
        """SHA's check runs (REST check-runs API)."""
        page = {"total_count": len(runs), "check_runs": runs}
        self.s.gh.store(f"{API}/commits/{sha}/check-runs?per_page=100.json", page)

    def writes(self) -> int:
        """The fake gh's writes so far (a GET carries no -X)."""
        return sum(ln.startswith("api -X ") for ln in self.s.gh.log())

    def pr(self, n: int) -> dict[str, Any]:
        """PR N as the fake gh holds it."""
        return cast("dict[str, Any]", self.s.gh.pr(n))

    def comments(self, n: int = 7) -> list[dict[str, Any]]:
        return self.pr(n)["comments"]

    def lane(
        self, *args: str, want: int = 0, env: dict[str, str] | None = None, stdin: str | None = None
    ) -> Ran:
        return self.s.run([L, *args], want=want, cwd=self.r, env=env, stdin=stdin)

    def ask(self, *extra: str, want: int = 0, env: dict[str, str] | None = None) -> Ran:
        return self.lane("merge-ask", "7", "--status", STATUS, *extra, want=want, env=env)

    def rows(self, a: str, b: str = "", extra: str = "") -> str:
        """Rows a and b judged at A (b at B when given), evidence r, then EXTRA."""
        return (
            f"| demo#acceptance-a | pass | judged {a} | r |\n"
            f"| demo#acceptance-b | pass | judged {b or a} | r |{extra}"
        )

    def body(self, **o: str) -> str:
        """The complete section, a line overridden by each of O: parent head judged rows review
        built failed."""
        ev = "qc report a1b2.json, cmd ok"
        rows = (
            f"| demo#acceptance-a | pass | judged {self.js} | {ev} |\n"
            f"| acceptance-b | pass | judged {self.js} | {ev} |"
        )
        return (
            f"{o.get('parent', 'Closes #6')}\n\n## Summary\n\nLane work.\n\n## Merge ask\n\n"
            f"Head: {o.get('head', self.h[:12])}\n"
            f"Checks: check, ci/x pass on {self.h[:12]}\n"
            f"Judged: {o.get('judged', self.proof)}\n"
            f"{HDR}\n{o.get('rows', rows)}\n"
            f"Review verdict: {o.get('review', self.url)}\n"
            f"Built: {o.get('built', 'demo#acceptance-a acceptance-b')}\n"
            f"{o.get('failed', 'Failed: none')}\n\n## Notes\n\nafter the section\n"
        )

    def setpr(self, *edits: Edit, **o: str) -> None:
        """PR #7 as kept, its body body(**O), EDITS applied."""
        d = copy.deepcopy(self.keep)
        d["body"] = self.body(**o)
        for e in edits:
            e(d)
        self.s.gh.put(7, d)

    def bad(self, want: str, *edits: Edit, regex: bool = False, **o: str) -> Ran:
        """merge-ask exits 1 naming WANT (a regex with REGEX), nothing on stdout."""
        self.setpr(*edits, **o)
        r = self.ask(want=1)
        said = re.search(want, r.err, re.MULTILINE) if regex else want in r.err
        assert said, f"merge-ask did not say {want!r}: {r.err}"
        assert not r.out, f"a failing merge ask printed to stdout: {r.out}"
        return r

    def at(self, sha: str, subject: str) -> tuple[list[Edit], dict[str, str]]:
        """PR #7 at SHA, a commit SUBJECT the review and `just qc` judged in its place: the edits
        and the body lines."""
        edits = [pr_head(sha, subject), verdict_says(f"Head: {self.j}", f"Head: {sha}")]
        lines = {
            "head": sha[:12],
            "judged": f"{sha[:12]} is the PR head",
            "rows": self.rows(sha[:9]),
        }
        return edits, lines


def first(r: Ran) -> str:
    return r.out.splitlines()[0]


def section(out: str) -> list[str]:
    """merge-ask's output before its gate time block (which comes last)."""
    return out.split("\nGate time (", 1)[0].splitlines()


# --- verdict ---


def verdict_posts(s: Scratch) -> None:
    """verdict creates the one marker comment, updates it in place, reads stdin, and an
    unchanged rerun writes nothing."""
    ln = Lane(s)
    j, h = ln.j, ln.h
    s.gh.put(7, {**ln.keep, "comments": []})
    (s.gh.dir / "log").write_text("")
    url = ln.lane("verdict", "7", ln.js, ln.report).out  # the review judged J, while qc made H
    assert url == "https://github.com/o/r/pull/7#issuecomment-1001", url
    post = "api -X POST repos/{owner}/{repo}/issues/7/comments "
    assert any(x.startswith(post) for x in s.gh.log()), s.gh.log()
    assert len(ln.comments()) == 1
    r = ln.lane("verdict", "7", j, ln.file("report2", ranged(REPORT2, ln.b, j)))
    assert r.out == url, r.out
    assert len(ln.comments()) == 1, "rerun did not update in place"
    patch = "api -X PATCH repos/{owner}/{repo}/issues/comments/1001 "
    assert any(x.startswith(patch) for x in s.gh.log()), s.gh.log()
    b = ln.comments()[0]["body"]
    assert b.startswith("<!-- octo-feather-review-verdict -->"), b
    assert f"Head: {j}\nPR head: {h}\n" in b, b
    assert "Verdict: blocking\n" in b, b
    assert "a nit" in b, b
    ln.lane("verdict", "7", j, "-", stdin=ranged(REPORT, ln.b, j))  # stdin, back to clear
    assert ln.writes() == 3, s.gh.log()
    assert len(ln.comments()) == 1
    r = ln.lane("verdict", "7", j, ln.report)
    assert ln.writes() == 3, "unchanged rerun wrote"
    assert "unchanged" in r.err, r.err


def verdict_reader_scope(s: Scratch) -> None:
    """The verdict is the last line in the reader scope (.agents/skills/code-review/SKILL.md step
    4 Report fields): fenced and quoted lines aside (#144, #121 D10, PR #140); a proxy check posts
    only with a blocking verdict, in the header."""
    ln = Lane(s)

    def said(text: str, verdict: str) -> str:
        """The report TEXT posted (a write) with VERDICT: the comment's body."""
        log = len(s.gh.log())
        r = ln.lane("verdict", "7", ln.j, ln.file("r", ranged(text, ln.b, ln.j)))
        assert f"({verdict}, head" in r.err, f"{text}: {r.err}"
        assert any(x.startswith("api -X PATCH") for x in s.gh.log()[log:]), f"{text}: not posted"
        return ln.comments()[0]["body"]

    fenced = (
        "Ran the gate:\n```\nVerdict: clear\n```\n> Verdict: clear\n\n"
        f"The quoted run predates the fix commit.\n{BLOCK}Checks: none\nVerdict: blocking\n"
    )
    b = said(fenced, "blocking")
    assert f"\nVerdict: blocking\nChecks: none\n{SHADOW}\n### Rounds" in b, b
    said(f"> the implementer wrote:\n\nVerdict: blocking\n{BLOCK}Checks: none\n", "blocking")
    said(
        f"> > nested:\n~~~\nVerdict: clear\n~~~\n{BLOCK}Checks: none\nVerdict: blocking\n",
        "blocking",
    )
    said("    ```\n\nVerdict: clear\nChecks: none\n", "clear")  # 4-space indented backticks
    said("- item\n  > quote\n    ```\nVerdict: clear\nChecks: none\n", "clear")
    rule = "tests reach no internals (docs/adr/0002)"
    reads = "reads: code tokens in tests/*.sh"
    b = said(
        f"Check: `scripts/check-x`: {rule} | {reads} | class: Proxy\n{BLOCK}Verdict: blocking\n",
        "blocking",
    )
    want = f"Check: scripts/check-x: {rule} | {reads} | class: proxy\n{SHADOW}\n### Rounds"
    want = f"\nVerdict: blocking\n{want}"
    assert want in b, f"proxy check not in the verdict header: {b}"


def verdict_refusals(s: Scratch) -> None:
    """Each refusal exits 1 naming its fix and writes nothing."""
    ln = Lane(s)
    j, h = ln.j, ln.h
    n = ln.writes()

    def no(want: str, *args: str, regex: bool = False) -> None:
        r = ln.lane("verdict", "7", *args, want=1)
        said = re.search(want, r.err) if regex else want in r.err
        assert said, f"{args}: want {want!r}: {r.err}"

    def report(text: str, want: str, *, regex: bool = False) -> None:
        no(want, j, ln.file("r", text), regex=regex)

    no(f"is not a commit of PR #7 (head {h[:12]}): push the reviewed head", OTHER, ln.report)
    report("looks fine\n", "add a line `Verdict: clear`")
    lazy = ("> the implementer wrote:", "> > nested, quoted:", "> - a quoted item")
    for q in (*lazy, ">     quoted code\n> the reply"):  # D10: lazy continuation lines
        report(q + "\nVerdict: clear\nChecks: none\n", "report names no verdict")
    report("Verdict: clear\n> quoted:\nChecks: none\n", "report classifies no check")
    both = "verdicts that disagree (clear, blocking): keep one"
    report("Verdict: clear\nmore\nVerdict: blocking\n", both)
    nocls = "report classifies no check: add `Checks: none` when"
    report("Verdict: clear\n```\nChecks: none\n```\n", nocls)  # the fenced one ignored
    proxy = "Check: scripts/check-x: tests reach no internals (docs/adr/0002) | reads: code tokens"
    blocks = (
        r"with a proxy check \(Check: scripts/check-x: .*\): a proxy check blocks \(docs/adr/0008\)"
    )
    report(f"{proxy} | class: proxy\nVerdict: clear\n", blocks, regex=True)
    meaning = "Check: scripts/check-x: r (ADR 1) | reads: y | class: meaning\nVerdict: blocking\n"
    report(
        meaning, "has class 'meaning'; write `class: exact`, `class: proxy` or `class: declaration`"
    )
    shape = "check line `Check: scripts/check-x is a fact` is not `Check: <path>"
    report("Check: scripts/check-x is a fact\nVerdict: clear\n", shape)
    owner = "check line for scripts/x names no owner: write its rule as stated where it is owned"
    for rule in ("r", "r ()", "r (  )", "(ADR 1)"):  # the rule names its owner (review of 2e1a0da)
        report(f"Check: scripts/x: {rule} | reads: y | class: exact\nVerdict: clear\n", owner)
    report("Checks: fine\nVerdict: clear\n", "`Checks: fine`; `Checks:` takes only `none`")
    exact = "Check: scripts/check-x: r (ADR 1) | reads: y | class: exact"
    report(f"Checks: none\n{exact}\nVerdict: clear\n", "has `Checks: none` and `Check:` lines")
    no("cannot read report", j, str(ln.t / "missing"))
    no("is empty", j, ln.file("empty", ""))
    no("commit sha", "xyz", ln.report)
    no("usage", j)
    r = ln.lane("verdict", "9", j, ln.report, want=1)
    assert "check PR #9 exists" in r.err, r.err
    assert ln.writes() == n, "a refusal wrote"


def verdict_write_fails(s: Scratch) -> None:
    """A failed create leaves no comment; a failed update changes nothing; a failed read names
    the fix; two marker comments are refused, nothing written."""
    ln = Lane(s)
    j, h = ln.j, ln.h
    d = copy.deepcopy(ln.keep)
    d["comments"] = []
    s.gh.put(7, d)
    ln.fail("issues/7/comments")
    r = ln.lane("verdict", "7", j, ln.report, want=1)
    assert re.search(r"was not created; fix the cause.*then rerun", r.err), r.err
    assert ln.comments() == [], "failed create left a comment"
    s.gh.put(7, ln.keep)
    ln.fail("issues/comments/1001")
    r = ln.lane("verdict", "7", j, ln.file("report2", ranged(REPORT2, ln.b, j)), want=1)
    assert "was not updated" in r.err, r.err
    assert "Verdict: clear" in ln.comments()[0]["body"], "failed update changed the comment"
    (s.gh.dir / "down").touch()
    r = ln.lane("verdict", "7", j, ln.report, want=1)
    assert re.search(r"error connecting.*gh auth status", r.err), r.err
    (s.gh.dir / "down").unlink()
    two = copy.deepcopy(ln.keep)
    c = dict(two["comments"][0])
    c["url"] = c["url"][:-4] + "1099"
    two["comments"].append(c)
    s.gh.put(7, two)
    n = ln.writes()
    r = ln.lane("verdict", "7", h, ln.file("reporth", ranged(REPORT, ln.b, h)), want=1)
    assert re.search(r"has 2 verdict comments.*delete all but one", r.err), r.err
    assert ln.writes() == n


def offline_gh(s: Scratch) -> None:
    """The same PR through the qc sandbox's offline gh (snapshot layout of octo-feather-qc-ghsnap):
    merge-ask passes, verdict refuses to write."""
    ln = Lane(s)
    ln.setpr()
    snap = ln.t / "snap"
    (snap / "pr").mkdir(parents=True)
    (snap / "meta.json").write_text('{"repo": "o/r", "counts": {}, "capped": []}')
    (snap / "fetched_at").write_text("x\n")
    shutil.copy(s.gh.dir / "pr" / "7.json", snap / "pr" / "7.json")
    env = {
        "OCTO_FEATHER_GHSNAP": str(snap),
        "PATH": f"{ROOT / '.agents/skills/github-pr/scripts'}:{s.env['PATH']}",
    }
    assert first(ln.ask(env=env)) == "## Merge ask"
    report2 = ln.file("report2", ranged(REPORT2, ln.b, ln.h))
    r = ln.lane("verdict", "7", ln.h, report2, want=1, env=env)
    assert "was not updated" in r.err, r.err
    assert "offline read-only snapshot" in r.err, r.err


# --- merge-ask ---


def qc_report(ln: Lane, stamp: str, results: list[tuple[str, str, str]]) -> None:
    """A qc report at J as octo-feather-qc writes it: (id, verdict, decision) per criterion."""
    q = ln.t / "qc"
    q.mkdir(exist_ok=True)
    short = (
        "demo did not run to its end (exit 77, a step it needs could not run here): needs GitHub"
    )

    def res(i: str, v: str, dec: str) -> dict[str, object]:
        r: dict[str, object] = {"id": i, "verdict": v, "evidence": "complete", "decision": dec}
        r |= {"record": "r", "head": ln.j}
        if v == "insufficient evidence":
            r |= {"evidence": "incomplete", "missing": [short]}
        return r

    rep = {"head": ln.j, "spec": "demo", "results": [res(*x) for x in results]}
    (q / f"{ln.j}-{stamp}.json").write_text(json.dumps(rep))


def merge_ask_passes(s: Scratch) -> None:
    """A complete section passes and prints exactly it (its head, checks, rows judged J, Judged
    proof line, review verdict link, Built), the check classes, and each row's decision source
    (quality#acceptance-qc-fallback): none yet, then from a qc report, a later report at the
    same head replacing it, never from qc.toml; then a failed row with its triage under Failed;
    merge-ask writes nothing."""
    ln = Lane(s)
    n = ln.writes()
    ln.setpr()
    out = ln.ask().out
    lines = section(out)
    assert lines[0] == "## Merge ask", out
    assert "Failed: none" in lines, out
    classes = "Review check classes (from the verdict comment, docs/adr/0008):"
    rounds = "Review rounds (from the verdict comment, issue-lifecycle #lanes-one-head):"
    full = f"- Round 1: {ln.b[:12]}..{ln.j[:12]} full, verdict clear"
    js, ev = ln.js, "qc report a1b2.json, cmd ok"
    for want in (  # the head, its checks, the rows judged J, the head proof, Built
        f"Head: {ln.h[:12]}",
        f"Checks: check, ci/x pass on {ln.h[:12]}",
        f"| demo#acceptance-a | pass | judged {js} | {ev} |",
        f"| acceptance-b | pass | judged {js} | {ev} |",
        f"Judged: {ln.proof}",
        "Built: demo#acceptance-a acceptance-b",
    ):
        assert want in lines, f"{want!r} not shown: {out}"
    facts = lines.index(
        "Review facts (beside the review verdict, issue-lifecycle #lanes-review-findings):"
    )
    assert lines[facts - 7 : facts] == [
        classes,
        "- Checks: none",
        "",
        rounds,
        full,
        "  - Checks: none",
        "",
    ], out
    assert f"Review verdict: {ln.url}" in lines, out
    assert "Notes" not in out, out
    assert "Summary" not in out, out
    src = (
        f"Decision sources (the latest qc result at the judged head {ln.j[:12]}; "
        "quality spec #qc-results):"
    )

    def sources(out: str) -> list[str]:
        i = out.splitlines().index(src)
        return out.splitlines()[i + 1 : i + 3]

    trend = ln.t / "xdg" / "octo-feather" / "check-runs.jsonl"  # the gate time's read, none here
    assert f"  no gate run recorded ({trend}: none)" in out.splitlines(), out
    none = "no qc result at the judged head"
    assert sources(out) == [f"- demo#acceptance-a: {none}", f"- demo#acceptance-b: {none}"], out
    tagged = "tagged test assertions"
    a, b = ("acceptance-a", "pass", tagged), ("acceptance-b", "pass", "demo checks")
    qc_report(ln, "20261029T090000Z-src123", [a, b])
    out = ln.ask().out
    assert sources(out) == [f"- demo#acceptance-a: {tagged}", "- demo#acceptance-b: demo checks"]
    qc_report(ln, "20261029T100000Z-src124", [("acceptance-b", "pass", "a rerun")])
    out = ln.ask().out
    assert sources(out) == [f"- demo#acceptance-a: {tagged}", "- demo#acceptance-b: a rerun"]
    # a failed criterion with its triage (issue-lifecycle#acceptance-merge-ask-evidence)
    c_fail = f"\n| demo#acceptance-c | fail | judged {js} | r |"
    triage = "- acceptance-c: outside the lane, the spec behaviour is untouched (reason)"
    ln.setpr(rows=ln.rows(js, extra=c_fail), failed=f"Failed:\n{triage}")
    lines = section(ln.ask().out)
    assert lines[lines.index("Failed:") + 1] == triage, lines
    assert f"| demo#acceptance-c | fail | judged {js} | r |" in lines, lines
    assert ln.writes() == n, "merge-ask wrote"
    stale_by_model(ln)


def stale_by_model(ln: Lane) -> None:
    """quality#acceptance-qc-eval-stale-model: a later qc status commit H2 on H holds
    acceptance-a, built with this PR, and acceptance-d, built on main by PR #3 and proved again
    (its PR kept), each with its evidence link and stale_by_model ["worker"], as just qc writes
    them (octo-feather-qc --help); merge-ask on H2 passes, Built listing acceptance-a and b."""
    j = ln.j
    link = {
        "record": "20261029T110000Z-abcdef12",
        "commit": j,
        "tests": [],
        "stale_by_model": ["worker"],
    }

    def qc_again() -> None:
        data = json.loads((ln.r / STATUS).read_text())
        data["criteria"]["acceptance-a"] = {"status": "built", "pr": 7} | link
        data["criteria"]["acceptance-d"] = {"status": "built", "pr": 3} | link
        ln.write(STATUS, json.dumps(data, indent=2) + "\n")
        ln.commit(f"qc: built acceptance-a acceptance-d (judged {j[:12]})")

    h2 = ln.on(ln.h, qc_again)
    ln.git("reset", "-q", "--hard", h2)
    ln.ci(h2, workflows=True)
    subject = f"qc: built acceptance-a acceptance-d (judged {j[:12]})"
    proof = f"{j[:12]} to {h2[:12]}: qc status commits {ln.h[:12]} {h2[:12]} {ONLY}"
    ln.setpr(pr_head(h2, subject), head=h2[:12], judged=proof)
    lines = section(ln.ask().out)
    assert "Built: demo#acceptance-a acceptance-b" in lines, lines


def evidence_gaps(ln: Lane) -> None:
    """issue-lifecycle#acceptance-merge-ask-evidence's refusals through merge-ask on LN: a stale
    head, a missing or unjudged criterion row, no review verdict link, a Built list other than
    the status files', and a failed criterion with no triage each refuse naming it (what a
    passing ask shows: merge_ask_passes; a failing check: no_ci)."""
    h, js = ln.h, ln.js
    c_fail = f"\n| demo#acceptance-c | fail | judged {js} | r |"
    ln.bad(f"Head: names {OTHER[:12]}, the PR's head is {h[:12]} (stale)", head=OTHER[:12])
    ln.bad(
        "criterion row demo#acceptance-b: missing (it is in Built)",
        rows=f"| demo#acceptance-a | pass | judged {js} | r |",
    )
    ok = ln.rows(js).replace("b | pass", "b | ok")
    ln.bad("criterion row demo#acceptance-b: qc verdict 'ok'; write pass or fail", rows=ok)
    ln.bad("Review verdict: empty is not a comment on PR #7", review="")
    ln.bad(
        "Built: lists demo#acceptance-a, the status files hold built with PR #7: "
        "demo#acceptance-a demo#acceptance-b",
        built="demo#acceptance-a",
    )
    ln.bad("criterion row demo#acceptance-c: fail with no triage", rows=ln.rows(js, extra=c_fail))


def one_head_gaps(ln: Lane) -> None:
    """issue-lifecycle#acceptance-one-head's refusals through merge-ask on LN, each naming it:
    rows naming two judged heads, a verdict on another head, a Built id no `qc: built` commit
    names, a code commit after J, and a clean merge of main that changed the lane's own hunks
    (at H the pass with the Judged proof line: merge_ask_passes; a merge that left them
    unchanged, its proof line demanded: lane_merge_ask_hunks.py, which runs this first). LN's
    origin/main is B again after it."""
    j, h, js = ln.j, ln.h, ln.js
    two = ln.bad("criterion table: rows name 2 judged heads (", rows=ln.rows(js, h[:7]))
    heads = sorted(
        re.findall(r"rows name 2 judged heads \(([0-9a-f]{12}), ([0-9a-f]{12})\)", two.err)[0]
    )
    assert heads == sorted([j[:12], h[:12]]), two.err
    assert "qc and the review judge one head" in two.err, two.err
    ln.bad(
        f"Review verdict: the comment names head {OTHER}, not ",
        verdict_says(f"Head: {j}", f"Head: {OTHER}"),
    )

    def only_a() -> None:
        ln.status("built", "7")
        ln.commit(f"qc: built acceptance-a (judged {j[:12]})")

    q = ln.on(j, only_a)
    qc_a = [
        {"oid": j, "messageHeadline": "feat: x", "messageBody": ""},
        {
            "oid": q,
            "messageHeadline": f"qc: built acceptance-a (judged {j[:12]})",
            "messageBody": "",
        },
    ]
    ln.bad(
        "Built: demo#acceptance-b in no `qc: built` commit of PR #7 (they passed acceptance-a)",
        lambda d: d.update(headRefOid=q, commits=qc_a),
        head=q[:12],
        judged=f"{j[:12]} to {q[:12]}: qc status commits {q[:12]} {ONLY}",
    )
    c = ln.change(h, "feat: after qc", text="c")
    ln.bad(
        f"Judged: commit {c[:12]} 'feat: after qc' after the judged head {j[:12]} changes app.py",
        pr_head(c, "feat: after qc"),
        head=c[:12],
    )

    def one() -> None:  # main makes the lane's own edit: the lane's hunk is gone
        ln.line(1, "one")
        ln.commit("main: one")

    m = ln.on(ln.b, one)
    ln.main(m)
    r = ln.merge(h, m)
    ln.bad(
        "Judged: after merging origin/main, the lane's own hunks changed in app.py",
        pr_head(r, "Merge main"),
        head=r[:12],
    )
    ln.main(ln.b)


def single_gaps(s: Scratch) -> None:
    """PR #16's real body names each missing item (each single gap: test_merge_ask.py and
    test_merge_ask_checks.py, in-process); then PR #7's section through the command
    (evidence_gaps)."""
    ln = Lane(s)
    (s.gh.dir / "pr" / "16.json").write_text(fixture("lane-merge-ask/pr16.json"))
    overview = str(ROOT / "docs/specs/overview.status.json")
    r = ln.lane("merge-ask", "16", "--status", overview, want=1)
    for item in (
        (
            "PR commits: PR #16's head f5f90b85a488 is not a commit in this repo: run it in the "
            "lane worktree after git fetch origin"
        ),
        "`## Merge ask` section",
        "Head: missing",
        "Checks: missing",
        "criterion table: missing",
        "Review verdict: missing",
        "Built: missing",
        "Failed: missing",
    ):
        assert f"  - {item}" in r.err, f"PR #16: {item!r} not named: {r.err}"
    evidence_gaps(ln)


def no_ci(s: Scratch) -> None:
    """The Checks rules' reads and output through merge-ask (the rules: test_merge_ask.py,
    in-process): a reported check reads no tree and its failure is named; none reported and no
    workflow file reads the head's tree, the base's branch protection and rulesets, in that
    order, and passes printing the no-CI line; a tree gh cannot read is one named item, never
    an abort of the ask (--help)."""
    ln = Lane(s)
    h = ln.h
    ln.ci(h, workflows=False)
    k = len(s.gh.log())
    ln.bad(f"Checks: failing on head {h[:12]}: check failure", FAILURE)
    read = [x for x in s.gh.log()[k:] if x.startswith("api ")]
    assert not read, f"a reported check still read the tree: {read}"
    this = "gh api repos/<this repo>"
    tree = f"no workflow file under .github/workflows at head {h[:12]} ({this}/git/trees/{h[:12]})"
    rules = "rules/branches/main"
    ln.setpr(no_checks)
    k = len(s.gh.log())
    out = ln.ask().out
    want = (
        f"Checks: no CI: {tree}; base main requires no check ({this}/branches/main: no "
        f"required status check; {this}/{rules}: no required_status_checks rule), so required "
        "checks are none"
    )
    assert want in out.splitlines(), f"no-CI head did not pass naming both facts: {out}"
    api = "api repos/{owner}/{repo}"
    read = [x for x in s.gh.log()[k:] if x.startswith("api ")]
    assert read == [f"{api}/git/trees/{h}", f"{api}/branches/main", f"{api}/{rules}"], read
    # the head's tree unreadable: that one Checks item fails closed naming the read
    ln.ci(h, workflows=True)
    ln.fail(f"git/trees/{h}")
    r = ln.bad(
        f"\n  - Checks: none reported on head {h[:12]}, and the no-CI fact could not be read "
        f"(gh api repos/{{owner}}/{{repo}}/git/trees/{h} failed ({ERR502})",
        no_checks,
    )
    assert "merge ask incomplete" in r.err, f"an unreadable tree aborted the ask: {r.err}"
    assert r.err.startswith("Gate time"), f"an unreadable tree aborted the ask: {r.err}"


def _run(state: str, conclusion: str | None, i: int = 2) -> dict[str, object]:
    """A check run named check, ID I, in STATE with CONCLUSION."""
    return {"id": i, "name": "check", "status": state, "conclusion": conclusion}


# J's runs as ci_status_only leaves them: its latest check run passed, an earlier one skipped
# while the PR was a draft (ci_status_chain starts from them)
J_RUNS = [_run("completed", "success", 3), _run("completed", "skipped", 1)]


def ci_status_only(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-status-only (the rule: #lanes-one-head): check SKIPPED on
    qc's commit H; J's CI carried by the Judged proof, or refused: missing, pending, skipped or
    red on J (PR #608 at d0e4381). The rest: ci_status_chain (the scenario split in two items,
    each within the CPU budget, quality #acceptance-test-cpu-budget)."""
    ln = Lane(s)
    j, h = ln.j, ln.h
    skip = (
        f"Checks: check skipped on head {h[:12]}, carried from the judged head {j[:12]} by the "
        "Judged proof,"
    )

    ln.runs(j, [])
    ln.bad(f"{skip} and {j[:12]} has no check run", SKIPPED)
    ln.runs(j, [_run("in_progress", None)])
    ln.bad(f"{skip} and pending on {j[:12]}: check in_progress", SKIPPED)
    ln.runs(j, [_run("completed", "failure")])
    ln.bad(f"{skip} and failing on {j[:12]}: check failure", SKIPPED)
    ln.runs(j, [_run("completed", "skipped")])  # J's own run skipped (a draft PR)
    ln.bad(f"{skip} and skipped on {j[:12]} too: CI never ran there", SKIPPED)
    # the demo: J's latest check run passed (an earlier one skipped while the PR was a draft)
    ln.runs(j, J_RUNS)
    ln.setpr(SKIPPED)
    out = ln.ask().out
    carried = f"- check: skipped on {h[:12]}; success on {j[:12]}, the judged head"
    assert carried in out.splitlines(), f"a status-only head did not pass on J's CI: {out}"
    read = f"api repos/{{owner}}/{{repo}}/commits/{j}/check-runs"
    assert any(read in x for x in s.gh.log()), f"J's check runs not read: {s.gh.log()}"


def ci_status_chain(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-status-only, after ci_status_only (J's runs as it leaves
    them): no Judged proof, or H the judged head itself, refused; a judged head itself
    status-only carries from the nearest commit below it with a run (gh1692, #1704)."""
    ln = Lane(s)
    j, h = ln.j, ln.h
    ln.runs(j, J_RUNS)
    # a code commit C between J and the status-only head S: no Judged proof, nothing carries
    c = ln.change(h, "fix: y", text="fix")
    sh = ln.empty(c, f"qc: built acceptance-a acceptance-b (judged {j[:12]})")
    r = ln.bad(
        f"Checks: skipped on head {sh[:12]}: check; a skipped check is no pass and no Judged "
        "proof carries",
        SKIPPED,
        pr_head(c, "fix: y"),
        pr_head(sh, "x"),
        head=sh[:12],
    )
    code = f"Judged: commit {c[:12]} 'fix: y' after the judged head {j[:12]} changes app.py"
    assert code in r.err, r.err
    # the judged head is the PR head and its check skipped (a draft's run): refused
    ln.bad(
        f"Checks: skipped on head {j[:12]}: check; a skipped check is no pass",
        SKIPPED,
        lambda d: d.update(headRefOid=j),
        head=j[:12],
        judged=f"{j[:12]} is the PR head",
    )
    # the gh1692 chain (PR #1696, #1704): qc ran again on its own status-only commit H, so the
    # judged head H is itself one and the PR head Q a second; no check run on H (CI never runs
    # it on a status-only push): the check carries from J, the nearest commit below H with a
    # green run through status-only commits only, named on the ask
    subject = f"qc: built acceptance-a acceptance-b (judged {h[:12]})"
    q = ln.change(h, subject, STATUS, "")  # qc's second status-only commit, on H
    proof = f"{h[:12]} to {q[:12]}: qc status commits {q[:12]} {ONLY}"
    at = [SKIPPED, pr_head(q, subject), verdict_says(f"Head: {j}", f"Head: {h}")]
    o = {"head": q[:12], "judged": proof, "rows": ln.rows(h[:9])}
    ln.runs(h, [])
    ln.runs(j, [_run("completed", "success")])
    ln.setpr(*at, **o)
    out = ln.ask().out
    carried = f"- check: skipped on {q[:12]}; success on {j[:12]}, below the judged head {h[:12]}"
    assert any(x.startswith(carried) for x in out.splitlines()), f"J's run not carried: {out}"
    # a code commit C between J and a status-only judged head: J's run carries nothing to it
    c = ln.change(j, "fix: z", text="fix")
    hc = ln.on(c, lambda: (ln.status("built", "7"), ln.commit(subject)))
    qc = ln.change(hc, f"qc: built acceptance-a acceptance-b (judged {hc[:12]})", STATUS, "")
    ln.runs(hc, [])
    ln.runs(c, [])
    proof = f"{hc[:12]} to {qc[:12]}: qc status commits {qc[:12]} {ONLY}"
    ln.bad(
        f"Checks: check skipped on head {qc[:12]}, carried from the judged head {hc[:12]} by the "
        f"Judged proof, and {c[:12]} has no check run",
        SKIPPED,
        pr_head(c, "fix: z"),
        pr_head(hc, subject),
        pr_head(qc, subject),
        verdict_says(f"Head: {j}", f"Head: {hc}"),
        head=qc[:12],
        judged=proof,
        rows=ln.rows(hc[:9]),
    )


# gh786 (PR #788): suite 10, the draft's skipped runs; suite 20, the eligible run; workflow 5
JOBS = [
    (1, "scope", 10, "skipped"),
    (2, "check", 10, "skipped"),
    (3, "scope", 20, "success"),
    (4, "check", 20, "success"),
]


class CurrentHead:
    """PR #7's head H with JOBS' check runs (a draft's skips, then the eligible run's success),
    its rollup showing them all, and J's own green run as the status-only case left it."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.ln = s, Lane(s)
        h, j = self.ln.h, self.ln.j
        self.hh, self.jj = h[:12], j[:12]
        run: dict[str, object] = {"name": "check", "status": "completed"}
        green, skip = (
            run | {"id": 3, "conclusion": "success"},
            run | {"id": 1, "conclusion": "skipped"},
        )
        self.ln.runs(j, [green, skip])
        self.rollup = [
            {
                "__typename": "CheckRun",
                "name": r["name"],
                "status": "COMPLETED",
                "conclusion": r["conclusion"].upper(),
                "workflowName": "check",
                "detailsUrl": r["html_url"],
            }
            for r in self.runs()
        ]
        self.head(self.runs())
        self.ln.setpr(self.projection)
        assert first(self.ln.ask()) == "## Merge ask", "draft skips beside a success on H"

    def runs(self, **last: object) -> list[dict[str, Any]]:
        """GitHub's check runs on H (REST check-runs), the eligible check's updated by LAST."""
        rs: list[dict[str, Any]] = [
            {
                "id": i,
                "name": name,
                "head_sha": self.ln.h,
                "app": {"id": 1},
                "check_suite": {"id": suite},
                "html_url": f"https://github.com/o/r/actions/runs/{suite}/job/{i}",
                "status": "completed",
                "conclusion": conclusion,
            }
            for i, name, suite, conclusion in JOBS
        ]
        rs[-1].update(last)
        return rs

    def projection(self, d: dict[str, Any]) -> None:
        d["statusCheckRollup"] = copy.deepcopy(self.rollup)

    def head(self, rs: list[dict[str, Any]], workflow: int = 5, skipped: int = 10) -> None:
        """H's check runs RS and its workflow runs (actions/runs), suite 20's of WORKFLOW, suite
        10's (skipped) run id SKIPPED."""
        h = self.ln.h
        self.ln.runs(h, rs)
        wf = [{"id": skipped, "check_suite_id": 10, "workflow_id": 5, "head_sha": h}]
        wf[0]["conclusion"] = "skipped"
        wf.append({"id": 20, "check_suite_id": 20, "workflow_id": workflow, "head_sha": h})
        page = f"{API}/actions/runs?head_sha={h}&per_page=100.json"
        self.s.gh.store(page, {"total_count": 2, "workflow_runs": wf})

    def refused(self, want: str, *edits: Edit) -> None:
        self.ln.bad(want, self.projection, *edits)


def current_head_checks(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-status-only (gh786, PR #788): a draft's skipped runs and the
    eligible run's success on the SAME PR head pass; the current run failing, pending (a skipped
    run newer than it beside, PR #1817's shape, #1844), cancelled or unknown, or a red legacy
    status context beside it, each refuses naming it."""
    c = CurrentHead(s)
    failing = f"Checks: failing on head {c.hh}: check"
    c.head(c.runs(conclusion="failure"))
    c.refused(f"{failing} failure; fix them")
    c.head(c.runs(status="in_progress", conclusion=None))
    c.refused(f"Checks: pending on head {c.hh}: check in_progress; wait for them")
    # PR #1817's shape (#1844): the skipped run newer than the real one, which still runs
    c.head(c.runs(status="in_progress", conclusion=None), skipped=30)
    c.refused(f"Checks: pending on head {c.hh}: check in_progress; wait for them")
    c.head(c.runs(conclusion="cancelled"))
    c.refused(f"{failing} cancelled; fix them")
    c.head(c.runs(conclusion="unknown"))
    c.refused(f"{failing} unknown; fix them")
    c.head(c.runs())
    legacy = {"__typename": "StatusContext", "context": "required/security", "state": "FAILURE"}
    c.refused(
        f"Checks: failing on head {c.hh}: required/security failure",
        lambda d: d["statusCheckRollup"].append(legacy),
    )


def current_head_identity(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-status-only (gh786): the head's check runs are matched to
    its workflow runs by app and workflow; the eligible run missing, on another head, from
    another app or workflow, or without its app, each refuses naming it."""
    c = CurrentHead(s)
    unavailable = f"Checks: current check identities on {c.hh} unavailable"
    c.head(c.runs()[:-1])  # the eligible check run missing
    c.refused(f"{unavailable} ('https://github.com/o/r/actions/runs/20/job/4')")
    c.head(c.runs(head_sha="0" * 40))
    c.refused(f"{unavailable} (check on another head)")
    c.head(c.runs(app={"id": 2}))  # another app's run: the workflow's own is not there yet
    c.refused(f"Checks: pending on head {c.hh}: check queued")
    c.head(c.runs(), workflow=6)  # the success from another workflow: the skip is not carried
    c.refused(f"Checks: scope skipped on head {c.hh}, carried from the judged head {c.jj}")
    no_app = c.runs()
    del no_app[-1]["app"]
    c.head(no_app)
    c.refused(f"{unavailable} ('app')")


def full_pass(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-ask-full-proof (rule: #lanes-checkpoints): the passes
    stand on J's recorded full pass (H adds only qc's status commit). A head with none refuses,
    naming it, the section otherwise complete; a pass whose gate configuration or shared-machinery
    list is not the head's (main brought it) is stale; one recorded on a dirty tree proves
    nothing."""
    ln = Lane(s)
    j, h = ln.j, ln.h

    def none(head: str, at: str) -> str:
        return (
            f"Full pass: head {head[:12]} has no current recorded full gate pass for that head and "
            f"its gate configuration; the full pass recorded at {at[:12]} does not carry over: "
        )

    e = ln.change(h, "feat: no full pass", text="e")
    edits, lines = ln.at(e, "feat: no full pass")
    ln.setpr(*edits, **lines)
    r = ln.ask(want=1)
    code = f"commit {e[:12]} 'feat: no full pass' after the full pass {j[:12]} changes app.py"
    want = f"(1 item), head {e[:12]}:\n  - {none(e, j)}{code}"
    assert want in r.err, f"a head with no full pass: {r.err}"
    m1 = ln.change(ln.b, "main: notes", "notes.txt", "main")

    def merged(rel: str, text: str, msg: str) -> str:
        """H merged with a main that adds REL, a commit MSG off M1."""

        def make() -> None:
            ln.write(rel, text)
            ln.commit(msg)

        m = ln.on(m1, make)
        ln.main(m)
        return ln.merge(h, m)

    r5 = merged("justfile", "check:\n    true\n", "main: a gate")
    stale = r"is not the head's current [0-9a-f]{12} \(octo-feather-gate config "
    ln.bad(
        re.escape(none(r5, j)) + rf"its gate_config [0-9a-f]{{12}} {stale}{r5[:12]}\): stale",
        pr_head(r5, "Merge main"),
        regex=True,
        head=r5[:12],
    )
    # a checkpoint: the list changed, J's pass was recorded against none
    r6 = merged("shared-machinery.txt", "machinery\n", "main: a shared-machinery list")
    ln.bad(
        re.escape(none(r6, j)) + rf"its list absent {stale}{r6[:12]}\): stale",
        pr_head(r6, "Merge main"),
        regex=True,
        head=r6[:12],
    )
    ln.main(m1)

    def dirty() -> None:  # a pass recorded on a dirty tree (an untracked file beside the gate)
        with (ln.r / "app.py").open("a") as f:
            f.write("d\n")
        ln.git("commit", "-qam", "feat: dirty pass")
        ln.write("dirt", "x\n")
        ln.record()
        (ln.r / "dirt").unlink()

    d = ln.on(h, dirty)
    edits, lines = ln.at(d, "feat: dirty pass")
    ln.setpr(*edits, **lines)
    r = ln.ask(want=1)
    dirt = "it was recorded on a dirty tree (clean false): it proves nothing"
    want = f"(1 item), head {d[:12]}:\n  - {none(d, d)}{dirt}"
    assert want in r.err, f"a pass recorded on a dirty tree: {r.err}"


def usage_failures(s: Scratch) -> None:
    """Usage and execution failures name their fix."""
    ln = Lane(s)
    ln.setpr()
    for args, want in (
        (["7"], "name the lane's status file"),
        (["7", "--status", str(ln.t / "nope.json")], "not a readable status file"),
        (["0", "--status", STATUS], "positive integer"),
    ):
        r = ln.lane("merge-ask", *args, want=1)
        assert want in r.err, f"{args}: {r.err}"
    (s.gh.dir / "down").touch()
    r = ln.ask(want=1)
    assert re.search(r"error connecting.*gh auth status", r.err), r.err
    (s.gh.dir / "down").unlink()
    # a gh printing fewer fields than asked (the fake gh answers every field, as gh does)
    old = ln.t / "old-gh"
    old.mkdir()
    (old / "gh").write_text("#!/bin/sh\necho '{\"number\": 7}'\n")
    (old / "gh").chmod(0o755)
    r = ln.ask(want=1, env={"PATH": f"{old}:{s.env['PATH']}"})
    assert "lacks fields" in r.err, r.err


def help_alone(s: Scratch) -> None:
    """`merge-ask --help` and `-h` (issue #1497): exit 0, stdout merge-ask's own chunks of
    `octo-feather-lane --help`, its usage line then its section, each a piece of that help (no
    second copy); no gh call."""
    whole = s.run([L, "--help"], cwd=s.root, want=64).err
    for flag in ("--help", "-h"):
        out = s.run([L, "merge-ask", flag], cwd=s.root).out
        usage, mark, body = out.partition("`merge-ask` reads through `gh pr view --json`")
        assert usage.startswith("  octo-feather-lane merge-ask PR [--status FILE...]"), out
        assert usage.endswith("check the PR body's `## Merge ask` section; print it on pass\n"), out
        assert body.rstrip().endswith("is refused naming the criterion table."), out
        assert usage in whole, usage
        assert (mark + body).rstrip() in whole, body
    assert s.gh.log() == [], s.gh.log()


# --- a lane that builds no criterion (spec #lanes-one-head, #acceptance-merge-ask-no-criterion) ---


class Pr8:
    """PR #8: commit N off main, no qc commit, its full pass recorded and its clear verdict. Its
    lane's PR #7 holds no comment: PR #8's is the one a verdict updates."""

    def __init__(self, s: Scratch) -> None:
        ln = self.ln = Lane(s, pr8=True)
        self.n, self.url = ln.heads["n"], ln.heads["url8"]
        self.keep: dict[str, Any] = ln.pr(8)

    @staticmethod
    def build(ln: Lane, b: str) -> dict[str, str]:
        """PR #8 in the lane LN being built: N off B, its pass recorded, its verdict posted."""

        def fix() -> None:
            ln.line(2, "two")
            ln.git("commit", "-qam", "fix: a rule")
            ln.record()

        p = Pr8.__new__(Pr8)
        p.ln, p.n, p.url, p.keep = ln, ln.on(b, fix), "", {"comments": []}
        p.put(p.n, p.body())
        report = ln.file("report8", ranged(REPORT, b, p.n))
        return {"n": p.n, "url8": ln.lane("verdict", "8", p.n, report).out}

    def body(self, **o: str) -> str:
        """Its section, a line overridden by each of O: parent head judged table built failed."""
        return (
            f"{o.get('parent', 'Closes #6')}\n\n## Merge ask\n\n"
            f"Head: {o.get('head', self.n[:12])}\nChecks: check, ci/x pass\n"
            f"{o.get('judged', '')}\n{o.get('table', '')}\n"
            f"Review verdict: {self.url}\nBuilt: {o.get('built', 'none')}\n"
            f"{o.get('failed', 'Failed: none')}\n"
        )

    def put(self, head: str, body: str, *edits: Edit, subject: str = "") -> None:
        """PR #8 at HEAD (with SUBJECT: a commit of it after N) with BODY, EDITS applied."""
        d = copy.deepcopy(self.keep)
        commits = [{"oid": self.n, "messageHeadline": "fix: a rule", "messageBody": ""}]
        if subject:
            commits.append({"oid": head, "messageHeadline": subject, "messageBody": ""})
        d.update(number=8, baseRefName="main", headRefName="gh6", headRefOid=head, body=body)
        d.update(statusCheckRollup=copy.deepcopy(CHECK_OK), commits=commits)
        for e in edits:
            e(d)
        self.ln.s.gh.put(8, d)

    def ask(self, *extra: str, want: int = 0) -> Ran:
        return self.ln.lane("merge-ask", "8", *extra, want=want)


def no_criterion_lane(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-ask-no-criterion: a lane building no criterion passes on
    head, checks, parent line and the review verdict alone, --status optional, showing its head,
    checks passing and review verdict link, Built none and no criterion row (its rules:
    test_merge_ask.py, in-process, its judged head and full pass among them); a failing check, a
    stale head, a verdict on another head, and a qc verdict (Failed) or a criterion flipped to
    built without a criterion table each refuse naming it."""
    p = Pr8(s)
    n = p.n
    p.put(n, p.body())
    for args in ([], ["--status", STATUS]):
        out = p.ask(*args).out.splitlines()
        assert out[0] == "## Merge ask", (args, out)
        assert "Built: none" in out, (args, out)
    p.put(n, p.body(), FAILURE)
    assert "Checks: failing" in p.ask(want=1).err
    p.put(n, p.body())
    out = p.ask().out.splitlines()
    for want in (f"Head: {n[:12]}", "Checks: check, ci/x pass", f"Review verdict: {p.url}"):
        assert want in out, (want, out)
    assert not [x for x in out if x.startswith("|")], out
    p.put(n, p.body(head=OTHER[:12]))
    stale = f"Head: names {OTHER[:12]}, the PR's head is {n[:12]} (stale)"
    assert stale in p.ask(want=1).err
    p.put(n, p.body(), verdict_says(f"Head: {n}", f"Head: {OTHER}"))
    assert f"Review verdict: the comment names head {OTHER}, not " in p.ask(want=1).err
    table = "criterion table: missing; add `| criterion | qc verdict | judged | evidence |`"
    for o in ({"built": "demo#acceptance-a"}, {"failed": "Failed:\n- acceptance-c: #9"}):
        p.put(n, p.body(**o))
        assert table in p.ask("--status", STATUS, want=1).err, o


def many_commits(s: Scratch) -> None:
    """More than 100 commits: `gh pr view --json commits` lists at most 100, so the PR's commits
    are read from git (BASE..head): PR #8's head NL, the 101st commit off main, listed only to 100
    as GitHub does; verdict accepts NL and merge-ask passes on it."""
    p = Pr8(s)
    ln = p.ln

    def many() -> None:
        for i in range(1, 102):
            ln.write("many.txt", f"{i}\n")
            ln.commit(f"chore: step {i}")
        ln.record()

    nl = ln.on(ln.b, many)
    cap = ln.git("rev-list", "--reverse", f"{ln.b}..{nl}").splitlines()[:100]
    listed = [{"oid": c, "messageHeadline": "chore", "messageBody": ""} for c in cap]
    p.put(nl, p.body(head=nl[:12]), lambda d: d.update(commits=listed))
    oids = [c["oid"] for c in ln.pr(8)["commits"]]
    assert len(oids) == 100, "the 101-commit PR does not list 100"
    assert nl not in oids, "the 101-commit PR lists its head"
    r = ln.lane("verdict", "8", nl, ln.file("report-nl", ranged(REPORT, ln.b, nl)))
    assert f"(clear, head {nl[:12]})" in r.err, r.err
    assert first(p.ask()) == "## Merge ask"


def fields(s: Scratch) -> None:
    """fields: a label of words one space apart is a field (Prior art: code-review step 4,
    Report fields); two spaces is not."""
    p = s.root / "fields"
    p.write_text("Checks: none\nPrior art: PyYAML 6.0.2 | license: MIT\nPrior  art: x\n")
    f = json.loads(s.run([L, "fields", str(p)]).out)["fields"]
    assert f == {"Prior art": ["PyYAML 6.0.2 | license: MIT"]}, f


if __name__ == "__main__":
    main(
        verdict_posts,
        verdict_reader_scope,
        verdict_refusals,
        verdict_write_fails,
        offline_gh,
        merge_ask_passes,
        single_gaps,
        no_ci,
        ci_status_only,
        ci_status_chain,
        current_head_checks,
        current_head_identity,
        full_pass,
        usage_failures,
        help_alone,
        no_criterion_lane,
        many_commits,
        fields,
    )
