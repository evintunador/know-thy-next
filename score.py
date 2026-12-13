"""Local, teacher-forced scoring of cledger text turns."""
import argparse
from http.client import HTTPConnection, HTTPSConnection, HTTPException
import os
import subprocess
from urllib.parse import urlsplit
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "HuggingFaceTB/SmolLM2-135M"
REVISION = "93efa2f097d58c2a74874c7e644dbc9b0cee75a2"
PRESETS = {
    "base": (MODEL, REVISION, "pretrained"),
    "instruct": ("HuggingFaceTB/SmolLM2-135M-Instruct",
                 "12fd25f77366fa6b3b4b768ec3050bf629380bac", "instruction"),
}
WINDOW = 512
STRIDE = 256


def conversations(lines, counts):
    streams = defaultdict(dict)
    authors = set()
    for number, line in enumerate(lines, 1):
        try:
            event = json.loads(line)
            if event["schema"] != "annals/v1" or not isinstance(event["kind"], str):
                raise ValueError
            if event["kind"] != "conversation_turn":
                counts["other_events"] += 1
                continue
            stream = event["stream"]
            key, seq = stream["id"], stream["seq"]
            if not isinstance(key, str) or not key or type(seq) is not int or seq < 0:
                raise ValueError
            if stream.get("parent"):
                counts["child_turns"] += 1
                continue
            content = event["content"]
            role, actor = content["role"], event["actor"]["type"]
            if (role, actor) not in (("user", "human"), ("assistant", "agent")):
                counts["other_roles"] += 1
                continue
            blocks = content["blocks"]
            if not isinstance(blocks, list):
                raise ValueError
            if any(b["type"] != "text" for b in blocks):
                counts["nontext_turns"] += 1
                continue
            body = "".join(b["text"] for b in blocks)
            if not body:
                counts["empty_turns"] += 1
                continue
            if seq in streams[key]:
                raise ValueError
            if role == "user" and event["actor"].get("id"):
                authors.add(event["actor"]["id"])
            streams[key][seq] = (role, body)
        except (ValueError, KeyError, TypeError, AttributeError):
            raise ValueError(f"Invalid or ambiguous cledger event on line {number}") from None
    if len(authors) > 1:
        raise ValueError("Multiple human IDs. Select a single participant before scoring.")
    for turns in streams.values():
        if any(role == "user" for role, _ in turns.values()):
            yield [turns[i] for i in sorted(turns)]
        else:
            counts["assistant_only_turns"] += len(turns)


def serialize(turns, tokenizer):
    ids, mask = [], []
    for role, body in turns:
        for text, target in [(role + ": ", False), (body, role == "user"), ("\n", False)]:
            tokens = tokenizer.encode(text, add_special_tokens=False)
            if tokenizer.decode(tokens, clean_up_tokenization_spaces=False) != text or not tokens:
                raise ValueError("Tokenizer cannot preserve the exact text")
            ids.extend(tokens)
            mask.extend([target] * len(tokens))
    return torch.tensor(ids), torch.tensor(mask)


def prompt_losses(endpoint, name, prompt, positions):
    """Request observed prompt-token log probabilities from a vLLM server."""
    url = urlsplit(endpoint)
    if (url.scheme not in ("http", "https") or not url.hostname or url.username
            or url.query or url.fragment):
        raise ValueError("Expected a server URL without credentials or query parameters")
    if url.scheme == "http" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise ValueError("Use HTTPS for non-loopback servers")
    client = HTTPSConnection if url.scheme == "https" else HTTPConnection
    conn = client(url.hostname, url.port, timeout=120)
    headers = {"Content-Type": "application/json"}
    if key := os.environ.get("KTN_API_KEY"):
        headers["Authorization"] = "Bearer " + key
    body = dict(model=name, prompt=prompt, prompt_logprobs=1, max_tokens=1,
                return_token_ids=True, add_special_tokens=False, temperature=0)
    try:
        conn.request("POST", url.path.rstrip("/") + "/completions", json.dumps(body), headers)
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        choice = json.load(response)["choices"][0]
        rows = choice["prompt_logprobs"]
        if choice["prompt_token_ids"] != prompt or len(rows) != len(prompt):
            raise ValueError("token alignment")
        values = [rows[i][str(prompt[i])]["logprob"] for i in positions]
        if any(type(v) not in (float, int) or not math.isfinite(v) or v > 0 for v in values):
            raise ValueError("invalid probability")
        return [-v / math.log(2) for v in values]
    except (HTTPException, OSError, KeyError, IndexError, TypeError, ValueError):
        raise ValueError("Server failed to return aligned prompt token IDs and log probabilities") from None
    finally:
        conn.close()


@torch.inference_mode()
def losses(model, ids, mask, window=WINDOW, stride=STRIDE):
    # Position i predicts i+1. Overlap supplies history only.
    for first in range(1, len(ids), stride):
        end = min(first + stride, len(ids))
        targets = torch.arange(first, end)[mask[first:end]]
        if not len(targets):
            continue
        start = max(0, first - 1 - (window - stride))
        if isinstance(model, tuple):
            yield from prompt_losses(*model, ids[start:end].tolist(), (targets - start).tolist())
            continue
        inputs = ids[start:end - 1]
        logits = model(inputs[None], use_cache=False).logits[0]
        selected = logits[targets - 1 - start].double()
        bits = torch.nn.functional.cross_entropy(selected, ids[targets], reduction="none")
        yield from (bits / math.log(2)).tolist()


