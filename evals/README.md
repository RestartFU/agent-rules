# Evaluations

Run `python3 evals/replay.py` from the repo root to replay the synthetic [scenario](scenario.json). Use `--check` to compare against the committed [results](results.json). The replay uses temporary data and runs the actual `agent-log` helper. It also checks examples of the procedures described in the skills.

| Skill | Measurement in the fixture |
| --- | --- |
| Session Recovery | Files opened by reading all fixture transcripts versus the session identified in the handoff. Both must find the expected reviewed commit. |
| Context Management | UTF-8 bytes in a sample working record versus the same information plus repeated transcript excerpts. |
| Command Output | Complete log line count versus the lines printed by the helper. The exit status and log contents must match a direct run. |
| Resource Awareness | Total job requests and unique job IDs after removing duplicates. |
| Task Handoff | Present fields from the required goal, worktree, commit, verification, and next action. |
| Scheduled Checks | Polls, unique triage requests for failed jobs, and surfaced preflight errors. |

These counts describe the fixture. For a model evaluation, replay the same task and checkout in fresh sessions with and without the relevant skill. Keep the prompt, model, permissions, and tool budget fixed. Score recovery and handoff against known outcomes, collect total tokens and elapsed time, count reads or job starts from the execution trace, and include unsuccessful runs. The current results are deterministic procedure checks.
