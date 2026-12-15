#!/bin/sh
set -eu

skill=$(CDPATH= cd -- "$(dirname -- "$0")/skills/agent-rules" && pwd -P)
set -- "${CODEX_HOME:-$HOME/.codex}/skills/agent-rules" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/agent-rules"

for destination do
    if [ -e "$destination" ] || [ -L "$destination" ]; then
        if [ ! -L "$destination" ] || [ ! "$destination" -ef "$skill" ]; then
            echo "Existing skill at $destination. Left it unchanged." >&2
            exit 1
        fi
    fi
done
for destination do
    mkdir -p "$(dirname "$destination")"
    if [ ! -L "$destination" ]; then
        ln -sT "$skill" "$destination"
    fi
    printf 'Skill linked at %s\n' "$destination"
done
