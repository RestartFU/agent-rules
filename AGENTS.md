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
<!-- source: agent-workflows 773099e sha256:6bbd82755c69fe4ec1a3e12c84080fd57d44aef5ef00305e319f8d21de96fa85 -->
- Investigate read-only on your own. For a code PR, run `converge-pr` (delivery-loop, engineering-workflows) before calling it ready or merging. Claude Code runs it natively. Codex runs `node ~/.codex/.tmp/marketplaces/hashim-workflows/scripts/converge-pr.js` with JSON on stdin. Check standalone access first. If unavailable, leave the PR open and name the missing access. A brief to another agent names the workflow. Stricter repository gates still apply.
- Only the owner can explicitly skip review. Quote the instruction in the PR body. A changed head needs fresh evidence. After a provider interruption, resume in the same checkout with the same request and gate. Check local and remote state before repeating a write. Hand back uncertain work with the last checked commit and remaining findings.
- Before code: decide where the change belongs: the component that already owns the data it needs, in any repo. Then at most 5 done lines that state outcomes, never mechanisms, and optionally a size budget (lines, files, new concepts), never a gate. Only the owner's own words settle a product decision; decide the rest yourself and report it.
- A PR under review takes no new behavior. A new decision, second fix or new event becomes a new issue and PR.
- Risky change, including one that re-derives data another component already serves or adds a heavy runtime dependency: two blind design sketches across the workspace; build the smaller one that meets the done lines.
- A fix's test fails on the old code. The change deletes what it replaces.
- Pass the latest requested outcomes to every role, separate from builder notes. Require evidence for each on the draft and any proposed fix. Never weaken a check or reverse requested behavior to satisfy a reviewer. Only the request can justify a changed expectation.
- Run one independent review. Add another opinion on explicit `deep: true` or unresolved prior correctness risks. Size and simplification advice alone never trigger rewrites. Give concrete findings one fix pass. Independently verify local fixes before pushing. Unresolved correctness risks and failed required checks block readiness.
- A finding needs a realistic trigger and a material effect. For libraries, include every use the public contract permits. Resolve correctness risks at any priority or hand back the assumption and consequence. A P2 fix may only change, narrow or delete code, never add state, timers, flags or layers. A fix that causes a new finding is reverted.
- Review bots are advisory and start no round. Read them once on the final head, without waiting, and settle each open thread; a bot with no result yet is listed and does not block "ready".
- Where the repo runs the Review record check, never report a PR ready or merge it while that check is not green on the current head. Never hand-type a `Clean head` SHA: converge-pr or the review script writes it, and only the owner writes `owner-accepted <SHA>`. **Send the review table in chat** before every hand-back, acceptance request or request for another review, including a separate approval prompt. Open with an **Independent reviewer status** list: the primary review (reviewer, SHA, finding count, noting any fallback), any extra review, published fix commits since the draft (SHA and verifier), and required CI / Review record status. Then one table row per finding from those reviews, prior carried risks, and bots, under the columns Finding (ID, severity, and what goes wrong), Status (Fixed, Open, Follow-up, or Rejected, plus "reported again" when a prior risk repeats) and Was it right? (your verdict and why; complete the `handoff` draft from `converge-pr` or standalone `codex-review.js`). Options and questions come after the table. An owed device check blocks the release.
- A PR body ends with a line naming the agent and model that built it, such as "Built by Claude Opus 5.5" or "Built by Codex GPT-6.2 Sol". Name each one when several built it.
<!-- agents-block:end -->
