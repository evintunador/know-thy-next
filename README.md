# know-thy-next

**How predictable are you when you work with a coding agent?** Give a small language model the conversation so far and measure how surprising it finds what you typed next. Try the same model on two projects to see where your messages are harder to predict.

[See the leaderboard](LEADERBOARD.md) · [Instructions for your agent or you](docs/guide.md) · [Try a synthetic conversation](docs/guide.md#reproduce-the-example)

## Would I want this on my machine?

| Question | What to expect |
| --- | --- |
| Do I need a subscription? | No. The default scorer runs on your CPU. The first setup downloads Python dependencies and model files. Cached local runs work offline. |
| How much space? | About 1 GB in our Apple Silicon test, including roughly 715 MiB for the Python environment and 260 MiB for the base model. Allow extra space for installer caches. Platform, extra models and accelerator packages can change that considerably. |
| Will it run in the background? | No. You start each run. Larger histories take more CPU time. The scorer installs no hooks or scheduler. |
| What does it read? | A [conversation-ledger](https://github.com/evintunador/conversation-ledger) export from your current branch or a file you choose. A synthetic example lets you try it without installing cledger or sharing your own work. |
| Where do my messages go? | Local scoring processes the export in memory and prints an aggregate result. It creates no transcript copy or analytics database. The optional server mode sends recoverable conversation tokens to the server you choose. |
| Do I have to compete? | No. Nothing is submitted automatically. Keep private projects local. Personal rankings will require public conversation history and separately published scoring records. |

## What would I learn?

In the [bread example](fixtures/demo.jsonl), the base model scores two human messages at **6.895 bits per token**. A token is a piece of text, sometimes just part of a word. Higher scores mean the model assigned lower probabilities to the text you wrote. Only your messages count toward the score. Prior assistant replies help the model predict them.

Stage 1 uses the active conversation without training on you or looking across your other chats. Compare results under the same evaluator and settings. Language, topic, typos and pasted code all affect the number. A high score says little about the quality of the work.

The [leaderboard](LEADERBOARD.md) currently shows synthetic examples only. [Public participation](docs/design.md#what-a-public-ranking-requires) is still in development. You get one summary per run today. Saved turn histories and a local dashboard are [planned](docs/design.md).

## Ask your agent

> Follow the [operator guide](docs/guide.md) to run the synthetic example locally. Explain the score and what you would read before trying one of my projects. Keep the results local.

| Goal | Instructions |
| --- | --- |
| Install, score a project or change models | [Operator guide](docs/guide.md#install-the-command) |
| Compare projects or check eligibility | [Compare runs](docs/guide.md#compare-projects-and-models) · [Submission rules](docs/guide.md#submit-a-result) |
| Check a machine's numerical results | [Conformance guide](docs/conformance.md) |
| Pick up an implementation issue | [Roadmap and dependencies](docs/roadmap.md) |
| Understand or change the benchmark | [Requirements](docs/requirements.md) · [Specification](docs/spec.md) · [Coding agent instructions](AGENTS.md) |
