"""`octo-feather-qc --covers` on commits of an installed TypeScript-template target (its rule: the
script's --help; review of #1526): a commit's checkout lacks the ignored node_modules, so the
contract's own setup prepares it before its tests are collected.

typescript: the template repo, packages installed, and a commit adding a Vitest test tagged
app#acceptance-new with no qc.toml entry: `--covers HEAD~1` reads the commit before it in a
checkout and this one in the worktree, and refuses naming the class and that criterion, never the
template's covered app#acceptance-hello-json."""

from __future__ import annotations

from testkit import Scratch, kit, main, pnpm_store
from testkit.template import Repo

TEST = """import { it } from "vitest";

it("is new", { tags: ["app#acceptance-new"] }, () => {});
"""


def typescript(s: Scratch) -> None:
    r = Repo(s, "typescript")
    s.env["npm_config_store_dir"] = pnpm_store()  # the kit's one store, never the scratch HOME's
    r.write("tests/new.test.ts", TEST)
    r.commit("a tagged test, no entry")
    refused = r.run(kit("octo-feather-qc"), "--covers", "HEAD~1", want=1, nopy=False)
    want = "octo-feather-qc: class qc-contract-missing: app#acceptance-new: a test carries it"
    assert want in refused.out, refused.out
    assert "app#acceptance-hello-json" not in refused.out, refused.out


if __name__ == "__main__":
    main(typescript)
