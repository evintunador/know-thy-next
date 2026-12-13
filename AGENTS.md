# Working on know-thy-next

Start with [requirements](docs/requirements.md), then read the [protocol](docs/spec.md) and the [contributor workflow](docs/guide.md). The [README](README.md) is the public entry point.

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

Use the [review instructions](docs/guide.md#what-can-reviewers-check). Inspect score-only PRs as data. Never execute submitted code with access to secrets or private ledgers. The PR check runs the base branch validator. Land protocol updates before submissions that require the new validator.

## Documentation responsibilities

Humans should find a first run and score interpretation in the README, privacy and recovery steps in the guide, and hardware contribution instructions in [conformance](docs/conformance.md). Keep the guide usable without reading source. This file gives coding agents the change map, invariants, tests and review boundaries. Keep the shared requirements authoritative for intent and the spec authoritative for implemented behavior. The two documents have different purposes. Verify their headings and content as well as links.

Read [design decisions](docs/design.md) before planning storage or ranking changes. R9–R14 are targets. Avoid guessing annals APIs. Preserve frozen-export operation and defer upstream-specific adapters. Never infer permission to publish from permission to persist. Use only synthetic data for conformance. Run `python conformance.py` for numerical changes and report skipped hardware. Keep scoring outputs separate from diagnostic reports.
