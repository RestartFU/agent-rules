---
name: resource-awareness
description: Reduce avoidable disk, memory, and CPU use during coding tasks. Use when planning a search, choosing where to run an expensive command, or investigating duplicate work.
---

# Resource Awareness

- In OpenCode, use session metadata to select one session ID before reading transcript contents.
- Narrow source searches to the relevant checkout and file types. Use tracked-file searches when the answer is likely in Git. Narrow transcript reads to a specific project, session, or date.
- Reuse a completed check when the relevant inputs and commit match. Record the command and result so another session can tell whether it still applies.
- After a timeout, check the original process or runner job ID. Reattach if it is still doing useful work. Cancel work you started if a verified replacement makes it redundant.
- Use the project's documented runner for resource-intensive checks. Keep small inspections local and choose the smallest test target that verifies the behavior.
- Diagnose resource pressure by identifying the process, owner, and bottleneck. Coordinate with the owner before stopping or changing shared work.
