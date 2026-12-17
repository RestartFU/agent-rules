# Agent Rules

Six skills for Claude Code, Codex, and OpenCode that help coding agents recover interrupted work, manage context and logs, and avoid repeated work. Install them through the Claude Code or Codex marketplace, or link the skills from a checkout.

The plugin contains only guidance. The log helper and T3 archive guard have separate, opt-in installs.

## Install

The GitHub marketplace requires access to this repository while it is private. From a checkout, pass its absolute path to either marketplace add command to test local changes.

### Claude Code

```sh
claude plugin marketplace add RestartFU/agent-rules
claude plugin install agent-rules@restartfu
```

### Codex

```sh
codex plugin marketplace add RestartFU/agent-rules
codex plugin add agent-rules@restartfu
```

If your Codex build exposes installation through the Plugins Directory, select **Agent Rules** from the **restartfu** marketplace there. Start a new session after installing. See the host documentation for [Claude Code marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) and [Codex plugin packaging](https://developers.openai.com/plugins/build/plugins).

### Standalone skills

On Linux or macOS, clone the repo to a permanent directory and run the installer from its root.

```sh
git clone https://github.com/RestartFU/agent-rules.git
cd agent-rules
./install.sh
```

The installer links the six skills into the default Claude Code and Codex skill directories, honoring `CLAUDE_CONFIG_DIR` and `CODEX_HOME` when set. Run `./install.sh --uninstall` to remove links owned by this checkout. See [upgrades and removal](docs/upgrades.md) for the previous single-skill install and marketplace removal.

### OpenCode

From a permanent checkout on Linux or macOS, run the installer with the OpenCode option.

```sh
./install.sh --opencode
```

The installer links the six skills into `~/.config/opencode/skills` by default. It uses `$OPENCODE_CONFIG_DIR/skills` when set, or `$XDG_CONFIG_HOME/opencode/skills` if only the XDG override is set. Export the override before running both the installer and OpenCode.

OpenCode V2 reuses its background server across sessions. If you changed config directories while it was running, run `opencode service restart` from the shell with the new settings when it’s safe to interrupt the service. For a separate server selected with `--server`, install the skills on that host and start the server with the same settings.

Open a new session and try “@session-recovery Find the last reviewed commit for this worktree.” If the skill does not appear, check your shell’s config path with `opencode debug paths` and check skill permissions. See the [OpenCode skills documentation](https://opencode.ai/docs/skills/).

OpenCode also discovers skills linked into `~/.claude/skills` by the standalone installer. If those skills are already available, you can use them directly. See [upgrades and removal](docs/upgrades.md) to remove the native OpenCode links.

## Skills

| Skill | Use it to |
| --- | --- |
| [Session Recovery](plugins/agent-rules/skills/session-recovery/SKILL.md) | Find where an interrupted task or review stopped and check which commit the evidence covers. |
| [Context Management](plugins/agent-rules/skills/context-management/SKILL.md) | Keep decisions and verified results available through a long session or compaction. |
| [Command Output](plugins/agent-rules/skills/command-output/SKILL.md) | Keep complete command logs with a short diagnostic and the original exit status. |
| [Resource Awareness](plugins/agent-rules/skills/resource-awareness/SKILL.md) | Scope searches, reuse verified checks, and identify duplicate jobs. |
| [Task Handoff](plugins/agent-rules/skills/task-handoff/SKILL.md) | Pass on the exact checkout, evidence, blocker, and next action. |
| [Scheduled Checks](plugins/agent-rules/skills/scheduled-checks/SKILL.md) | Check status without a model and start triage when intervention is needed. |

Try “Use Session Recovery to find the last reviewed commit for this worktree and tell me what still needs verification.”

## Command-line utility

Run noisy builds, tests, or CI commands through [`agent-log`](scripts/agent-log). It stores full output in a private log file and prints the exit code and path, plus a short diagnostic excerpt on failure.

```sh
install -d "$HOME/.local/bin"
ln -s "$PWD/scripts/agent-log" "$HOME/.local/bin/agent-log"
agent-log cargo test
```

Put `~/.local/bin` on your PATH. Logs go under `${XDG_STATE_HOME:-$HOME/.local/state}/agent-logs`. Remove the symlink to uninstall the helper.

## Optional integrations

Copy the [shared rules](docs/shared-rules.md) into an existing `AGENTS.md` or `CLAUDE.md`. This makes the short rules available even in sessions without the skills. OpenCode reads project `AGENTS.md` and can also use a global `AGENTS.md` in its config directory. For a repository shared by multiple agents, keep a single managed block in the project file. Use `check` for drift detection and `status` to inspect copies. See [OpenCode instructions](https://opencode.ai/docs/instructions/).

```sh
python3 scripts/agents_block.py sync /path/to/your/repo/AGENTS.md
python3 scripts/agents_block.py check /path/to/your/repo/AGENTS.md
```

To refresh those copies on a schedule, use the [block sync action](docs/block-sync.md).

On Linux hosts running T3, the [archive guard](integrations/t3/README.md) intercepts common broad transcript searches. Its instructions cover install, updates, and restoring bundled Codex binaries.

## Verify and contribute

Run `python3 scripts/validate.py` to check the package, then `sh tests/check.sh` on Linux for the integration suite. The suite requires Python 3.9+, GNU coreutils, and `rg` at `/usr/bin/rg`.

See the [evaluation fixtures and measured results](evals/README.md), [contribution guidelines](CONTRIBUTING.md), and [changelog](CHANGELOG.md).

## License

[MIT](LICENSE).
