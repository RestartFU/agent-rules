# Automatically sync shared rules

First, [sync the shared rules](shared-rules.md) into each target file with the CLI. The action refreshes existing blocks and opens a pull request when they change. It checks that the proposed changes match the upstream block exactly and preserves the rest of each file.

Add the following workflow to the consuming repository. Replace `FULL_COMMIT_SHA` with the Agent Rules commit containing the action. Pinning the action keeps the updater code fixed. The rules themselves come from the current Agent Rules `main` commit.

```yaml
name: Sync Agent Rules

on:
  schedule:
    - cron: '19 8 * * 1'
  workflow_dispatch:

permissions:
  contents: write
  pull-requests: write

concurrency:
  group: agent-rules-sync-${{ github.ref }}
  cancel-in-progress: false

jobs:
  sync:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: RestartFU/agent-rules/.github/actions/agents-block-sync@FULL_COMMIT_SHA
        with:
          files: AGENTS.md
          source-token: ${{ secrets.AGENT_RULES_READ_TOKEN }}
          token: ${{ secrets.AGENT_RULES_SYNC_TOKEN }}
```

Use `files` for a space-separated list such as `AGENTS.md docs/CLAUDE.md`. List the destination file itself if an instructions file is symlinked. Use `check` for a trusted validation command that runs before the commit, such as a Markdown or context budget check. The action skips publishing while a previous sync pull request for the same branch is open.

The action requests a squash merge by default and follows the consuming repository's branch requirements. Set `merge: 'false'` to handle merging manually. Enable squash merging and, when the branch needs checks or reviews, configure [GitHub auto-merge](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository) or use manual merging.

## Access and tokens

- While Agent Rules is private, [allow eligible private repositories to use its actions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository#allowing-access-to-components-in-a-private-repository). Give `AGENT_RULES_READ_TOKEN` Contents read access to Agent Rules when the caller's token cannot read it. Omit `source-token` for public access or for calls from Agent Rules itself.
- Set `AGENT_RULES_SYNC_TOKEN` to a GitHub App installation token or fine-grained personal access token with Contents and Pull requests write permissions in the consuming repository. If using a GitHub App, pass the output of its token creation step in place of the secret. This lets the resulting pull request trigger CI without manual workflow approval. [GitHub workflow trigger behavior](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
- With no `token` input, the action uses the workflow's `GITHUB_TOKEN`. The consuming repository must allow GitHub Actions to create pull requests. GitHub may require a user to approve the pull request workflow runs before they start.

## Agent Rules' own workflows

Two workflows refresh the blocks in [AGENTS.md](../AGENTS.md).

| Workflow | Source | Schedule |
| --- | --- | --- |
| [Sync Agent Rules block](../.github/workflows/sync-agent-rules.yml) | Shared operating rules from this repository | Mondays at 08:19 UTC |
| [Sync Agent Workflows block](../.github/workflows/sync-agent-workflows.yml) | Upstream delivery rules via the pinned Agent Workflows action | Mondays at 08:49 UTC |

Run either workflow manually from the default branch. GitHub runs them one at a time because they both update the same file.

Both workflows use the repository's GitHub token. Under **Settings → Actions → General → Workflow permissions**, enable **Allow GitHub Actions to create and approve pull requests** so both actions can open sync PRs.
