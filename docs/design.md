# How know-thy-next compares conversations

A developer might ask, “Were my messages harder to predict during release week than during the rest of the month?” A project maintainer might ask the same question across contributors. Both questions start with the same measurement. How much probability did a particular language model assign to the text attributed to a person, given the dialogue available up to that point?

**Today** the [local scorer](guide.md) reads one export and returns one summary. It accepts missing human IDs but rejects multiple distinct known human IDs. For now, a multi-contributor project needs separate runs per person. The [example board](../LEADERBOARD.md) shows synthetic conversations. The [scoring specification](spec.md) describes the running code. This document explains the design for saved histories and public competition. Those features are still planned.

## From a conversation to a score

[Conversation-ledger](https://github.com/evintunador/conversation-ledger), or cledger, records conversations in a project's version history. A human turn is one eligible message attributed to a person. The assistant that originally replied and the model evaluating the conversation can be different.

The evaluator reads the retained dialogue in order. For each token in a human message, it estimates the probability of that token given the preceding text. Halving the probability adds one bit of surprise. Earlier assistant replies provide context. Only human text contributes to the score. The evaluator starts over for each conversation.

Suppose Robin asks a short question and later writes a long follow-up.

| Human turn | Tokens | Surprise in bits | Bits per token |
| --- | ---: | ---: | ---: |
| Question | 10 | 80 | 8.0 |
| Follow-up | 90 | 360 | 4.0 |
| Combined | 100 | 440 | 4.4 |

The combined score is 440 divided by 100. A long message contributes more tokens. The same rule works across conversations, people and projects. Perplexity is two raised to the combined bits per token. Compare scores only under compatible models, tokenizers and scoring settings.

Higher scores rank first because the game asks whose words the evaluator found hardest to predict. Pasted logs, random strings and unusual terminology can all raise the score. Reproducing the arithmetic cannot establish human authorship or the value of the work. The longer-term research question is how surprising people are while doing consequential work. Repository stars, independent reviews and merge status can help explore that question. Show when mutable metadata was observed so readers can interpret changes between refreshes. Each has selection biases. A conversation anchored to a commit may concern something else entirely.

## Selecting a time period

Robin can choose any interval, including an hour, a release cycle or two adjacent months. The proposed time rule uses the message's occurrence time. The [synthetic example](../fixtures/demo.jsonl) took place in January and was recorded in December. It belongs in January.

For a release week beginning January 5, select turns from January 5 at 00:00 UTC up to, but excluding, January 12 at 00:00 UTC. A turn precisely at the end belongs to the next week. Display the time zone and preserve the exact bounds in shared views. Report turns with unknown occurrence times separately. A public comparison applies the same interval to everyone.

A filter selects whole, previously scored messages. A January 5 reply keeps the context it originally had from January 4, within the evaluator's context limit. Cutting the conversation at midnight before scoring would change the question. Conversation sequence determines context even when clocks disagree.

For “last 50 human turns,” first apply the project, participant and date filters, then take up to 50 eligible turns in chronological order from the end. As with date ranges, omit undated turns from this chronological view and count them separately. Use stable source references to break timestamp ties. Show actual conversation, turn and token counts. An empty slice has no score. A filtered view of a high-scoring week does not replace the default ranking.

## What gets saved

| Choice per project | Where the results live | What it enables |
| --- | --- | --- |
| No saved history | One summary printed by the scorer | A quick local check |
| Local history | SQLite outside the checkout by default | Offline queries, including private or partial data, without adding derived records to the project |
| Unpublished project history | A separate annals namespace with no publication or automatic sync | Project-specific storage when the owner permits it |
| Public participation | Batches of turn measurements in a separate [annals](https://github.com/evintunador/annals) namespace, linked to public cledger records | Independent inspection and replay before ranking |

Annals stores versioned records. A namespace keeps the benchmark's derived records separate from cledger's original events. Saving a batch and publishing it require separate choices. If transport cannot keep unpublished records local, use SQLite. A participant can keep a local index as well. The scorer must never install hooks or add derived metadata to an employer's repository automatically.

**One scored human turn is the smallest saved observation.** Keep its occurrence time, source event and ordering references, run identifier, total bits, exact token and UTF-8 byte counts, and count of targets with shortened history. Record the evaluator revision, tokenizer, scoring settings, runtime, source snapshot, selection rules, exclusions, coverage and attribution mapping with the run. Record the original assistant model when available.

This supports message-level quantiles, variance and skewness, change over time and resampling by conversation. Total bits per message describe a different distribution from bits per token within each message. Comparisons of context or personalization require matched runs on the same targets. Semantic novelty and usefulness would require separate evidence.

Discard individual token losses after scoring. A researcher can replay an accessible snapshot for finer detail. Only the synthetic numerical tests retain per-token reference losses. Avoid duplicating transcript text, token IDs or logits in derived records. Even timing and source references can reveal activity.

## Reusing measurements across metrics

Suppose Robin scores 100 turns and saves each turn’s total bits and token count in annals. Later Robin tries an experimental metric that weights each message by a classifier’s estimate of how likely it is to contain natural language. The classifier needs to read those messages, but the language model that scored them can stay offline. A single perplexity for all 100 turns would lose the information needed to apply different weights.

Metric dependencies form a directed acyclic graph (DAG). Each metric declares the measurements it needs and how to combine them. A run evaluates shared dependencies once and rejects cycles before starting inference. For each selected turn, look up compatible results in authorized annals records or local storage. The same calculation must work from scratch, with partial reuse or entirely from existing measurements.

| Available evidence for the 100 turns | Work required for the weighted score |
| --- | --- |
| None | Score and classify all 100 turns. |
| All losses and counts, 60 classifier results | Classify the remaining 40 turns. |
| All losses, counts and classifier results | Combine the measurements without running either model. |

For this example, divide the sum of weighted bits by the sum of weighted token counts. Report no score if the denominator is zero. Changing only the weighting formula can reuse both sets of inputs. The classifier and formula remain research proposals.

Match each measurement to its source and the inputs that actually affected it. A language model loss depends on the target, preceding context, model and tokenizer revisions, scoring protocol and compatible runtime. A classifier reading only the target can reuse its prediction after an earlier reply changes. Switching classifier versions invalidates those predictions while preserving compatible language model losses.

Record which measurements were reused or recomputed and the versions that produced them. If a required value cannot be recovered or recomputed, report incomplete coverage. Never silently drop the turn. Reuse does not establish independent verification or override source permissions. An independent replay must be able to bypass saved results.

## What a public ranking requires

Every real public entry, including a custom view, requires published annals batches. A local database, an aggregate JSON file or a public code repository alone cannot qualify. Until the evidence workflow exists, the example board is for synthetic demonstrations only.

A public score must be traceable to a particular run. Its evidence includes the published scoring records, the source revision and the public cledger history needed to replay the calculation. That includes earlier turns used as context. Following those references can reveal the original conversation. Private projects stay local, including their names, counts, hashes and scores.

Project owners control participation through annals. The design relies on annals to enforce project setup and any permissions specific to know-thy-next. A contributor's ability to submit a code change alone conveys no permission to publish scoring records. The benchmark consumes authorized public records and leaves project permissions to annals. This integration is pending.

### Coverage depends on what projects make available

Suppose Robin contributes to 50 repositories. Twelve have recorded conversations, but only eleven make the necessary history available. The default people ranking considers those eleven. The other projects have no effect on Robin's score or eligibility. The board does not investigate why a ledger is unavailable or infer that a project has zero activity.

Robin must still cover all eligible public history in those eleven projects under the discovery rule. Choosing to score only ten leaves a partial result for local analysis. Check coverage before applying display filters so a narrower view cannot conceal a skipped project. A Git author identity alone cannot verify a hosting account.

The proposed discovery rule follows attributable contributions on public source repositories' remote default branches, including accessible archives and third-party projects. Count upstream contributions once across forks and mirrors. For example, a squash merge may replace three commits with one. If cledger maps the old conversation anchors to the merged commit, follow that mapping instead of guessing from the text.

### A date range uses the evidence available at refresh

The leaderboard answers “What do currently available records tell us about January?” A January conversation published in March can change January's result. If a source disappears, becomes private or loses required context, the next refresh removes affected observations and recomputes totals, eligibility and positions. A participant with no qualifying evidence drops out. Any affected later predictions require valid context before they can count again.

Pinning inputs for an individual run supports independent replay while the evidence remains accessible. A shared leaderboard link saves the query. Opening it again uses the latest available evidence. No central archive of past rankings, exposure dates or aggregate changes is required. Removing a result cannot recall copies others downloaded.

## Canonical means the default view

Maintainers select a versioned evaluator, metric, coverage rule, default filters and tie policy. A shared view identifies its policy version, metric, interval and filters. A change of default leaves earlier metric definitions identifiable. Label custom views and keep incompatible evaluator configurations separate.

The dashboard lets readers combine filters on any recorded field visible in their view, including repository, organization, original assistant, evaluator and occurrence time. For example, select one organization's projects during release week, then group by repository. Organization membership here describes repository ownership. It says little about employment. Show contributor counts and whether a single contributor dominates.

Minimum sample sizes are adjustable display filters. A people view might start with at least three repositories and 25 conversations per person. These numbers illustrate the controls. Readers can lower either minimum and inspect the resulting counts. Changing a filter never waives public evidence requirements or reveals private entries.

### Gaming and alternative metrics

The benchmark addresses gaming through transparent metrics and metadata filters. It has no process for judging individual messages or disqualifying people for writing unusual text. The scoring protocol still defines which turns contain eligible human text.

One experiment could use embeddings to measure how closely a message relates to the project. Another could estimate a probability that the message resembles natural language and use it to weight the message's contribution to mean bits per token. A probability between zero and one requires a conversion from the classifier's raw logit. Either approach could undervalue genuine code, unfamiliar languages or a sudden change of direction. Test those cases alongside random strings before considering an adjusted metric for the default view. Keep raw surprisal available and identify the model and formula for each alternative.

## Implementation boundaries

- **Updates.** Support full rebuilds from frozen exports. A cledger event ID can omit attribution metadata. A late turn or redaction can change later predictions. Pin the relevant representation, recompute affected measurements and expose only complete runs. Defer integration details until annals defines snapshot and change tracking.
- **Local controls.** Start compute manually. Dashboard prompts, idle periods, scheduled windows and continuous updates are opt-in. The local dashboard and SQL queries can include private data. Public views use only reviewed public inputs. Never transmit local filters or private records to create a share link.
- **Hardware.** Test candidate reference models on an 8 GB M1 Air and modest Windows and Linux machines. Measure memory, throughput and [numerical agreement](conformance.md) before grouping runtimes. [Review close rankings](https://github.com/evintunador/know-thy-next/issues/1) when precision matters.
- **Future services.** Hosted scoring and paid queries would require separate consent and rights review. Local use remains independent of either service.

## Questions still open

- How should attribution work when the same person uses multiple Git identities?
- Which sample thresholds make the default views informative across different project sizes?
- How much independent replay is required before a result can appear?
