# Implementation roadmap

Each issue is a starting point for one worktree and a fresh development conversation. The [requirements](requirements.md) define acceptance criteria, the [design](design.md) explains the product and the [specification](spec.md) describes what runs today.

| Priority | GitHub issue | Suggested worktree | Requirements |
| --- | --- | --- | --- |
| 1 | [#2 Persist human-turn measurements in local SQLite](https://github.com/evintunador/know-thy-next/issues/2) | `turn-storage` | R9, R10 |
| 2 | [#3 Reuse compatible measurements through a metric dependency DAG](https://github.com/evintunador/know-thy-next/issues/3) | `metric-dag` | R16, R15 |
| 3 | [#4 Query saved turns by time, project and participant](https://github.com/evintunador/know-thy-next/issues/4) | `history-queries` | R9, R11, R13 |
| 4 | [#5 Build an offline dashboard for personal project analytics](https://github.com/evintunador/know-thy-next/issues/5) | `local-dashboard` | R9, R13 |
| 5 | [#6 Benchmark reference evaluators and compare numerical results across hardware](https://github.com/evintunador/know-thy-next/issues/6) | `reference-evaluator` | R14 |
| 6 | [#7 Discover and score cledger projects recursively](https://github.com/evintunador/know-thy-next/issues/7) | `bulk-discovery` | R7, R10, R12, R13 |
| 7 | [#8 Read and publish derived measurements through annals](https://github.com/evintunador/know-thy-next/issues/8) | `annals-evidence` | R10, R12, R16 |
| 8 | [#9 Reproduce public submissions and compute eligible leaderboard rankings](https://github.com/evintunador/know-thy-next/issues/9) | `public-replay` | R10–R12, R14–R16 |
| 9 | [#10 Publish a filterable website for live public leaderboards](https://github.com/evintunador/know-thy-next/issues/10) | `public-dashboard` | R11–R15 |

## Choosing a starting point

- **Local analytics** starts with #2. Once the turn data is available, #3 and #4 can proceed independently. The local dashboard in #5 consumes the queries from #4.
- **Hardware testing** in #6 can start independently. The [precision review](https://github.com/evintunador/know-thy-next/issues/1) is a separate follow-up for when small differences affect real rankings.
- **Discovery** in #7 can start with synthetic local repositories. Persistence depends on #2. Public discovery and #8 require the actual upstream annals and cledger contracts.
- **Public competition** in #9 needs discovery, published evidence and a tested evaluator. The website in #10 can share UI work with #5 using synthetic fixtures. Real entries must pass #9 first.

## Starting a worktree conversation

> Work on know-thy-next issue #N in this worktree. Read the issue and AGENTS.md, check which dependencies have landed, then implement the acceptance criteria that are ready. Keep the scoring protocol reproducible, use synthetic fixtures and update documentation with behavior. Flag unresolved product choices and report checks and remaining blockers.

Use the latest main branch containing the necessary dependencies. Keep private exports and worktree-specific paths outside commits. No public ranking can depend on unpublished inputs.
