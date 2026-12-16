# Agent Rules

A shared [skill for Claude and Codex](skills/agent-rules/SKILL.md) for recovering interrupted T3 work without reading every conversation on the machine. It covers finding the right review, handling a timed-out search, and passing enough context to the next agent.

## Install the skill

On Linux, clone this repo somewhere permanent and run the installer from its root.

```sh
git clone git@github.com:RestartFU/agent-rules.git
cd agent-rules
./install.sh
```

The installer links the skill into `~/.codex/skills` and `~/.claude/skills`. It respects `CODEX_HOME` and `CLAUDE_CONFIG_DIR` and leaves conflicting entries alone. Pulling changes updates both links. Start a fresh session to pick up the skill.

Try “Use agent-rules to recover the review for this worktree. Find the last reviewed commit and tell me what remains.”

## Keep command logs out of agent context

The skill also covers [context and output practices](skills/agent-rules/references/context-and-output.md). Install the optional log helper in a directory on your PATH.

```sh
install -d ~/.local/bin
ln -s "$(pwd)/skills/agent-rules/scripts/agent-log" ~/.local/bin/agent-log
```

## Optional T3 search guard

The skill works on its own. To add command checks inside a Linux T3 environment, run the following in the T3 user's checkout.

```sh
sh skills/agent-rules/scripts/install-guard.sh
```

This requires GNU coreutils, Python 3.9+, grep and ripgrep in `/usr/bin`. Put `~/.local/bin` before `/usr/bin` on PATH. The installer copies the guard into `~/.local/share/t3-archive-guard` and links `grep` and `rg` into `~/.local/bin`. It preserves the active standalone Codex release's ripgrep as `rg.vendor` and puts the wrapper in its place. Re-run the installer after changing the guard code.

When `T3CODE_THREAD_ID` is set, the wrapper checks common recursive searches at the Claude and Codex archive roots and rejects bulk arguments covering more than four Claude projects or Codex dates combined. It skips Claude memory files when counting projects. A blocked command exits with status 2 and a message on stderr. Outside T3 the wrapper forwards commands directly.

The guard catches common command patterns. Scripts, direct file reads, unusual options and alternate binaries can bypass it. Keep transcript searches scoped even when the command runs successfully.

## Keep the guard after Codex updates

Re-run the guard installer after a standalone Codex update, or use the included systemd user units on a host where the T3 home is mounted at `~/t3pod/home`. The units watch that specific standalone package directory and reconnect the wrapper when the selected release changes.

Run these commands on the host, from a checkout of this repo, after installing the guard inside T3.

```sh
install -d ~/.local/share/t3-archive-guard ~/.config/systemd/user
install -m 600 skills/agent-rules/scripts/install-rg.py ~/.local/share/t3-archive-guard/
install -m 644 skills/agent-rules/assets/t3-archive-guard.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now t3-archive-guard.path t3-archive-guard.service
```

## Verify

Run `warmrack run --mem 1G -- sh tests/check.sh` from the repository root. The tests use a temporary home with synthetic transcripts and two simulated Codex releases. They check installation, ordinary searches, bulk rejection, non-T3 behavior, and preservation of the bundled binary.

## Remove

Remove only the two `agent-rules` skill links to uninstall the guidance. To remove enforcement, first disable the watcher on the host with `systemctl --user disable --now t3-archive-guard.path t3-archive-guard.service` if installed. In T3, for each standalone release whose `codex-path/rg` links to this guard, move its sibling `rg.vendor` back over that link. Remove the `~/.local/bin/grep` and `~/.local/bin/rg` links only if they point to the guard. Keep the guard files until all links have been removed.
