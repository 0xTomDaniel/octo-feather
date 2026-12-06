"""`octo-feather-qc --covers` on commits of an installed TypeScript-template target (its rule: the
script's --help; review of #1526): a commit's checkout lacks the ignored node_modules, so the
contract's own setup prepares it before its tests are collected.

typescript: the template repo, packages installed, committed: `--covers HEAD` passes as `--covers`
on the worktree does; a commit adding a Vitest test tagged app#acceptance-new, no qc.toml entry:
`--covers HEAD~1 HEAD` refuses naming the class and the criterion."""

from __future__ import annotations

from testkit import Scratch, kit, main, pnpm_store
from testkit.template import Repo

PASSED = "has a covered path in qc.toml"
TEST = """import { it } from "vitest";

it("is new", { tags: ["app#acceptance-new"] }, () => {});
"""


def typescript(s: Scratch) -> None:
    r = Repo(s, "typescript")
    s.env["npm_config_store_dir"] = pnpm_store()  # the kit's one store, never the scratch HOME's
    here = r.run(kit("octo-feather-qc"), "--covers", nopy=False)
    assert PASSED in here.out, here.out
    at = r.run(kit("octo-feather-qc"), "--covers", "HEAD", nopy=False)
    assert PASSED in at.out, at.out
    r.write("tests/new.test.ts", TEST)
    r.commit("a tagged test, no entry")
    refused = r.run(kit("octo-feather-qc"), "--covers", "HEAD~1", "HEAD", want=1, nopy=False)
    want = "octo-feather-qc: class qc-contract-missing: app#acceptance-new: a test carries it"
    assert want in refused.out, refused.out


if __name__ == "__main__":
    main(typescript)
