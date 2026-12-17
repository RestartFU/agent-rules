---
name: command-output
description: Capture verbose build, test, and CI output in a local log while preserving the command's exit status. Use when diagnosing failing commands or reporting verification results.
---

# Command Output

If `agent-log` is installed, wrap the noisy command.

```sh
agent-log cargo test
```

It reports the exit code and log path. On failure it also prints a bounded excerpt from the end of the log. Read around the first actionable error if the excerpt only shows the final summary.

Without the helper, redirect both streams to a private file and save the command's exit status before running another command. When a check runs remotely, save the local wrapper's output or retrieve the full log from the runner.

Keep short commands such as `git status` inline. In the handoff, cite the exact command and commit, the failing test or diagnostic, and the path to the full log. Check excerpts for credentials and private data before sharing them.
