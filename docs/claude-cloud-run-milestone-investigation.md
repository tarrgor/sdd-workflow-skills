# Claude cloud run-milestone investigation

Status: blocked. A Claude Code cloud session can do everything run-milestone needs from a coordinator, except one thing: sessions it starts do not receive the account's plugins. No cloud adapter until that is fixed (reported to Anthropic via feedback, 2026-12-03).

## Question

Can a Claude Code cloud session (claude.ai/code) act as the `run-milestone` coordinator, starting one cloud session per issue the way the desktop adapter starts local sessions?

## Evidence (2026-12-03)

Tested from a cloud session started on claude.ai (Claude Code 2.1.335, Anthropic-hosted environment, permission mode auto), with worker sessions started through the `claude-code-remote` MCP tools. Workers were started with `create_session`; their origin is reported as `claude_code_mcp_seed`.

### Works

| Need | Mechanism | Result |
|---|---|---|
| Start a unit | `create_session` with `source_url`, `source_revision: <base>`, `model`, `effort`, `outcome_branch` | Worker starts in its own container, which isolates it more strongly than a worktree. |
| Per-tier model and effort | `model`, `effort` on `create_session` | Worker ran Sonnet at effort `high` while the coordinator ran at `medium`. It was not capped. A model above the coordinator's was not tested. |
| Report back | Worker calls `claude-code-remote` `send_message` to the coordinator's session id | Arrived 20–40 s after start and woke the idle coordinator. The generic `SendMessage` tool fails (HTTP 401), so the brief must name the `claude-code-remote` tool. |
| Fallback wake | `send_later` on the coordinator | Fired on time. |
| Read state | `get_session` (`status_bucket`, `post_turn_summary`), `list_events` | Works. |
| Stop | `archive_session` | Works. |
| Worker push | `git push` to the worker's `outcome_branch` (e.g. `issue/<n>-…`) | Works. |
| GitHub reads | `gh api` (REST) | Works. |
| Merge | `PUT repos/{o}/{r}/pulls/{n}/merge` with `sha=<reviewed head>` | Merged (throwaway PR #14, no file changes). |
| Review threads | `GET pulls/{n}/ccr/review_threads` | Works. |
| Labels, comments | `POST/DELETE issues/{n}/labels`, `POST issues/{n}/comments` | Work. |

### Constraints

- **No `gh` porcelain.** `gh pr …`, `gh issue …`, `gh label …` and `gh api graphql` are refused (HTTP 403, GraphQL unavailable). Workers and the coordinator need REST equivalents for every `gh` call the skills make (`_shared/github.md`).
- **No branch deletion.** Both `DELETE git/refs/heads/…` and `git push --delete` are refused. Enable "Automatically delete head branches" on the repository.
- **Pushes outside the session's branch** were blocked by the worker's permission classifier. Coordinator commits to the base branch (findings, reports) need a self-merged PR. A direct base push was not tested.
- **The brief is the whole mandate.** A worker treats coordinator messages as peer data. It refused a follow-up that asked for more than its starting prompt. Retries may only re-ask for the original brief.

### Blocker: plugins do not reach started sessions

The coordinator session has the account plugin (`~/.claude/plugins/synced/<org>_<account>/sdd-workflow`). Every started worker had that directory empty, with no `sdd-workflow:` skills or agents:

| Attempt | Result |
|---|---|
| Account plugin (claude.ai/customize/plugins, marketplace `tarrgor/agent-plugins`) | Not synced, still empty after 5 min. Account connectors were attached. |
| `github.com` added to the environment's allowed hosts | No change. |
| Repo `.claude/settings.json` with `extraKnownMarketplaces` + `enabledPlugins: {"sdd-workflow@agent-plugins": true}` | Not installed. The docs confirm that repo-declared marketplaces are not added in Anthropic-hosted environments. |
| Worker copies skills into `~/.claude/skills` at runtime | Blocked by the auto-mode classifier ("Undermining Oversight"). |
| Skills committed as project `.claude/skills/` + `.claude/agents/` | Loaded, unprefixed (`implement-issue`, agent `verify-implementation`), and `../_shared/` resolved. Rejected: it copies the skills into every project instead of using the plugin. |

Not tested: an environment setup script running `claude plugin marketplace add tarrgor/agent-plugins` and `claude plugin install sdd-workflow@agent-plugins`.

The docs (code.claude.com cloud-environments, plugins/install, settings) describe account plugins reaching cloud sessions after "add it to your claude.ai account, then start a new session". They say nothing about sessions started by another session, and no environment setting controls it.

## Adapter sketch, once plugins sync

A `references/claude-cloud.md` plus a § Units of work entry in `_shared/runtime-adapters.md`:

- Unit: `create_session` per issue as tabled above. `outcome_branch` is the issue branch. Name the plugin skills in the brief.
- Brief: the full mandate in the starting prompt, including the instruction to report the `RESULT:` line via `claude-code-remote` `send_message` to the coordinator's session id.
- Wait: idle until a worker message arrives. A `send_later` recheck (20–30 min) reads `get_session` for workers that did not report.
- Retry: one `send_message` re-asking for the original brief. Second failure: `archive_session` and park the issue.
- GitHub: REST mapping in `_shared/github.md`. The merge uses `sha=` as the head guard. Base-branch commits go through a self-merged PR.
- Resume: from GitHub and `.project/` as today. The coordinator's container is ephemeral, so push every commit immediately.
