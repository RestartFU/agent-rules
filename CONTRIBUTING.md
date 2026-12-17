# Contributing

Propose skills that solve a recurring problem across coding-agent sessions. Include a realistic prompt and the expected outcome, then check whether the guidance fits an existing skill. Keep instructions concise and move environment-specific examples into integrations.

- Place each skill in `plugins/agent-rules/skills/<name>/SKILL.md` and include Codex metadata in `agents/openai.yaml`.
- Keep plugin installs limited to content. Document the supported platforms, side effects, and removal steps of optional tools.
- Add synthetic fixtures for behavior that would otherwise depend on private transcripts, logs, or infrastructure.
- Run `python3 scripts/validate.py` and `sh tests/check.sh` before submitting changes.

See [release preparation](docs/releasing.md) for versioning and publication.
