"""Measure runtime differences on public synthetic turns only."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import platform
from types import SimpleNamespace

import torch
import transformers

import score

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REFERENCE = FIXTURES / "conformance.json"


def cases():
    lines = (FIXTURES / "demo.jsonl").read_text(encoding="utf-8").splitlines()
    yield "dialogue", next(score.conversations(lines, Counter()))
    yield "unicode", [("user", "  café\t東京 🥖\n"), ("assistant", "¿Cuánto?"),
                      ("user", "3.14\n\n  typo??")]
    yield "window", [("user", "Wait."), ("assistant", " bread" * 530),
                     ("user", "What was the first word?")]


def measure(device):
    torch.set_num_threads(1)
    torch.manual_seed(0)
    options = dict(revision=score.REVISION, local_files_only=True)
    tokenizer = score.AutoTokenizer.from_pretrained(score.MODEL, **options)
    model = score.AutoModelForCausalLM.from_pretrained(
        score.MODEL, dtype=torch.float32, use_safetensors=True,
        attn_implementation="eager", **options).eval().to(device)

    # Keep indexing and double-precision loss reduction identical on all systems.
    def forward(inputs, use_cache):
        return SimpleNamespace(logits=model(inputs.to(device), use_cache=use_cache).logits.cpu())

    results = {}
    for name, turns in cases():
        ids, mask = score.serialize(turns, tokenizer)
        if name == "window" and not mask[score.WINDOW + 1:].any():
            raise ValueError("fixture no longer exercises truncation")
        encoded = json.dumps([ids.tolist(), mask.tolist()], separators=(",", ":")).encode()
        bits = list(score.losses(forward, ids, mask))
        if len(bits) != int(mask.sum()) or not all(math.isfinite(x) for x in bits):
            raise ValueError("Invalid loss sequence")
        results[name] = dict(input_sha256=hashlib.sha256(encoded).hexdigest(), bits=bits)
    return dict(model=score.MODEL, revision=score.REVISION, window=score.WINDOW,
                stride=score.STRIDE, cases=results)


def compare(reference, run):
    if (reference.keys() != run.keys() or reference["cases"].keys() != run["cases"].keys()
            or any(reference[k] != run[k] for k in reference if k != "cases")):
        raise ValueError("Different suite or evaluator")
    report = {}
    for name, case in run["cases"].items():
        base = reference["cases"][name]
        if case["input_sha256"] != base["input_sha256"]:
            raise ValueError(f"Tokenization or mask mismatch in {name}")
        errors = [a - b for a, b in zip(case["bits"], base["bits"], strict=True)]
        report[name] = dict(tokens=len(errors), mean_delta=math.fsum(errors) / len(errors),
                            mean_absolute_delta=math.fsum(map(abs, errors)) / len(errors),
                            max_absolute_delta=max(map(abs, errors)))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=["cpu", "mps", "cuda"], default="cpu")
    parser.add_argument("--emit-reference", action="store_true", help="Write CPU baseline to stdout")
    args = parser.parse_args()
    if args.emit_reference and args.device != "cpu":
        parser.error("Reference must use CPU")
    run = measure(args.device)
    environment = dict(os=platform.system(), release=platform.release(), arch=platform.machine(),
                       python=platform.python_version(), torch=str(torch.__version__),
                       transformers=transformers.__version__, device=args.device,
                       precision="fp32-eager", threads=1, seed=0)
    if args.device == "cuda":
        environment.update(gpu=torch.cuda.get_device_name(), cuda=torch.version.cuda,
                           hip=torch.version.hip, tf32=torch.backends.cuda.matmul.allow_tf32)
    if args.emit_reference:
        output = dict(environment=environment, run=run)
    else:
        raw = REFERENCE.read_bytes()
        output = dict(environment=environment, reference_sha256=hashlib.sha256(raw).hexdigest(),
                      deltas_bits=compare(json.loads(raw)["run"], run))
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
