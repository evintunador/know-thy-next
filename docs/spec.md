# Stage 1 scoring specification

[Requirements](requirements.md) · [Operator guide](guide.md) · [Example record](../scores/demo.json) · [Numerical checks](conformance.md)

This describes the current implementation. [Design decisions](design.md) cover future storage and competition rules.

## Input and ordering

`cledger-text-v1` reads a UTF-8 annals/v1 JSONL export. With no file the CLI requires a successful `cledger export` in the current directory. The [fixture](../fixtures/demo.jsonl) came from synthetic drafts via cledger 0.27.1 append and export, with Git context removed.

1. Count non-conversation_turn records as `other_events`. Require a nonempty string stream ID and nonnegative integer sequence. Exclude streams with a parent as `child_turns`.
2. Keep only user/human and assistant/agent role/actor pairs. Count others as `other_roles`. Exclude whole turns with any non-text blocks as `nontext_turns`. Concatenate text blocks with no separator. Count empty bodies as `empty_turns`. Preserve whitespace.
3. Group by stream ID, sort by stream sequence and reset context per stream. Reject duplicate retained sequence positions and multiple distinct known human IDs. Missing IDs remain eligible for local scoring. Count retained turns in streams lacking a human target as `assistant_only_turns`. Reject an empty target set.
4. Ignore raw payloads, tools, system prompts, reasoning and other omitted events. The resulting history is the retained text dialogue. Human attribution remains a claim.

## Token boundaries and loss

For `role-text-v1`, encode three segments separately in order for each retained turn. Use the lowercase role followed by colon and one space, then the unmodified body, then one newline. Disable automatic special tokens and require each segment to decode exactly. Add no BOS, EOS or native chat template. Mask everything except human bodies.

For each stream let `x` be the whole serialized token sequence. Index from zero. For block starts `f = 1, 257, 513, ...`, set `e = min(f+256, len(x))` and `s = max(0, f-257)`. For human positions `i` in `[f,e)`, record

```text
bits(i) = -log2 P(x[i] | x[s:i])
```

The CPU evaluator uses the causal logits at offset `i-1-s` from input `x[s:e-1]`. Ignore other positions. Overlap supplies history only. The first 512 predictions retain the entire prefix. Thereafter each target sees 257–512 preceding tokens. `truncated_tokens` counts targets at positions above 512. No target is discarded to fit the window.

Use a pinned model and matching tokenizer revision. Local inference uses eager attention, eval mode, FP32 weights and one CPU thread. Compute cross-entropy in FP64 and divide by ln(2). The experimental vLLM backend sends `x[s:e]`, requests prompt log probabilities and returned IDs, verifies alignment, and selects the actual token's natural log probability at offset `i-s`. Discard the generated token. Missing target probabilities fail the run. Local directories and remote model identities are declared by the operator.

## Score record and public examples

Sum token losses within streams and then across streams with `math.fsum`. Divide total bits by human token count for the token-weighted mean. Perplexity equals two raised to this mean.

The CLI produces personal or synthetic aggregates. Only synthetic demonstrations may enter the repository board. Both rendering from disk and `--check` reject personal records until the [public evidence requirement](design.md#what-a-public-ranking-requires) can be verified. A track label alone cannot authenticate a fixture.

Each file in `scores/*.json` is one UTF-8 object up to 16 KiB. The [example](../scores/demo.json) enumerates required fields. Unknown fields are rejected.

| Fields | Meaning |
| --- | --- |
| participant, project, dataset | Public labels of 1–64 ASCII letters, digits, underscores or hyphens. Dataset identifies a frozen sample within a project. |
| track | personal or synthetic, both unpersonalized |
| config | Stage, checkpoint type, model owner/name, revision (40 lowercase hex digits), tokenizer, template, protocol, window, stride, inference and library versions |
| conversations, messages, tokens | Retained streams, human messages and human tokens |
| truncated_tokens, excluded | Shortened histories and exclusion counts. Missing categories mean zero. |
| bits, bits_per_token, perplexity | Finite aggregate metrics. Derived values must agree within 1e-9 relative tolerance for arithmetic on the same JSON record. |

Group by track and full configuration. Rank descending by mean bits/token, then alphabetical participant, project and dataset. Reject duplicate samples within a group. Across models under one protocol, the same track, participant, project and dataset must have identical conversation, message and exclusion counts. Token counts may vary. The arithmetic check says nothing about agreement between independent inference runs.
