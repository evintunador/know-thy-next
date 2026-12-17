"""Render aggregate records without loading models or submitted code."""
from collections import defaultdict
import argparse
import json
import math
from pathlib import Path
import re


def validate(row):
    fields = {"participant", "project", "dataset", "track", "config", "tokens", "messages",
              "conversations", "truncated_tokens", "excluded", "bits", "bits_per_token", "perplexity"}
    if not isinstance(row, dict) or set(row) != fields:
        raise ValueError("missing or unexpected record fields")
    for field in ("participant", "project", "dataset"):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", row[field]):
            raise ValueError("invalid public label")
    if row["track"] not in ("synthetic", "personal"):
        raise ValueError("invalid track")
    config = row["config"]
    if set(config) != {"stage", "model", "revision", "checkpoint", "tokenizer", "template",
                       "protocol", "window", "stride", "inference", "torch", "transformers"}:
        raise ValueError("missing or unexpected configuration fields")
    if not re.fullmatch(r"[0-9a-f]{40}", config["revision"]):
        raise ValueError("expected full model commit SHA")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+", config["model"]):
        raise ValueError("expected model owner/name")
    if config["checkpoint"] not in ("pretrained", "instruction"):
        raise ValueError("invalid checkpoint type")
    if set(row["excluded"]) - {"child_turns", "other_events", "other_roles", "nontext_turns",
                               "empty_turns", "assistant_only_turns"}:
        raise ValueError("unknown exclusion")
    if config["stage"] != "unpersonalized":
        raise ValueError("unsupported stage")
    for field in ("model", "revision", "checkpoint", "tokenizer", "template", "protocol",
                  "inference", "torch", "transformers"):
        if not re.fullmatch(r"[a-zA-Z0-9_./+-]+", config[field]):
            raise ValueError("invalid configuration")
    for n in (config["stride"], config["window"], row["tokens"], row["messages"],
              row["conversations"], row["truncated_tokens"], *row["excluded"].values()):
        if type(n) is not int or n < 0:
            raise ValueError("invalid count")
    if not (0 < config["stride"] <= config["window"]
            and 0 < row["conversations"] <= row["messages"] <= row["tokens"]
            and row["truncated_tokens"] <= row["tokens"]):
        raise ValueError("inconsistent counts")
    for field in ("bits", "bits_per_token", "perplexity"):
        if type(row[field]) not in (float, int) or not math.isfinite(row[field]):
            raise ValueError("invalid metric")
    mean = row["bits"] / row["tokens"]
    if not (math.isfinite(mean) and mean >= 0 and math.isclose(mean, row["bits_per_token"])
            and math.isclose(2 ** mean, row["perplexity"])):
        raise ValueError("inconsistent metrics")


def render(records):
    groups = defaultdict(list)
    seen = set()
    samples = {}
    for row in records:
        validate(row)
        group = row["track"], json.dumps(row["config"], sort_keys=True)
        sample = row["track"], row["participant"], row["project"], row["dataset"]
        if (group, sample) in seen:
            raise ValueError("duplicate project/sample for the same evaluator")
        seen.add((group, sample))
        counts = row["messages"], row["conversations"], row["excluded"]
        if samples.setdefault((sample, row["config"]["protocol"]), counts) != counts:
            raise ValueError("same sample has different message, conversation or exclusion counts")
        groups[group].append(row)
    lines = ["# Human surprisal", "", "[Participation rules](docs/guide.md#submit-a-result) · Synthetic examples only, "
             "highest bits per human token first. Personal rankings await public annals evidence.", ""]
    for (track, key), rows in sorted(groups.items()):
        c = json.loads(key)
        lines.extend([
            f"## {track.title()} · {c['stage']} · {c['model']}",
            "",
            f"`{c['checkpoint']}@{c['revision']}` · tokenizer `{c['tokenizer']}`<br>",
            f"{c['protocol']} · {c['template']} · window {c['window']} · stride {c['stride']}<br>",
            f"{c['inference']} · torch {c['torch']} · transformers {c['transformers']}",
            "",
            "| Participant | Project | Sample | Bits/token | Bits | Perplexity | Tokens | Messages | Conversations |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|",
        ])
        for r in sorted(rows, key=lambda r: (-r["bits_per_token"], r["participant"], r["project"], r["dataset"])):
            lines.append("| {participant} | {project} | {dataset} | {bits_per_token:.4f} | {bits:.3f} | "
                         "{perplexity:.3f} | {tokens} | {messages} | {conversations} |".format(**r))
        lines.append("")
    return "\n".join(lines)


def read_scores(root):
    for path in sorted((root / "scores").glob("*.json")):
        try:
            if path.is_symlink() or path.stat().st_size > 16384:
                raise ValueError("expected a small regular score file")
            row = json.loads(path.read_text(encoding="utf-8"))
            validate(row)
            if row["track"] != "synthetic":
                raise ValueError("personal rankings require public annals batches, currently unsupported")
            yield row
        except (KeyError, TypeError, AttributeError, ValueError, OverflowError) as error:
            raise SystemExit(f"{path}: invalid score ({error})") from None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, metavar="ROOT", help="Check a repo without writing")
    args = parser.parse_args()
    root = args.check or Path(".")
    board = root / "LEADERBOARD.md"
    output = render(read_scores(root))
    if args.check:
        if board.is_symlink() or board.read_text(encoding="utf-8") != output:
            raise SystemExit("Regenerate LEADERBOARD.md with python leaderboard.py")
    else:
        board.write_text(output, encoding="utf-8")
