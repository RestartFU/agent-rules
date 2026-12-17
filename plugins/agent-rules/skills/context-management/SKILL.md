---
name: context-management
description: Manage context on long coding tasks, prepare for compaction, and recover the facts needed to continue. Use when repeated exploration or large tool outputs take up context.
---

# Context Management

- Keep a short working record of the user goal, settled decisions, files in play, and remaining work. Update it after a decision or verification step changes the next action.
- Read the smallest source range that answers the current question. Keep long command output on disk and retain a path plus the relevant excerpt.
- Before compaction, record the worktree and commit, where uncommitted work lives, exact checks and results, and the next action. After compaction, confirm these against the checkout before rerunning work.
- In OpenCode, keep the session ID and any custom server address (without credentials) with that record so someone can reopen the same session after automatic compaction or an interruption.
- When evaluating a different compaction threshold, compare completed tasks with the same model and task inputs. Track total tokens, reopened files, and checks or decisions that had to be reconstructed.
