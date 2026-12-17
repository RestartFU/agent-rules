# T3 recovery and archive guard

In T3, start session recovery from the thread link or search by worktree, title, or branch. When you need a workflow journal, select a specific Claude project and session first. Journals typically live under `subagents/workflows/<workflow-id>/journal.jsonl` inside that session directory. In Codex, narrow to a session ID and date before reading JSONL content.

## Install the optional guard

On Linux in the T3 user's checkout, run the following. It requires GNU coreutils, Python 3.9+, grep, and ripgrep at their usual `/usr/bin` paths.

```sh
sh integrations/t3/archive-guard/install-guard.sh
```

Put `~/.local/bin` ahead of `/usr/bin` on PATH. The installer copies its files to `~/.local/share/t3-archive-guard` and adds `grep` and `rg` symlinks in `~/.local/bin`. If the default standalone Codex installation has an active release under `~/.codex/packages/standalone`, the installer also preserves its original `rg` as `rg.vendor` and puts the wrapper in its place.

With `T3CODE_THREAD_ID` set, the guard rejects common recursive searches at the default Claude and Codex transcript roots and commands targeting more than four Claude projects or Codex dates combined. Rejected commands exit with status 2. Outside T3 the wrapper forwards commands to the underlying tool. The guard is a convenience for interactive searches. Direct file reads and other binaries can bypass it.

## Keep the guard across Codex updates

Rerun the installer after a standalone Codex update, or set up the optional systemd watcher on the Linux host mounting the T3 user's home. Install the guard inside T3 first. The host and T3 guest need access to the same package directory and guard files.

Run these commands from the repo on the host with the T3 home mount as the path argument.

```sh
t3_home=/absolute/path/to/t3/home
watcher=$(systemd-escape --path --template=t3-archive-guard@.path "$t3_home")
refresh=${watcher%.path}.service
install -d "$HOME/.local/share/t3-archive-guard" "$HOME/.config/systemd/user"
install -m 600 integrations/t3/archive-guard/install-rg.py "$HOME/.local/share/t3-archive-guard/"
install -m 644 integrations/t3/archive-guard/t3-archive-guard@.* "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user start "$refresh"
systemctl --user enable --now "$watcher"
```

If the previous untemplated watcher is installed, disable it first with `systemctl --user disable --now t3-archive-guard.path t3-archive-guard.service`.

## Remove

Disable the watcher on the host first if installed. Use the same mount path and watcher name as at setup.

```sh
systemctl --user disable --now "$watcher"
systemctl --user stop "${watcher%.path}.service"
```

In T3, run `sh integrations/t3/archive-guard/install-guard.sh --uninstall`. It restores the bundled binary for each release pointing to this guard and removes the PATH wrappers belonging to it. A missing backup aborts restoration. Copied guard files are retained and can be removed after all wrapper links have been removed.
