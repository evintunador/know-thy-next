# Working on know-thy-next

For installation, scoring or submission, follow the [operator guide](docs/guide.md). For development, start with [requirements](docs/requirements.md), then read the [protocol](docs/spec.md). The [README](README.md) is the public entry point.

## Change workflow

1. Identify the affected requirement or add an acceptance criterion. For behavior changes, edit the requirements and exact spec in the same PR as code and tests. Keep commands, examples and links in the README and guide current. Update this file when development or review steps change.
2. Keep scoring in `score.py`, validation and rendering in `leaderboard.py`, and regression cases in `test_score.py`. Use synthetic fixtures only. Check actual cledger exports before changing field assumptions.
3. Version incompatible scoring changes. Preserve old groups and never silently relabel old results. Keep prior turns causal, mask every non-human token and report exclusions. Never infer genuine authorship from a role or a passing check.
4. Run the checks below. When changing scoring, also reproduce both presets using the guide. Explain any skipped checks or changed example scores in the PR.

## Checks

Use the [setup](docs/guide.md#reproduce-the-example) first. With the environment activated, run

```sh
python leaderboard.py
python leaderboard.py --check .
python -m unittest -v
TEST_MODEL=1 python -m unittest -v
git diff --check
```

The last test command needs the cached base preset. Generate the Markdown board from score records. Review the diff for private data and incidental files. Never commit real transcripts, private handoffs, paths or credentials.

## Score review

Use the [review instructions](docs/guide.md#what-can-reviewers-check). Inspect score-only PRs as data. Accept only reproducible synthetic examples until the public annals workflow exists. A synthetic label alone is insufficient. Never execute submitted code with access to secrets or private ledgers. The PR check runs the base branch validator. Land protocol updates before submissions that require the new validator.

## Documentation responsibilities

Write the README for someone deciding whether to delegate a task. Explain what they gain, setup size, ongoing resource use, data access, sharing and limits. Put exact commands, inputs, expected outputs and troubleshooting in the [operator guide](docs/guide.md) for agents and hands-on users. Use this file for development boundaries and checks. Keep requirements authoritative for intent and the specification authoritative for implemented behavior. Verify content as well as links.

Preserve token-level calculation and synthetic numerical checks. For saved analytics, one scored human turn is the finest unit. Do not add a token cache or approximate a token window when a whole-turn filter suffices.

Read [design decisions](docs/design.md) before planning storage or ranking changes. R9–R14 are targets. Avoid guessing annals APIs. Preserve frozen-export operation and defer upstream-specific adapters. Never infer permission to publish from permission to persist. Use only synthetic data for conformance. Run `python conformance.py` for numerical changes and report skipped hardware. Keep scoring outputs separate from diagnostic reports.
