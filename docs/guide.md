# Operator guide for agents and hands-on users

[Home](../README.md) · [Leaderboard](../LEADERBOARD.md) · [Scoring spec](spec.md)

Use this guide to run the benchmark. For code changes, read [AGENTS.md](../AGENTS.md). If the user wants a trial, start with the [synthetic example](#reproduce-the-example). Keep installation, reading a real ledger, sending tokens to a server and publishing results separate in scope. Never paste an export into the agent conversation.

## Install the command

For an existing cledger user, install directly with [uv](https://docs.astral.sh/uv/). Run the second command inside the selected project with the user's chosen labels. It invokes `cledger export` internally.

```sh
uv tool install --python 3.12 git+https://github.com/evintunador/know-thy-next.git
know-thy-next --participant robin --project garden --dataset sample-01 --preset base --download
```

Check that the JSON has positive message and token counts and inspect exclusions. Omit `--download` after caching the model. If cledger is missing, [install it separately](https://github.com/evintunador/conversation-ledger) or supply an existing export. For a local checkout, use `uv tool install --python 3.12 .` or `python -m pip install .` in an activated Python 3.12 virtual environment.

The installed command accepts the same arguments as `python score.py`. Omit the JSONL filename to export the current branch in memory. Use an explicit file to freeze the same input across runs. The default track is personal. Use `--track synthetic` for examples. Redirect stdout to a private location outside the project if you want to save a result.

## Use your own model

For a directory of local Transformers weights, substitute the actual public model identity, full revision and location. Here is the base preset expressed as a custom checkpoint.

```sh
know-thy-next --participant robin --project garden --dataset sample-01 \
  --model HuggingFaceTB/SmolLM2-135M --revision 93efa2f097d58c2a74874c7e644dbc9b0cee75a2 \
  --checkpoint pretrained --model-dir /path/to/snapshot
```

Use `--checkpoint instruction` for instruction-tuned weights. The model label and revision are your declarations. The scorer cannot verify that local files match them. Without `--model-dir`, the CLI uses the local Hugging Face cache, or fetches missing public files with `--download`.

### Self-hosted vLLM (experimental)

**Only use a trusted server authorized to receive the conversation.** Token IDs reveal the text. Servers and proxies can log it. Try a synthetic export first. From a clone with the CLI installed, replace the URL, model alias and runtime label with your actual settings.

```sh
know-thy-next fixtures/demo.jsonl --track synthetic --participant demo --project bakery \
  --dataset bread-v1 --preset base --download --vllm http://127.0.0.1:8000/v1 \
  --served-name my-smollm --runtime 0.12.0-bf16
```

Replace the preset with the three custom checkpoint flags above for other models. Only the matching tokenizer is loaded locally in server mode. Supply `--model-dir` instead of `--download` for a local tokenizer. The server needs at least 514 positions. Use HTTPS outside loopback and optionally set `KTN_API_KEY` in the environment. The URL, alias and key stay out of the score. Record the actual server version and precision, including quantization, in the public runtime label.

This adapter has simulated response tests only. It needs [vLLM completion responses](https://github.com/vllm-project/vllm/blob/main/vllm/entrypoints/openai/completion/serving.py) with aligned prompt IDs and observed prompt log probabilities. Check a known fixture against local scoring before using it. A chat-only endpoint or generated-token probabilities are insufficient. Stop if the server cannot provide prompt likelihoods.

## Reproduce the example

Clone the repository if needed. Use your fork and a new branch for submissions.

```sh
git clone https://github.com/evintunador/know-thy-next.git
cd know-thy-next
```

Use Python 3.12 and [uv](https://docs.astral.sh/uv/) in the repo root. The first run downloads public model files. No paid service, GPU or cledger installation is needed for the example.

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
source .venv/bin/activate
python score.py fixtures/demo.jsonl --participant demo --project bakery --dataset bread-v1 --track synthetic --download
python -m unittest -v
TEST_MODEL=1 python -m unittest -v
python leaderboard.py
```

Expect 2 human messages, 19 human tokens, about 130.997 bits, 6.8946 bits/token and 118.979 perplexity. Small floating-point differences are possible. The optional model test checks each token against a separate forward pass ending immediately before that token. The other tests need no weights.

The default is the pretrained [SmolLM2-135M checkpoint](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/tree/93efa2f097d58c2a74874c7e644dbc9b0cee75a2). Its small size makes full next-token distributions practical on CPU. Both this model and its instruction-tuned sibling have been tested. To experiment, supply all three options together, `--model owner/name --revision FULL_COMMIT_SHA --checkpoint pretrained` (or `instruction`). Use a trusted, non-personalized, standard causal Transformers model with safetensors, at least 512 positions, and a lossless tokenizer in the same revision. Check alignment before relying on another model. The template stays fixed even for instruction-tuned models.

## Score a private export

First cache the model using the synthetic run above. From this repo, replace the source path and public labels below. Use only exports you are authorized to process.

```sh
umask 077
mkdir -p private
(cd /path/to/source-repo && cledger export) > private/ledger.jsonl
python score.py private/ledger.jsonl --participant robin --project garden --dataset sample-01 --track personal > private/result.json
cat private/result.json
```

[conversation-ledger](https://github.com/evintunador/conversation-ledger) exports the current branch by default. The JSONL may contain secrets, third-party data and raw payloads. Keep it local. Without `--download`, model loading uses cached files only. The scorer writes aggregate JSON to stdout and does not include transcripts, source IDs, paths or content hashes. Public labels and even aggregate statistics can be identifying.

Use one participant per export. Review the source locally for automated user turns, duplicates, redactions, forks and missing history. If needed, select entire streams in advance and keep their original events. Different known human IDs cause an error. Missing IDs, shared identities and harness-inserted user text make actual authorship impossible to establish automatically.

## Compare projects and models

Cache the second preset once with the demo. Then score each project export against both cached models. In this example you have saved two separate exports as `private/garden.jsonl` and `private/tools.jsonl`. Use public aliases if project names are sensitive.

```sh
python score.py fixtures/demo.jsonl --participant demo --project bakery --dataset bread-v1 --track synthetic --preset instruct --download
for project in garden tools; do
  for model in base instruct; do
    python score.py "private/$project.jsonl" --participant robin --project "$project" \
      --dataset sample-01 --track personal --preset "$model" \
      > "private/robin-$project-sample-01-$model.json" || break 2
  done
done
```

Reuse the exact export across models. Change the sample label when the export changes. Compare rows within one model configuration. More tokens can mean more conversation or just a different tokenizer.

## Submit a result

Submit only synthetic examples or results derived entirely from publicly accessible projects and public cledger records. Keep private results local, even in aggregate. The current board is provisional. Its automated check cannot enforce source visibility. The [planned default ranking](design.md#canonical-means-the-default-view) will require reproduction and coverage checks.

1. Choose a pseudonym, a project alias and an opaque sample label. Reuse that dataset label only for the same sample. Describe your sampling rule in the PR without identifying the underlying work.
2. Review the aggregate, including counts and exclusions. Copy only that JSON into a new file such as `scores/robin-garden-sample-01.json`.
3. Run `python leaderboard.py`, then `python -m unittest -v`. Open a pull request with just the new JSON and updated `LEADERBOARD.md`. Inspect the diff for private information before sharing.

The board orders self-reported results by descending token-weighted bits/token within each track and full evaluation configuration. Dataset labels identify individual samples. Different samples can vary greatly in size and difficulty. The board checks arithmetic, not authorship or execution. Synthetic scores stay separate. Personalized harnesses and fine-tunes are outside this protocol.

### What can reviewers check?

In your PR, link the public project commit and public ledger revision for real submissions and describe how you selected conversations. A commit link can establish that a project exists. It cannot connect a private transcript to that project. Never attach private evidence. Reviewers can repeat a run locally if they already have authorized access to the same export. They should use the trusted scorer at the stated revision, compare counts exactly and report any numerical differences. Even a matching rerun cannot prove who wrote the messages or whether the sample was cherry-picked.

For a score-only PR, reviewers should check that the diff adds only aggregate records and regenerates the board, read all public fields for sensitive details, and inspect the automated check. Run the validator from a trusted checkout with `python -I leaderboard.py --check /path/to/submission`. Keep credentials and private exports out of untrusted checkouts.
