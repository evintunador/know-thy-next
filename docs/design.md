# Design decisions and open questions

[Home](../README.md) · [Requirements](requirements.md) · [Implemented protocol](spec.md)

These are planned behaviors. Today the CLI emits one aggregate per run and the Markdown board is self-reported.

## What people come for

Start with “How unusual are my messages?” Let users explore which projects, agents and time periods account for the result. Build participation around real work captured in cledger. The longer-term aim is to measure unpredictability in consequential work. Random text can score highly. Stars, reviews and merge history are contextual clues with biases, never proof of quality.

## Keep one observation per scored human turn

Calculate the loss of every target token, then discard individual losses and retain the turn's total bits, exact human token and UTF-8 byte counts, truncated-target count, time, ordered source reference and run reference. Keep model provenance, selection policy, input snapshot and attribution mapping with the run. Distinguish the original assistant from the evaluator. Avoid copying text, token IDs or logits. Derived statistics and references can still be sensitive.

| Question | Minimum evidence |
| --- | --- |
| Bits/token, perplexity, bits/byte, project or organization rollups | Sum turn totals and denominators before dividing. Never average perplexities. |
| Message variance, skewness, quantiles, outliers or robust ranks | Turn totals and lengths. Analyze bits/message separately from bits/token per message. |
| Date filters, trends, project interactions and clustered resampling | Turn time, grouping keys and stream boundaries |
| Last K human turns | Filter eligible turns, order by time with stable source tie-breakers and take up to K whole turns. Report the actual turn and token counts. |
| Context gain, stronger vs weaker model, personalization | Matched runs on the same targets. Extra tokens from one evaluator cannot supply another prediction. |
| Semantic surprise or utility | A separately defined measurement and evidence |

History filters select previously scored turns. Preserve their original conversation context, even when it precedes the filter. Compute bits/token as total bits divided by total human tokens across the selected turns. For example, two turns of 10 and 90 tokens costing 80 and 360 bits yield 4.4 bits/token.

Keep analytics at turn granularity. Exact trailing-token filters and token anomaly searches are out of scope. A researcher with access to the original cledger snapshot and evaluator can rerun the conversation for finer detail. The synthetic conformance suite retains per-token reference values solely to test numerical alignment.

## Storage belongs to the participant

Choose persistence separately for each project. Preserve a no-save option. Default persistent storage should be local SQLite outside the source checkout. Allow explicit opt-in to a separate annals namespace for derived turn batches referencing cledger events. Writing to a ledger and publishing it are separate permissions. Never auto-install hooks or add derived metadata in an employer repository. A local-only database may be the sole copy of computed results.

Start with frozen exports and full rebuilds. Keep selection, source references and reading changes at the input boundary. Keep persistence downstream of scoring. Wait for annals to settle representation digests, snapshots and incremental reads before binding to specific APIs. Event identity alone omits some attribution. A late insertion or redaction can invalidate subsequent predictions. Rebuild affected streams when dependency coverage is uncertain.

## Canonical means the default view

Maintainers can revise the default evaluator, metric, eligibility, coverage rules and tie policy. Publish changes with immutable policy versions. A shared view should pin policy, data snapshot and filters. Preserve prior views where source access allows it. Label custom views and never merge incompatible evaluation configurations silently.

Start with people and projects. Consider an organization view based on repository ownership at the snapshot date, with visible contributor counts and coverage. Deduplicate mirrored events and forks. Distinguish work in an organization's repositories from employee behavior. Test whether results mostly reflect one contributor before promoting this view.

The proposed default people view requires independently reproducible results covering all discoverable eligible public history under a versioned discovery rule. Partial runs remain useful locally. Never upload private project counts, digests or scores. Start with public source repositories and their remote default branch, including accessible archives and attributable contributions in organizations and third-party projects. Exclude unavailable repositories. Deduplicate fork contributions upstream. Report incomplete discovery separately. Git author identity can be missing or differ from a forge account.

Use reachability and re-anchoring instead of guessing branch intent from text. Record mutable metadata such as stars and review status with observation time. A reachable anchor does not prove that a conversation led to merged work. Keep that distinction visible.

## Compute and exploration

Manual refresh is the default. Offer optional dashboard prompts, idle or scheduled windows and explicit continuous updates. New data need not trigger inference. Keep the local dashboard and SQL queries useful offline, including private and partial samples. Share rendering with a public view restricted to reviewed public data. Never transmit local filter values or private records to construct a share link.

Evaluate candidate reference models on an 8 GB M1 Air and modest Windows/Linux machines. Measure memory, throughput and numerical differences before changing the default. Future hosted evaluation or paid query access requires separate consent and rights review. Neither is a dependency of local use.
