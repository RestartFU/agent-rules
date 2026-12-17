#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
case "${1-}" in
    "") action=install ;;
    --uninstall) action=uninstall ;;
    *) printf 'Usage: %s [--uninstall]\n' "$0" >&2; exit 2 ;;
esac
test "$#" -le 1 || exit 2

install_into() {
    operation=$1
    directory=$2
    for source in "$root"/plugins/agent-rules/skills/* "$root/skills/agent-rules"; do
        destination="$directory/${source##*/}"
        if [ "$operation" = check ]; then
            if [ "$source" = "$root/skills/agent-rules" ]; then
                continue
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
        elif [ "$source" != "$root/skills/agent-rules" ] && [ ! -L "$destination" ]; then
            ln -s "$source" "$destination"
            printf 'Skill linked at %s\n' "$destination"
        fi
    done
}

codex_skills="${CODEX_HOME:-$HOME/.codex}/skills"
claude_skills="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
if [ "$action" = install ]; then
    install_into check "$codex_skills"
    install_into check "$claude_skills"
    mkdir -p "$codex_skills" "$claude_skills"
fi
install_into "$action" "$codex_skills"
install_into "$action" "$claude_skills"
