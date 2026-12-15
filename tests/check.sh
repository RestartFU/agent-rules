#!/bin/sh
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
source_dir="$repo/skills/agent-rules/scripts"
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
unset CODEX_HOME CLAUDE_CONFIG_DIR
export HOME="$fixture" T3CODE_THREAD_ID="fixture"
bin="$HOME/.local/bin"
guard="$HOME/.local/share/t3-archive-guard"
c="$HOME/.claude/projects"
d="$HOME/.codex/sessions"
mkdir -p "$bin" "$d/2026/12/15" "$HOME/worktree"
echo keep > "$bin/rg"
if sh "$source_dir/install-guard.sh" 2>/dev/null; then exit 1; fi
test "$(cat "$bin/rg")" = keep
test ! -e "$bin/grep"
rm "$bin/rg"
for attempt in 1 2; do
    sh "$repo/install.sh"
    sh "$source_dir/install-guard.sh"
done
for target in .claude .codex; do
    test "$HOME/$target/skills/agent-rules/SKILL.md" -ef "$repo/skills/agent-rules/SKILL.md"
done
export PATH="$bin:$PATH"
for name in a b c d e f; do
    mkdir -p "$c/$name/memory"
    echo needle > "$c/$name/log.jsonl"
    echo needle > "$c/$name/memory/note.md"
done
echo needle > "$d/2026/12/15/log.jsonl"
echo needle > "$HOME/worktree/code"
blocked() {
    result=0
    "$@" > "$HOME/out" 2>"$HOME/err" || result=$?
    if [ "$result" != 2 ] || ! /usr/bin/grep -q 'T3 skipped' "$HOME/err" || [ -s "$HOME/out" ]; then
        echo "unexpected result $result for $*" >&2
        cat "$HOME/err"; exit 1
    fi
}
cd "$HOME/worktree"
blocked grep -rlE "needle" "$c" "$d"
blocked grep -rl --include='*.jsonl' needle "$c/"
blocked grep -Rn -e needle "$d"
blocked grep -l needle "$c"/*/*.jsonl
for day in 11 12 13 14; do
    mkdir -p "$d/2026/12/$day"
    echo needle > "$d/2026/12/$day/log.jsonl"
done
blocked rg needle "$d"/2026/12/*/log.jsonl
rg -ql needle "$d"/2026/12/1[2-5]/log.jsonl
blocked grep -r needle "$HOME"
blocked grep --recursive needle "$HOME/.codex"
blocked rg needle "$d"
blocked rg --hidden -g '*.jsonl' needle "$c"
grep -rq needle .
grep -rl needle "$c/a" | /usr/bin/grep -q 'a/log.jsonl'
grep -ql needle "$d/2026/12/15/log.jsonl"
grep -ql needle "$c"/*/memory/note.md
printf '%s\n' "$c" | grep -Fq "$c"
unset T3CODE_THREAD_ID
grep -rq needle "$c"
export T3CODE_THREAD_ID=fixture
cd "$c"
blocked grep -rl --include='*.jsonl' needle .
blocked grep -r needle
blocked rg needle
blocked grep -l needle */*.jsonl
grep -rq needle a
grep -Fq needle a/log.jsonl
if [ -x /usr/bin/rg ]; then
    rg -q needle a
    rg --version | head -1
fi
cd "$HOME/worktree"
packages="$HOME/.codex/packages/standalone"
for release in first updated; do
    bundled="$packages/releases/$release/codex-path"
    mkdir -p "$bundled"
    cp /usr/bin/rg "$bundled/rg"
    original=$(stat -c %i "$bundled/rg")
    ln -sfn "/container/home/.codex/packages/standalone/releases/$release" "$packages/current"
    sh "$source_dir/install-guard.sh"
    sh "$source_dir/install-guard.sh"
    test "$(stat -c %i "$bundled/rg.vendor")" = "$original"
    test "$bundled/rg" -ef "$guard/search"
    export PATH="$bundled:$PATH"
    test "$(command -v rg)" = "$bundled/rg"
    blocked rg -n needle "$d"
    blocked rg --hidden -g '*.jsonl' needle "$c"
    blocked rg -l needle "$c"/*/*.jsonl
    blocked "$bundled/rg" --files "$c"
    (cd "$c" && blocked rg needle .)
    rg -q needle .
    rg -q needle "$c/a"
    rg -q needle "$d/2026/12/15/log.jsonl"
    printf 'needle\n' | rg -q needle
    test "$(rg --version)" = "$("$bundled/rg.vendor" --version)"
    env -u T3CODE_THREAD_ID rg -q needle "$c"
done
echo "Archive guards, ordinary searches, non-T3 commands and Codex upgrades passed"
