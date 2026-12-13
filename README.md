# know-thy-next

**How surprising is your next message?** Run a small language model locally on your coding conversations. See how well it predicts what you actually typed, one token at a time.

[View the leaderboard](LEADERBOARD.md) · [Submit your scores](docs/guide.md#submit-a-result) · [Compare projects and models](docs/guide.md#compare-projects-and-models)

## Already have cledger?

Install directly from GitHub with [uv](https://docs.astral.sh/uv/). From a project where `cledger export` works, use your own public aliases in place of the examples.

```sh
uv tool install --python 3.12 git+https://github.com/evintunador/know-thy-next.git
know-thy-next --participant robin --project garden --dataset sample-01 --preset base --download
```

The CLI reads the current branch through your installed `cledger`, scores locally and prints JSON. Nothing is submitted automatically. Omit `--download` after the first run. Use `--preset instruct` for the other preset. [Bring your own weights or vLLM server](docs/guide.md#use-your-own-model) if you already host a model.

## Try it on a synthetic conversation

From the repository root with [uv](https://docs.astral.sh/uv/) installed, run

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
source .venv/bin/activate
python score.py fixtures/demo.jsonl --participant demo --project bakery --dataset bread-v1 --track synthetic --preset base --download
```

The [bread conversation](fixtures/demo.jsonl) has two human messages. The base preset scores their 19 tokens at about **6.895 bits/token**. Higher means the model found the words less predictable. Topic, typos, pasted text and sample selection matter. This metric says nothing about intelligence.

## Stage 1 in plain English

Imagine pausing a conversation just before each word you typed. The evaluator sees the preceding dialogue and the part of your message already typed. It assigns a probability to what comes next. The scorer repeats this for every human token, including the first one. The model sees no other conversations and learns no personal weights. **No training, paid API or GPU required.**

Both pretrained and instruction-tuned models can compete in this stage. Personalized context and fine-tuning are future experiments.

## Bring your own projects

Export each project locally with [conversation-ledger](https://github.com/evintunador/conversation-ledger), then run one or both SmolLM2 presets or a compatible checkpoint. Submit one aggregate JSON per public project, sample and model by pull request. Keep private project results local. Keep the transcripts private. The leaderboard separates model configurations and labels all results **self-reported**. Automated checks catch inconsistent records, but cannot establish that someone actually ran a model on genuine conversations.

| I want to… | Start here |
| --- | --- |
| Run, compare, submit or review scores | [Contributor guide](docs/guide.md) |
| Decide what the benchmark should do | [Requirements and acceptance criteria](docs/requirements.md) |
| Reimplement or audit the calculation | [Scoring and record specification](docs/spec.md) |
| Compare a machine or contribute numerical results | [Conformance guide](docs/conformance.md) |
| Understand planned storage and ranking rules | [Design decisions](docs/design.md) |
| Change the code with a coding agent | [Agent instructions](AGENTS.md) |
