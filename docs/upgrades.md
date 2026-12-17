# Upgrades and removal

## Previous standalone installs

Update the existing checkout in place to preserve the original skill and log helper symlinks. The old `agent-rules` skill remains available as a compatibility entry. Run `./install.sh` to link the six focused skills. This checks both host directories for name conflicts before linking.

For a marketplace install, remove this checkout's standalone skill links with `./install.sh --uninstall` so each skill appears once. This also removes the original `agent-rules` link when it points to this checkout. It preserves links owned by other checkouts and regular files.

## OpenCode updates and removal

Update the checkout in place to refresh the linked skills. Run `./install.sh --opencode --uninstall` from the same checkout with the same configuration directory to remove its OpenCode links. OpenCode may still discover the skills through a standalone Claude Code install in `~/.claude/skills`.

## Marketplace updates and removal

In Claude Code, run `claude plugin marketplace update restartfu`, then `claude plugin update agent-rules@restartfu`. To remove the plugin, run `claude plugin uninstall agent-rules@restartfu`.

In Codex CLI, run `codex plugin marketplace upgrade restartfu`. To remove the plugin, run `codex plugin remove agent-rules@restartfu`. Codex builds with the Plugins Directory also expose plugin management there. Start a new session after updating or removing a plugin.

The marketplace and standalone skill installers leave any copy of `agent-log` or the [T3 archive guard](../integrations/t3/README.md) in place. Remove the optional tools separately.
