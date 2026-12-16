---
# A box's role overlay for octo-feather (roles spec #role-overlay): one optional file per role, outside the kit's
# tracked source, merged over the committed role file agents/<role>.md at every launch through pi-role, in a pane or
# headless, so an edit here takes effect on the next launch, with no commit, merge or kit refresh. The role file stays
# the default; each launch says each value set here with this file's path.
#
# Put it in place for a role (from the kit install's root; <role> as the role file's name, e.g. implementer):
#   mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/octo-feather/agents"
#   cp role-overlay.template.md "${XDG_CONFIG_HOME:-$HOME/.config}/octo-feather/agents/<role>.md"
#
# Frontmatter only: nothing after the closing line. A line opening with # is a comment. Each key below is commented
# out, so a copy changes nothing until a line is uncommented; uncomment and edit only a key whose value differs from
# the role file's.

# model: the role's model, as the role file's model: key (provider/id).
# model: anthropic/claude-opus-5-5

# thinking: the role's thinking level, as the role file's thinking: key (a level Pi knows).
# thinking: high
---
