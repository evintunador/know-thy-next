# Benchmark requirements

[Home](../README.md) · [Specification](spec.md) · [Agent guide](../AGENTS.md)

Stage 1 measures human text predictability in the active conversation. These are the current acceptance criteria. Change them alongside implementation and tests when the product changes.

| ID | Required outcome | How to check |
| --- | --- | --- |
| R1 | A newcomer can score a synthetic cledger export on CPU without a hosted inference account. Cached runs work offline. | Run the [guide](guide.md) twice, omitting `--download` the second time. |
| R2 | Count human text only. Keep prior dialogue in order, isolate conversations and reject ambiguous input. | Run the order, invalid data and mask tests. |
| R3 | Use actual next-token probabilities. Preserve targets through windowing and disclose counts, exclusions and lost history. | Check the toy distribution, overlap and real-prefix tests against the [spec](spec.md). |
| R4 | One participant can score multiple projects and multiple model revisions. Keep incomparable runs separate and reject duplicate or inconsistent records. | Run the board tests and regenerate the [leaderboard](../LEADERBOARD.md). |
| R5 | Keep transcripts and identities local by default. Allow only synthetic examples on the board until public annals evidence can be checked. | Inspect the example JSON, allowed fields and PR diff. Run the submission check. |
| R6 | Visitors can decide whether to install from the README. Agents and hands-on users can follow linked procedures. | Check that cost, disk, compute, privacy and results are clear without reading commands. Test the linked procedures. |
| R7 | A user with cledger on PATH can install directly from GitHub and run in a project without saving transcripts. | Compare installed CLI output against explicit file input for the same export. |
| R8 | Support pinned checkpoints from cache or disk. An explicit trusted vLLM endpoint may provide observed prompt probabilities. | Compare local weights against the preset and run the server alignment test. Live server compatibility remains experimental. |

## Outside current scope

Personalized retrieval, fine-tuning, training-run verification and a hosted submission service have no active leaderboard. A future personalization experiment should compare the same held-out targets against stage 1 and prevent future context from entering the predictor.

## Planned acceptance criteria

See [design decisions](design.md) for rationale. These are development targets, separate from the current [specification](spec.md).

| ID | Required outcome | Acceptance example |
| --- | --- | --- |
| R9 | Save one observation per scored human turn with exact token count and total bits. Discard individual token losses. | Query arbitrary time intervals and the last K eligible human turns without splitting messages or rescoring. Adjacent intervals count a boundary turn exactly once. Verify counts, token-weighted mean and turn quantiles. |
| R10 | Select storage per project. Require published batches of turn scores linked to public cledger events in a separate annals namespace for every real public ranking. | Run a local SQLite project beside an opt-in derived ledger. Verify local scoring creates no derived refs, hooks or configuration in the source. Reject SQLite-only and aggregate-only public entries. |
| R11 | Share versioned view settings against the latest available evidence. Allow combined filters on all visible recorded fields and adjustable sample minimums. | Reopen a saved organization and repository filter after a late publication. Verify the settings persist and the date range includes newly available turns by occurrence time. |
| R12 | Require reproducible coverage of all available eligible public history for default people rankings. Respect project permissions through annals. | With one of twelve ledgers unavailable, rank using the eleven available. Recompute when a source disappears. A participant who skips an available eligible project lacks full coverage. |
| R13 | Offer local analytics and optional refresh controls. | Query partial private data offline. New events alone never start compute under default settings. |
| R14 | Establish numerical comparability empirically. | Collect [synthetic reports](conformance.md) across target machines. Check alignment exactly and compare loss deltas before setting a ranking tolerance. |
| R15 | Address gaming through versioned metrics and default filters without per-message moderation. | Verify that a custom metric leaves raw scores intact and changing sample filters preserves public evidence requirements. |
| R16 | Use a metric dependency DAG to compute from scratch or reconstruct results fully or partially from compatible annals or local measurements. Reject cycles and evaluate shared inputs once. | Compare all three paths on identical turns. With 100 saved turn losses and counts and 60 compatible classifier results, classify only the missing 40 and make zero language model calls. Verify agreement with a fresh run and reject stale inputs. |
