#!/bin/sh
set -eu

source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
guard="$HOME/.local/share/t3-archive-guard"
bin="$HOME/.local/bin"
case "${1-}" in
    --uninstall)
        /usr/bin/python3 -IS "$source_dir/install-rg.py" "$HOME" --uninstall
        for link in "$bin/grep" "$bin/rg"; do
            if [ -L "$link" ] && [ "$(readlink "$link")" = "$guard/search" ]; then
                rm -- "$link"
            fi
        done
        printf 'Guard links removed. Copied files are retained at %s.\n' "$guard"
        exit 0
        ;;
    "") ;;
    *) printf 'Usage: %s [--uninstall]\n' "$0" >&2; exit 2 ;;
esac
for executable in /usr/bin/grep /usr/bin/rg /usr/bin/python3; do
    if [ ! -x "$executable" ]; then
        echo "Required executable missing at $executable" >&2
        exit 1
    fi
done
for link in "$bin/grep" "$bin/rg"; do
    if [ -e "$link" ] || [ -L "$link" ]; then
        if [ ! -L "$link" ] || [ "$(readlink "$link")" != "$guard/search" ]; then
            echo "Existing command at $link. Left it unchanged." >&2
            exit 1
        fi
    fi
done

mkdir -p "$bin" "$guard"
stage=$(mktemp -d "$guard/.install.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
install -m 755 "$source_dir/search" "$stage/"
install -m 600 "$source_dir/search.py" "$source_dir/install-rg.py" "$stage/"
for file in search.py search install-rg.py; do
    mv -Tf "$stage/$file" "$guard/$file"
done
for link in "$bin/grep" "$bin/rg"; do
    if [ ! -L "$link" ]; then
        ln -sT "$guard/search" "$link"
    fi
done
/usr/bin/python3 -IS "$guard/install-rg.py" "$HOME"
printf 'Guard installed. Make sure %s precedes /usr/bin on PATH.\n' "$bin"
