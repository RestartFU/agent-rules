# Agent Rules repository instructions

## Agent Rules

The shared operating rules come from [docs/shared-rules.md](docs/shared-rules.md).

<!-- agent-rules:start -->
- Scope transcript searches to a known project, session, or date.
- Keep verbose command output in a log and carry forward the exit status, relevant diagnostic, and log path.
- Before restarting timed-out work, check whether the original job is still running.
- Hand off the worktree, commit, verified results, and next action.
<!-- agent-rules:end -->

## Agent Workflows

The delivery rules come from the Agent Workflows [delivery-loop skill](https://github.com/HashimTheArab/agent-workflows/blob/main/plugins/engineering-workflows/skills/delivery-loop/SKILL.md).

<!-- agents-block:start -->
<!-- source: agent-workflows 9479643 sha256:0ab9565a21fa6b0f1263aa45c529cb48c3d6c701c68f57295c91ee530924cbaf -->
- Investigate solo and read-only. For code PRs, run `converge-pr` before readiness or merge. Use Claude Code’s native workflow or pipe JSON to the installed command or Codex launcher in `delivery-loop`. Name it in delegated briefs. Follow stricter repo gates. Check access first and leave the PR open if unavailable.
- Only the owner can skip review. Quote that instruction in the PR body. A changed head needs fresh evidence. After interruption, verify local and remote state before repeating writes. Resume in the same checkout with the same inputs or report the last checked commit and open findings.
- Before coding, find the component that owns the data across repos. Keep one independently shippable behavior per PR. Write up to five verifiable outcomes without prescribing implementation. Only the owner settles product decisions. Get explicit owner authorization for merges, force-pushes, deploys and spending. Decide and report the rest. A size budget is optional and never gates delivery.
- Keep new behavior out of a PR under review or after `Clean head` unless the owner changes its scope. Track unrelated work separately.
- For risky changes, including copying, re-deriving or re-rendering data another component serves or adding a heavy runtime dependency, get two independent designs across the workspace. Choose the smaller one meeting the outcomes. Record ownership, lifetime, failure and rollout in a design note.
- For a fix, show the regression test failing on the old code. Delete what the change replaces.
- Give every role the current outcomes separately from builder notes. Verify each outcome on the draft and proposed fixes. Never weaken checks or undo requested behavior to satisfy review. Change test expectations only when the request warrants it.
- Run one independent review. If it hands back findings, fix them, push and rerun it, up to three rounds per PR, without asking the owner. Add a second opinion for `deep: true` or unresolved prior P0/P1 findings. Size or simplification advice alone never warrants a rewrite. Settle P0/P1 findings with up to two locally verified fix attempts before pushing.
- Require a realistic trigger and material effect. Cover all public API uses the contract permits. Open P0 and P1 findings block readiness and merge; P2/P3 findings are advisory follow-ups. Report the assumption and consequence. P2 fixes add no state, timers, flags or layers. Revert fixes that cause new findings.
- Read advisory bots once on the final head. Settle open findings (verifying fixes or arbitrating P0/P1 rejections), note missing results and never wait for bots. Post replies only with authorization.
- Require green mandatory checks and, where used, Review record on the current head before readiness or merge. Only review tooling writes a clean SHA. Only the owner writes `owner-accepted`. Before handoff or any approval or review request, send **Independent reviewer status** in chat (reviewers, fallback, SHA, counts, fixes and verifiers, required CI and Review record). Include the **Finding / Status / Was it right?** table even if empty. Cover prior risks, repeats and bots with verdicts and evidence. Ask questions last. Finish required device checks before release.
- End the PR body with a `Built by` line naming every builder’s agent and model.
<!-- agents-block:end -->
