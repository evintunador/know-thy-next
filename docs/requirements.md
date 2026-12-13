# Benchmark requirements

[Home](../README.md) · [Specification](spec.md) · [Agent guide](../AGENTS.md)

Stage 1 measures human text predictability in the active conversation. These are the current acceptance criteria. Change them alongside implementation and tests when the product changes.

| ID | Required outcome | How to check |
| --- | --- | --- |
| R1 | A newcomer can score a synthetic cledger export on CPU without a hosted inference account. Cached runs work offline. | Run the [guide](guide.md) twice, omitting `--download` the second time. |
| R2 | Count human text only. Keep prior dialogue in order, isolate conversations and reject ambiguous input. | Run the order, invalid data and mask tests. |
| R3 | Use actual next-token probabilities. Preserve targets through windowing and disclose counts, exclusions and lost history. | Check the toy distribution, overlap and real-prefix tests against the [spec](spec.md). |
| R4 | One participant can submit multiple projects and multiple model revisions. Keep incomparable runs separate and reject duplicate or inconsistent records. | Run the board tests and regenerate the [leaderboard](../LEADERBOARD.md). |
| R5 | Keep transcripts and identities local by default. Publish aggregate records labeled self-reported. | Inspect the example JSON, allowed fields and PR diff. Run the submission check. |
| R6 | Visitors and agents can find current requirements, exact behavior and runnable instructions from the README. | Follow the README links and run changed examples before merging. |
| R7 | A user with cledger on PATH can install directly from GitHub and run in a project without saving transcripts. | Compare installed CLI output against explicit file input for the same export. |
| R8 | Support pinned checkpoints from cache or disk. An explicit trusted vLLM endpoint may provide observed prompt probabilities. | Compare local weights against the preset and run the server alignment test. Live server compatibility remains experimental. |

## Outside current scope

Personalized retrieval, fine-tuning, training-run verification and a hosted submission service have no active leaderboard. A future personalization experiment should compare the same held-out targets against stage 1 and prevent future context from entering the predictor.
