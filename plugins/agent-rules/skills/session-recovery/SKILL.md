---
name: session-recovery
description: Resume an interrupted coding task or review using a known worktree, commit, or session. Use when recovering previous decisions or locating the last verified result.
---

# Session Recovery

1. Identify the task from the thread link, worktree, branch, or last handoff. Read that thread or task record first if the host provides one.
2. In the relevant checkout, read `git status --short --branch`, `git rev-parse HEAD`, and `git rev-parse --absolute-git-dir`. Check task and review records for the commit they covered. Recheck affected outcomes if the head moved.
3. If evidence is still missing, locate a single project and session by identifier or date before reading transcript contents. Start at the end of that session's log or workflow journal and read only the relevant part. Claude Code commonly groups sessions under its config directory's `projects/`. Codex commonly groups sessions by date under `sessions/` in its home directory.
   - In OpenCode, use the session ID and original server from the handoff. For a custom V2 server, add `--server <url>` to the list and export commands. If the ID is missing, use `opencode session list --max-count 20 --format json` and match the worktree and task before opening a transcript.
   - Export only that session with `opencode session export <id>` in V2 or `opencode export <id>` in V1. Keep any export private and read only the relevant excerpt.
   - When asked to resume, confirm the ID exists on the original server first. If you cannot verify it, ask for the missing details. V2 can create a new session under an unknown ID. Use `opencode --server <url> --session <id>` for a custom V2 server or `opencode --session <id>` for the local default.
4. If a search timed out, check whether its process or job is still running before retrying. Stop a duplicate search you started and narrow the target.
5. Record the exact checkout, current commit, last verified result, and next action.

Keep transcript reads scoped to a known project, session, or date. If metadata and review records cannot identify the source, ask for the missing identifier before widening the search.
