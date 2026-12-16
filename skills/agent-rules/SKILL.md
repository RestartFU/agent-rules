---
name: agent-rules
description: Recover a T3 thread, interrupted review, Claude workflow, or Codex session without scanning conversation archives. Use before searching past agent transcripts or handing off an interrupted review, and when a T3 search is blocked or times out.
---

# Recover agent work on a shared machine

A recursive search over many private transcripts can saturate a shared disk. Several agents doing this together once stalled T3 for 29 seconds. Keep the search tied to the work you need.

1. Start with the T3 thread. If you have its ID, read that thread. Otherwise look up its title, branch, or worktree. Check the latest handoff for a session or workflow ID.
2. From the relevant checkout, run `git rev-parse --absolute-git-dir` and `git rev-parse HEAD`. Look for review records in that worktree's Git directory. Check which commit the evidence covers before resuming.
3. If you still need a transcript, narrow by file or directory name before reading content. For Claude, select the worktree directory under `~/.claude/projects`. A workflow journal is typically at `<project>/<session>/subagents/workflows/<workflow-id>/journal.jsonl`. For Codex, use the session ID and date under `~/.codex/sessions/YYYY/MM/DD/`. Start with the tail of the matching file.
4. If a command timed out, check its task ID. Stop your own redundant background search if it is still running. Avoid launching another copy.
5. Hand off the worktree, commit, thread link, known session or workflow ID, and the next unfinished step. Include a path to the specific evidence when useful.

Never search all of `~/.claude/projects` or `~/.codex/sessions` for transcript contents. This includes shell globs, scripts, `find` piped to `xargs`, and splitting a bulk scan into batches. If you lack a reliable identifier, request the missing detail after checking the thread and worktree metadata.

## When a search is blocked

The optional T3 guard rejects common recursive searches at archive roots and bulk commands spanning more than four Claude project directories or Codex dates combined. A guard refusal prints “T3 skipped a broad transcript search” and exits with status 2. Narrow the target and retry. Ordinary source searches and reading a named memory file can proceed normally.

Loading this skill only supplies guidance. Run `scripts/install-guard.sh` only when asked to install or update enforcement. It installs the T3 wrappers and connects standalone Codex's bundled ripgrep. The optional systemd files in `assets/` are specific to a host with a T3 home mounted at `~/t3pod/home`.

## Control context and command output

Read [Control context growth](references/context-and-output.md) when reducing token use or designing scheduled checks. Keep verbose logs on disk and give agents the exact result and relevant excerpt.
