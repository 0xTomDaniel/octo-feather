# role-overlay

Criteria:

- [roles#acceptance-overlay-applies](../../../../docs/specs/roles.spec.html#acceptance-overlay-applies)
- [roles#acceptance-overlay-show](../../../../docs/specs/roles.spec.html#acceptance-overlay-show)

Drive criterion: `roles#acceptance-overlay-show`

## Sub-features

- `applies` a launch (`pi-role --json`) with the box's implementer overlay setting thinking: the overlay's level, the role file's model, stderr naming the value and the overlay file.
- `show` `pi-role --show implementer` with that overlay: the merged role file on stdout, the overlay file on stderr.
- `show-parses` that print, as a role file, launched by `pi-role --json` with no overlay on the box.
- `show-none` `pi-role --show implementer` with no overlay: the role file itself, nothing said.

## How to get to it (user POV)

- Copy `role-overlay.template.md` to the role's overlay file and uncomment a key; then launch the role (`herdr-spawn --role <role>`, `pi-role agents/<role>.md -p`) or run `pi-role --show <role>`. What an overlay is, where it lives and what a launch does with it: [roles#role-overlay](../../../../docs/specs/roles.spec.html#role-overlay); the flags: `pi-role --help`.

## Driving it with verify-octo-feather

Preconditions:

- `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0; the kit's uv environment synced (`uv sync --locked`): pi-role checks an overlay with the kit's locked jsonschema (scripts/box_config.py).

Run: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive role-overlay` (or `run role-overlay`). Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/role-overlay/`. `XDG_CONFIG_HOME` (where the overlay lives) and `XDG_CACHE_HOME` (where `--json` writes the role body) are under the run state. `PI_CODING_AGENT_DIR` is a scratch one and the kit's probe stub `tests/fixtures/pi-probe` is first on PATH: each `--json` launch's reach proof (`pi-role --help`, Reach proof) is made and kept there, no model called, never the box's.

- **Applies** (`applies`). The scratch `XDG_CONFIG_HOME`'s `octo-feather/agents/implementer.md` sets `thinking` to a level other than the role file's. Run `pi-role --json <kit>/agents/implementer.md`. Observe exit 0, `--thinking` the overlay's, `--model` the role file's, stderr `thinking <level> from role overlay <file>`.
- **Show** (`show`). Same box. Run `pi-role --show implementer`. Observe exit 0; stdout's frontmatter with the overlay's `thinking` and the role file's `model`, everything after it the role file's byte for byte, no overlay named; stderr naming the value and the overlay file.
- **The print is a role file** (`show-parses`). The show's stdout written as `agents/implementer.md` of a scratch kit (`.agents`, `extensions`, `web-mcp.json` linked to this kit), `XDG_CONFIG_HOME` an empty scratch dir. Run `pi-role --json <scratch kit>/agents/implementer.md`. Observe exit 0, the overlay's `--thinking`, the role file's `--model`, the `--append-system-prompt` file holding the role file's body, stderr naming no role overlay.
- **No overlay** (`show-none`). Same empty `XDG_CONFIG_HOME`. Run `pi-role --show implementer`. Observe exit 0, stdout the role file byte for byte, stderr empty.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- Offline and no model turn: a pass proves the launch Pi is given and the printed document, not that Pi ran at that level. That the first model request carries the overlay's level, in a tab and headless, is proven by `tests/gate/kit/role_overlay.py` (applies).
- `--show` takes a role name, not a path (`pi-role --help`, --show).
