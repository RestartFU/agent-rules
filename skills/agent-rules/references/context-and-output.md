# Control context growth

These practices apply to Codex and Claude. Use the provider's own compaction setting. Start by trying a 120,000-token window on comparable work, then check usage per completed task and whether the agent has to rediscover decisions. On long sessions, record the current goal, exact files and commit, verified results, and next step before compacting or handing off.

## Keep full logs on disk

For a noisy build, test, or CI log command, run it through `agent-log`. It prints the exit code and path on success. On failure it also prints the end of the log and returns the original exit code. Open the targeted section around the first relevant error when more context is needed. If using warmrack, wrap the warmrack command or bring its log back as an artifact.

```sh
agent-log warmrack run -- cargo test -p small-package
```

Use this for commands that can produce long output. Keep ordinary search, git status, and other concise output inline. Include the failing test or diagnostic and a log path in handoffs.

## Avoid unnecessary model turns

Turn off prompt suggestions if you rarely use them. In T3, the setting is under **Settings → Threads → Suggest next prompt**. Standalone Claude also has `promptSuggestionEnabled` in its user settings.

Give each scheduled status check a deterministic preflight when its data source supports one. Capture the exact run ID and check its terminal status outside the model. Leave running jobs with the preflight and skip clean results. Start an agent with the run link, status, and a short diagnostic when there is a failure to investigate. Surface errors in the preflight itself so a broken check cannot silently report success. Keep the existing triage, review, and approval rules in the failure task.
