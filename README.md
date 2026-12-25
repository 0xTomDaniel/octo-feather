# octo-feather

Lightweight agentic dev kit: Pi agents in Herdr, one director, spec first, airtight validation gate. See AGENTS.md, docs/adr/, docs/specs/index.spec.html.

## Bootstrap a box

What a box needs and why (host, toolchain, models, review service): docs/specs/remote.spec.html. As your own user, bash, no secret on any command line:

```sh
git clone https://github.com/0xTomDaniel/octo-feather.git ~/src/octo-feather   # the live kit install: it stays on main
cd ~/src/octo-feather
curl -fsSL https://mise.run | MISE_VERSION="v$(cat mise-version)" sh   # mise at its pin, checksum verified, into ~/.local/bin
echo 'export PATH="$HOME/.local/bin:$PATH"; eval "$(~/.local/bin/mise activate bash --shims)"' >> ~/.bashrc
. ~/.bashrc                    # mise's shims first on PATH, here and in every pane
mkdir -p ~/.local/bin && ln -sfn "$PWD/scripts/octo-feather-inbox" ~/.local/bin/octo-feather-inbox   # your inbox command in your own login shell, where you answer asks (just install-check proves it)
scripts/octo-feather-mise-install   # node, pnpm, uv, just, shellcheck, scc at mise.lock: only the kit's tools, never your global mise tools
uv python install --no-bin     # the gate's Python at .python-version (--no-bin: nothing in ~/.local/bin)
gh auth login && gh auth setup-git   # GitHub sign-in (interactive); git fetches private pins through gh
scripts/pi-role --set-identity "Your Name" you@example.com   # the factory commit identity: every role launch applies it, none starts a committing role without it (pi-role --help)
just vendored-fetch            # offline caches the gate reads: vendored skills at their Skillfile pins,
uv sync --locked               # the gate's Python packages, then each eval fixture's and the Python template's:
v="$(mktemp -d)"; for l in evals/fixtures/*/uv.lock templates/python/uv.lock; do UV_PROJECT_ENVIRONMENT="$v" uv sync --locked --quiet --project "${l%/uv.lock}"; done; rm -rf "$v"
pnpm fetch --frozen-lockfile --dir templates/typescript   # the TypeScript template's packages (CI fetches the same: .github/workflows/check.yml)
just install-check             # run each fix it prints, then rerun, until it exits 0
just install-check-models      # one short call per role model through Pi (the model key is Pi's config)
GATE_WORKERS=1 just check      # one full gate run, green
just start                     # director in Herdr workspace `director`
```

## Daily

```sh
just check                # the gate
just test -k NAME         # a few of its items (pytest arguments: --lf reruns the last failures)
just start [DIR]          # director in Herdr workspace `director`
just supervise TICKET [WORKTREE]  # supervisor for TICKET (12, ENG-123) in the workspace named by its lane key (gh12, eng-123), tab `supervisor`
```

Derived in part from octo-lite (Sebastian Varela, Apache-2.0); see NOTICE.