def score(lines, model, tokenizer):
    excluded = Counter()
    totals = []
    messages = tokens = truncated = 0
    for turns in conversations(lines, excluded):
        ids, mask = serialize(turns, tokenizer)
        messages += sum(role == "user" for role, _ in turns)
        tokens += int(mask.sum())
        truncated += int(mask[WINDOW + 1:].sum())
        totals.append(math.fsum(losses(model, ids, mask)))
    if not tokens:
        raise ValueError(f"No eligible human text. Exclusions {dict(excluded)}")
    total = math.fsum(totals)
    return dict(conversations=len(totals), messages=messages, tokens=tokens,
                truncated_tokens=truncated, excluded=dict(excluded), bits=total,
                bits_per_token=total / tokens, perplexity=2 ** (total / tokens))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, nargs="?", help="JSONL file, defaults to cledger export in cwd")
    parser.add_argument("--model-dir", type=Path, help="Local checkpoint or server tokenizer directory")
    parser.add_argument("--vllm", help="Send conversation token IDs to a trusted vLLM /v1 URL")
    parser.add_argument("--served-name", help="Model alias on the server")
    parser.add_argument("--runtime", help="Public server version, precision and quantization label")
    parser.add_argument("--participant", required=True)
    parser.add_argument("--project", required=True, help="Public project label or alias")
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--track", choices=["synthetic", "personal"], default="personal")
    parser.add_argument("--model", help="Alternative Hugging Face owner/name")
    parser.add_argument("--revision", help="Full commit SHA of alternative model and tokenizer")
    parser.add_argument("--checkpoint", choices=["pretrained", "instruction"])
    parser.add_argument("--download", action="store_true", help="Allow fetching public model files")
    args = parser.parse_args()
    for label in (args.participant, args.project, args.dataset):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", label):
            parser.error("Use 1–64 letters, digits, underscores or hyphens for public labels")
    if (args.model_dir or args.vllm) and not (args.preset or args.model):
        parser.error("Identify the checkpoint explicitly with --preset or --model and revision")
    if any(x is not None for x in (args.model, args.revision, args.checkpoint)):
        if args.preset:
            parser.error("Use either --preset or a custom model")
        if not (re.fullmatch(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+", args.model or "")
                and re.fullmatch(r"[0-9a-f]{40}", args.revision or "") and args.checkpoint):
            parser.error("Supply --model owner/name, --revision <40 hex digits> and --checkpoint together")
    else:
        args.model, args.revision, args.checkpoint = PRESETS[args.preset or "base"]
    if args.model_dir and (args.download or not args.model_dir.is_dir()):
        parser.error("--model-dir requires an existing directory and offline operation")
    if args.vllm:
        if not args.runtime or not re.fullmatch(r"[A-Za-z0-9_.+-]{1,64}", args.runtime):
            parser.error("Declare --runtime with server version and precision, e.g. 0.12.0-bf16")
    elif args.runtime or args.served_name:
        parser.error("--runtime and --served-name require --vllm")
    options = (dict(local_files_only=True) if args.model_dir else
               dict(revision=args.revision, local_files_only=not args.download))
    source = args.model_dir or args.model
    torch.set_num_threads(1)
    tokenizer = AutoTokenizer.from_pretrained(source, **options)
    inference = "cpu-fp32-eager"
    if args.vllm:
        model = (args.vllm, args.served_name or args.model)
        inference = "vllm-" + args.runtime
    else:
        model = AutoModelForCausalLM.from_pretrained(
            source, dtype=torch.float32, use_safetensors=True, attn_implementation="eager", **options
        ).eval()
        if getattr(model.config, "max_position_embeddings", 0) < WINDOW:
            parser.error("Model must support at least 512 input positions")
    config = dict(stage="unpersonalized", checkpoint=args.checkpoint, model=args.model,
                  revision=args.revision, tokenizer="same-revision", template="role-text-v1",
                  protocol="cledger-text-v1", window=WINDOW, stride=STRIDE,
                  inference=inference, torch=torch.__version__.split("+")[0],
                  transformers=transformers.__version__)
    try:
        if args.export:
            with args.export.open(encoding="utf-8") as lines:
                metrics = score(lines, model, tokenizer)
        else:
            try:
                result = subprocess.run(["cledger", "export"], stdout=subprocess.PIPE, check=True)
            except (OSError, subprocess.CalledProcessError):
                parser.error("Run inside a repository with working cledger export or pass a JSONL file")
            metrics = score(result.stdout.splitlines(), model, tokenizer)
        print(json.dumps(dict(participant=args.participant, project=args.project, dataset=args.dataset,
                              track=args.track, config=config, **metrics), indent=2, allow_nan=False))
    except (ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
