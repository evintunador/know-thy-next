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

Higher scores rank first because the game asks whose words the evaluator found hardest to predict. Pasted logs, random strings and unusual terminology can all raise the score. Reproducing the arithmetic cannot establish human authorship or the value of the work. The longer-term research question is how surprising people are while doing consequential work. Repository stars, independent reviews and merge status can help explore that question. Record when each was observed so a new star or review cannot silently change an old comparison. Each has selection biases. A conversation anchored to a commit may concern something else entirely.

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

**One scored human turn is the smallest saved observation.** Keep its occurrence time, source event and ordering references, run identifier, total bits, exact token and UTF-8 byte counts, and count of targets with shortened history. Record the evaluator revision, tokenizer, scoring settings, runtime, source snapshot, selection rules and attribution mapping with the run. Record the original assistant model when available.

This supports message-level quantiles, variance and skewness, change over time and resampling by conversation. Total bits per message describe a different distribution from bits per token within each message. Comparisons of context or personalization require matched runs on the same targets. Semantic novelty and usefulness would require separate evidence.

Discard individual token losses after scoring. A researcher can replay an accessible snapshot for finer detail. Only the synthetic numerical tests retain per-token reference losses. Avoid duplicating transcript text, token IDs or logits in derived records. Even timing and source references can reveal activity.

## What a public ranking requires

Every real public entry, including a custom view, requires published annals batches. A local database, an aggregate JSON file or a public code repository alone cannot qualify. Until the evidence workflow exists, the example board is for synthetic demonstrations only.

For example, Robin works on a public library and a private application. Both can appear in Robin's local analytics. To enter the library in a public comparison, Robin would need to do the following.

1. Identify a frozen public revision of the library and its public cledger history. All inputs needed for replay, including earlier turns used as context, must be accessible. A reviewer could read the original dialogue by following the links.
2. Explicitly publish the library's derived batches in the benchmark namespace. A reviewer should be able to trace each measurement to its source, inspect the run settings and reproduce the aggregate. Never include the private application's name, counts, hashes or scores.
3. Establish coverage separately. If Robin skips a second eligible public project, the library score alone cannot qualify Robin for the default people ranking. The private application never counts toward public coverage.

The default people ranking requires **all discoverable eligible public history under a versioned discovery rule**. A successful run over a handpicked sample can still have incomplete coverage. Check coverage before applying a time filter so a narrow date range cannot conceal skipped projects.

The proposed discovery rule starts with attributable contributions on public source repositories' remote default branches. Include accessible archives, organizations and third-party projects. Count upstream contributions once across forks and mirrors. Exclude inaccessible repositories and disclose gaps in discovery.

Use cledger's rules to determine which records belong to the default branch. For example, a squash merge may replace three commits with one. If cledger maps the old conversation anchors to the merged commit, follow that mapping instead of guessing from the text.

A proposed distinction is to list a repository with no public ledger as outside the measurable population. A failed fetch of a known public ledger or unresolved attribution leaves coverage uncertain and would block the default rank until resolved. A Git author identity alone cannot verify a hosting account.

## Canonical means the default view

Maintainers choose a versioned default evaluator, metric, eligibility rules, coverage requirement and tie policy. Label custom views explicitly. People can share alternative views by pinning the policy version, public snapshot and filters. Keep older views reproducible while their sources remain available. A backdated event can affect a new snapshot of last January while the previously shared January view stays pinned. A change to the default must leave historical scores labeled with their original rules.

People and projects are the initial subjects. A possible organization view would group repositories by owner at the snapshot date. Show contributor counts and how much one contributor dominates the result. Repository ownership says little about employment.

## Implementation boundaries

- **Updates.** Begin with frozen exports and full rebuilds. A cledger event ID can omit attribution metadata. A late turn or redaction can change later predictions. Pin the relevant representation, rebuild affected conversations and expose only complete runs. Defer integration details until annals defines snapshot and change tracking.
- **Local controls.** Start compute manually. Dashboard prompts, idle periods, scheduled windows and continuous updates are opt-in. The local dashboard and SQL queries can include private data. Public views use only reviewed public inputs. Never transmit local filters or private records to create a share link.
- **Hardware.** Test candidate reference models on an 8 GB M1 Air and modest Windows and Linux machines. Measure memory, throughput and [numerical agreement](conformance.md) before grouping runtimes. [Review close rankings](https://github.com/evintunador/know-thy-next/issues/1) when precision matters.
- **Future services.** Hosted scoring and paid queries would require separate consent and rights review. Local use remains independent of either service.

## Questions still open

- What evidence distinguishes a repository without public cledger history from an incomplete search?
- Where can a contributor publish batches if they lack write access to the source repository?
- Which views may include partial coverage, and what sample size supports a meaningful rank?
- How much independent replay is required before a result can appear?
- How should the board respond to redaction or a source going private? Removing a listing cannot recall copies already downloaded.
