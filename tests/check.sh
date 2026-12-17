#!/bin/sh
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
source_dir="$repo/integrations/t3/archive-guard"
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
unset CODEX_HOME CLAUDE_CONFIG_DIR OPENCODE_CONFIG_DIR XDG_CONFIG_HOME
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
mkdir -p "$HOME/.codex/skills" "$HOME/.claude/skills"
ln -s "$repo/skills/agent-rules" "$HOME/.codex/skills/agent-rules"
ln -s "$repo/skills/agent-rules" "$HOME/.claude/skills/agent-rules"
ln -s "$repo/skills/agent-rules/scripts/agent-log" "$bin/agent-log"
printf 'keep\n' > "$HOME/.claude/skills/task-handoff"
if sh "$repo/install.sh" 2>/dev/null; then exit 1; fi
test ! -e "$HOME/.codex/skills/task-handoff"
test "$(cat "$HOME/.claude/skills/task-handoff")" = keep
rm "$HOME/.claude/skills/task-handoff"
for attempt in 1 2; do
    sh "$repo/install.sh"
    sh "$source_dir/install-guard.sh"
done
for target in .claude .codex; do
    test "$HOME/$target/skills/agent-rules/SKILL.md" -ef "$repo/skills/agent-rules/SKILL.md"
    for skill in "$repo"/plugins/agent-rules/skills/*; do
        test "$HOME/$target/skills/${skill##*/}/SKILL.md" -ef "$skill/SKILL.md"
    done
done
test ! -e "$HOME/.config/opencode"
sh "$repo/install.sh" --opencode
test "$HOME/.config/opencode/skills/session-recovery/SKILL.md" -ef "$repo/plugins/agent-rules/skills/session-recovery/SKILL.md"
sh "$repo/install.sh" --opencode --uninstall
test -z "$(ls -A "$HOME/.config/opencode/skills")"
legacy="$HOME/.config/opencode/skills/agent-rules"
ln -s "$repo/skills/agent-rules" "$legacy"
sh "$repo/install.sh" --opencode
sh "$repo/install.sh" --uninstall --opencode
test "$(readlink "$legacy")" = "$repo/skills/agent-rules"

export XDG_CONFIG_HOME="$fixture/xdg config"
sh "$repo/install.sh" --opencode
test -L "$XDG_CONFIG_HOME/opencode/skills/session-recovery"
export OPENCODE_CONFIG_DIR="$fixture/opencode config"
opencode_skills="$OPENCODE_CONFIG_DIR/skills"
mkdir -p "$opencode_skills"
printf 'keep\n' > "$opencode_skills/task-handoff"
if sh "$repo/install.sh" --opencode 2>/dev/null; then exit 1; fi
test ! -e "$opencode_skills/command-output"
test "$(cat "$opencode_skills/task-handoff")" = keep
rm "$opencode_skills/task-handoff"
printf '%s\n' --- 'name: task-handoff' 'description: Personal handoff' --- 'keep' > "$opencode_skills/task-handoff.md"
if sh "$repo/install.sh" --opencode 2>/dev/null; then exit 1; fi
test ! -e "$opencode_skills/command-output"
test ! -e "$opencode_skills/task-handoff"
grep -qx keep "$opencode_skills/task-handoff.md"
rm "$opencode_skills/task-handoff.md"
for attempt in 1 2; do
    sh "$repo/install.sh" --opencode
done
for skill in "$repo"/plugins/agent-rules/skills/*; do
    test "$opencode_skills/${skill##*/}/SKILL.md" -ef "$skill/SKILL.md"
done
rm "$opencode_skills/task-handoff"
ln -s "$fixture/foreign-checkout/task-handoff" "$opencode_skills/task-handoff"
sh "$repo/install.sh" --uninstall --opencode
sh "$repo/install.sh" --opencode --uninstall
test "$(ls -A "$opencode_skills")" = task-handoff
test "$(readlink "$opencode_skills/task-handoff")" = "$fixture/foreign-checkout/task-handoff"
test -L "$HOME/.codex/skills/session-recovery"
test -L "$HOME/.claude/skills/session-recovery"
test -L "$XDG_CONFIG_HOME/opencode/skills/session-recovery"
unset OPENCODE_CONFIG_DIR XDG_CONFIG_HOME
grep -Fq 'opencode service restart' "$repo/README.md"
grep -Fq 'opencode --server <url> --session <id>' "$repo/plugins/agent-rules/skills/session-recovery/SKILL.md"
grep -Fq -- '--server' "$repo/plugins/agent-rules/skills/task-handoff/SKILL.md"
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

PATH="$bin:$PATH"
backup="$packages/releases/updated/codex-path/rg.vendor"
mv "$backup" "$fixture/saved-rg"
if sh "$source_dir/install-guard.sh" --uninstall 2>/dev/null; then exit 1; fi
test -L "$packages/releases/first/codex-path/rg"
test -L "$bin/rg"
mv "$fixture/saved-rg" "$backup"
mkdir -p "$packages/releases/foreign/codex-path"
ln -s /usr/bin/rg "$packages/releases/foreign/codex-path/rg"
sh "$source_dir/install-guard.sh" --uninstall
test -L "$packages/releases/foreign/codex-path/rg"
sh "$source_dir/install-guard.sh" --uninstall
test ! -L "$bin/rg"
test ! -L "$bin/grep"
for release in first updated; do
    bundled="$packages/releases/$release/codex-path"
    test ! -L "$bundled/rg"
    test ! -e "$bundled/rg.vendor"
    cmp "$bundled/rg" /usr/bin/rg
done
sh "$repo/install.sh" --uninstall
for target in .claude .codex; do
    test -z "$(ls -A "$HOME/$target/skills")"
done

status=0
XDG_STATE_HOME="$HOME/state" agent-log sh -c 'echo diagnostic; exit 7' > "$HOME/report" || status=$?
test "$status" = 7
grep -qx diagnostic "$HOME/report"
log=$(sed -n 's/^Exit 7 · Log //p' "$HOME/report")
test "$(cat "$log")" = diagnostic
test "$(stat -c %a "$log")" = 600

rules="$repo/scripts/agents_block.py"
printf '%s\r\n' '# Project rules' > "$HOME/AGENTS.md"
ln -s "$HOME/AGENTS.md" "$HOME/CLAUDE.md"
python3 "$rules" sync "$HOME/CLAUDE.md"
printf '%s\r\n' 'Keep this project rule.' >> "$HOME/AGENTS.md"
cp "$HOME/AGENTS.md" "$HOME/expected"
python3 "$rules" sync "$HOME/AGENTS.md"
cmp "$HOME/expected" "$HOME/AGENTS.md"
python3 "$rules" check "$HOME/CLAUDE.md"
test -L "$HOME/CLAUDE.md"
sed -i 's/Scope transcript/Scan transcript/' "$HOME/AGENTS.md"
if python3 "$rules" check "$HOME/AGENTS.md"; then exit 1; fi
python3 "$rules" sync "$HOME/AGENTS.md"
cmp "$HOME/expected" "$HOME/AGENTS.md"
printf '%s\n' '<!-- agent-rules:start -->' >> "$HOME/AGENTS.md"
cp "$HOME/AGENTS.md" "$HOME/expected"
if python3 "$rules" sync "$HOME/AGENTS.md"; then exit 1; fi
cmp "$HOME/expected" "$HOME/AGENTS.md"

echo "Install, removal, logging, shared rules and archive guards passed"
