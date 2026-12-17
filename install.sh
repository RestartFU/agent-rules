#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
action=install
hosts=default
for option do
    case "$option:$action:$hosts" in
        --uninstall:install:*) action=uninstall ;;
        --opencode:*:default) hosts=opencode ;;
        *) printf 'Usage: %s [--opencode] [--uninstall]\n' "$0" >&2; exit 2 ;;
    esac
done

install_into() {
    operation=$1
    directory=$2
    set -- "$root"/plugins/agent-rules/skills/*
    if [ "$hosts" = default ] && [ "$operation" = uninstall ]; then
        set -- "$@" "$root/skills/agent-rules"
    fi
    for source do
        destination="$directory/${source##*/}"
        if [ "$operation" = check ]; then
            if [ "$hosts" = opencode ] && [ -f "$destination.md" ]; then
                printf 'Existing skill at %s.md. Left it unchanged.\n' "$destination" >&2
                exit 1
            fi
            if [ -e "$destination" ] || [ -L "$destination" ]; then
                if [ ! -L "$destination" ] || [ "$(readlink "$destination")" != "$source" ]; then
                    printf 'Existing skill at %s. Left it unchanged.\n' "$destination" >&2
                    exit 1
                fi
            fi
        elif [ "$operation" = uninstall ]; then
            if [ -L "$destination" ] && [ "$(readlink "$destination")" = "$source" ]; then
                rm -- "$destination"
                printf 'Removed %s\n' "$destination"
            fi
        elif [ ! -L "$destination" ]; then
            ln -s "$source" "$destination"
            printf 'Skill linked at %s\n' "$destination"
        fi
    done
}

if [ "$hosts" = opencode ]; then
    set -- "${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}/skills"
else
    set -- "${CODEX_HOME:-$HOME/.codex}/skills" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
fi
if [ "$action" = install ]; then
    for directory do
        install_into check "$directory"
    done
    mkdir -p -- "$@"
fi
for directory do
    install_into "$action" "$directory"
done
