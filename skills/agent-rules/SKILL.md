---
name: agent-rules
description: Recover an interrupted Claude Code, Codex, or T3 session using a known worktree, review record, or session ID. Compatibility entry for existing standalone installs.
---

# Recover agent work

Follow [Session Recovery](../../plugins/agent-rules/skills/session-recovery/SKILL.md). When handing off, use [Task Handoff](../../plugins/agent-rules/skills/task-handoff/SKILL.md) to capture what the next agent needs to resume.

Keep transcript reads scoped to a known project, session, or date. If the T3 guard rejects a broad search, narrow the target. See [T3 recovery and search guard](../../integrations/t3/README.md) for details.
